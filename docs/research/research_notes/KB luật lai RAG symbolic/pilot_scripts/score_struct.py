import json,sys,collections
mode=sys.argv[1]
M={'dung':'đúng','sai':'sai','khong_du_can_cu':'không đủ căn cứ'}
G={json.loads(l)['mid']:json.loads(l) for l in open('<GOLD_DEV_DIR>/dap_an_dev.jsonl')}
def lab(r): return M.get((r.get('p') or {}).get('nhan'))
rag={}
for f in ('base_rag_1.jsonl','base_rag_2.jsonl'):
    for l in open(f):
        r=json.loads(l); rag.setdefault(r['mid'],[]).append(lab(r))
R=[json.loads(l) for l in open(f'qa_{mode}_1.jsonl')]
R=[r for r in R if not r.get('skip')]
print(mode,'số câu chạy',len(R),'| JSON hỏng',sum(1 for r in R if not r['j']))
for key in ('v_strict','v_perm'):
    cov=[r for r in R if r[key] is not None]
    ok=sum(1 for r in cov if r[key]==r['gold'])
    ragok=sum(1 for r in cov if rag[r['mid']][0]==r['gold'])
    ragok2=sum(1 for r in cov if rag[r['mid']][1]==r['gold'])
    hy=0
    for r in R:
        v=r[key] if r[key] is not None else rag[r['mid']][0]
        hy+= v==r['gold']
    raga=sum(1 for r in R if rag[r['mid']][0]==r['gold'])
    print(f"  {key}: phủ {len(cov)}/{len(R)} | symbolic đúng {ok}/{len(cov)} ({ok/max(len(cov),1):.0%}) | RAG trên cùng tập {ragok},{ragok2} | lai (symbolic nếu có, không thì RAG) {hy}/{len(R)} vs RAG một mình {raga}/{len(R)}")
    print('    nhãn symbolic',collections.Counter(r[key] for r in cov), '| sai theo gold',collections.Counter((r['gold'],r[key]) for r in cov if r[key]!=r['gold']))
