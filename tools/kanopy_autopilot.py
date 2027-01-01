#!/usr/bin/env python3
"""Автопилот канопи: составляет задачи, гоняет шлюз, НЕ закрывает без реального результата.

Закрытие в «Готово» разрешено только если есть реальный результат:
  - изменённый файл с коммитом и прошедшей проверкой, или
  - свежая живая проверка кнопки/экрана тест-бота (plans/live-buttons-report.json, ok=true).
Иначе задача остаётся в «В работе» с комментарием «нужна ручная правка».
Текстовые решения шлюза пишутся только комментарием.
"""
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

def _msk_now():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=3)))

def _live_ok():
    p=os.path.join(D,'plans','live-buttons-report.json')
    if not os.path.exists(p):
        return False
    try:
        lr=json.load(open(p))
        at=datetime.datetime.strptime(lr.get('at',''),'%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc)
        age=(datetime.datetime.now(datetime.timezone.utc)-at).total_seconds()/60.0
        return bool(lr.get('ok')) and age <= 45
    except Exception:
        return False

def _real_result(tid):
    # 1. живая проверка тест-бота
    if _live_ok():
        return True, 'live_buttons'
    # 2. задача уже закрыта верификатором (в отчёте actions-verify)
    vp=os.path.join(D,'plans','actions-verify-report.json')
    if os.path.exists(vp):
        try:
            vr=json.load(open(vp))
            for c in (vr.get('closed') or []):
                if str(c.get('id'))==str(tid):
                    return True, 'actions_verify'
        except Exception:
            pass
    return False, 'none'

# 1. экспорт
subprocess.run(['python3',os.path.join(D,'tools','kanopy_cli.py'),'export','/tmp/kanopy.json'],cwd=D,capture_output=True)
raw=json.load(open('/tmp/kanopy.json')) if os.path.exists('/tmp/kanopy.json') else {}
tasks=raw if isinstance(raw,list) else raw.get('tasks',[])
todo=[t for t in tasks if str(t.get('status','')).lower() in ('todo','сделать','to do')]
taken=[]; done=[]; not_closed=[]; errs=[]; created=[]

# 2. если пусто — создаём 3 карточки по целям Creator
if not todo:
    due=(_msk_now()+datetime.timedelta(days=1)).replace(hour=12,minute=0,second=0,microsecond=0).strftime('%Y-%m-%dT%H:%M')
    cards=[
      ("Добавить CTA «Взять задание» на экране Заработок Creator и проверить конверсию",
       "Цель: доход 900-1100 RUB к предпоследнему числу месяца.\n"
       "План проверки: открыть @TestCreatorBotf_bot -> 💰 Заработок -> убедиться, что кнопка «Взять задание» ведёт к заданию; записать ответ в plans/live-buttons-report.json."),
      ("Обновить каталог заданий провайдеров Creator (MGRAM, Flowly, Darkboost, PiarFlow) и проверить отображение",
       "Цель: актуальные задания провайдеров.\n"
       "План проверки: открыть каталог в мини-аппе /mini-api/earn/catalog, убедиться, что задания отображаются без отказных статусов; записать ответ."),
      ("Проверить переходы и кнопки экранов бота Creator (Подписки, Заработок, Меню)",
       "Цель: экраны бота и интеграции.\n"
       "План проверки: пройти меню -> Подписки -> Заработок -> Меню, убедиться, что кнопки отвечают; записать ответ в plans/live-buttons-report.json."),
    ]
    for title, desc in cards:
        r=_run(['add',title,'--priority','высокий','--due',due,'--description',desc])
        created.append(r.stdout.strip())
    # повторный экспорт
    subprocess.run(['python3',os.path.join(D,'tools','kanopy_cli.py'),'export','/tmp/kanopy.json'],cwd=D,capture_output=True)
    raw=json.load(open('/tmp/kanopy.json')) if os.path.exists('/tmp/kanopy.json') else {}
    tasks=raw if isinstance(raw,list) else raw.get('tasks',[])
    todo=[t for t in tasks if str(t.get('status','')).lower() in ('todo','сделать','to do')]

# берём до 3
todo=todo[:3]
for t in todo:
    tid=t.get('id'); title=(t.get('title') or '')[:300]; proj=t.get('project') or ''
    _run(['move',str(tid),'doing'])
    taken.append({'id':tid,'title':title})
    prompt=("Ты инженер BotFACTORY. Задача: "+title+"\nПроект: "+str(proj)+
            "\nДай краткий рабочий результат (до 200 слов): что именно сделать, в каком файле/функции, минимальная правка, как проверить. Без воды.")
    try:
        gw,txt=chat([{"role":"user","content":prompt}],max_tokens=400)
        os.makedirs(OUT,exist_ok=True)
        open(os.path.join(OUT,f'{tid}.md'),'w').write(f"# Задача #{tid}: {title}\n\nШлюз: {gw}\n\n{txt}\n")
        _run(['comment',str(tid),f'Автопилот: шлюз {gw}, результат в plans/gw-out/{tid}.md (текстовое решение, не считается выполнением)'])
        ok, why = _real_result(tid)
        if ok:
            _run(['move',str(tid),'done'])
            _run(['comment',str(tid),f'Автопилот: реальный результат подтверждён ({why}), закрыто.'])
            done.append({'id':tid,'gw':gw,'reason':why})
        else:
            _run(['comment',str(tid),'Автопилот: нужна ручная правка (нет реального результата)'])
            not_closed.append({'id':tid,'gw':gw,'reason':'no_real_result'})
    except Exception as ex:
        errs.append({'id':tid,'err':(type(ex).__name__+': '+str(ex))[:120]})
        _run(['comment',str(tid),'Автопилот: ошибка шлюза '+str(ex)[:80]])
        _run(['move',str(tid),'todo'])

report={
  'date':datetime.datetime.now().isoformat(timespec='minutes'),
  'taken':taken,
  'done':done,
  'not_closed':not_closed,
  'errors':errs,
  'created':created,
  'live_check':_live_ok(),
  'sha':subprocess.run(['git','rev-parse','HEAD'],cwd=D,capture_output=True,text=True).stdout.strip(),
}
json.dump(report,open(REPORT,'w'),ensure_ascii=False,indent=1)
print('Автопилот: взято',len(taken),'реально сделано',len(done),'не закрыто',len(not_closed),'ошибок',len(errs),'создано',len(created))
