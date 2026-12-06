import json,collections,glob
M={'dung':'đúng','sai':'sai','khong_du_can_cu':'không đủ căn cứ'}
for f in sorted(glob.glob('base_*.jsonl')):
    R=[json.loads(l) for l in open(f)]
    ok=collections.Counter(); n=collections.Counter(); cite=0; citeN=0; bad=0; ok_cc=0
    for r in R:
        p=r['p']
        if not p or p.get('nhan') not in M: bad+=1; lab=None
        else: lab=M[p['nhan']]
        pv=r['pv']; n[pv]+=1
        good = lab==r['gold']; ok[pv]+=good
        gold_art={u.split('.')[1] for u in r['gold_cc'] if u.startswith('BLLD')}
        if gold_art:
            cited=set()
            if p:
                import re
                for c in p.get('can_cu') or []:
                    m=re.search(r'(\d+)',str(c)); 
                    if m: cited.add('D'+m.group(1))
            citeN+=1; hit=gold_art<=cited; cite+=hit
            ok_cc+= good and hit
    tot=sum(ok.values())
    print(f, 'đúng nhãn',tot,'/',len(R),dict(ok),'| phân tích lỗi',bad,'| có căn cứ gold: cite đủ',cite,'/',citeN,'| ĐÚNG NHÃN + CITE ĐỦ',ok_cc)
