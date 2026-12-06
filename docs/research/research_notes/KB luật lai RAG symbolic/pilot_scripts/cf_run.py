from common import *
exec(open('recall.py').read().split("ks=[1,3,5,10,20]")[0])
from cf_items import AMEND,ITEMS
import collections
# phiên bản cũ / mới của văn bản mỗi Điều
def patched(text,d):
    for o,n in AMEND.get(d,[]):
        assert o in text,(d,o)
        text=text.replace(o,n)
    return text
def build(amended):
    docs2=dict(docs)
    for d in AMEND:
        i='BLLD_45-2019.'+d
        docs2[i]=patched(docs[i],d) if amended else docs[i]
    F2={i:collections.Counter(feats(docs2[i])) for i in ids}
    return docs2,F2
M={'dung':'đúng','sai':'sai','khong_du_can_cu':'không đủ căn cứ'}
SYS="Bạn là chuyên gia pháp luật lao động Việt Nam. Trả lời DUY NHẤT một JSON, không giải thích ngoài JSON."
FMT='Trả về JSON: {"nhan":"dung"|"sai"|"khong_du_can_cu","ly_do":"tối đa 2 câu"}. "dung" nếu mệnh đề đúng theo quy định, "sai" nếu sai, "khong_du_can_cu" nếu không đủ dữ kiện.'
def lab(t):
    p=pj(t); return M.get((p or {}).get('nhan')) if p else None
def closedbook(it):
    t,_=call(SYS,f"Tình huống: {it[2]}\nMệnh đề: {it[3]}\n{FMT}",max_tokens=800); return lab(t)
def rag(it,docs2,F2,amended):
    # BM25 trên chỉ mục Điều đã vá
    global F
    Fsave=F; F=F2
    sDx=mk(lambda i:i in dieu); F=Fsave
    top=sDx(it[2]+' '+it[3])[:3]
    ctx='\n\n'.join(f"[{i.split('.')[-1]}] {B[i]['heading']}\n{docs2[i]}" for i in top)
    t,_=call(SYS,f"Căn cứ là các điều của Bộ luật Lao động dưới đây (có thể không đủ):\n{ctx}\n\nTình huống: {it[2]}\nMệnh đề: {it[3]}\nChỉ dựa vào luật cung cấp.\n{FMT}",max_tokens=800)
    return lab(t),top
if __name__=='__main__':
    dN,FN=build(True); dO,FO=build(False)
    out=[]
    def work(it):
        r={'id':it[0],'exp_new':it[4],'exp_old':it[5]}
        r['closed']=closedbook(it)
        r['rag_stale'],r['top_s']=rag(it,dO,FO,False)
        r['rag_new'],r['top_n']=rag(it,dN,FN,True)
        return r
    with cf.ThreadPoolExecutor(4) as ex: out=list(ex.map(work,ITEMS))
    json.dump(out,open('cf_rag.json','w'),ensure_ascii=False)
    for k in ('closed','rag_stale','rag_new'):
        print(k,'đúng theo luật MỚI',sum(r[k]==r['exp_new'] for r in out),'/16 | khớp luật CŨ',sum(r[k]==r['exp_old'] for r in out))
