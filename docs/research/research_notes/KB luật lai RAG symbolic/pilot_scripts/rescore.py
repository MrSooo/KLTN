import json,re,collections,sys
M={'dung':'đúng','sai':'sai','khong_du_can_cu':'không đủ căn cứ'}
G={}
for l in open('<GOLD_DEV_DIR>/dap_an_dev.jsonl'):
    d=json.loads(l); G[d['mid']]=d
def gold(m): d=G[m]; return d['nhan_neu_ap_BLLD2019'],[u for u in d['can_cu_BLLD2019_tuong_ung'] if u.startswith('BLLD')],d['pham_vi_neu_ap_BLLD2019'],d['luat_hieu_luc_ngay_hoi']
def arts(c): return {'D'+(m.group(1) or m.group(2)) for m in re.finditer(r'[Đđ]iều\s*(\d+)|\bD(\d+)\b',str(c))}
print('Bộ nhãn BLLĐ-2019. phạm vi:',collections.Counter(gold(m)[2] for m in G), '| căn cứ rỗng:',sum(1 for m in G if not gold(m)[1]))
print('nhãn:',collections.Counter(gold(m)[0] for m in G))
for f in ('base_closed_1','base_closed_2','base_rag_1','base_rag_2'):
    R=[json.loads(l) for l in open(f+'.jsonl')]
    ok=cite=both=n=0; byp=collections.Counter(); byt=collections.Counter(); errs=collections.Counter()
    for r in R:
        lab=M.get((r['p'] or {}).get('nhan')); g,cc,pv,luat=gold(r['mid'])
        good=lab==g; ok+=good
        byp[(pv,good)]+=1; byt[(luat,good)]+=1
        ga={'D'+u.split('.')[1][1:] for u in cc}
        if ga:
            n+=1; c=set().union(*[arts(x) for x in (r['p'] or {}).get('can_cu') or []]) if (r['p'] or {}).get('can_cu') else set()
            h=ga<=c; cite+=h; both+=good and h
    print(f,f'nhãn {ok}/110 | theo phạm vi (đúng/tổng):',{pv:(byp[(pv,True)],byp[(pv,True)]+byp[(pv,False)]) for pv in ['chỉ BLLĐ','ngoài kho','cần văn bản hướng dẫn']},'| theo luật hiệu lực:',{k:(byt[(k,True)],byt[(k,True)]+byt[(k,False)]) for k in ['BLLĐ 2019','BLLĐ 2012']},f'| cite Điều đủ {cite}/{n} | nhãn+cite {both}')
# lỗi RAG cả hai lần theo phạm vi / luật
r1={json.loads(l)['mid']:json.loads(l) for l in open('base_rag_1.jsonl')}; r2={json.loads(l)['mid']:json.loads(l) for l in open('base_rag_2.jsonl')}
w=[m for m in G if M.get((r1[m]['p'] or {}).get('nhan'))!=gold(m)[0] and M.get((r2[m]['p'] or {}).get('nhan'))!=gold(m)[0]]
print('RAG sai cả 2 lần:',len(w),'| theo phạm vi',collections.Counter(gold(m)[2] for m in w),'| theo luật',collections.Counter(gold(m)[3] for m in w))
# nhánh symbolic: trích dẫn Điều/Khoản của quy phạm được chọn (bản 1, bm25 và oracle)
EX={json.loads(l)['dieu']:json.loads(l) for l in open('extract_dieu.jsonl')}
def unitset(cc): return set(cc)
for tag in ('qa_oracle_1','qa_bm25_1'):
    R=[json.loads(l) for l in open(tag+'.jsonl')]; R=[r for r in R if not r.get('skip')]
    cov=ok=citeD=citeK=bothD=bothK=0
    for r in R:
        if r['v_strict'] is None: continue
        g,cc,pv,luat=gold(r['mid']); 
        nid=r['j']['quy_pham']; a='BLLD_45-2019.'+nid.split('.')[0]; k=int(nid.split('.N')[1])-1
        norm=EX[a]['p']['quy_pham'][k]; nguon=[str(x).strip('[]') for x in norm.get('nguon') or []]
        cited_units={a}|{a+'.'+x for x in nguon if x and x!='Điều'}
        good=r['v_strict']==g; cov+=1; ok+=good
        if cc:
            hD=all(any(u==x or u.startswith(x+'.') or x.startswith(u+'.') or u.split('.')[1]==x.split('.')[1] for x in cited_units) for u in cc) and {u.split('.')[1] for u in cc}<= {a.split('.')[1]}
            hK=all(any(x==u or x.startswith(u+'.') or u.startswith(x+'.') for x in cited_units) for u in cc)
            citeD+=hD; citeK+=hK; bothD+=good and hD; bothK+=good and hK
    print(tag,'symbolic: trả lời',cov,'đúng nhãn',ok,'| cite mức Điều',citeD,'| cite mức Khoản',citeK,'| nhãn+cite Điều',bothD,'| nhãn+cite Khoản',bothK)
print('--- so cặp trên cùng tập symbolic trả lời và có căn cứ gold ---')
r1={json.loads(l)['mid']:json.loads(l) for l in open('base_rag_1.jsonl')}
for tag in ('qa_oracle_1','qa_bm25_1'):
    R=[json.loads(l) for l in open(tag+'.jsonl')]; R=[r for r in R if not r.get('skip') and r['v_strict'] is not None]
    n=sb=rb=sl=rl=0
    for r in R:
        g,cc,pv,luat=gold(r['mid'])
        if not cc: continue
        n+=1
        nid=r['j']['quy_pham']; a='BLLD_45-2019.'+nid.split('.')[0]; k=int(nid.split('.N')[1])-1
        norm=EX[a]['p']['quy_pham'][k]; nguon=[str(x).strip('[]') for x in norm.get('nguon') or []]
        cu={a}|{a+'.'+x for x in nguon if x and x!='Điều'}
        hK=all(any(x==u or x.startswith(u+'.') or u.startswith(x+'.') for x in cu) for u in cc)
        good=r['v_strict']==g; sl+=good; sb+=good and hK
        p=r1[r['mid']]['p'] or {}; lab=M.get(p.get('nhan')); c=set().union(*[arts(x) for x in p.get('can_cu') or []]) if p.get('can_cu') else set()
        ga={'D'+u.split('.')[1][1:] for u in cc}; rg=lab==g; rl+=rg; rb+=rg and ga<=c
    print(tag,'n',n,'| symbolic nhãn đúng',sl,'nhãn+cite(Khoản)',sb,'| RAG nhãn đúng',rl,'nhãn+cite(Điều)',rb)
