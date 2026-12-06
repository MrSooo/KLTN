from common import *
exec(open('recall.py').read().split("ks=[1,3,5,10,20]")[0])
mode,run=sys.argv[1],sys.argv[2]
EX={}
for l in open('extract_dieu.jsonl'):
    r=json.loads(l); EX[r['dieu']]=r
G={json.loads(l)['mid']:json.loads(l) for l in open('<GOLD_DEV_DIR>/dap_an_dev.jsonl')}
def norms_of(i):
    p=(EX.get(i) or {}).get('p') or {}
    return [n for n in p.get('quy_pham',[]) if isinstance(n,dict)]
def render_norms(arts):
    lines=[];idx={}
    for a in arts:
        for j,n in enumerate(norms_of(a)):
            nid=f"{a.split('.')[1]}.N{j+1}"; idx[nid]=n
            c=[]
            for gi,g in enumerate(n.get('dieu_kien') or []):
                if isinstance(g,dict): c.append(f"({'tất cả' if g.get('kieu')=='tat_ca' else 'một trong'}) "+' ; '.join(f"{nid}.c{gi+1}_{k+1}: {x}" for k,x in enumerate(g.get('cac') or [])))
            ex=' ; '.join(f"{nid}.e{k+1}: {x}" for k,x in enumerate(n.get('ngoai_le') or []))
            so=' ; '.join(f"{nid}.s{k+1}: {s.get('ten')} {s.get('op')} {s.get('gia_tri')} {s.get('don_vi')}" for k,s in enumerate(n.get('so') or []) if isinstance(s,dict))
            lines.append(f"{nid} [{n.get('loai')}] nguồn {','.join(map(str,n.get('nguon') or []))} | chủ thể: {n.get('chu_the')} | hành vi: {n.get('hanh_vi')} | điều kiện: {' / '.join(c) or '-'} | ngoại lệ: {ex or '-'} | {'ĐÓNG' if n.get('dong') else 'mở'} | số: {so or '-'}")
    return '\n'.join(lines),idx
SYS="Bạn là bộ phân tích pháp lý. Chỉ trả về một JSON."
INS='''Dưới đây là các quy phạm đã mã hoá của một số điều Bộ luật Lao động 2019, rồi một tình huống và một mệnh đề cần đánh giá.
Việc của bạn: (1) chọn MỘT quy phạm quyết định nhãn của mệnh đề ("quy_pham": mã như "125.N3", hoặc null nếu không quy phạm nào dùng được); (2) "khang_dinh": CHỈ ghi mệnh đề NÓI gì, KHÔNG đánh giá mệnh đề đúng hay sai và không xét tình huống có thoả điều kiện không: "co" nếu câu mệnh đề nói hệ quả pháp lý của quy phạm xảy ra / có hiệu lực cho tình huống (nói rằng được phép, phải làm, bị cấm, hợp đồng chấm dứt, mức đúng quy định...); "khong" CHỈ nếu câu mệnh đề tự nó có chữ phủ định hệ quả đó (nói rằng không được, không phải, không chấm dứt, không đủ mức...). Ví dụ với quy phạm "người sử dụng lao động được sa thải khi ...": "Công ty được sa thải anh A" -> "co"; "Công ty không được sa thải anh A" -> "khong"; "Việc sa thải anh A là hợp pháp" -> "co". (3) với MỖI điều kiện, ngoại lệ của quy phạm đã chọn, cho giá trị "dung" (tình huống nêu rõ hoặc suy ra chắc chắn là thoả), "sai" (tình huống nêu rõ không thoả), "khong_ro" (tình huống không đủ dữ kiện); (4) với mỗi đại lượng số "s", ghi số trong tình huống/mệnh đề nếu có ("gia_tri_tinh_huong", số thuần, cùng đơn vị với luật; đổi đơn vị nếu cần) hoặc null.
Chỉ dựa vào tình huống và quy phạm, không suy diễn thêm sự kiện.
Trả về: {"quy_pham":"..."|null,"khang_dinh":"co"|"khong","dieu_kien":{"<mã>":"dung|sai|khong_ro"},"ngoai_le":{"<mã>":"dung|sai|khong_ro"},"so":{"<mã>":số|null},"ly_do":"1 câu"}

QUY PHẠM:
'''
def evalnorm(n,j):
    nid=j['quy_pham']; dk=j.get('dieu_kien') or {}; ex=j.get('ngoai_le') or {}; so=j.get('so') or {}
    res=[]  # list of group results: 'T','F','U'
    for gi,g in enumerate(n.get('dieu_kien') or []):
        if not isinstance(g,dict): continue
        vals=[dk.get(f"{nid}.c{gi+1}_{k+1}",'khong_ro') for k in range(len(g.get('cac') or []))]
        if not vals: continue
        if g.get('kieu')=='tat_ca': r='F' if 'sai' in vals else ('T' if all(v=='dung' for v in vals) else 'U')
        else: r='T' if 'dung' in vals else ('F' if all(v=='sai' for v in vals) else 'U')
        res.append(r)
    numfail=False
    for k,s in enumerate(n.get('so') or []):
        if not isinstance(s,dict): continue
        v=so.get(f"{nid}.s{k+1}"); g=s.get('gia_tri'); op=s.get('op')
        if not isinstance(v,(int,float)) or g is None: continue
        try:
            if op=='<=': ok=v<=g
            elif op=='>=': ok=v>=g
            elif op=='=': ok=v==g
            elif op=='khoang': ok=g[0]<=v<=g[1]
            else: continue
        except Exception: continue
        res.append('T' if ok else 'F'); numfail|=(not ok)
    exc=[ex.get(f"{nid}.e{k+1}",'khong_ro') for k in range(len(n.get('ngoai_le') or []))]
    exc_true='dung' in exc
    if exc_true or 'F' in res: holds='F'
    elif 'U' in res: holds='U'
    else: holds='T'
    return holds,exc_true,numfail
def verdict(n,j,permissive):
    holds,exc_true,numfail=evalnorm(n,j); co=j.get('khang_dinh')=='co'
    if holds=='U': return None
    if holds=='T': return 'đúng' if co else 'sai'
    if exc_true or numfail or n.get('dong') or permissive: return 'sai' if co else 'đúng'
    return 'không đủ căn cứ' if co else None
def work(d):
    x=q[d['mid']]; Q=x['tinh_huong']+' '+x['menh_de']
    if mode=='oracle':
        arts=sorted({'BLLD_45-2019.'+u.split('.')[1] for u in d['can_cu_BLLD2019_tuong_ung'] if u.startswith('BLLD')})
        if not arts: return {'mid':d['mid'],'skip':True}
    else: arts=sD(Q)[:3]
    txt,idx=render_norms(arts)
    t,sr=call(SYS,INS+txt+f"\n\nTÌNH HUỐNG: {x['tinh_huong']}\nMỆNH ĐỀ: {x['menh_de']}",max_tokens=3000)
    j=pj(t); out={'mid':d['mid'],'gold':d['nhan_neu_ap_BLLD2019'],'arts':arts,'j':j,'raw':'' if j else t[:200]}
    if j and j.get('quy_pham') in idx:
        n=idx[j['quy_pham']]; out['v_strict']=verdict(n,j,False); out['v_perm']=verdict(n,j,True)
    else: out['v_strict']=out['v_perm']=None
    return out
dev=[G[m] for m in G]
with cf.ThreadPoolExecutor(5) as ex_:
    res=list(ex_.map(work,dev))
open(f'qa2_{mode}_{run}.jsonl','w').write('\n'.join(json.dumps(r,ensure_ascii=False) for r in res))
