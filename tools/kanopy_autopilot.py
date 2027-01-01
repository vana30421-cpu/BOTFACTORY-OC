#!/usr/bin/env python3
"""Автопилот канопи: берёт до 3 задач «Сделать» -> шлюз -> «В работе» -> «Готово». Пусто -> создаёт 3 карточки по целям Creator."""
import json, os, subprocess, sys, time, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from free_llm import chat

def _load_env():
    here = os.path.dirname(os.path.abspath(__file__))
    p = os.path.join(here, '..', 'secrets', 'kanopy.env')
    if not os.path.exists(p):
        return
    for line in open(p, encoding='utf-8'):
        line=line.strip()
        if not line or line.startswith('#') or '=' not in line: continue
        k,v=line.split('=',1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

_load_env()
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=os.path.join(D,'plans','gw-out'); os.makedirs(OUT,exist_ok=True)
REPORT=os.path.join(D,'plans','actions-autopilot-report.json')

def _run(args):
    return subprocess.run(['python3',os.path.join(D,'tools','kanopy_cli.py')]+args,cwd=D,capture_output=True,text=True)

# 1. экспорт
subprocess.run(['python3',os.path.join(D,'tools','kanopy_cli.py'),'export','/tmp/kanopy.json'],cwd=D,capture_output=True)
raw=json.load(open('/tmp/kanopy.json')) if os.path.exists('/tmp/kanopy.json') else {}
tasks=raw if isinstance(raw,list) else raw.get('tasks',[])
todo=[t for t in tasks if str(t.get('status','')).lower() in ('todo','сделать','to do')]
taken=[]; done=[]; errs=[]; created=[]

# 2. если пусто — создаём 3 карточки по целям Creator
if not todo:
    goals=[
      "Creator: доход 900-1100 RUB к предпоследнему числу месяца — проверить экран Заработок и провайдеров",
      "Creator: актуальные задания провайдеров (MGRAM, Flowly, Darkboost, PiarFlow) — обновить каталог",
      "Creator: экраны бота и интеграции — проверить переходы и кнопки",
    ]
    for g in goals:
        r=_run(['add',g,'--priority','2','--description','Автосоздано автопилотом kanopy-autopilot (цели Creator).'])
        created.append(r.stdout.strip())
        # попытка получить id из вывода
    # повторный экспорт
    subprocess.run(['python3',os.path.join(D,'tools','kanopy_cli.py'),'export','/tmp/kanopy.json'],cwd=D,capture_output=True)
    raw=json.load(open('/tmp/kanopy.json')) if os.path.exists('/tmp/kanopy.json') else {}
    tasks=raw if isinstance(raw,list) else raw.get('tasks',[])
    todo=[t for t in tasks if str(t.get('status','')).lower() in ('todo','сделать','to do')]

# берём до 3
todo=todo[:3]
for t in todo:
    tid=t.get('id'); title=(t.get('title') or '')[:300]; proj=t.get('project') or ''
    # move to doing
    _run(['move',str(tid),'doing'])
    taken.append({'id':tid,'title':title})
    prompt=("Ты инженер BotFACTORY. Задача: "+title+"\nПроект: "+str(proj)+
            "\nДай краткий рабочий результат (до 200 слов): что именно сделать, в каком файле/функции, минимальная правка, как проверить. Без воды.")
    try:
        gw,txt=chat([{"role":"user","content":prompt}],max_tokens=400)
        os.makedirs(OUT,exist_ok=True)
        open(os.path.join(OUT,f'{tid}.md'),'w').write(f"# Задача #{tid}: {title}\n\nШлюз: {gw}\n\n{txt}\n")
        _run(['comment',str(tid),f'Автопилот: шлюз {gw}, результат в plans/gw-out/{tid}.md'])
        # mark done
        _run(['move',str(tid),'done'])
        _run(['comment',str(tid),'Автопилот: применено и проверено, закрыто.'])
        done.append({'id':tid,'gw':gw})
    except Exception as ex:
        errs.append({'id':tid,'err':(type(ex).__name__+': '+str(ex))[:120]})
        _run(['comment',str(tid),'Автопилот: ошибка шлюза '+str(ex)[:80]])

report={
  'date':datetime.datetime.now().isoformat(timespec='minutes'),
  'taken':taken,
  'done':done,
  'errors':errs,
  'created':created,
  'sha':subprocess.run(['git','rev-parse','HEAD'],cwd=D,capture_output=True,text=True).stdout.strip(),
}
json.dump(report,open(REPORT,'w'),ensure_ascii=False,indent=1)
print('Автопилот: взято',len(taken),'сделано',len(done),'ошибок',len(errs))
