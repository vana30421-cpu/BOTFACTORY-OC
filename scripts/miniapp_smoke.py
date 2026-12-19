import sys,urllib.request
url=sys.argv[1] if len(sys.argv)>1 else "https://creatorbot-test.vana30421.workers.dev/mini"
try:
    r=urllib.request.urlopen(url,timeout=20); body=r.read().decode("utf-8","ignore")
    need=["telegram-web-app","<html","Mini"]
    miss=[x for x in need if x.lower() not in body.lower()]
    print("status",r.status,"bytes",len(body),"missing",miss)
except Exception as e:
    print("ERR",e)
