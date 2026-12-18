import re,sys
p=sys.argv[1] if len(sys.argv)>1 else "creatorbot_topup_fixed.js"
s=open(p,encoding="utf-8").read()
inline=len(re.findall(r"inline_keyboard\s*:",s))
reply=len(re.findall(r"resize_keyboard\s*:",s))
print(f"inline_keyboard blocks: {inline}; reply keyboards: {reply}")
