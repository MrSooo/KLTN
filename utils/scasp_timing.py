"""Đo thời gian s(CASP) trên chương trình 1.9 đầy đủ (02/12, thêm sau A83; không sửa mã đóng băng). Chạy: python -X utf8 -I utils/scasp_timing.py
(1) một tệp nhiều tình huống (kiểu lần chạy 1 của G5), (2) G5 hiện tại song song 6 luồng, (3) truy vấn hình dạng B2. Cần swipl; 1) có thể chạy tới 10 phút (hạn 150 giây mỗi truy vấn). Chỉ in số, không ghi file."""
import sys, time, re, collections, tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import scasp_compile as sc
doc="BLLD_45-2019"
rules=sc.load_rules(doc); pairs,est,cond_exc=sc.load_exception_pairs(doc); res=sc.compile_all(rules,pairs,sc.load_intervals(doc),cond_exc); clauses=res["clauses"]; program=sc.program_text(clauses)
cases=sc.g5_cases(clauses); w=Path(tempfile.mkdtemp())
def run(name, facts, q, timeout=150):
    f=w/(re.sub(r'\W','_',name)[:60]+".pl")
    g=collections.defaultdict(list)
    for x in facts: g[re.match(r"-?[a-z_]+",x).group(0)].append(x)
    f.write_text(program+"\n"+"".join(f"{x}.\n" for k in sorted(g) for x in sorted(g[k])),encoding="utf-8")
    goal=f"findall(M,scasp(({q}),[model(M)]),Ms), length(Ms,Nn), format('KQ:~w~n',[Nn]), halt"
    t0=time.time()
    try: out,err=sc.swipl_run(f,goal,timeout=timeout)
    except Exception as e: return time.time()-t0,"HET_GIO"
    m=re.search(r"KQ:(\d+)",out)
    return time.time()-t0,(m.group(1) if m else "khong_ra "+err[:60])

print("=== 0. TUAN TU, moi ca mot tep (G5 hien tai) ===")
tot=0
for c in cases:
    t,k=run(c["nhan"],c["facts"],c["truy_van"]); tot+=t; print("%.2fs"%t,c["nhan"],k)
print("tong tuan tu %.1fs"%tot)
print("=== 1. MOT TEP, nhieu tinh huong (kieu lan chay 1) ===")
allf=[]; qs=[]
for i,c in enumerate(cases):
    ren=lambda s,i=i: re.sub(r"\bs(\d)\b",lambda m:f"s{i}x{m.group(1)}",s)
    allf+= [ren(x) for x in c["facts"]]; qs.append((c["nhan"],ren(c["truy_van"])))
allf=sorted(set(allf))
print("so dk:",len(allf))
for nhan,q in [qs[0],qs[2],qs[14],qs[-3],qs[-2],qs[-1]]:
    print("%.2fs"%run("one_"+nhan,allf,q)[0], nhan, run("one2_"+nhan,allf,q)[1])
print("=== 2. SONG SONG 6 luong, moi ca mot tep (G5 hien tai) ===")
t0=time.time()
with ThreadPoolExecutor(6) as ex: r=list(ex.map(lambda c:run(c["nhan"],c["facts"],c["truy_van"]),cases))
print("tong tuong 6 luong: %.1fs, max mot ca %.1fs"%(time.time()-t0,max(x[0] for x in r)))
print("=== 3. Hinh dang B2 that ===")
picks=[c for c in cases if c["nhan"].startswith(("co_duoc","co_phai","co_cam","co_-phai","co_muc"))][:5]
for c in picks:
    q=c["truy_van"]; head=re.match(r"(-?)(\w+)\(",q)
    neg = q[1:] if q.startswith("-") else "-"+q
    th=[x for x in c["facts"] if x.startswith("tinh_huong")]
    a=run("a",c["facts"],q); b=run("b",th,q); d=run("c",c["facts"],neg); e=run("d",th,neg)
    print(f"{c['nhan'][:34]:34} phi+facts {a[0]:.2f}s({a[1]}) | phi khong facts {b[0]:.2f}s({b[1]}) | -phi+facts phi {d[0]:.2f}s({d[1]}) | -phi khong facts {e[0]:.2f}s({e[1]})")
t,k=run("ne",["tinh_huong(s1)"],"duoc(s1,xyz,abc)"); print("atom khong ton tai: %.2fs (%s)"%(t,k))
