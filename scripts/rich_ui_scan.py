import re,sys
p=sys.argv[1] if len(sys.argv)>1 else "creatorbot_topup_fixed.js"
s=open(p,encoding="utf-8").read()
kb=len(re.findall(r"inline_keyboard",s))
styles=len(re.findall(r'style\s*:\s*["\'](?:success|danger|primary)["\']',s))
plain=len(re.findall(r"parse_mode",s))
print(f"inline_keyboard refs: {kb}; colored styles: {styles}; parse_mode refs: {plain}")
