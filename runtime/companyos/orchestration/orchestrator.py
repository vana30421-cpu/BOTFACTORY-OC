"""The Orchestrator: the executable form of ``ai/orchestration/README.md``.

    request -> CEO/entry -> Planner -> Task Decomposer -> selection -> spawning
            -> parallel execution -> aggregation -> review -> (rework) -> synthesis

Everything it coordinates is replaceable: the registry reads Markdown specs, the
provider is an interface, the scheduler only knows about a DAG, and the
reviewers are whichever reviewer specs the repository contains.
"""

from __future__ import annotations

import asyncio
from typing import Any, Mapping, Sequence

from ..config import Budget, RuntimeConfig
from ..errors import LimitExceeded, NoSuitableAgentError
from ..ids import now
from ..memory.scratch import RunScratchpad
from ..memory.store import MemoryStore
from ..models import AgentResult, RunRecord, Task, TaskGraph
from ..observability import EventBus, EventType, JsonlSink
from ..providers import Provider, resolve_provider
from ..registry import AgentRegistry
from ..registry import capabilities as caps
from ..status import RunStatus, TaskStatus, Verdict
from ..tools import ToolRegistry
from .aggregator import Aggregation, ResultAggregator
from .agent_map import build_agent_map
from .context import ContextBuilder
from .decomposer import TaskDecomposer
from .planner import Planner
from .reviewer import ReviewCoordinator
from .scheduler import DAGScheduler
from .selector import AgentSelector
from .spawner import AgentSpawner
from .synthesizer import Synthesizer

#: Agent budget held back for the reviewers, so execution cannot consume it all.
_REVIEWER_RESERVE = 2


class Orchestrator:
    """Runs one request end to end."""

    def __init__(
        self,
        config: RuntimeConfig,
        *,
        registry: AgentRegistry | None = None,
        provider: Provider | None = None,
        tools: ToolRegistry | None = None,
        memory: MemoryStore | None = None,
        bus: EventBus | None = None,
        entry_agent: str | None = None,
        trace_to_disk: bool = True,
    ) -> None:
        self.config = config
        self.registry = registry or AgentRegistry.discover(config.root)
        self.provider = provider or resolve_provider(config.provider)
        self.tools = tools or ToolRegistry.default()
        self.bus = bus or EventBus()
        self.selector = AgentSelector(self.registry)
        self.entry_agent = entry_agent or self.registry.ceo_id
        self.trace_to_disk = trace_to_disk

        if memory is None:
            from ..memory.filestore import FileMemoryStore

            memory = FileMemoryStore(
                config.root, allow_promotion=config.allow_memory_promotion
            )
        self.memory = memory
        from ..memory.ledger import RequestLedger

        self.request_ledger = (
            RequestLedger(config.traces_dir / "request-ledger.jsonl")
            if config.request_ledger_enabled else None
        )
        from ..memory.improvement import ImprovementJournal

        self.improvement_journal = (
            ImprovementJournal(config.traces_dir / "improvement-journal.jsonl")
            if config.improvement_journal_enabled else None
        )

    # -- public API ------------------------------------------------------------

    def run_sync(self, request: str, **kwargs: Any) -> RunRecord:
        """Blocking wrapper around :meth:`run`, for CLI and scripts."""
        return asyncio.run(self.run(request, **kwargs))

    async def run(
        self, request: str, *, cancel: asyncio.Event | None = None
    ) -> RunRecord:
        """Execute a request and return the complete run record."""
        run = RunRecord(request=request.strip(), entry_agent=self.entry_agent)
        budget = Budget(self.config.limits)
        scratch = RunScratchpad(run.id)
        sink: JsonlSink | None = None

        if self.trace_to_disk:
            try:
                sink = JsonlSink(self.config.traces_dir, run.id)
                self.bus.subscribe(sink)
            except OSError:  # pragma: no cover - unwritable trace dir is not fatal
                sink = None

        self.bus.emit(
            EventType.RUN_STARTED,
            run_id=run.id,
            agent_id=self.entry_agent,
            message=run.request[:120],
            data={"provider": self.provider.describe(), "limits": budget.snapshot()["limits"]},
        )

        try:
            # Memory files are the source of truth. Refresh the retrieval index
            # before every request; never carry stale cached context forward.
            refresh_memory = getattr(self.memory, "refresh", None)
            if callable(refresh_memory):
                refresh_memory()

            # Fail fast on a misconfigured provider before planning or spawning.
            self.provider.preflight()
            await self._execute_run(run, budget, scratch, cancel)
        except asyncio.CancelledError:
            run.status = RunStatus.CANCELLED
            run.errors.append("run cancelled")
            raise
        except LimitExceeded as exc:
            run.errors.append(str(exc))
            self.bus.emit(
                EventType.LIMIT_HIT, run_id=run.id, message=str(exc), data={"limit": exc.limit}
            )
            if run.status not in (RunStatus.AWAITING_APPROVAL,):
                run.status = RunStatus.COMPLETED if run.final_output else RunStatus.FAILED
        except Exception as exc:  # noqa: BLE001 - a run must always return a record
            run.status = RunStatus.FAILED
            run.errors.append(f"{type(exc).__name__}: {exc}")
            self.bus.emit(EventType.RUN_FAILED, run_id=run.id, message=str(exc))
        finally:
            run.completed_at = now()
            run.budget = budget.snapshot()
            run.events = self.bus.to_list()
            self.bus.emit(
                EventType.RUN_COMPLETED,
                run_id=run.id,
                message=run.status.value,
                data={
                    "duration_s": round(run.duration_s, 3),
                    "usage": run.usage.to_dict(),
                    "agents_spawned": budget.agents_spawned,
                },
            )
            run.events = self.bus.to_list()
            if sink is not None:
                sink.close()
            improvement_record = None
            if self.improvement_journal is not None:
                try:
                    improvement_record = self.improvement_journal.append_run(run)
                except OSError as exc:
                    self.bus.emit(EventType.RUN_FAILED, run_id=run.id, message=f"improvement journal write failed: {exc}")
            if self.request_ledger is not None:
                task_statuses: dict[str, int] = {}
                for task in run.graph or []:
                    key = task.status.value
                    task_statuses[key] = task_statuses.get(key, 0) + 1
                proposals = getattr(self.memory, "proposals", lambda: [])()
                try:
                    self.request_ledger.append({
                        "run_id": run.id,
                        "request_summary": run.request,
                        "status": run.status.value,
                        "duration_s": round(run.duration_s, 3),
                        "entry_agent": self.entry_agent,
                        "task_count": len(run.graph or []),
                        "task_statuses": task_statuses,
                        "memory_proposals": sum(1 for p in proposals if not p.run_id or p.run_id == run.id),
                        "error_count": len(run.errors),
                        "review_verdicts": [r.verdict.value for r in run.reviews],
                        "improvement_candidates": len((improvement_record or {}).get("candidates", [])),
                    })
                except OSError as exc:
                    self.bus.emit(EventType.RUN_FAILED, run_id=run.id, message=f"request ledger write failed: {exc}")

        return run

    def agent_map(self, run: RunRecord) -> dict:
        """The Agent Map document for a finished or in-flight run."""
        return build_agent_map(run, self.registry)

    # -- the pipeline ----------------------------------------------------------

    async def _execute_run(
        self,
        run: RunRecord,
        budget: Budget,
        scratch: RunScratchpad,
        cancel: asyncio.Event | None,
    ) -> None:
        planner = Planner(self.registry, self.provider, self.config, self.bus, self.memory)
        decomposer = TaskDecomposer(self.registry, self.provider, self.config, self.bus)
        aggregator = ResultAggregator()
        review_coordinator = ReviewCoordinator(
            self.registry, self.selector, self.provider, self.config, self.bus
        )
        synthesizer = Synthesizer(
            self.registry, self.provider, self.config, self.bus, self.entry_agent
        )
        context_builder = ContextBuilder(self.config, self.memory)
        spawner = AgentSpawner(
            self.config, self.provider, self.tools, self.bus, budget, self.memory, scratch
        )
        scheduler = DAGScheduler(self.config, self.bus, run.id)

        # T0/T1 fast lane: deterministic, single-task informational requests
        # skip two planning model round-trips. Risky/actionable requests always
        # use the full planner + decomposer pipeline.
        self._set_status(run, RunStatus.PLANNING)
        if self._is_t0_t1_fast_path(run.request):
            detected = caps.extract(run.request)
            ranked = sorted(detected.items(), key=lambda item: (-item[1], item[0]))
            required = [ranked[0][0]] if ranked else ["operations.process"]
            plan = {
                "objective": run.request,
                "success_criteria": ["Answer the bounded informational request accurately."],
                "strategy": "T0/T1 deterministic single-task fast path.",
                "required_capabilities": required,
                "divisions": sorted(caps.divisions_for(required)),
                "risks": [],
                "parallelizable": False,
                "fast_path": "t0_t1",
            }
            task = Task(
                objective=run.request,
                description="Bounded informational response; no external state changes or tool actions.",
                required_capabilities=required,
                acceptance_criteria=["Directly answer the request; state uncertainty where evidence is insufficient."],
            )
            graph = TaskGraph([task])
            self.bus.emit(EventType.PLAN_CREATED, run_id=run.id, agent_id="orchestration/planner",
                          message=run.request[:120], data={"required_capabilities": required, "fast_path": True})
            self.bus.emit(EventType.TASKS_DECOMPOSED, run_id=run.id, agent_id="orchestration/task-decomposer",
                          message="1 task in 1 wave (fast path)", data={"tasks": [{"id": task.id, "objective": task.objective, "dependencies": []}], "waves": [[task.id]], "fast_path": True})
        else:
            plan, plan_usage = await planner.plan(run.request, run_id=run.id)
            budget.charge_tokens(plan_usage.total)
            max_tasks = max(1, self.config.limits.max_agents - _REVIEWER_RESERVE)
            graph, decompose_usage = await decomposer.decompose(
                run.request, plan, run_id=run.id, max_tasks=max_tasks
            )
            budget.charge_tokens(decompose_usage.total)
        run.plan = plan
        run.graph = graph
        run.root_task_id = graph.tasks[0].id if len(graph) else None

        # 3. SELECT -------------------------------------------------------------
        self._set_status(run, RunStatus.SPAWNING)
        self._assign_agents(graph, plan, run)

        async def execute(task: Task) -> AgentResult:
            return await self._run_task(
                task, graph, run, spawner, context_builder, plan
            )

        # 4-6. EXECUTE -> REVIEW -> REWORK --------------------------------------
        aggregation = Aggregation()
        review = None
        pending: set[str] | None = None

        while True:
            try:
                budget.charge_iteration()
            except LimitExceeded as exc:
                self.bus.emit(
                    EventType.LIMIT_HIT, run_id=run.id, message=str(exc),
                    data={"limit": exc.limit},
                )
                break

            self._set_status(run, RunStatus.RUNNING)
            await scheduler.run(
                graph, execute, cancel=cancel, results=run.results, only=pending
            )
            if cancel is not None and cancel.is_set():
                run.status = RunStatus.CANCELLED
                run.errors.append("run cancelled")
                return

            aggregation = aggregator.collect(graph, run.results)

            self._set_status(run, RunStatus.REVIEWING)
            review = await review_coordinator.review(
                run.request, aggregation, run_id=run.id, concerns=self._concerns(graph)
            )
            run.reviews.append(review)
            budget.charge_tokens(review.usage.total)

            if review.verdict.needs_human:
                run.requires_human_approval = True
                run.approval_reason = (
                    f"{review.verdict.value} from {review.reviewer}: {review.summary}"
                )
                break
            if not review.verdict.needs_rework:
                break

            pending = self._open_rework(graph, review, budget, run)
            if not pending:
                break
            self._set_status(run, RunStatus.RETRYING)

        # 7. SYNTHESIZE ---------------------------------------------------------
        self._set_status(run, RunStatus.SYNTHESIZING)
        run.final_output, synth_usage = await synthesizer.synthesize(
            run.request, aggregation, review, run_id=run.id, plan=plan
        )
        try:
            budget.charge_tokens(synth_usage.total)
        except LimitExceeded:
            pass  # the answer is already composed; do not discard it

        spawner.terminate_all("run finished")
        self._record_memory_proposals(run)

        if run.requires_human_approval:
            run.status = RunStatus.AWAITING_APPROVAL
        elif aggregation.empty:
            run.status = RunStatus.FAILED
        else:
            run.status = RunStatus.COMPLETED

    # -- stages ----------------------------------------------------------------

    def _assign_agents(
        self, graph: TaskGraph, plan: Mapping[str, Any], run: RunRecord
    ) -> None:
        """Capability-match every task to an agent definition, before execution."""
        assigned: set[str] = set()
        for task in graph:
            required = task.required_capabilities or list(
                plan.get("required_capabilities") or []
            )[:1]
            text = f"{task.objective}\n{task.description}"
            try:
                # Prefer staffing a specialist not already working this run --
                # two tasks that both half-match one agent are better served by
                # two agents. Reuse is still allowed when nothing else fits.
                try:
                    candidate = self.selector.select(required, text, exclude=assigned)
                except NoSuitableAgentError:
                    candidate = self.selector.select(required, text)
            except NoSuitableAgentError as exc:
                # task-routing.md: no match escalates rather than guessing.
                task.mark(TaskStatus.FAILED, error=str(exc))
                self.bus.emit(
                    EventType.SELECTION_FAILED,
                    run_id=run.id,
                    task_id=task.id,
                    message=str(exc),
                    data={"required_capabilities": required},
                )
                continue

            task.assigned_agent = candidate.agent_id
            assigned.add(candidate.agent_id)
            self.bus.emit(
                EventType.AGENT_SELECTED,
                run_id=run.id,
                task_id=task.id,
                agent_id=candidate.agent_id,
                message=f"{candidate.definition.name} (score {candidate.score:.2f})",
                data=candidate.to_dict(),
            )

    async def _run_task(
        self,
        task: Task,
        graph: TaskGraph,
        run: RunRecord,
        spawner: AgentSpawner,
        context_builder: ContextBuilder,
        plan: Mapping[str, Any],
    ) -> AgentResult:
        """Spawn one temporary instance, run it, retire it."""
        definition = self.registry.get(task.assigned_agent or "")
        task.attempts += 1
        bundle = context_builder.build(
            task, graph, run.results, plan=plan, request=run.request
        )
        instance = spawner.spawn(
            definition,
            task,
            bundle,
            run_id=run.id,
            parent_agent_id=self.registry.supervisor_for(definition) or self.entry_agent,
        )
        try:
            return await instance.run()
        finally:
            spawner.retire(instance)

    def _open_rework(
        self, graph: TaskGraph, review, budget: Budget, run: RunRecord
    ) -> set[str]:
        """Return tasks to a specialist with the findings attached.

        Per ``execution-lifecycle.md`` this is a *deterministic* failure path:
        the work goes back to its author with the review findings, not a blind
        retry, and only while attempts and agent budget remain.
        """
        rework: set[str] = set()
        for task_id in review.tasks_needing_rework:
            task = graph.get(task_id)
            if task is None or task.attempts >= self.config.limits.max_attempts_per_task:
                continue
            if budget.agents_remaining() <= 0:
                break
            task.findings = [f.to_dict() for f in review.findings_for(task_id)]
            task.output = None
            task.error = None
            task.completed_at = None
            task.mark(TaskStatus.RETRYING)
            run.results.pop(task_id, None)
            rework.add(task_id)
            self.bus.emit(
                EventType.TASK_RETRY,
                run_id=run.id,
                task_id=task_id,
                agent_id=task.assigned_agent or "",
                message=f"attempt {task.attempts + 1} with {len(task.findings)} finding(s)",
                data={"findings": task.findings},
            )
        return rework

    # -- helpers ---------------------------------------------------------------

    @staticmethod
    def _is_t0_t1_fast_path(request: str) -> bool:
        """Allow only short, clearly informational requests with no action intent."""
        normalized = " ".join(request.lower().split())
        if not normalized or len(normalized) > 500:
            return False
        prefixes = ("what is ", "what are ", "define ", "explain ", "summarize ", "translate ")
        if not normalized.startswith(prefixes):
            return False
        blocked = (
            "deploy", "delete", "remove", "modify", "change", "create", "implement",
            "install", "execute", "run ", "production", "database", "credential",
            "password", "token", "authentication", "authorization", "payment",
            "security", "medical", "diagnos", "legal", "invest", "financial",
            "transfer", "send ", "publish", "commit", "merge",
        )
        return not any(term in normalized for term in blocked)

    def _set_status(self, run: RunRecord, status: RunStatus) -> None:
        run.status = status
        self.bus.emit(EventType.RUN_STATUS, run_id=run.id, message=status.value)

    @staticmethod
    def _concerns(graph: TaskGraph) -> list[str]:
        """Which reviewer specialities this work calls for."""
        concerns = {"correctness"}
        for task in graph:
            for capability in task.required_capabilities:
                namespace = caps.namespace(capability)
                if namespace == "security":
                    concerns.add("security")
                elif capability.startswith("engineering.testing") or namespace == "devops":
                    concerns.add("quality")
                elif namespace == "docs":
                    concerns.add("documentation")
        return sorted(concerns)

    def _record_memory_proposals(self, run: RunRecord) -> None:
        """Surface proposed memory writes without persisting them."""
        proposals = getattr(self.memory, "proposals", lambda: [])()
        for proposal in proposals:
            if proposal.run_id and proposal.run_id != run.id:
                continue
            self.bus.emit(
                EventType.MEMORY_PROPOSED,
                run_id=run.id,
                task_id=proposal.task_id,
                agent_id=proposal.agent_id,
                message=f"{proposal.store}: {proposal.text[:80]}",
                data=proposal.to_dict(),
            )


def run_request(request: str, config: RuntimeConfig, **kwargs: Any) -> RunRecord:
    """One-call convenience entry point."""
    return Orchestrator(config, **kwargs).run_sync(request)
