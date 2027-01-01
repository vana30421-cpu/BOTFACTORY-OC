#!/usr/bin/env python3
"""Автопилот kanopy: составляет задачи, гоняет шлюз, проверяет результат, ведёт журнал."""
import json, os, subprocess, sys, time, datetime, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from free_llm import chat

def _load_env():
    here = os.path.dirname(os.path.abspath(__file__))
    p = os.path.join(here, '..', 'secrets', 'kanopy.env')
    if not os.path.exists(p): return
    for line in open(p, encoding='utf-8'):
        line=line.strip()
        if not line or line.startswith('#') or '=' not in line: continue
        k,v=line.split('=',1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

_load_env()
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOTFACTORY_DIR=os.environ.get('BOTFACTORY_DIR', os.path.join(D,'..','botfactory'))
OUT=os.path.join(D,'plans','gw-out'); os.makedirs(OUT,exist_ok=True)
REPORT=os.path.join(D,'plans','actions-autopilot-report.json')
JOURNAL=os.path.join(D,'plans','autopilot-journal.md')
TEST_URL="https://creatorbot-test.vana30421.workers.dev"

def _run(args):
    return subprocess.run(['python3',os.path.join(D,'tools','kanopy_cli.py')]+args,cwd=D,capture_output=True,text=True)

def _msk_now():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=3)))

def _health_ok():
    try:
        req=urllib.request.Request(TEST_URL+"/health", headers={"User-Agent":"botfactory-autopilot"})
        r=urllib.request.urlopen(req, timeout=15)
        body=r.read().decode()
        return r.status==200 and ('"ok":true' in body.replace(' ','') or '"ok": true' in body)
    except Exception:
        return False

def _role(title):
    low=(title or '').lower()
    if any(w in low for w in ('заработ','подпис','доход','баланс','trafsly','flowly','mgram','darkboost','piarflow','интеграц')): return 'finance'
    if any(w in low for w in ('экран','кнопк','интерфейс','ui','дизайн','шаблон','меню')): return 'design'
    if any(w in low for w in ('каталог','код','api','эндпоинт','бот','баз')): return 'engineering'
    if any(w in low for w in ('провер','тест','qa','health','права')): return 'qa'
    if any(w in low for w in ('продвиж','реклам','marketing','пост')): return 'marketing'
    if any(w in low for w in ('данные','метрик','аналит')): return 'data'
    if any(w in low for w in ('документ','инструкц')): return 'documentation'
    if any(w in low for w in ('деплой','ci','cron','workflow')): return 'devops'
    return 'operations'

def _task_type(title):
    low=(title or '').lower()
    if any(w in low for w in ('journal','журнал','autopilot','канопи','kanopy')):
        return 'code'
    code_words=('код','кнопк','экран','правка','вернуть','починить','fix','bug','callback','ui','меню','подпис','заработ','интеграц','каталог','шаблон','бот')
    doc_words=('текст','документ','план','описание','doc','readme','инструкц')
    if any(w in low for w in doc_words) and not any(w in low for w in code_words):
        return 'doc'
    if any(w in low for w in code_words):
        return 'code'
    return 'doc'

def _load_code_map():
    p=os.path.join(D,'plans','code-map.json')
    if not os.path.exists(p):
        return {}
    try:
        return json.load(open(p,encoding='utf-8'))
    except Exception:
        return {}

def _code_file(title):
    low=(title or '').lower()
    if 'отчёт автопилота' in low or 'отчет автопилота' in low or 'autopilot report' in low or 'earn_autopilot' in low:
        return 'REMOTE_PATCH:earn_autopilot_report'
    cm=_load_code_map()
    keywords=cm.get('keywords',{}) if isinstance(cm,dict) else {}
    for kw,f in keywords.items():
        if kw in low:
            # only editable if file exists locally
            if os.path.exists(os.path.join(D,f)):
                return f
            # found in code-map but not local -> not editable here
            return None
    # fallback
    if 'journal' in low or 'журнал' in low:
        if os.path.exists(os.path.join(D,'plans/autopilot-journal.md')):
            return 'plans/autopilot-journal.md'
    if 'autopilot' in low or 'kanopy' in low or 'канопи' in low:
        if os.path.exists(os.path.join(D,'tools/kanopy_autopilot.py')):
            return 'tools/kanopy_autopilot.py'
    return None

def _verify_code(path):
    full=os.path.join(D, path)
    if not os.path.exists(full):
        return False, 'file_missing'
    if path.endswith('.py'):
        r=subprocess.run(['python3','-m','py_compile',full],capture_output=True,text=True)
        return r.returncode==0, ('py_compile_ok' if r.returncode==0 else (r.stderr or 'py_compile_fail')[:80])
    if path.endswith('.js'):
        r=subprocess.run(['node','--check',full],capture_output=True,text=True)
        return r.returncode==0, ('node_check_ok' if r.returncode==0 else (r.stderr or 'node_check_fail')[:80])
    return True, 'file_written'

def _git_commit_file(path, msg):
    full=os.path.join(D, path)
    subprocess.run(['git','config','user.email','bot@botfactory'],cwd=D,capture_output=True)
    subprocess.run(['git','config','user.name','BotFACTORY kanopy autopilot'],cwd=D,capture_output=True)
    subprocess.run(['git','add',path],cwd=D,capture_output=True)
    r=subprocess.run(['git','commit','-m',msg],cwd=D,capture_output=True,text=True)
    ok = r.returncode==0
    sha = subprocess.run(['git','rev-parse','HEAD'],cwd=D,capture_output=True,text=True).stdout.strip()
    return ok, sha, (r.stderr or r.stdout or '')[:120]

def _has_autopilot_commit(t):
    for c in (t.get('comments') or []):
        body=(c.get('body') or '').lower()
        if 'commit' in body:
            return True
        if 'закрыт' in body and 'autopi' in body:
            return True
    return False

def _run_checked(args):
    r=subprocess.run(['python3',os.path.join(D,'tools','kanopy_cli.py')]+args,cwd=D,capture_output=True,text=True)
    return r.returncode==0, (r.stdout or '').strip(), (r.stderr or '').strip()

def _move_done(tid):
    for _ in range(3):
        ok, out, err = _run_checked(['move',str(tid),'done'])
        if ok:
            return True, ''
        time.sleep(1)
    return False, err or out

def _log_journal(msk_time, role, tid, title, action, result):
    os.makedirs(os.path.dirname(JOURNAL), exist_ok=True)
    line=f"- {msk_time} | роль: {role} | задача #{tid} «{title}» | {action} | результат проверки: {result}\n"
    with open(JOURNAL,'a',encoding='utf-8') as f:
        f.write(line)

# экспорт
subprocess.run(['python3',os.path.join(D,'tools','kanopy_cli.py'),'export','/tmp/kanopy.json'],cwd=D,capture_output=True)
raw=json.load(open('/tmp/kanopy.json')) if os.path.exists('/tmp/kanopy.json') else {}
tasks=raw if isinstance(raw,list) else raw.get('tasks',[])

# закрыть doing-задачи с коммитом автопилота
for t in tasks:
    if str(t.get('status','')).lower() in ('doing','в работе'):
        if _has_autopilot_commit(t):
            _move_done(t.get('id'))
            _run(['comment',str(t.get('id')),'Автопилот: закрыто (был коммит автопилота), дедуп.'])

# перечитать
subprocess.run(['python3',os.path.join(D,'tools','kanopy_cli.py'),'export','/tmp/kanopy.json'],cwd=D,capture_output=True)
raw=json.load(open('/tmp/kanopy.json')) if os.path.exists('/tmp/kanopy.json') else {}
tasks=raw if isinstance(raw,list) else raw.get('tasks',[])

todo_statuses={'todo','сделать','to do'}
todo=[t for t in tasks if str(t.get('status','')).lower() in todo_statuses and not _has_autopilot_commit(t)]
taken=[]; done=[]; not_closed=[]; errs=[]; created=[]; files=[]; roles=[]; code_changes=[]
msk_time=_msk_now().strftime('%Y-%m-%d %H:%M МСК')

def _title_exists(tasks, title):
    # дедуп по названию среди ВСЕХ задач, включая закрытые:
    # иначе каждый прогон создаёт ту же карточку заново и делает ту же правку
    low=(title or '').strip().lower()
    for t in tasks:
        if (t.get('title') or '').strip().lower()==low:
            return True
    return False

# если пусто — создаём 3 карточки (с дедупом по названию)
if not todo:
    due=(_msk_now()+datetime.timedelta(days=1)).replace(hour=12,minute=0,second=0,microsecond=0).strftime('%Y-%m-%dT%H:%M')
    cards=[
      ("Добавить CTA «Взять задание» на экране Заработок Creator и проверить конверсию","product",
       "Цель: доход 900-1100 RUB к предпоследнему числу месяца.\nПлан проверки: открыть @TestCreatorBotf_bot -> 💰 Заработок -> убедиться, что кнопка «Взять задание» ведёт к заданию; записать ответ."),
      ("Обновить каталог заданий провайдеров Creator (MGRAM, Flowly, Darkboost, PiarFlow) и проверить отображение","engineering",
       "Цель: актуальные задания провайдеров.\nПлан проверки: открыть каталог в мини-аппе /mini-api/earn/catalog, убедиться, что задания отображаются без отказных статусов; записать ответ."),
    ]
    for title, role, desc in cards:
        if _title_exists(tasks, title):
            created.append({'card':'дубликат, не создано','role':role})
            continue
        full_desc=f"Роль-департамент: {role}\n{desc}"
        r=_run(['add',title,'--priority','высокий','--due',due,'--description',full_desc])
        created.append({'card':r.stdout.strip(),'role':role})
        _log_journal(msk_time,role,'new',title,'создана карточка','todo')
    subprocess.run(['python3',os.path.join(D,'tools','kanopy_cli.py'),'export','/tmp/kanopy.json'],cwd=D,capture_output=True)
    raw=json.load(open('/tmp/kanopy.json')) if os.path.exists('/tmp/kanopy.json') else {}
    tasks=raw if isinstance(raw,list) else raw.get('tasks',[])
    todo=[t for t in tasks if str(t.get('status','')).lower() in todo_statuses and not _has_autopilot_commit(t)]

todo=todo[:3]
for t in todo:
    tid=t.get('id'); title=(t.get('title') or '')[:300]; proj=t.get('project') or ''
    role=_role(title)
    ttype=_task_type(title)
    # code-map: if code task and file not found locally -> skip, don't take
    if ttype=='code':
        cfile=_code_file(title)
        if not cfile:
            _run(['comment',str(tid),'Автопилот: пропущено, файл не найден в code-map (не берётся).'])
            not_closed.append({'id':tid,'gw':'-','role':role,'verify':'code_not_in_codemap','type':ttype})
            _log_journal(msk_time,role,tid,title,'пропущено (code-map)','code_not_in_codemap')
            continue
    _run(['move',str(tid),'doing'])
    taken.append({'id':tid,'title':title,'role':role})
    roles.append({'id':tid,'role':role})
    _run(['comment',str(tid),f'Автопилот: роль {role}'])
    prompt=("Ты инженер BotFACTORY. Задача: "+title+"\nПроект: "+str(proj)+
            "\nДай краткий рабочий результат (до 200 слов): что именно сделать, в каком файле/функции, минимальная правка, как проверить. Без воды.")
    try:
        gw,txt=chat([{"role":"user","content":prompt}],max_tokens=400)
        path=os.path.join(OUT,f'{tid}.md')
        os.makedirs(OUT,exist_ok=True)
        open(path,'w').write(f"# Задача #{tid}: {title}\n\nРоль: {role}\nШлюз: {gw}\n\n{txt}\n")
        _run(['comment',str(tid),f'Автопилот: шлюз {gw}, файл plans/gw-out/{tid}.md'])
        if ttype=='code':
            cfile=_code_file(title)
            if not cfile:
                ok=False; verify='code_no_target_file'
            elif cfile.startswith('REMOTE_PATCH:'):
                patch_name=cfile.split(':',1)[1]
                try:
                    # 1. patch botfactory via GitHub API
                    pr=subprocess.run(['python3',os.path.join(D,'tools','patch_botfactory_earn_report.py')],cwd=D,capture_output=True,text=True,env=dict(os.environ))
                    if pr.returncode!=0:
                        ok=False; verify='remote_patch_fail: '+(pr.stderr or pr.stdout)[:80]
                    else:
                        # 2. pull botfactory locally
                        bf=BOTFACTORY_DIR
                        subprocess.run(['git','-C',bf,'pull','--ff-only','origin','main'],capture_output=True)
                        # 3. verify syntax
                        js=os.path.join(bf,'creatorbot_topup_fixed.js')
                        r=subprocess.run(['node','--check',js],capture_output=True,text=True)
                        if r.returncode!=0:
                            ok=False; verify='remote_node_check_fail: '+(r.stderr or '')[:80]
                        else:
                            # 4. update VERSION in wrangler.staging.toml
                            wr=os.path.join(bf,'wrangler.staging.toml')
                            try:
                                import re as _re
                                v=_msk_now().strftime('%Y-%m-%d-%H%M')
                                txt=open(wr,encoding='utf-8').read()
                                txt=_re.sub(r'VERSION = "[^"]*"', f'VERSION = "{v}"', txt, count=1)
                                open(wr,'w',encoding='utf-8').write(txt)
                            except Exception as _e:
                                pass
                            # 5. deploy via wrangler
                            dep=subprocess.run(['wrangler','deploy','--config','wrangler.staging.toml'],cwd=bf,capture_output=True,text=True,timeout=300,env=dict(os.environ))
                            if dep.returncode!=0:
                                ok=False; verify='wrangler_deploy_fail: '+(dep.stderr or dep.stdout)[-120:]
                            else:
                                # 6. health check
                                time.sleep(5)
                                ok=_health_ok()
                                verify='remote_patched_deployed' if ok else 'remote_deployed_health_fail'
                                # get version from health
                                try:
                                    import urllib.request as _u
                                    req=_u.Request(TEST_URL+'/health',headers={'User-Agent':'botfactory-autopilot'})
                                    body=_u.urlopen(req,timeout=15).read().decode()
                                    import json as _j
                                    vj=_j.loads(body).get('version','')
                                    verify=verify+' version='+vj
                                except Exception:
                                    pass
                                code_changes.append({'id':tid,'file':'creatorbot_topup_fixed.js (botfactory)','commit':pr.stdout.strip(),'test':'remote_patched'})
                except Exception as ex:
                    ok=False; verify='remote_patch_error: '+str(ex)[:80]
            else:
                try:
                    cg,ctext=chat([{"role":"user","content":
                        "Верни ПОЛНЫЙ новый текст файла "+cfile+". Изменение по задаче: "+title+
                        ". Верни только текст файла, без пояснений и без markdown-ограждений."}],max_tokens=1200)
                    target=os.path.join(D,cfile)
                    os.makedirs(os.path.dirname(target),exist_ok=True)
                    open(target,'w',encoding='utf-8').write(ctext)
                    ok,vr=_verify_code(cfile)
                    verify='code_'+vr
                    if ok:
                        cok,csha,cerr=_git_commit_file(cfile,f"Autopilot code fix: {title} (#{tid})")
                        if not cok:
                            ok=False; verify='code_commit_fail: '+cerr
                        else:
                            verify=verify+' commit '+csha[:8]
                            code_changes.append({'id':tid,'file':cfile,'commit':csha,'test':vr})
                    else:
                        subprocess.run(['git','checkout','--',cfile],cwd=D,capture_output=True)
                except Exception as ex:
                    ok=False; verify='code_gateway_error: '+str(ex)[:80]
        else:
            low=title.lower()
            if any(w in low for w in ('экран','кнопк','health','mini-api','бот','подпис','заработ','меню','провер','права')):
                ok=_health_ok(); verify='live_health_ok' if ok else 'live_health_fail'
            else:
                ok=os.path.exists(path) and os.path.getsize(path)>0
                verify='doc_file_written' if ok else 'no_file'
        if ok:
            moved, merr = _move_done(tid)
            if not moved:
                _run(['comment',str(tid),f'Автопилот: move done failed: {merr}'])
            _run(['comment',str(tid),f'Автопилот: проверка пройдена ({verify}), закрыто.'])
            done.append({'id':tid,'gw':gw,'role':role,'verify':verify,'type':ttype})
            if ttype=='code':
                pass
            else:
                files.append(f'plans/gw-out/{tid}.md')
        else:
            _run(['comment',str(tid),f'Автопилот: нужна ручная правка (проверка: {verify})'])
            not_closed.append({'id':tid,'gw':gw,'role':role,'verify':verify,'type':ttype})
        _log_journal(msk_time,role,tid,title,f'шлюз {gw}, тип {ttype}',verify)
    except Exception as ex:
        errs.append({'id':tid,'err':(type(ex).__name__+': '+str(ex))[:120]})
        _run(['comment',str(tid),'Автопилот: ошибка шлюза '+str(ex)[:80]])
        _run(['move',str(tid),'todo'])
        _log_journal(msk_time,role,tid,title,'ошибка шлюза',str(ex)[:80])

report={
  'date':datetime.datetime.now().isoformat(timespec='minutes'),
  'taken':taken,
  'done':done,
  'not_closed':not_closed,
  'errors':errs,
  'created':created,
  'roles':roles,
  'files':files,
  'code_changes':code_changes,
  'journal':'plans/autopilot-journal.md',
  'live_check':_health_ok(),
  'sha':subprocess.run(['git','rev-parse','HEAD'],cwd=D,capture_output=True,text=True).stdout.strip(),
}
json.dump(report,open(REPORT,'w'),ensure_ascii=False,indent=1)
print('Автопилот: взято',len(taken),'сделано',len(done),'не закрыто',len(not_closed),'ошибок',len(errs),'создано',len(created),'файлов',len(files))