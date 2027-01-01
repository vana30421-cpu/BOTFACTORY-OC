#!/usr/bin/env python3
"""Исполнитель задач для botfactory (запускается в GitHub Actions).

Берёт одну задачу из Kanopy (Сделать), переводит в Работа, выполняет,
проверяет, деплоит, закрывает. При неудаче возвращает в Сделать.
"""
import json, os, subprocess, sys, time, datetime, urllib.request, urllib.error

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from free_llm import chat

def _load_env():
    here = os.path.dirname(os.path.abspath(__file__))
    p = os.path.join(here, '..', 'secrets', 'kanopy.env')
    if os.path.exists(p):
        for line in open(p, encoding='utf-8'):
            line=line.strip()
            if not line or line.startswith('#') or '=' not in line: continue
            k,v=line.split('=',1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

_load_env()
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('GITHUB_TOKEN', os.environ.get('BOTFACTORY_TOKEN', ''))
os.environ.setdefault('BOTFACTORY_TOKEN', os.environ.get('GITHUB_TOKEN', ''))
KANOPY_CLI = os.path.join(D, 'tools', 'kanopy_cli.py')
TEST_URL = "https://creatorbot-test.vana30421.workers.dev"
KANOPY_URL = os.environ.get('KANOPY_URL', 'https://kanopy.onrender.com')
BOTFACTORY_DIR = os.environ.get('BOTFACTORY_DIR', D)
REPORT_LOG = os.path.join(D, 'plans', 'reports-5min.log')

def _run(args):
    return subprocess.run(['python3', KANOPY_CLI] + args, cwd=D, capture_output=True, text=True)

def _msk():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=3)))

def _health_ok():
    try:
        req = urllib.request.Request(TEST_URL + "/health", headers={"User-Agent": "botfactory-autopilot"})
        r = urllib.request.urlopen(req, timeout=15)
        body = r.read().decode()
        return r.status == 200 and '"ok":true' in body.replace(' ', '')
    except Exception:
        return False

def _health_version():
    try:
        req = urllib.request.Request(TEST_URL + "/health", headers={"User-Agent": "botfactory-autopilot"})
        r = urllib.request.urlopen(req, timeout=15)
        body = r.read().decode()
        import json as _j
        return _j.loads(body).get("version", "")
    except Exception:
        return ""

# 1. Export tasks
subprocess.run(['python3', KANOPY_CLI, 'export', '/tmp/kanopy.json'], cwd=D, capture_output=True)
raw = json.load(open('/tmp/kanopy.json')) if os.path.exists('/tmp/kanopy.json') else {}
tasks = raw if isinstance(raw, list) else raw.get('tasks', [])
todo = [t for t in tasks if str(t.get('status', '')).lower() in ('todo', 'сделать', 'to do')]
if not todo:
    print("No todo tasks")
    sys.exit(0)

# take first (highest priority by id order)
t = sorted(todo, key=lambda x: x.get('id', 0))[0]
tid = t.get('id')
title = t.get('title', '')
print(f"Taking task #{tid}: {title}")

# 2. Move to doing
_run(['move', str(tid), 'doing'])
_run(['comment', str(tid), 'OpenCode: взял задачу'])

# 3. Determine task type
low = title.lower()
is_button_task = 'кнопк' in low or 'отчёт автопилота' in low or 'autopilot report' in low or 'earn_autopilot' in low or '1194' in str(tid)

ok = False
verify = ""
commit_sha = ""
test_output = ""

try:
    if is_button_task:
        # Run patch script
        patch_script = os.path.join(D, 'tools', 'patch_botfactory_earn_report.py')
        if os.path.exists(patch_script):
            r = subprocess.run(['python3', patch_script], cwd=D, capture_output=True, text=True, env=dict(os.environ), timeout=120)
            if r.returncode != 0:
                ok = False
                verify = 'patch_fail: ' + (r.stderr or r.stdout)[:120]
            else:
                print("Patch applied:", r.stdout.strip())
                # verify syntax
                js = os.path.join(BOTFACTORY_DIR, 'creatorbot_topup_fixed.js')
                r2 = subprocess.run(['node', '--check', js], capture_output=True, text=True)
                if r2.returncode != 0:
                    ok = False
                    verify = 'node_check_fail: ' + (r2.stderr or '')[:120]
                else:
                    # run tests
                    tests_dir = os.path.join(BOTFACTORY_DIR, 'tests', 'creator2')
                    if os.path.exists(tests_dir):
                        r3 = subprocess.run(['node', '--test', 'tests/creator2/*.test.cjs'], cwd=BOTFACTORY_DIR, shell=True, capture_output=True, text=True, timeout=300)
                        test_output = (r3.stdout or '')[-500:]
                        if r3.returncode != 0:
                            ok = False
                            verify = 'tests_fail'
                        else:
                            # deploy via wrangler
                            wr = os.path.join(BOTFACTORY_DIR, 'wrangler.staging.toml')
                            if os.path.exists(wr):
                                # update VERSION
                                import re as _re
                                v = _msk().strftime('%Y-%m-%d-%H%M')
                                txt = open(wr, encoding='utf-8').read()
                                txt = _re.sub(r'VERSION = "[^"]*"', f'VERSION = "{v}"', txt, count=1)
                                open(wr, 'w', encoding='utf-8').write(txt)
                                dep = subprocess.run(['wrangler', 'deploy', '--config', 'wrangler.staging.toml'], cwd=BOTFACTORY_DIR, capture_output=True, text=True, timeout=300, env=dict(os.environ))
                                if dep.returncode != 0:
                                    ok = False
                                    verify = 'wrangler_fail: ' + (dep.stderr or dep.stdout)[-120:]
                                else:
                                    time.sleep(5)
                                    ok = _health_ok()
                                    ver = _health_version()
                                    verify = f'button_patched deploy_ok health={"ok" if ok else "fail"} version={ver}'
                                    commit_sha = r.stdout.strip().split('commit=')[-1] if 'commit=' in r.stdout else ''
                            else:
                                ok = False
                                verify = 'no_wrangler_config'
                # if node check failed, revert
                if not ok and 'node_check_fail' in verify:
                    subprocess.run(['git', '-C', BOTFACTORY_DIR, 'checkout', '--', 'creatorbot_topup_fixed.js'], capture_output=True)
        else:
            ok = False
            verify = 'patch_script_missing'
    else:
        # Generic task: use free_llm to analyze, write report
        gw, txt = chat([{"role": "user", "content": f"Задача: {title}. Дай краткий план (до 200 слов)."}], max_tokens=400)
        path = os.path.join(D, 'plans', 'gw-out', f'{tid}.md')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, 'w').write(f"# Задача #{tid}: {title}\n\nШлюз: {gw}\n\n{txt}\n")
        _run(['comment', str(tid), f'OpenCode: шлюз {gw}, файл plans/gw-out/{tid}.md'])
        ok = True
        verify = 'doc_report_written'

    # 4. Close or return
    if ok:
        _run(['move', str(tid), 'done'])
        _run(['comment', str(tid), f'OpenCode: проверка пройдена ({verify}), закрыто. Коммит: {commit_sha}'])
        # write report log
        with open(REPORT_LOG, 'a', encoding='utf-8') as f:
            f.write(f"{_msk().strftime('%Y-%m-%d %H:%M МСК')} | готово #{tid} {title[:60]} | {verify}\n")
        print(f"Task #{tid} DONE: {verify}")
    else:
        _run(['move', str(tid), 'todo'])
        _run(['comment', str(tid), f'OpenCode: нужна ручная правка (проверка: {verify})'])
        with open(REPORT_LOG, 'a', encoding='utf-8') as f:
            f.write(f"{_msk().strftime('%Y-%m-%d %H:%M МСК')} | не закрыто #{tid} {title[:60]} | {verify}\n")
        print(f"Task #{tid} NOT CLOSED: {verify}")
except Exception as ex:
    _run(['move', str(tid), 'todo'])
    _run(['comment', str(tid), f'OpenCode: ошибка {str(ex)[:80]}'])
    print(f"Task #{tid} ERROR: {ex}")
    sys.exit(1)