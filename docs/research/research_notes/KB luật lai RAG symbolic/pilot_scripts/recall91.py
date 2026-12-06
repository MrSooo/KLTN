import json,re,math,collections,unicodedata,sys
R='/Users/tu/Documents/KLTN/'
n=[json.loads(l) for l in open(R+'data/processed/graph/graph_nodes.jsonl')]
B={x['id']:x for x in n if x['id'].startswith('BLLD_45-2019')}
kids=collections.defaultdict(list)
for x in B.values():
    if x['parent']: kids[x['parent']].append(x['id'])
def full(i):
    x=B[i]; t=[x['text']]
    for k in kids[i]: t.append(full(k))
    return ' '.join(t)
def art(i): return i.split('.')[1] if '.' in i else i
dieu={i:x for i,x in B.items() if x['type']=='dieu'}
khoan={i:x for i,x in B.items() if x['type']=='khoan'}
def tok(s):
    s=unicodedata.normalize('NFC',s.lower())
    w=re.findall(r'[^\W\d_]+|\d+',s)
    return w
STOP=set('của và các là có được trong cho này đã khi theo về với một những người để không phải bị thì mà tại từ'.split())
def feats(s):
    w=[x for x in tok(s)]
    f=[x for x in w if x not in STOP]
    bi=[w[i]+'_'+w[i+1] for i in range(len(w)-1) if not(w[i] in STOP and w[i+1] in STOP)]
    return f+bi
docs={}
for i,x in dieu.items(): docs[i]=(x['heading']+' ')*2+full(i)
for i,x in khoan.items():
    d=B[x['parent']]
    docs[i]=d['heading']+' '+full(i)
ids=list(docs); F={i:collections.Counter(feats(docs[i])) for i in ids}
def mk(sub):
    S=[i for i in ids if sub(i)]
    N=len(S); df=collections.Counter()
    for i in S:
        for t in F[i]: df[t]+=1
    avg=sum(sum(F[i].values()) for i in S)/N
    def score(q):
        qf=collections.Counter(feats(q)); out=[]
        for i in S:
            L=sum(F[i].values()); s=0
            for t in qf:
                if t in F[i]:
                    idf=math.log(1+(N-df[t]+.5)/(df[t]+.5)); f=F[i][t]
                    s+=idf*f*2.2/(f+1.2*(.25+.75*L/avg))
            out.append((s,i))
        out.sort(reverse=True); return [i for s,i in out]
    return score
sD=mk(lambda i:i in dieu); sK=mk(lambda i:i in khoan)
dev=[json.loads(l) for l in open('<GOLD_DEV_DIR>/dap_an_dev.jsonl')]
q={}
for l in open('<GOLD_DEV_DIR>/chan_doan_dev.jsonl'):
    x=json.loads(l); q[x['mid']]=x
ks=[1,3,5,10,20]
resD=collections.Counter(); resK=collections.Counter(); n_=0; resDany=collections.Counter()
for d in dev:
    g=[u for u in d['can_cu_BLLD2019_tuong_ung'] if u.startswith('BLLD')]
    if not g: continue
    n_+=1; x=q[d['mid']]; Q=x['tinh_huong']+' '+x['menh_de']
    rD=sD(Q); rK=sK(Q)
    gA={art(u) for u in g}
    def hitK(u,gu):  # khoan-level: retrieved khoan overlaps gold unit (ancestor/descendant/equal)
        return u==gu or u.startswith(gu+'.') or gu.startswith(u+'.')
    for k in ks:
        top=rD[:k]; a=[art(u) for u in top]
        if all(x in a for x in gA): resD[k]+=1
        if any(x in a for x in gA): resDany[k]+=1
        topk=rK[:k]
        if all(any(hitK(u,gu) for u in topk) or (gu.count('.')==1 and any(art(u)==art(gu) for u in topk) and False) for gu in g): resK[k]+=1
print('N câu có căn cứ BLLĐ',n_)
for k in ks: print('k',k,'Điều: đủ mọi căn cứ',resD[k],'ít nhất 1',resDany[k],'| Khoản-level đủ mọi căn cứ',resK[k])
