#!/usr/bin/env python3
"""Отчёт автопилота: читает очередь Kanopy и пишет короткий отчёт.

Старая логика (генерация файлов целиком, REMOTE_PATCH, авто-карточки по шаблону,
закрытие задач по одному /health) удалена. Новая схема: Cloudflare Worker
pravlenie-cron запускает OpenCode в GitHub Actions (botfactory).
"""
import json, os, datetime, urllib.request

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
REPORT_LOG=os.path.join(D,'plans','reports-5min.log')
os.makedirs(os.path.dirname(REPORT_LOG), exist_ok=True)

def _run(args):
    import subprocess
    return subprocess.run(['python3',os.path.join(D,'tools','kanopy_cli.py')]+args,cwd=D,capture_output=True,text=True)

# export tasks
subprocess_run=__import__('subprocess').run
subprocess_run(['python3',os.path.join(D,'tools','kanopy_cli.py'),'export','/tmp/kanopy.json'],cwd=D,capture_output=True)
raw=json.load(open('/tmp/kanopy.json')) if os.path.exists('/tmp/kanopy.json') else {}
tasks=raw if isinstance(raw,list) else raw.get('tasks',[])

todo=[t for t in tasks if str(t.get('status','')).lower() in ('todo','сделать','to do')]
doing=[t for t in tasks if str(t.get('status','')).lower() in ('doing','в работе')]
done=[t for t in tasks if str(t.get('status','')).lower() in ('done','готово')]

msk=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=3))).strftime('%Y-%m-%d %H:%M МСК')
line=f"{msk} | в работе: {len(doing)} | в очереди: {len(todo)} | готово: {len(done)}\n"
for t in doing:
    line+=f"  - #{t.get('id')} {t.get('title','')[:80]}\n"
for t in todo[:5]:
    line+=f"  - todo #{t.get('id')} {t.get('title','')[:80]}\n"

with open(REPORT_LOG,'a',encoding='utf-8') as f:
    f.write(line)

print(line.strip())
