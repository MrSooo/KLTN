# Đo liên kết giữa các quy tắc, từ vựng chủ thể, nguồn atom rác trên một KB đã dựng (chỉ đọc KB). Dùng: python -X utf8 -I utils/kb_do_lien_ket.py <thư_mục_data_processed>
import json, re, collections, sys
D=sys.argv[1].rstrip("/")+"/"
atoms={json.loads(l)["atom"]:json.loads(l)["khai_niem"] for l in open(D+"scasp_compile/scasp_atoms_BLLD_45-2019.jsonl",encoding="utf-8")}
cl=[json.loads(l) for l in open(D+"scasp_compile/scasp_clauses_BLLD_45-2019.jsonl",encoding="utf-8")]
lit=lambda s: re.match(r"(not )?(-?\w+)\((.*)\)$",s.strip())
def parse(s):
    m=lit(s); 
    if not m: return None
    a=[x.strip() for x in re.split(r",(?![^()]*\))",m.group(3))]
    return bool(m.group(1)),m.group(2),a[1:]
heads=collections.defaultdict(set)   # (pred,args) -> don_vi
head_by_x=collections.defaultdict(set)
for c in cl:
    n,p,a=parse(c["dau"]); heads[(p,tuple(a))].add(c["don_vi"])
    if len(a)>=2: head_by_x[(p,a[1])].add(c["don_vi"])
print("1. LIÊN KẾT GIỮA CÁC QUY TẮC (literal trong thân mệnh đề)")
cnt=collections.Counter(); share=collections.Counter()
for c in cl:
    for b in c["than"]:
        r=parse(b)
        if not r: cnt["khác"]+=1; continue
        neg,p,a=r
        if p=="tinh_huong": continue
        if p=="ap_dung": cnt[("not " if neg else "")+"ap_dung (tham chiếu đơn vị, từ 1.5/1.3)"]+=1; continue
        if p in ("dk","thuc_hien"): cnt[p+" (điều kiện/việc đã làm, nguyên đoạn chữ)"]+=1; continue
        if p in ("cam","duoc","phai","-phai","trang_thai"):
            key="not "+p if neg else p
            cnt[key+" (dùng lại atom của luật khác)"]+=1
            same=(p,tuple(a)) in heads and any(u!=c["don_vi"] for u in heads[(p,tuple(a))])
            gen=("cam",("moi_chu_the",a[1])) in heads if len(a)>1 else False
            if same: share["đúng đầu của một luật ở đơn vị khác"]+=1
            elif gen: share["khớp đầu 'moi_chu_the' (cấm chung) ở luật khác"]+=1
            elif len(a)>1 and (p,a[1]) in head_by_x: share["không khớp A nhưng cùng X với luật khác"]+=1
            else: share["không có luật nào ở đầu (treo)"]+=1
        else: cnt["loại khác: "+p]+=1
for k,v in cnt.most_common(): print(f"   {v:5d}  {k}")
print("   -- literal dùng lại atom của luật khác, chúng trỏ tới:", dict(share))
print("2. TỪ VỰNG CHỦ THỂ (A) ở đầu mệnh đề")
A=collections.Counter()
for c in cl:
    n,p,a=parse(c["dau"])
    if p in ("duoc","phai","-phai","cam","trang_thai","khoang") and a: A[a[0]]+=1
tot=sum(A.values()); cum=0; k=0
for a,v in A.most_common():
    cum+=v; k+=1
    if cum>=0.9*tot: break
print(f"   {len(A)} atom A khác nhau trên {tot} mệnh đề; {k} atom đầu phủ 90%")
print("   top:",[(atoms.get(a,a)[:28],v) for a,v in A.most_common(8)])
print("3. NGUỒN ATOM RÁC (ngắn <=2 âm tiết hoặc kết thúc chữ so sánh): vai trò trong mệnh đề")
syl=lambda t: re.findall(r"\w+",t.lower())
CMP=re.compile(r"\b(ít|nhất|tối|đa|thiểu|quá|trở lên|trở xuống|nhiều|dưới|trên)\s*$")
junk={a for a,t in atoms.items() if len(syl(t))<=2 or CMP.search(t.lower().strip())}
role=collections.Counter(); used=set()
for c in cl:
    n,p,a=parse(c["dau"])
    for i,x in enumerate(a):
        if x in junk: role[f"đầu {p} vị trí {i}"]+=1; used.add(x)
    for b in c["than"]:
        r=parse(b)
        if r:
            for x in r[2]:
                if x in junk: role[f"thân {r[1]}"]+=1; used.add(x)
print(f"   {len(used)} atom rác đang dùng; vai trò:",dict(role.most_common(8)))
print("---- KIỂM LẠI ----")
# 3'. atom rác thật: kết thúc chữ so sánh hoặc mở đầu bằng chữ phương thức; vai trò
MOD=re.compile(r"^(có trách nhiệm|có nghĩa vụ|có quyền|phải|được|không được|ít|nhiều|tối đa|tối thiểu|trả thêm)\b")
junk2={a for a,t in atoms.items() if CMP.search(t.lower().strip()) or MOD.search(t.lower())}
role2=collections.Counter(); used2=set()
for c in cl:
    n,p,a=parse(c["dau"])
    for i,x in enumerate(a):
        if x in junk2: role2[f"đầu {p} vị trí {i}"]+=1; used2.add(x)
    for b in c["than"]:
        r=parse(b)
        if r:
            for x in r[2]:
                if x in junk2: role2[f"thân {r[1]}"]+=1; used2.add(x)
print(f"3'. atom có chữ phương thức/so sánh dính vào (ví dụ 'có quyền...', 'nghỉ ít'): {len(used2)} đang dùng; vai trò:",dict(role2.most_common(8)))
# 1'. luật cấm treo có thật sự có luật cấm cùng ý nhưng khác atom? so âm tiết X
camx=[(set(syl(atoms.get(a[1],a[1]))),c["don_vi"]) for c in cl for (n,p,a) in [parse(c["dau"])] if p=="cam" and len(a)>1]
dang=0; maybe=0
for c in cl:
    for b in c["than"]:
        r=parse(b)
        if r and r[0] and r[1]=="cam" and len(r[2])>1 and ("cam",tuple(r[2])) not in heads and ("cam",("moi_chu_the",r[2][1])) not in heads:
            dang+=1; sx=set(syl(atoms.get(r[2][1],r[2][1])))
            if any(len(sx&t)/max(1,len(sx|t))>=0.5 for t,u in camx if u!=c["don_vi"]): maybe+=1
print(f"1'. guard 'not cam' treo: {dang}; trong đó có luật cấm khác có X giống >=50% âm tiết (có thể là cùng ý khác cách ghi): {maybe}")
# 2'. phủ theo top-k chủ thể
tot=sum(A.values()); cum=0
for k,(a,v) in enumerate(A.most_common(),1):
    cum+=v
    if k in (5,10,20,30,50): print(f"2'. top {k} chủ thể phủ {100*cum/tot:.0f}% mệnh đề")
