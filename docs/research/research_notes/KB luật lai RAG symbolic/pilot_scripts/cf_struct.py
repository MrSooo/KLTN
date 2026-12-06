import sys
from common import *
from cf_items import AMEND,ITEMS
import collections
exec(open('recall.py').read().split("ks=[1,3,5,10,20]")[0])
sys.argv=['x','oracle','1']
src=open('qa_struct.py').read().split("def work(d)")[0]
exec(src)                       # render_norms, INS, evalnorm, verdict, EX (bản gốc), G
INS_V1=INS
INS_V2=open('qa_struct2.py').read().split("INS='''")[1].split("'''")[0]
# --- trích xuất lại CHỈ các Điều bị sửa, trên văn bản đã sửa ---
exs=open('extract.py').read().split("def work(i)")[0]
exec(exs.split("ids=sorted")[0])   # render, SYS (extract), INS (extract)
EXTRACT_SYS=SYS; EXTRACT_INS=INS
def patched(text,d):
    for o,n in AMEND[d]:
        assert o in text,(d,o); text=text.replace(o,n)
    return text
EXN=dict(EX)
for d in AMEND:
    i='BLLD_45-2019.'+d
    txt=patched(render(i),d)
    t,sr=call(EXTRACT_SYS,EXTRACT_INS+txt,max_tokens=7000)
    EXN[i]={'dieu':i,'text':txt,'p':pj(t),'stop':sr}
    print('trích lại',i,'JSON' if EXN[i]['p'] else 'HỎNG',len((EXN[i]['p'] or {}).get('quy_pham',[])),'quy phạm')
EX.clear(); EX.update(EXN)
# chỉ mục BM25 trên văn bản đã sửa
docsN=dict(docs)
for d in AMEND: docsN['BLLD_45-2019.'+d]=patched(docs['BLLD_45-2019.'+d],d)
F=collections.Counter  # placeholder
FN={i:collections.Counter(feats(docsN[i])) for i in ids}
_F=globals()['F']
globals()['F']=FN
sDN=mk(lambda i:i in dieu)
SYSJ="Bạn là bộ phân tích pháp lý. Chỉ trả về một JSON."
res=[]
def work(it):
    top=sDN(it[2]+' '+it[3])[:3]
    txt,idx=render_norms(top); r={'id':it[0],'exp':it[4],'top':top}
    for tag,ins in (('v1',INS_V1),('v2',INS_V2)):
        t,_=call(SYSJ,ins+txt+f"\n\nTÌNH HUỐNG: {it[2]}\nMỆNH ĐỀ: {it[3]}",max_tokens=3000); j=pj(t)
        if j and j.get('quy_pham') in idx:
            n=idx[j['quy_pham']]; r[tag]=verdict(n,j,False); r[tag+'_norm']=j['quy_pham']
        else: r[tag]=None
    return r
with cf.ThreadPoolExecutor(4) as ex: res=list(ex.map(work,ITEMS))
json.dump(res,open('cf_struct.json','w'),ensure_ascii=False)
for tag in ('v1','v2'):
    cov=[r for r in res if r[tag] is not None]; ok=sum(r[tag]==r['exp'] for r in cov)
    print(tag,'phủ',len(cov),'/16 | đúng theo luật mới',ok,'/',len(cov))
rag=json.load(open('cf_rag.json'))
rm={r['id']:r for r in rag}
for tag in ('v1','v2'):
    cov=[r for r in res if r[tag] is not None]
    print(tag,'RAG-amended trên cùng tập:',sum(rm[r['id']]['rag_new']==r['exp'] for r in cov),'/',len(cov))
