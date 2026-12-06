import json,os,sys,urllib.request,time,collections,concurrent.futures as cf
sys.path.insert(0,'/Users/tu/Documents/KLTN/src'); import llm_client as L
exec(open('recall.py').read().split("ks=[1,3,5,10,20]")[0])   # reuse index (dieu, full, sD, dev, q)
KEY=os.environ['CKEY_API_KEY']; MODEL='deepseek-v4.1-flash'
def call(system,user,tries=3):
    body=json.dumps({"model":MODEL,"max_tokens":1500,"system":system,"messages":[{"role":"user","content":user}],"stream":True,"temperature":0},ensure_ascii=False).encode()
    for a in range(tries):
        req=urllib.request.Request('https://api.xah.io/v1/messages',data=body,method='POST',headers={"Authorization":"Bearer "+KEY,"Content-Type":"application/json","anthropic-version":"2023-06-01","User-Agent":L.USER_AGENT})
        try:
            with urllib.request.urlopen(req,timeout=240) as r:
                d=L.read_sse(r,deadline=time.monotonic()+400) if 'event-stream' in (r.headers.get('Content-Type') or '') else json.loads(r.read())
            return ''.join(b.get('text','') for b in d.get('content') or [] if b.get('type')=='text'), d.get('usage',{})
        except Exception as e:
            err=str(e); time.sleep(3*(a+1))
    return 'ERR '+err,{}
SYS="Bạn là chuyên gia pháp luật lao động Việt Nam. Trả lời DUY NHẤT một JSON, không giải thích ngoài JSON."
FMT='Trả về JSON: {"nhan":"dung"|"sai"|"khong_du_can_cu","can_cu":["Điều 125", ...],"ly_do":"tối đa 2 câu"}. "dung" nếu mệnh đề đúng theo pháp luật, "sai" nếu sai, "khong_du_can_cu" nếu tình huống không đủ dữ kiện để kết luận.'
def prompt_closed(x): return f"Ngày: {x['ngay_hoi']}\nTình huống: {x['tinh_huong']}\nMệnh đề cần đánh giá: {x['menh_de']}\n{FMT}"
def prompt_rag(x,top):
    ctx='\n\n'.join(f"[{i.split('.')[-1]}] {B[i]['heading']}\n{full(i)}" for i in top)
    return f"Căn cứ là các điều của Bộ luật Lao động 2019 dưới đây (có thể không đủ):\n{ctx}\n\nNgày: {x['ngay_hoi']}\nTình huống: {x['tinh_huong']}\nMệnh đề cần đánh giá: {x['menh_de']}\nChỉ dựa vào luật cung cấp và kiến thức pháp luật lao động chắc chắn.\n{FMT}"
def parse(t):
    try:
        t=t.strip().strip('`'); t=t[t.index('{'):t.rindex('}')+1]; return json.loads(t)
    except Exception: return None
mode,run=sys.argv[1],sys.argv[2]
out=open(f'base_{mode}_{run}.jsonl','w')
def work(d):
    x=q[d['mid']]; Q=x['tinh_huong']+' '+x['menh_de']
    if mode=='closed': p=prompt_closed(x); top=[]
    else: top=sD(Q)[:3]; p=prompt_rag(x,top)
    t,u=call(SYS,p); return {'mid':d['mid'],'gold':d['nhan_dung'],'gold_cc':d['can_cu_dung'],'pv':d['pham_vi'],'top':top,'raw':t,'p':parse(t),'u':u}
with cf.ThreadPoolExecutor(4) as ex:
    for r in ex.map(work,dev): out.write(json.dumps(r,ensure_ascii=False)+'\n'); out.flush()
