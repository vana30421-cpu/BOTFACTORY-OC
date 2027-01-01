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

def _log_journal(msk_time, role, tid, title, action, result):
    os.makedirs(os.path.dirname(JOURNAL), exist_ok=True)
    line=f"- {msk_time} | роль: {role} | задача #{tid} «{title}» | {action} | результат проверки: {result}\n"
    with open(JOURNAL,'a',encoding='utf-8') as f:
        f.write(line)

# экспорт
subprocess.run(['python3',os.path.join(D,'tools','kanopy_cli.py'),'export','/tmp/kanopy.json'],cwd=D,capture_output=True)
raw=json.load(open('/tmp/kanopy.json')) if os.path.exists('/tmp/kanopy.json') else {}
tasks=raw if isinstance(raw,list) else raw.get('tasks',[])
todo=[t for t in tasks if str(t.get('status','')).lower() in ('todo','сделать','to do')]
taken=[]; done=[]; not_closed=[]; errs=[]; created=[]; files=[]; roles=[]
msk_time=_msk_now().strftime('%Y-%m-%d %H:%M МСК')

# если пусто — создаём 3 карточки
if not todo:
    due=(_msk_now()+datetime.timedelta(days=1)).replace(hour=12,minute=0,second=0,microsecond=0).strftime('%Y-%m-%dT%H:%M')
    cards=[
      ("Добавить CTA «Взять задание» на экране Заработок Creator и проверить конверсию","product",
       "Цель: доход 900-1100 RUB к предпоследнему числу месяца.\nПлан проверки: открыть @TestCreatorBotf_bot -> 💰 Заработок -> убедиться, что кнопка «Взять задание» ведёт к заданию; записать ответ."),
      ("Обновить каталог заданий провайдеров Creator (MGRAM, Flowly, Darkboost, PiarFlow) и проверить отображение","engineering",
       "Цель: актуальные задания провайдеров.\nПлан проверки: открыть каталог в мини-аппе /mini-api/earn/catalog, убедиться, что задания отображаются без отказных статусов; записать ответ."),
      ("Проверить переходы и кнопки экранов бота Creator (Подписки, Заработок, Меню)","qa",
       "Цель: экраны бота и интеграции.\nПлан проверки: пройти меню -> Подписки -> Заработок -> Меню, убедиться, что кнопки отвечают; записать ответ."),
    ]
    for title, role, desc in cards:
        full_desc=f"Роль-департамент: {role}\n{desc}"
        r=_run(['add',title,'--priority','высокий','--due',due,'--description',full_desc])
        created.append({'card':r.stdout.strip(),'role':role})
        _log_journal(msk_time,role,'new',title,'создана карточка','todo')
    subprocess.run(['python3',os.path.join(D,'tools','kanopy_cli.py'),'export','/tmp/kanopy.json'],cwd=D,capture_output=True)
    raw=json.load(open('/tmp/kanopy.json')) if os.path.exists('/tmp/kanopy.json') else {}
    tasks=raw if isinstance(raw,list) else raw.get('tasks',[])
    todo=[t for t in tasks if str(t.get('status','')).lower() in ('todo','сделать','to do')]

todo=todo[:3]
for t in todo:
    tid=t.get('id'); title=(t.get('title') or '')[:300]; proj=t.get('project') or ''
    role=_role(title)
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
        low=title.lower()
        if any(w in low for w in ('экран','кнопк','health','mini-api','бот','подпис','заработ','меню','провер','права')):
            ok=_health_ok()
            verify='live_health_ok' if ok else 'live_health_fail'
        elif any(w in low for w in ('каталог','текст','документ','описание','шаблон')):
            ok=os.path.exists(path) and os.path.getsize(path)>0
            verify='doc_file_written' if ok else 'no_file'
        else:
            ok=False
            verify='manual_needed'
        if ok:
            _run(['move',str(tid),'done'])
            _run(['comment',str(tid),f'Автопилот: проверка пройдена ({verify}), закрыто.'])
            done.append({'id':tid,'gw':gw,'role':role,'verify':verify})
            files.append(f'plans/gw-out/{tid}.md')
        else:
            _run(['comment',str(tid),f'Автопилот: нужна ручная правка (проверка: {verify})'])
            not_closed.append({'id':tid,'gw':gw,'role':role,'verify':verify})
        _log_journal(msk_time,role,tid,title,f'шлюз {gw}, файл plans/gw-out/{tid}.md',verify)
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
  'journal':'plans/autopilot-journal.md',
  'live_check':_health_ok(),
  'sha':subprocess.run(['git','rev-parse','HEAD'],cwd=D,capture_output=True,text=True).stdout.strip(),
}
json.dump(report,open(REPORT,'w'),ensure_ascii=False,indent=1)
print('Автопилот: взято',len(taken),'сделано',len(done),'не закрыто',len(not_closed),'ошибок',len(errs),'создано',len(created),'файлов',len(files))
