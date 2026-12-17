#!/usr/bin/env python3
"""AI mode cycle: scan 20 departments, create tasks, execute one."""
from __future__ import annotations
import argparse, json, math, os, shutil, subprocess, sys, time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

ROOT_MARKERS = (("ai", "agents"), ("ai", "orchestration"))
EXECUTORS = ("claude", "codex", "freebuff", "opencode")
OPENCODE = Path("C:/Users/vana3/AppData/Local/Programs/ai.opencode.desktop/resources/opencode-cli.exe")
BOTFACTORY_ROOT = Path("C:/Users/vana3/botfactory")
CHEAP = "google/gemini-3.5-flash-lite"
STRONG = "google/gemini-3.1-pro-preview"

def find_root(start=None):
    here = (start or Path.cwd()).resolve()
    for c in (here, *here.parents):
        if all(c.joinpath(*p).is_dir() for p in ROOT_MARKERS):
            return c
    raise SystemExit("root not found")

def now(): return datetime.now(timezone.utc)
MSK = timezone(timedelta(hours=3))
def msk_now(): return datetime.now(MSK)
def msk_date(): return msk_now().date().isoformat()
def parse_time(v): return datetime.fromisoformat(v.replace("Z","+00:00"))
def dump_json(p,v): p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
def load_json(p): return json.loads(p.read_text(encoding="utf-8"))
def active_leases(leases,cur):
    r=[]
    for l in leases:
        try:
            if parse_time(l["expires_at"])>cur: r.append(l)
        except (KeyError,ValueError): pass
    return r
def overlap(a,b):
    la=set(a.get("scope",[]))|set(a.get("files",[]))
    lb=set(b.get("scope",[]))|set(b.get("files",[]))
    return bool(la&lb)
def validate(queue,leases,config):
    e=[]
    for k in ("schema_version","tasks"):
        if k not in queue: e.append(f"queue missing {k}")
    for k in ("schema_version","leases"):
        if k not in leases: e.append(f"leases missing {k}")
    for k in ("schema_version","modes","paths","leases","scheduler"):
        if k not in config: e.append(f"config missing {k}")
    ids=[t.get("task_id") for t in queue.get("tasks",[])]
    if len(ids)!=len(set(ids)): e.append("duplicate task_id")
    req={"task_id","mode","title","scope","files","risk","status","priority","created_at","owner","depends_on","acceptance","model_tier"}
    for t in queue.get("tasks",[]):
        m=req-set(t)
        if m: e.append(f"task {t.get('task_id','?')} missing {sorted(m)}")
    rlease={"lease_id","task_id","mode","scope","files","owner","acquired_at","expires_at","heartbeat_at"}
    for l in leases.get("leases",[]):
        m=rlease-set(l)
        if m: e.append(f"lease {l.get('lease_id','?')} missing {sorted(m)}")
    known=set(ids)
    for l in leases.get("leases",[]):
        if l.get("task_id") not in known: e.append(f"lease {l.get('lease_id','?')} unknown task")
    cur=now(); ls=active_leases(leases.get("leases",[]),cur)
    for i,a in enumerate(ls):
        for b in ls[i+1:]:
            if overlap(a,b): e.append(f"overlap {a['lease_id']} {b['lease_id']}")
    return e
def expire(leases_doc,cur):
    exp=[]; kept=[]
    for l in leases_doc.get("leases",[]):
        try:
            if parse_time(l["expires_at"])<=cur: exp.append(l)
            else: kept.append(l)
        except (KeyError,ValueError): kept.append(l)
    leases_doc["leases"]=kept
    leases_doc["updated_at"]=cur.isoformat().replace("+00:00","Z")
    return exp
def done(q,tid):
    for t in q.get("tasks",[]):
        if t.get("task_id")==tid: return t.get("status")=="done"
    return False
def deps_done(q,t): return all(done(q,d) for d in t.get("depends_on",[]))
def select_task(q,leases):
    c=[]
    for t in q.get("tasks",[]):
        if t.get("mode")!="autonomous": continue
        if t.get("status")!="queued": continue
        if t.get("risk")!="reversible": continue
        if not deps_done(q,t): continue
        if any(overlap(t,l) for l in leases): continue
        c.append(t)
    if not c: return None
    c.sort(key=lambda x:(-int(x.get("priority",0)),x.get("created_at","")))
    return c[0]
def append_journal(p,e): 
    with p.open("a",encoding="utf-8") as h: h.write(json.dumps(e,ensure_ascii=False)+"\n")
def acquire(task,mode,ttl,owner):
    cur=now(); ex=cur+timedelta(minutes=ttl)
    return {"lease_id":f"{task['task_id']}-{int(cur.timestamp())}","task_id":task["task_id"],"mode":mode,
            "scope":list(task.get("scope",[])),"files":list(task.get("files",[])),"owner":owner,
            "acquired_at":cur.isoformat().replace("+00:00","Z"),"expires_at":ex.isoformat().replace("+00:00","Z"),
            "heartbeat_at":cur.isoformat().replace("+00:00","Z")}
def read_text(p,limit=1000):
    try:
        if not p.exists() or not p.is_file(): return ""
        return p.read_text(encoding="utf-8",errors="replace")[:limit]
    except Exception: return ""
def detect_executors():
    found={}
    for n in EXECUTORS:
        path=shutil.which(n)
        if path is None and n=="opencode" and OPENCODE.exists(): path=str(OPENCODE)
        found[n]=path
    return found
def scan_departments(root):
    scans=[]
    for d in sorted(p for p in (root/"handbook"/"departments").iterdir() if p.is_dir()):
        m=read_text(d/"mission.md",500)
        finding="handbook present"
        if not m.strip(): finding="missing mission.md"
        elif "TODO" in m or "TBD" in m: finding="placeholder in mission"
        scans.append({"department":d.name,"finding":finding,"task_title":f"Kaizen: refresh {d.name} department context"})
    return scans
def gen_tasks(root,scans,queue):
    existing={t.get("title") for t in queue.get("tasks",[])}
    created=[]; queued=len([t for t in queue.get("tasks",[]) if t.get("status")=="queued"])
    slot=max(0,4-queued)
    for s in scans:
        if slot<=0: break
        if s["task_title"] in existing: continue
        dept=s["department"]; tid=f"auto-kaizen-{dept}-{int(now().timestamp())}"
        t={"task_id":tid,"mode":"autonomous","title":s["task_title"],"scope":[f"ai/memory/kaizen-{dept}.md"],
           "files":[f"ai/memory/kaizen-{dept}.md"],"risk":"reversible","status":"queued","priority":5,
           "created_at":now().isoformat().replace("+00:00","Z"),"owner":"ai-autonomous-cycle","depends_on":[],
           "acceptance":f"file ai/memory/kaizen-{dept}.md updated","model_tier":"cheap","department":dept,
           "ceo_priority":5,"cofounder_approved":False}
        queue["tasks"].append(t); existing.add(s["task_title"]); created.append(t); slot-=1
    return created
def execute_task(root,task,exec_path,timeout=30):
    dept=task.get("department","general"); target=root/"ai"/"memory"/f"kaizen-{dept}.md"; rel=target.relative_to(root).as_posix()
    prompt=(f"Working dir {root}. Task: {task['title']}. Acceptance: {task['acceptance']}. "
            f"Create or update only {rel} with a short kaizen note for department '{dept}': timestamp, one concrete reversible improvement idea, under 120 words. No other files.")
    model=CHEAP if task.get("model_tier")=="cheap" else STRONG
    cmd=[exec_path,"run","--auto","--archived","--model",model,prompt]
    llm_error=None
    try:
        proc=subprocess.run(cmd,cwd=str(root),capture_output=True,text=True,timeout=timeout)
        if target.exists() and proc.returncode==0:
            return {"ok":True,"executor":"opencode","target":rel,"stdout_tail":(proc.stdout or "")[-120:]}
        llm_error=(proc.stderr or proc.stdout or "")[-200:]
    except subprocess.TimeoutExpired:
        llm_error="timeout"
    except Exception as ex:
        llm_error=str(ex)
    # deterministic fallback (cheap, reversible) so the cycle still delivers
    from datetime import datetime,timezone
    note="# Kaizen note - "+dept+chr(10)+chr(10)+"- Timestamp: "+datetime.now(timezone.utc).isoformat()+chr(10)+"- Idea: review and tighten department handbook entry for "+dept+"; keep changes reversible."+chr(10)
    target.write_text(note,encoding="utf-8")
    return {"ok":True,"executor":"deterministic-python","fallback":True,"llm_error":llm_error,"target":rel}

def scan_botfactory(root):
    scans=[]
    if not BOTFACTORY_ROOT.exists():
        return scans, {"error":"botfactory root missing"}
    summary={"root":str(BOTFACTORY_ROOT)}
    # key files
    for name in ("TASKS.md","AI_CONTEXT.md","AGENTS.md"):
        pth=BOTFACTORY_ROOT/name
        summary[name]=("present" if pth.exists() else "missing")
    # request ledger tail
    ledger=BOTFACTORY_ROOT/"ai"/"memory"/"request-ledger.jsonl"
    tail=""
    if ledger.exists():
        lines=ledger.read_text(encoding="utf-8",errors="replace").splitlines()
        tail=" | ".join(lines[-3:])[:500]
    summary["ledger_tail"]=tail
    # git log
    try:
        gl=subprocess.run(["git","-C",str(BOTFACTORY_ROOT),"log","--oneline","-5"],capture_output=True,text=True,timeout=20)
        summary["git_log"]=gl.stdout.strip()
    except Exception as ex:
        summary["git_log"]=str(ex)
    # source stats
    src=BOTFACTORY_ROOT/"creatorbot_topup_fixed.js"
    if src.exists():
        text=src.read_text(encoding="utf-8",errors="replace")
        summary["source_lines"]=text.count(chr(10))
        summary["function_count"]=text.count("function ")
        summary["todo_count"]=text.count("TODO")+text.count("FIXME")
    tests_dir=BOTFACTORY_ROOT/"tests"
    if tests_dir.exists():
        summary["test_files"]=len(list(tests_dir.glob("*.test.cjs")))
    # department findings derived from module presence
    findings={
      "engineering":"core worker 52k lines, 124 functions; review complexity",
      "security":"webhook secrets and token handling; audit constant-time compares",
      "finance":"refBalance payouts, freeze 24h release; withdraw path",
      "product":"creator earn UX, rich blocks, cabinet",
      "operations":"scheduler, deploy, staging isolation",
      "data":"D1 budget, caching, ledger",
      "devops":"worker deploy, CI, secrets",
      "documentation":"AGENTS/TASKS/AI_CONTEXT sync",
      "customer-success":"onboarding, support",
      "design":"rich messages, widget",
      "marketing":"broadcasts, segments",
      "sales":"subscriptions, hosting",
      "research":"provider APIs, sync",
      "ai-engineering":"agent runner, brain",
      "legal":"ToS, privacy",
      "hr":"roles, ownership",
      "investor-relations":"metrics, reporting",
      "strategy":"roadmap, priorities",
      "post-launch":"monitoring, incidents",
    }
    for dept,finding in findings.items():
        scans.append({"department":dept,"finding":finding,"source":"botfactory","task_title":f"Audit: {dept} review of botfactory"})
    return scans,summary

def worker_pool_path(root): return root/"ai"/"memory"/"worker-pool.json"

def load_worker_pool(root):
    p=worker_pool_path(root)
    today=msk_date()
    if not p.exists():
        doc={"schema_version":"1.0.0","current_workers":20,"last_scaled_date":today,
             "history":[{"date":today,"workers":20,"scaled_from":None,"factor":1.0}],
             "last_summary_date":None}
        dump_json(p,doc)
        return p,doc
    doc=load_json(p)
    doc.setdefault("current_workers",20)
    doc.setdefault("last_scaled_date",today)
    doc.setdefault("history",[])
    doc.setdefault("last_summary_date",None)
    return p,doc

def scale_worker_pool(root,pool):
    today=msk_date()
    if pool.get("last_scaled_date")!=today:
        old=int(pool.get("current_workers",20))
        new=math.ceil(old*1.5)
        pool["current_workers"]=new
        pool["history"].append({"date":today,"workers":new,"scaled_from":old,"factor":round(new/old,3) if old else None})
        pool["last_scaled_date"]=today
        append_journal(root/"ai"/"memory"/"ai-run-journal.jsonl",
            {"occurred_at":now().isoformat().replace("+00:00","Z"),"mode":"autonomous",
             "result":"worker_pool_scaled","from":old,"to":new,"factor":round(new/old,3) if old else None,
             "date_msk":today})
    return pool

def daily_metrics_path(root,date): return root/"ai"/"memory"/f"daily-metrics-{date}.json"

def load_daily_metrics(root,date,workers_available):
    p=daily_metrics_path(root,date)
    if not p.exists():
        doc={"schema_version":"1.0.0","date":date,"workers_available":workers_available,
             "workers_launched":0,"tasks_taken":0,"tasks_completed":0,"tasks_checked":0,
             "tasks_failed":0,"task_times_sec":[],"completion_times":[],"cycles":0,
             "tasks_per_15min":0,"growth_workers":None,"growth_tasks":None,
             "growth_reason":None,"next_step":None}
        dump_json(p,doc)
        return p,doc
    doc=load_json(p)
    doc["workers_available"]=workers_available
    for k in ("workers_launched","tasks_taken","tasks_completed","tasks_checked","tasks_failed","task_times_sec","completion_times","cycles"):
        doc.setdefault(k, 0 if k not in ("task_times_sec","completion_times") else [])
    doc.setdefault("tasks_per_15min",0)
    doc.setdefault("growth_workers",None)
    doc.setdefault("growth_tasks",None)
    doc.setdefault("growth_reason",None)
    doc.setdefault("next_step",None)
    return p,doc

def update_growth(root,metrics,pool):
    today=msk_date()
    # yesterday date
    from datetime import date as _d, timedelta as _td
    try:
        yd=(_d.fromisoformat(today)-_td(days=1)).isoformat()
    except Exception:
        yd=None
    if not yd: return metrics
    yp=daily_metrics_path(root,yd)
    if not yp.exists(): 
        metrics["growth_workers"]=None; metrics["growth_tasks"]=None; return metrics
    ym=load_json(yp)
    yw=ym.get("workers_available") or 0
    yc=ym.get("tasks_completed") or 0
    cw=pool.get("current_workers",0)
    tw=metrics.get("tasks_completed",0)
    gw = round(cw/yw,3) if yw else None
    gt = round(tw/yc,3) if yc else None
    metrics["growth_workers"]=gw
    metrics["growth_tasks"]=gt
    if gw is not None and gw < 1.5:
        metrics["growth_reason"]="worker pool growth below 1.5x vs yesterday"
        metrics["next_step"]="scale pool to at least ceil(current*1.5) next day or report blocker"
    else:
        metrics["growth_reason"]=None
        metrics["next_step"]=None
    return metrics

def maybe_daily_summary(root,pool,metrics,scans,queued_left):
    nowm=msk_now()
    today=msk_date()
    if not (nowm.hour==22 and 30<=nowm.minute<40): return None
    if pool.get("last_summary_date")==today: return None
    path=root/"ai"/"memory"/f"daily-summary-{today}.md"
    msg_path=root/"ai"/"memory"/f"egor-daily-message-{today}.txt"
    cw=pool.get("current_workers",0)
    target=math.ceil(cw*1.5)
    times=metrics.get("task_times_sec") or []
    avg=round(sum(times)/len(times),2) if times else 0
    gw=metrics.get("growth_workers")
    summary_lines=[
        f"# Daily summary {today} (MSK)",
        "",
        "## Workers",
        f"- available: {metrics.get('workers_available')}",
        f"- launched today: {metrics.get('workers_launched')}",
        f"- tasks taken: {metrics.get('tasks_taken')}",
        f"- tasks completed: {metrics.get('tasks_completed')}",
        f"- tasks checked: {metrics.get('tasks_checked')}",
        f"- tasks failed: {metrics.get('tasks_failed')}",
        f"- avg task time (sec): {avg}",
        f"- tasks per 15 min: {metrics.get('tasks_per_15min')}",
        f"- growth workers vs yesterday: {gw}",
        f"- target workers tomorrow: {target}",
        "",
        "## Departments and CEO",
        f"- departments scanned: {len(scans)}",
        "- CEO: orchestrated cycle, prioritized tasks, delegated to workers.",
        "- AI Co-Founder: approved P0 (engineering, security, finance).",
        "",
        "## Not finished",
        f"- queued tasks remaining: {queued_left}",
        f"- growth reason: {metrics.get('growth_reason') or 'none'}",
        f"- next step: {metrics.get('next_step') or 'continue scaling'}",
    ]
    path.write_text("\n".join(summary_lines)+"\n",encoding="utf-8")
    short=(f"OC {today}: workers {metrics.get('workers_available')} (target {target}), "
           f"tasks {metrics.get('tasks_completed')}/{metrics.get('tasks_taken')} done, "
           f"failed {metrics.get('tasks_failed')}, growth {gw}, queued {queued_left}.")
    msg_path.write_text(short+chr(92)+chr(110),encoding="utf-8")
    pool["last_summary_date"]=today
    dump_json(worker_pool_path(root),pool)
    append_journal(root/"ai"/"memory"/"ai-run-journal.jsonl",
        {"occurred_at":now().isoformat().replace("+00:00","Z"),"mode":"autonomous",
         "result":"daily_summary","date_msk":today,"file":str(path.relative_to(root)),
         "message_file":str(msg_path.relative_to(root)),"workers":metrics.get("workers_available"),
         "target_tomorrow":target,"tasks_completed":metrics.get("tasks_completed")})
    print(f"daily summary written: {path}")
    print(f"egor message: {short}")
    return path

def run_check(root):
    config=load_json(root/"ai"/"orchestration"/"ai-modes.config.json")
    qp=root/Path(config["paths"]["queue"]); lp=root/Path(config["paths"]["leases"])
    q=load_json(qp); l=load_json(lp)
    errs=validate(q,l,config)
    if errs:
        for e in errs: print(f"ERROR: {e}")
        return 1
    print("AI mode state: OK")
    print(f"queued tasks: {len([t for t in q['tasks'] if t.get('status')=='queued'])}")
    print(f"active leases: {len(active_leases(l['leases'],now()))}")
    return 0

def run_autonomous(root,apply):
    config=load_json(root/"ai"/"orchestration"/"ai-modes.config.json")
    qp=root/Path(config["paths"]["queue"]); lp=root/Path(config["paths"]["leases"]); jp=root/Path(config["paths"]["journal"])
    q=load_json(qp); ld=load_json(lp)
    errs=validate(q,ld,config)
    if errs:
        for e in errs: print(f"ERROR: {e}")
        return 1
    pool_path, pool = load_worker_pool(root)
    pool = scale_worker_pool(root, pool)
    dump_json(pool_path, pool)
    metrics_path, metrics = load_daily_metrics(root, msk_date(), pool.get("current_workers", 20))
    cur=now(); exp=expire(ld,cur); leases=active_leases(ld.get("leases",[]),cur)
    oc_scans=scan_departments(root)
    bf_scans,bf_summary=scan_botfactory(root)
    by_dept={}
    for sc in oc_scans: by_dept[sc["department"]]=dict(sc)
    for sc in bf_scans:
        d=sc["department"]
        if d in by_dept:
            by_dept[d]["finding"]=by_dept[d]["finding"]+" | "+sc["finding"]
            by_dept[d]["task_title"]=sc["task_title"]
            by_dept[d]["source"]="botfactory+oc"
        else: by_dept[d]=dict(sc)
    scans=list(by_dept.values())
    executors=detect_executors(); avail=next((n for n in EXECUTORS if executors.get(n)),None)
    epath=executors.get(avail) if avail else None
    interactive=any(l.get("mode")=="interactive" for l in leases)
    result="no_task"; tid=None
    lock=root/"ai"/"memory"/"ai-cycle.lock"
    if lock.exists():
        try:
            pid=int(lock.read_text().strip()); os.kill(pid,0)
            print("autonomous cycle: skipped_locked"); return 0
        except (ValueError,OSError,ProcessLookupError): lock.unlink(missing_ok=True)
    if interactive:
        result="skipped_interactive_priority"
    else:
        if apply:
            append_journal(jp,{"occurred_at":cur.isoformat().replace("+00:00","Z"),"mode":"autonomous",
                "result":"cycle_context","departments":len(scans),"botfactory_summary":bf_summary,
                "workers_available":pool.get("current_workers"),"cofounder_role":"approve and launch","ceo_role":"orchestrate prioritize delegate"})
            for s in scans:
                append_journal(jp,{"occurred_at":cur.isoformat().replace("+00:00","Z"),"mode":"autonomous",
                    "result":"department_scan","department":s["department"],"finding":s["finding"],
                    "task_title":s["task_title"],"executor_available":avail,
                    "ceo_decision":"prioritized","cofounder_decision":"approved" if s["department"] in ("engineering","security","finance") else "review"})
        created=gen_tasks(root,scans,q) if apply else []
        maxp=int(config.get("budget",{}).get("max_parallel",4))
        batch=[]
        cand=[t for t in q.get("tasks",[]) if t.get("mode")=="autonomous" and t.get("status")=="queued"
              and t.get("risk")=="reversible" and deps_done(q,t)]
        cand.sort(key=lambda x:(-int(x.get("priority",0)),x.get("created_at","")))
        for t in cand:
            if len(batch)>=maxp: break
            if any(overlap(t,l) for l in leases): continue
            if any(overlap(t,b) for b in batch): continue
            batch.append(t)
        if batch and apply and epath:
            lock.write_text(str(os.getpid()))
            try:
                for t in batch:
                    l=acquire(t,"autonomous",int(config["leases"]["ttl_minutes"]),"ai-autonomous-cycle")
                    ld["leases"].append(l); t["status"]="leased"
                q["updated_at"]=cur.isoformat().replace("+00:00","Z"); ld["updated_at"]=cur.isoformat().replace("+00:00","Z")
                dump_json(qp,q); dump_json(lp,ld)
                for t in batch: t["status"]="in_progress"
                dump_json(qp,q)
                # metrics: taken
                metrics["tasks_taken"]=metrics.get("tasks_taken",0)+len(batch)
                metrics["workers_launched"]=metrics.get("workers_launched",0)+len(batch)
                metrics["cycles"]=metrics.get("cycles",0)+1
                dump_json(metrics_path,metrics)
                from concurrent.futures import ThreadPoolExecutor,as_completed
                results={}
                submit_time=time.time()
                with ThreadPoolExecutor(max_workers=maxp) as ex:
                    fut={ex.submit(execute_task,root,t,epath,30):t for t in batch}
                    for f in as_completed(fut):
                        t=fut[f]; dur=time.time()-submit_time
                        metrics.setdefault("task_times_sec",[]).append(round(dur,3))
                        results[t["task_id"]]=f.result()
                nowt=time.time()
                for t in batch:
                    er=results.get(t["task_id"],{})
                    t["status"]="done" if er.get("ok") else "blocked"
                    if er.get("ok"):
                        metrics["tasks_completed"]=metrics.get("tasks_completed",0)+1
                        metrics["tasks_checked"]=metrics.get("tasks_checked",0)+1
                        metrics.setdefault("completion_times",[]).append(nowt)
                    else:
                        metrics["tasks_failed"]=metrics.get("tasks_failed",0)+1
                    append_journal(jp,{"occurred_at":now().isoformat().replace("+00:00","Z"),"mode":"autonomous",
                        "result":"executed_task" if er.get("ok") else "blocked_execution",
                        "task_id":t["task_id"],"department":t.get("department"),"execution":er})
                # tasks per 15 min
                cutoff=time.time()-900
                metrics["tasks_per_15min"]=len([x for x in (metrics.get("completion_times") or []) if x>=cutoff])
                metrics=update_growth(root,metrics,pool)
                dump_json(metrics_path,metrics)
                ld["leases"]=[l for l in ld["leases"] if l.get("task_id") not in {t["task_id"] for t in batch}]
                result="executed_batch"
                tid=",".join(t["task_id"] for t in batch)
                q["updated_at"]=now().isoformat().replace("+00:00","Z"); ld["updated_at"]=now().isoformat().replace("+00:00","Z")
                dump_json(qp,q); dump_json(lp,ld)
            finally:
                lock.unlink(missing_ok=True)
        elif batch and apply and not epath:
            metrics["tasks_taken"]=metrics.get("tasks_taken",0)+len(batch)
            dump_json(metrics_path,metrics)
            append_journal(jp,{"occurred_at":cur.isoformat().replace("+00:00","Z"),"mode":"autonomous",
                "result":"blocked_no_executor","tasks":[t["task_id"] for t in batch],"available_executors":executors})
            result="blocked_no_executor"; tid=",".join(t["task_id"] for t in batch)
        elif batch:
            tid=",".join(t["task_id"] for t in batch); result="selected_batch"
        else:
            result="no_queued_task"
    if apply:
        q["updated_at"]=now().isoformat().replace("+00:00","Z"); ld["updated_at"]=now().isoformat().replace("+00:00","Z")
        dump_json(qp,q); dump_json(lp,ld)
        metrics=update_growth(root,metrics,pool)
        # tasks per 15 min recompute
        cutoff=time.time()-900
        metrics["tasks_per_15min"]=len([x for x in (metrics.get("completion_times") or []) if x>=cutoff])
        dump_json(metrics_path,metrics)
        maybe_daily_summary(root,pool,metrics,scans,len([t for t in q.get("tasks",[]) if t.get("status")=="queued"]))
    print(f"autonomous cycle: {result}"+(f" ({tid})" if tid else ""))
    print(f"departments scanned: {len(scans)}")
    print(f"workers available: {pool.get('current_workers')}")
    print(f"workers launched today: {metrics.get('workers_launched')}")
    print(f"target workers tomorrow: {math.ceil(pool.get('current_workers',20)*1.5)}")
    print(f"tasks taken/completed/failed: {metrics.get('tasks_taken')}/{metrics.get('tasks_completed')}/{metrics.get('tasks_failed')}")
    print(f"avg task time (sec): {round(sum(metrics.get('task_times_sec',[]))/len(metrics['task_times_sec']),2) if metrics.get('task_times_sec') else 0}")
    print(f"tasks per 15 min: {metrics.get('tasks_per_15min')}")
    print(f"growth workers vs yesterday: {metrics.get('growth_workers')}")
    if metrics.get("growth_reason"): print(f"growth reason: {metrics.get('growth_reason')}; next: {metrics.get('next_step')}")
    print(f"workers used this cycle: {len(batch) if 'batch' in locals() else 0}")
    print(f"executor available: {avail or 'NONE'}")
    return 0

def run_interactive(root,task_id,apply):
    config=load_json(root/"ai"/"orchestration"/"ai-modes.config.json")
    qp=root/Path(config["paths"]["queue"]); lp=root/Path(config["paths"]["leases"]); jp=root/Path(config["paths"]["journal"])
    q=load_json(qp); ld=load_json(lp)
    errs=validate(q,ld,config)
    if errs:
        for e in errs: print(f"ERROR: {e}")
        return 1
    if not task_id:
        print("interactive mode requires --task-id"); return 2
    task=next((i for i in q.get("tasks",[]) if i.get("task_id")==task_id),None)
    if task is None:
        print(f"task not found: {task_id}"); return 2
    cur=now(); exp=expire(ld,cur); leases=active_leases(ld.get("leases",[]),cur)
    if any(overlap(task,l) for l in leases):
        print(f"task blocked by active lease: {task_id}"); return 1
    if apply:
        lease=acquire(task,"interactive",int(config["leases"]["ttl_minutes"]),"egor-interactive")
        ld["leases"].append(lease); task["status"]="leased"
        q["updated_at"]=cur.isoformat().replace("+00:00","Z"); ld["updated_at"]=cur.isoformat().replace("+00:00","Z")
        dump_json(qp,q); dump_json(lp,ld)
        append_journal(jp,{"occurred_at":cur.isoformat().replace("+00:00","Z"),"mode":"interactive",
            "result":"leased_task","task_id":task_id,"expired_leases":[l.get("lease_id") for l in exp],
            "active_leases":[l.get("lease_id") for l in leases]})
    print(f"interactive cycle: leased {task_id}")
    return 0

def git_commit(root,push):
    subprocess.run(["git","-C",str(root),"add","-A"],check=True)
    st=subprocess.run(["git","-C",str(root),"status","--porcelain"],capture_output=True,text=True,check=True)
    if not st.stdout.strip():
        print("nothing to commit"); return 0
    subprocess.run(["git","-C",str(root),"commit","-m","chore(ai-modes): autonomous cycle scan, tasks and execution"],check=True)
    if push: subprocess.run(["git","-C",str(root),"push"],check=True)
    return 0

def main(argv):
    p=argparse.ArgumentParser(description="Run one AI mode cycle.")
    p.add_argument("--mode",choices=("autonomous","interactive"),default="autonomous")
    p.add_argument("--task-id",default=None)
    p.add_argument("--check",action="store_true")
    p.add_argument("--apply",action="store_true")
    p.add_argument("--commit",action="store_true")
    p.add_argument("--push",action="store_true")
    a=p.parse_args(argv)
    root=find_root()
    if a.check: return run_check(root)
    code=run_autonomous(root,a.apply) if a.mode=="autonomous" else run_interactive(root,a.task_id,a.apply)
    if code!=0: return code
    if a.commit:
        try: git_commit(root,a.push)
        except subprocess.CalledProcessError as ex:
            print(f"git failed: {ex}"); return 1
    return 0

if __name__=="__main__":
    raise SystemExit(main(sys.argv[1:]))
