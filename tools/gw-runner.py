#!/usr/bin/env python3
"""Конвейер: берёт задачи kanopy (todo) и гоняет через бесплатные шлюзы. Сохраняет результат, комментирует, считает за секунды."""
import json, os, subprocess, sys, time, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from free_llm import chat

# KANOPY_ENV_AUTOLOAD: грузим secrets/kanopy.env, иначе kanopy-cli падает и конвейер стоит
def _load_env():
    here = os.path.dirname(os.path.abspath(__file__))
    p = os.path.join(here, '..', 'secrets', 'kanopy.env')
    if not os.path.exists(p):
        return
    for line in open(p, encoding='utf-8'):
        line = line.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        k, v = line.split('=', 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

_load_env()
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=os.path.join(D,'plans','gw-out'); os.makedirs(OUT,exist_ok=True)
DUR=int(sys.argv[1]) if len(sys.argv)>1 else 120
exp=json.loads(subprocess.check_output(['python3',os.path.join(D,'kanopy','kanopy-cli.py'),'export','/tmp/kanopy.json'],cwd=os.path.join(D,'kanopy')).decode() or 'null') if False else None
subprocess.run(['python3',os.path.join(D,'kanopy','kanopy-cli.py'),'export','/tmp/kanopy.json'],cwd=os.path.join(D,'kanopy'),capture_output=True)
if not os.path.exists('/tmp/kanopy.json'):
    print('ОШИБКА: kanopy export не создал /tmp/kanopy.json (kanopy-cli export упал или не залогинен)'); sys.exit(2)
raw=json.load(open('/tmp/kanopy.json'))
tasks=raw if isinstance(raw,list) else raw.get('tasks',[])
def _fresh(tid):
    f=os.path.join(OUT,str(tid)+'.md')
    return os.path.exists(f) and (time.time()-os.path.getmtime(f))<6*3600
# чиним: берём задачи, у которых нет свежего (за 6 часов) результата шлюза, а не «когда-либо обработанные»
todo=[t for t in tasks if str(t.get('status','')).lower() in ('todo','сделать','to do','doing','в работе') and not _fresh(t.get('id'))]
only=set(sys.argv[2:])
if only: todo=[t for t in todo if str(t.get('id')) in only]
print('todo задач:',len(todo))
# правило Егора: в «В работе» не больше 100. Считаем запас и не переводим сверх него.
_doing_now=len([t for t in tasks if str(t.get('status','')).lower() in ('doing','в работе')])
_budget=max(0,100-_doing_now)
print('в работе сейчас:',_doing_now,'можно перевести:',_budget)
import threading
from concurrent.futures import ThreadPoolExecutor
moved=0; lock=threading.Lock()
t0=time.time(); done=[]; errs=0; fails=[]
PAR=int(os.environ.get('GW_PAR','6'))
def work(t):
    global moved, errs
    if time.time()-t0>DUR: return
    tid=t.get('id'); title=(t.get('title') or '')[:300]; proj=t.get('project') or t.get('projectName') or ''
    prompt=("Ты инженер BotFACTORY. Задача: "+title+"\nПроект: "+str(proj)+
        "\nДай краткий рабочий результат (до 250 слов): что именно сделать, в каком файле/функции, минимальная правка, как проверить. Без воды.")
    try:
        gw,txt=chat([{"role":"user","content":prompt}],max_tokens=450)
        open(os.path.join(OUT,f'{tid}.md'),'w').write(f"# Задача #{tid}: {title}\n\nШлюз: {gw}\n\n{txt}\n")
        subprocess.run(['python3',os.path.join(D,'kanopy','kanopy-cli.py'),'comment',str(tid),f'Шлюз {gw}: подготовлено решение в plans/gw-out/{tid}.md, нужно применить и проверить.'],cwd=os.path.join(D,'kanopy'),capture_output=True)
        with lock:
            if str(t.get('status','')).lower() in ('todo','сделать','to do') and moved<_budget:
                subprocess.run(['python3',os.path.join(D,'kanopy','kanopy-cli.py'),'move',str(tid),'doing'],cwd=os.path.join(D,'kanopy'),capture_output=True)
                moved+=1
            done.append({'id':tid,'gw':gw,'sec':round(time.time()-t0,1)})
    except Exception as ex:
        with lock:
            errs+=1
            fails.append({'id':tid,'err':(type(ex).__name__+': '+str(ex))[:120]})
with ThreadPoolExecutor(max_workers=PAR) as ex:
    for _ in ex.map(work, todo):
        if time.time()-t0>DUR: break
el=round(time.time()-t0,1)
json.dump({'date':datetime.datetime.now().isoformat(timespec='minutes'),'seconds':el,'tasks':len(done),'errors':errs,'done':done,'fails':fails[:30]},open(os.path.join(D,'plans','gw-run-last.json'),'w'),ensure_ascii=False,indent=1)
print(f'ГОТОВО за {el} с: {len(done)} задач через шлюзы, ошибок {errs}, в час: {round(len(done)/el*3600) if el else 0}')
