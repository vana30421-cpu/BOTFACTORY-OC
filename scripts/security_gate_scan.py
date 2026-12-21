import re,sys
p=sys.argv[1] if len(sys.argv)>1 else "creatorbot_topup_fixed.js"
raw=open(p,encoding="utf-8").read()
# убираем комментарии, чтобы не ловить ложные срабатывания
s=re.sub(r"//.*", "", raw)
s=re.sub(r"/\*.*?\*/", "", s, flags=re.S)
issues=[]
if re.search(r"if\s*\(\s*secret\s*&&\s*supplied",s): issues.append("webhook secret check allows empty secret")
if re.search(r"\beval\s*\(",s): issues.append("eval found")
if re.search(r"ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{25,}",s): issues.append("hardcoded secret")
if re.search(r"if\s*\([^)]*secretToken\s*!==\s*env\.",s): issues.append("non constant-time secret compare")
print("security issues:",len(issues))
for i in issues: print("-",i)
