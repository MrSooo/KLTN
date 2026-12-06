import json,os,sys,time,re,unicodedata,urllib.request,concurrent.futures as cf
sys.path.insert(0,'/Users/tu/Documents/KLTN/src'); import llm_client as L
KEY=os.environ['CKEY_API_KEY']; MODEL='deepseek-v4.1-flash'
def call(system,user,max_tokens=6000,tries=3):
    body=json.dumps({"model":MODEL,"max_tokens":max_tokens,"system":system,"messages":[{"role":"user","content":user}],"stream":True,"temperature":0},ensure_ascii=False).encode()
    err=''
    for a in range(tries):
        req=urllib.request.Request('https://api.xah.io/v1/messages',data=body,method='POST',headers={"Authorization":"Bearer "+KEY,"Content-Type":"application/json","anthropic-version":"2023-06-01","User-Agent":L.USER_AGENT})
        try:
            with urllib.request.urlopen(req,timeout=240) as r:
                d=L.read_sse(r,deadline=time.monotonic()+420) if 'event-stream' in (r.headers.get('Content-Type') or '') else json.loads(r.read())
            t=''.join(b.get('text','') for b in d.get('content') or [] if b.get('type')=='text')
            return t, d.get('stop_reason')
        except Exception as e: err=str(e); time.sleep(3*(a+1))
    return 'ERR '+err,'err'
def pj(t):
    try:
        t=t.strip(); t=t[t.index('{'):t.rindex('}')+1]; return json.loads(t)
    except Exception: return None
def norm(s): return re.sub(r'\s+',' ',unicodedata.normalize('NFC',str(s)).lower()).strip(' .,;:')
