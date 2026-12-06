import sys,json,collections
sys.argv=['x',sys.argv[1],'1']; mode=sys.argv[1]
src=open('qa_struct.py').read().split("dev=[G[m]")[0]
exec(src)
R=[json.loads(l) for l in open(f'qa_{mode}_1.jsonl')]; R=[r for r in R if not r.get('skip')]
pol=collections.Counter(); both=0; cov=0; okmax=0; oks=0
rag={}
for l in open('base_rag_1.jsonl'):
    r=json.loads(l); rag[r['mid']]=r
for r in R:
    j=r['j']
    if not j: continue
    pol[j.get('khang_dinh')]+=1
    txt,idx=render_norms(r['arts'])
    if j.get('quy_pham') not in idx: continue
    n=idx[j['quy_pham']]
    vs=set()
    for kd in ('co','khong'):
        jj=dict(j); jj['khang_dinh']=kd; v=verdict(n,jj,False)
        if v is not None: vs.add(v)
    if not vs: continue
    cov+=1; okmax+= r['gold'] in vs; oks+= r['v_strict']==r['gold']
print(mode,'phân bố khang_dinh',pol)
print('phủ',cov,'| đúng với cực LLM chọn',oks,'| đúng nếu cực hoàn hảo (trần)',okmax)
