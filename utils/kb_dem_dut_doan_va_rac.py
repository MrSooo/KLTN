# Đếm quy tắc đứt đoạn và khái niệm rác trên một KB đã dựng (chỉ đọc KB, không đọc gold). Dùng: python -X utf8 -I utils/kb_dem_dut_doan_va_rac.py <thư_mục_data_processed> . Dấu hiệu là cơ giới, tự đặt (06/12), chưa người duyệt.
import json, re, collections, sys
sys.path.insert(0,str(__import__("pathlib").Path(__file__).resolve().parent.parent/"src"))
import parse
D=sys.argv[1].rstrip("/")+"/"
rj=lambda p:[json.loads(l) for l in open(D+p,encoding="utf-8")]
R=rj("rule_assembly/rule_assembly_rules_BLLD_45-2019.jsonl"); CL=rj("scasp_compile/scasp_clauses_BLLD_45-2019.jsonl")
atoms={d["atom"]:d["khai_niem"] for d in rj("scasp_compile/scasp_atoms_BLLD_45-2019.jsonl")}
U=parse.load_units("BLLD_45-2019")
syl=lambda t:re.findall(r"\w+",t.lower())
S_BAD={"và","hoặc","của","thì","là","mà","nhưng","cũng"}
E_BAD={"cho","của","và","hoặc","với","để","theo","về","trong","tại","bởi","do","như","là","thì","mà","các","những","một","mỗi","nếu","khi","đã","sẽ","đang"}
PTR=re.compile(r"sau đây|như sau|các trường hợp sau|dưới đây")
COND=re.compile(r"\b(nếu|khi|trong trường hợp|trừ|đối với|trường hợp)\b",re.I)
print(f"=== A. QUY TẮC ĐỨT ĐOẠN (trên {len(R)} quy tắc, KB vòng 2) ===")
crit=collections.defaultdict(set); ex=collections.defaultdict(list)
body={}
for c in CL:
    for m in (c["ma_luat"] if isinstance(c["ma_luat"],list) else [c["ma_luat"]]):
        body.setdefault(m,[]).extend(c["than"])
for r in R:
    m=r["ma_luat"]; cells=[(k,t) for k,v in r["o"].items() for t in v]
    for k,t in cells:
        w=syl(t)
        if not w: crit["ô rỗng"].add(m); continue
        if len(w)<=1: crit["ô chỉ 1 âm tiết"].add(m); ex["ô chỉ 1 âm tiết"].append(t)
        if w[0] in S_BAD: crit["ô mở đầu bằng chữ nối (và, của, là, thì...)"].add(m); ex["ô mở đầu bằng chữ nối (và, của, là, thì...)"].append(t)
        if w[-1] in E_BAD: crit["ô kết thúc bằng giới từ/chữ nối (cho, của, để, các...)"].add(m); ex["ô kết thúc bằng giới từ/chữ nối (cho, của, để, các...)"].append(t)
        if PTR.search(t.lower()) or t.rstrip().endswith(":"): crit["ô là chữ trỏ ('sau đây', 'như sau')"].add(m); ex["ô là chữ trỏ ('sau đây', 'như sau')"].append(t)
    src=" ".join(str(U.get(r["don_vi"],{}).get("text","")).split())
    has_cond=any(k in ("Z","chi_khi","E") for k in r["o"]) or any(b.startswith(("dk(","thuc_hien(")) for b in body.get(m,[]))
    if COND.search(src) and not has_cond and r["mau"] in ("Q1","Q2","Q4","Q5"): crit["chữ nguồn có điều kiện (nếu/khi/trừ...) nhưng quy tắc không có điều kiện"].add(m); ex["chữ nguồn có điều kiện (nếu/khi/trừ...) nhưng quy tắc không có điều kiện"].append(r["don_vi"]+" "+r["mau"])
for k,v in crit.items(): print(f"  {len(v):4d}  {k}")
allr=set().union(*crit.values()) if crit else set()
print(f"  ---- hợp (ít nhất một dấu hiệu): {len(allr)}/{len(R)} = {100*len(allr)/len(R):.0f}%")
strict=set()
for k in ("ô chỉ 1 âm tiết","ô mở đầu bằng chữ nối (và, của, là, thì...)","ô kết thúc bằng giới từ/chữ nối (cho, của, để, các...)","ô là chữ trỏ ('sau đây', 'như sau')"): strict|=crit.get(k,set())
print(f"  ---- chỉ tính ô bị cắt cụt (4 dấu hiệu đầu, không tính 'mất điều kiện'): {len(strict)}/{len(R)} = {100*len(strict)/len(R):.0f}%")
for k,v in ex.items():
    if not k.startswith("chữ nguồn"): print(f"    ví dụ [{k[:34]}]:", [x[:60] for x in v[:4]])
# đơn vị rơi
ps=rj("pattern_selection/pattern_selection_BLLD_45-2019.jsonl"); iso=rj("rule_assembly/rule_assembly_isolated_BLLD_45-2019.jsonl")
print(f"=== A'. ĐƠN VỊ BỊ RƠI (không thành quy tắc nào) trên {len(ps)} đơn vị ===")
st=collections.Counter(r["trang_thai"] for r in ps); print("  1.6:",dict(st),"| cô lập ở 1.8:",len(iso))
# ---------- khái niệm rác ----------
print("=== B. KHÁI NIỆM RÁC (atom đang dùng) ===")
def parse_lit(s):
    m=re.match(r"(not )?(-?\w+)\((.*)\)$",s.strip())
    if not m: return None
    a=[x.strip() for x in re.split(r",(?![^()]*\))",m.group(3))]; return bool(m.group(1)),m.group(2),a[1:]
role=collections.defaultdict(set)
for c in CL:
    n,p,a=parse_lit(c["dau"])
    for i,x in enumerate(a):
        if p=="muc" and i in (1,2): continue
        role[x].add("đầu:"+p+("#unit" if p=="muc" and i==3 else ""))
    for b in c["than"]:
        r=parse_lit(b)
        if r and r[1]!="tinh_huong":
            for x in r[2]: role[x].add("thân:"+r[1])
A=[a for a in role if a in atoms]
MOD=re.compile(r"^(có trách nhiệm|có nghĩa vụ|có quyền|phải|được|không được|ít|nhiều|tối đa|tối thiểu|trả thêm)\b")
CMP=re.compile(r"\b(ít|nhất|tối|đa|thiểu|quá|trở lên|trở xuống|nhiều|dưới|trên)\s*$")
cat=collections.defaultdict(set)
for a in A:
    t=atoms[a].strip(); w=syl(t); low=t.lower()
    unit_only=role[a]<= {"đầu:muc#unit"}
    if MOD.search(low): cat["mở đầu bằng chữ phương thức (có quyền, có trách nhiệm, phải, ít...)"].add(a)
    if CMP.search(low): cat["kết thúc bằng chữ so sánh (ít nhất, quá, trở lên...)"].add(a)
    if w and (w[0] in S_BAD or w[-1] in E_BAD): cat["đầu/cuối là chữ nối hoặc giới từ"].add(a)
    if len(w)<=1 and not unit_only: cat["chỉ 1 âm tiết (không phải đơn vị đo)"].add(a)
    if re.search(r"\d",t) and not unit_only: cat["chứa con số trong tên khái niệm"].add(a)
    if len(w)>15: cat["quá dài (>15 âm tiết, cả mệnh đề chứ không phải khái niệm)"].add(a)
for k,v in cat.items(): print(f"  {len(v):4d}  {k}")
junk=set().union(*cat.values()); print(f"  ---- hợp: {len(junk)}/{len(A)} = {100*len(junk)/len(A):.0f}% khái niệm có ít nhất một dấu hiệu rác")
core=set(cat.get("mở đầu bằng chữ phương thức (có quyền, có trách nhiệm, phải, ít...)",set()))|cat.get("kết thúc bằng chữ so sánh (ít nhất, quá, trở lên...)",set())|cat.get("đầu/cuối là chữ nối hoặc giới từ",set())|cat.get("chỉ 1 âm tiết (không phải đơn vị đo)",set())
print(f"  ---- rác 'nặng' (không tính 'chứa số' và 'quá dài'): {len(core)}/{len(A)} = {100*len(core)/len(A):.0f}%")
inhead=sum(1 for a in junk if any(r.startswith("đầu:") for r in role[a])); print(f"  trong {len(junk)} khái niệm rác: nằm ở ĐẦU quy tắc {inhead}; chỉ ở thân (điều kiện) {len(junk)-inhead}")
for k,v in cat.items(): print(f"    ví dụ [{k[:30]}]:",[atoms[a][:55] for a in sorted(v)[:4]])
