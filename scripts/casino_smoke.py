import re,sys
p=sys.argv[1] if len(sys.argv)>1 else "creatorbot_topup_fixed.js"
s=open(p,encoding="utf-8").read()
cas=len(re.findall(r"casino_",s))
money=len(re.findall(r"callback_data\s*:\s*['\"][^'\"]*(?:deposit|withdraw|payout|card|pay)[^'\"]*['\"]",s,re.I))
print(f"casino markers: {cas}; money-like callbacks in file: {money}")
