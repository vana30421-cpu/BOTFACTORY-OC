#!/usr/bin/env python3
"""Run one AI mode cycle over the repository-backed queue and leases."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

ROOT_MARKERS = (("ai", "agents"), ("ai", "orchestration"))


def find_root(start: Path | None = None) -> Path:
    here = (start or Path.cwd()).resolve()
    for candidate in (here, *here.parents):
        if all(candidate.joinpath(*parts).is_dir() for parts in ROOT_MARKERS):
            return candidate
    raise SystemExit(f"CompanyOS root not found above {here}")


def now() -> datetime:
    return datetime.now(timezone.utc)


def parse_time(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def dump_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def active_leases(leases: list[dict[str, Any]], current: datetime) -> list[dict[str, Any]]:
    result = []
    for lease in leases:
        try:
            if parse_time(lease["expires_at"]) > current:
                result.append(lease)
        except (KeyError, ValueError):
            continue
    return result


def scopes_overlap(left: dict[str, Any], right: dict[str, Any]) -> bool:
    left_scope = set(left.get("scope", [])) | set(left.get("files", []))
    right_scope = set(right.get("scope", [])) | set(right.get("files", []))
    return bool(left_scope & right_scope)


def validate_state(queue: dict[str, Any], leases_doc: dict[str, Any], config: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    for key in ("schema_version", "tasks"):
        if key not in queue:
            errors.append(f"queue missing {key}")
    for key in ("schema_version", "leases"):
        if key not in leases_doc:
            errors.append(f"leases missing {key}")
    for key in ("schema_version", "modes", "paths", "leases", "scheduler"):
        if key not in config:
            errors.append(f"config missing {key}")

    task_ids = [task.get("task_id") for task in queue.get("tasks", [])]
    if len(task_ids) != len(set(task_ids)):
        errors.append("duplicate task_id in queue")

    required_task = {
        "task_id", "mode", "title", "scope", "files", "risk", "status",
        "priority", "created_at", "owner", "depends_on", "acceptance", "model_tier",
    }
    for task in queue.get("tasks", []):
        missing = required_task - set(task)
        if missing:
            errors.append(f"task {task.get('task_id', '?')} missing {sorted(missing)}")

    required_lease = {
        "lease_id", "task_id", "mode", "scope", "files", "owner",
        "acquired_at", "expires_at", "heartbeat_at",
    }
    for lease in leases_doc.get("leases", []):
        missing = required_lease - set(lease)
        if missing:
            errors.append(f"lease {lease.get('lease_id', '?')} missing {sorted(missing)}")

    known_tasks = set(task_ids)
    for lease in leases_doc.get("leases", []):
        if lease.get("task_id") not in known_tasks:
            errors.append(f"lease {lease.get('lease_id', '?')} references unknown task")

    current = now()
    leases = active_leases(leases_doc.get("leases", []), current)
    for i, left in enumerate(leases):
        for right in leases[i + 1:]:
            if scopes_overlap(left, right):
                errors.append(f"active leases overlap: {left['lease_id']} and {right['lease_id']}")

    return errors


def expire_leases(leases_doc: dict[str, Any], current: datetime) -> list[dict[str, Any]]:
    expired = []
    kept = []
    for lease in leases_doc.get("leases", []):
        try:
            if parse_time(lease["expires_at"]) <= current:
                expired.append(lease)
            else:
                kept.append(lease)
        except (KeyError, ValueError):
            kept.append(lease)
    leases_doc["leases"] = kept
    leases_doc["updated_at"] = current.isoformat().replace("+00:00", "Z")
    return expired


def task_done(queue: dict[str, Any], task_id: str) -> bool:
    for task in queue.get("tasks", []):
        if task.get("task_id") == task_id:
            return task.get("status") == "done"
    return False


def dependencies_done(queue: dict[str, Any], task: dict[str, Any]) -> bool:
    return all(task_done(queue, dep) for dep in task.get("depends_on", []))


def select_autonomous_task(queue: dict[str, Any], leases: list[dict[str, Any]]) -> dict[str, Any] | None:
    candidates = []
    for task in queue.get("tasks", []):
        if task.get("mode") != "autonomous":
            continue
        if task.get("status") != "queued":
            continue
        if task.get("risk") != "reversible":
            continue
        if not dependencies_done(queue, task):
            continue
        if any(scopes_overlap(task, lease) for lease in leases):
            continue
        candidates.append(task)
    if not candidates:
        return None
    candidates.sort(key=lambda item: (-int(item.get("priority", 0)), item.get("created_at", "")))
    return candidates[0]


def append_journal(path: Path, event: dict[str, Any]) -> None:
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(event, ensure_ascii=False) + "\n")


def acquire_lease(task: dict[str, Any], mode: str, ttl_minutes: int, owner: str) -> dict[str, Any]:
    current = now()
    expiry = current + timedelta(minutes=ttl_minutes)
    return {
        "lease_id": f"{task['task_id']}-{int(current.timestamp())}",
        "task_id": task["task_id"],
        "mode": mode,
        "scope": list(task.get("scope", [])),
        "files": list(task.get("files", [])),
        "owner": owner,
        "acquired_at": current.isoformat().replace("+00:00", "Z"),
        "expires_at": expiry.isoformat().replace("+00:00", "Z"),
        "heartbeat_at": current.isoformat().replace("+00:00", "Z"),
    }


def run_check(root: Path) -> int:
    config = load_json(root / "ai" / "orchestration" / "ai-modes.config.json")
    queue = load_json(root / Path(config["paths"]["queue"]))
    leases_doc = load_json(root / Path(config["paths"]["leases"]))
    errors = validate_state(queue, leases_doc, config)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print("AI mode state: OK")
    print(f"queued tasks: {len([t for t in queue['tasks'] if t.get('status') == 'queued'])}")
    print(f"active leases: {len(active_leases(leases_doc['leases'], now()))}")
    return 0


def run_autonomous(root: Path, apply: bool) -> int:
    config = load_json(root / "ai" / "orchestration" / "ai-modes.config.json")
    queue_path = root / Path(config["paths"]["queue"])
    leases_path = root / Path(config["paths"]["leases"])
    journal_path = root / Path(config["paths"]["journal"])
    queue = load_json(queue_path)
    leases_doc = load_json(leases_path)

    errors = validate_state(queue, leases_doc, config)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    current = now()
    expired = expire_leases(leases_doc, current)
    leases = active_leases(leases_doc.get("leases", []), current)

    result = "no_task"
    task_id = None
    interactive_active = any(lease.get("mode") == "interactive" for lease in leases)

    if interactive_active:
        result = "skipped_interactive_priority"
    else:
        task = select_autonomous_task(queue, leases)
        if task is not None and apply:
            lease = acquire_lease(task, "autonomous", int(config["leases"]["ttl_minutes"]), "ai-autonomous-cycle")
            leases_doc["leases"].append(lease)
            task["status"] = "leased"
            task_id = task["task_id"]
            result = "leased_task"
        elif task is not None:
            task_id = task["task_id"]
            result = "selected_task"

    if apply:
        queue["updated_at"] = current.isoformat().replace("+00:00", "Z")
        leases_doc["updated_at"] = current.isoformat().replace("+00:00", "Z")
        dump_json(queue_path, queue)
        dump_json(leases_path, leases_doc)
        append_journal(journal_path, {
            "occurred_at": current.isoformat().replace("+00:00", "Z"),
            "mode": "autonomous",
            "result": result,
            "task_id": task_id,
            "expired_leases": [lease.get("lease_id") for lease in expired],
            "active_leases": [lease.get("lease_id") for lease in leases],
        })

    print(f"autonomous cycle: {result}" + (f" ({task_id})" if task_id else ""))
    return 0


def run_interactive(root: Path, task_id: str | None, apply: bool) -> int:
    config = load_json(root / "ai" / "orchestration" / "ai-modes.config.json")
    queue_path = root / Path(config["paths"]["queue"])
    leases_path = root / Path(config["paths"]["leases"])
    journal_path = root / Path(config["paths"]["journal"])
    queue = load_json(queue_path)
    leases_doc = load_json(leases_path)

    errors = validate_state(queue, leases_doc, config)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    if not task_id:
        print("interactive mode requires --task-id")
        return 2

    task = next((item for item in queue.get("tasks", []) if item.get("task_id") == task_id), None)
    if task is None:
        print(f"task not found: {task_id}")
        return 2

    current = now()
    expired = expire_leases(leases_doc, current)
    leases = active_leases(leases_doc.get("leases", []), current)

    if any(scopes_overlap(task, lease) for lease in leases):
        print(f"task blocked by active lease: {task_id}")
        return 1

    if apply:
        lease = acquire_lease(task, "interactive", int(config["leases"]["ttl_minutes"]), "egor-interactive")
        leases_doc["leases"].append(lease)
        task["status"] = "leased"
        queue["updated_at"] = current.isoformat().replace("+00:00", "Z")
        leases_doc["updated_at"] = current.isoformat().replace("+00:00", "Z")
        dump_json(queue_path, queue)
        dump_json(leases_path, leases_doc)
        append_journal(journal_path, {
            "occurred_at": current.isoformat().replace("+00:00", "Z"),
            "mode": "interactive",
            "result": "leased_task",
            "task_id": task_id,
            "expired_leases": [lease.get("lease_id") for lease in expired],
            "active_leases": [lease.get("lease_id") for lease in leases],
        })
    print(f"interactive cycle: leased {task_id}")
    return 0


def git_commit(root: Path, push: bool) -> int:
    paths = [
        "ai/memory/ai-task-queue.json",
        "ai/memory/ai-task-leases.json",
        "ai/memory/ai-run-journal.jsonl",
    ]
    subprocess.run(["git", "-C", str(root), "add", *paths], check=True)
    status = subprocess.run(["git", "-C", str(root), "status", "--porcelain"], capture_output=True, text=True, check=True)
    if not status.stdout.strip():
        print("nothing to commit")
        return 0
    subprocess.run(["git", "-C", str(root), "commit", "-m", "chore(ai-modes): update shared queue and leases"], check=True)
    if push:
        subprocess.run(["git", "-C", str(root), "push"], check=True)
    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Run one AI mode cycle.")
    parser.add_argument("--mode", choices=("autonomous", "interactive"), default="autonomous")
    parser.add_argument("--task-id", default=None)
    parser.add_argument("--check", action="store_true", help="Validate state only.")
    parser.add_argument("--apply", action="store_true", help="Write state and journal.")
    parser.add_argument("--commit", action="store_true", help="Commit state files.")
    parser.add_argument("--push", action="store_true", help="Push after commit.")
    args = parser.parse_args(argv)

    root = find_root()
    if args.check:
        return run_check(root)

    if args.mode == "autonomous":
        code = run_autonomous(root, args.apply)
    else:
        code = run_interactive(root, args.task_id, args.apply)
    if code != 0:
        return code

    if args.commit:
        try:
            git_commit(root, args.push)
        except subprocess.CalledProcessError as exc:
            print(f"git failed: {exc}")
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
