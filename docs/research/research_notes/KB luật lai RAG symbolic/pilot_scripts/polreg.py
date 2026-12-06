import sys,json,re,collections
src=open('qa_struct.py').read().split("dev=[G[m]")[0]
sys.argv=['x','oracle','1']; exec(src)
Q={json.loads(l)['mid']:json.loads(l) for l in open('<GOLD_DEV_DIR>/chan_doan_dev.jsonl')}
NEG=re.compile(r'\b(không|chưa|chẳng|cấm|trái pháp luật|bất hợp pháp)\b',re.I)
M={'dung':'đúng','sai':'sai','khong_du_can_cu':'không đủ căn cứ'}
rag={json.loads(l)['mid']:json.loads(l) for l in open('base_rag_1.jsonl')}
for f in ('qa_oracle_1','qa2_oracle_1','qa_bm25_1','qa2_bm25_1'):
    R=[json.loads(l) for l in open(f+'.jsonl')]; R=[r for r in R if not r.get('skip')]
    cov=ok=ragok=0
    for r in R:
        j=r['j']
        if not j: continue
        txt,idx=render_norms(r['arts'])
        if j.get('quy_pham') not in idx: continue
        n=idx[j['quy_pham']]; jj=dict(j); jj['khang_dinh']='khong' if NEG.search(Q[r['mid']]['menh_de']) else 'co'
        v=verdict(n,jj,False)
        if v is None: continue
        cov+=1; ok+= v==r['gold']
        ragok+= M.get((rag[r['mid']]['p'] or {}).get('nhan'))==r['gold']
    print(f,'cực bằng regex: phủ',cov,'đúng',ok,f'({ok/max(cov,1):.0%})','| RAG cùng tập',ragok)
