"""Cỡ danh sách điều kiện của B1b theo từng đầu (toán tử, A, X), tính từ bảng mệnh đề của 1.9 (thẻ question_answering.md).
Chạy: python -X utf8 -I utils/qa_condition_sizes.py. Chỉ in số, không ghi file, không gọi mạng. Cách tính: literal thân dk/thuc_hien của (i) mệnh đề
cùng đầu, (ii) mệnh đề phía bù cùng X (cam cho duoc, -phai cho phai, phai cho -phai), (iii) thân ap_dung(S,w) cho mỗi `not ap_dung(S,w)`."""
import collections, json, re, statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
cl = [json.loads(l) for l in (ROOT / "data/processed/scasp_compile/scasp_clauses_BLLD_45-2019.jsonl").open(encoding="utf-8")]


def parse(lit):
    m = re.match(r"(not )?(-?\w+)\((.*)\)$", lit.strip())
    return (bool(m.group(1)), m.group(2), [a.strip() for a in re.split(r",(?![^()]*\))", m.group(3))]) if m else None


ap, byhead = collections.defaultdict(list), collections.defaultdict(list)
for c in cl:
    _, p, a = parse(c["dau"])
    if p == "ap_dung":
        ap[a[1]].append(c)
    else:
        byhead[(p,) + tuple(a[1:])].append(c)


def conds(c):
    out, ex = set(), []
    for lit in c["than"]:
        n, p, a = parse(lit)
        if p in ("dk", "thuc_hien"):
            out.add((p,) + tuple(a[1:]))
        elif p == "ap_dung" and n:
            ex.append(a[1])
    return out, ex


def size(hd, with_comp):
    S, exs, cs = set(), [], list(byhead[hd])
    comp = {"duoc": "cam", "phai": "-phai", "-phai": "phai"}.get(hd[0])
    if with_comp and comp:
        for k, v in byhead.items():
            if k[0] == comp and k[-1] == hd[-1]:
                cs += v
    for c in cs:
        o, ex = conds(c)
        S |= o
        exs += ex
    if with_comp:
        for w in set(exs):
            for c in ap.get(w, []):
                S |= conds(c)[0]
    return len(S)


heads = [h for h in byhead if h[0] in ("duoc", "phai", "-phai", "cam", "trang_thai", "muc", "khoang")]
print("mệnh đề:", len(cl), dict(collections.Counter(parse(c["dau"])[1] for c in cl)))
for wc in (False, True):
    sz = [size(h, wc) for h in heads]
    print("cấu trúc (cùng đầu + phía bù + ap_dung)" if wc else "chỉ mệnh đề cùng đầu", "| đầu:", len(sz), "tối đa", max(sz), "trung vị", statistics.median(sz),
          "| >10:", sum(x > 10 for x in sz), ">20:", sum(x > 20 for x in sz), "| 0 điều kiện:", sum(x == 0 for x in sz))
print("atom dk khác nhau:", len({parse(l)[2][1] for c in cl for l in c["than"] if parse(l) and parse(l)[1] == "dk"}))


# ---- Bảng nhãn có thể tới theo toán tử (thẻ question_answering.md, "Bảng nhãn có thể tới"): máy tính từ chương trình, chưa gán nhãn gold.
def pairs(pred):
    return {(h[1], h[2]) for h in byhead if h[0] == pred}


duoc_p, cam_p, phai_p, nphai_p = pairs("duoc"), pairs("cam"), pairs("phai"), pairs("-phai")
cam_x = {x for _, x in cam_p}
duoc_x = {x for _, x in duoc_p}
print("\nNhãn có thể tới theo toán tử B1a (đếm đầu (A, X) hay X; ket_luan_duoc luôn tới được khi có mệnh đề cùng đầu):")
print(f"  duoc    : {len(duoc_p)} đầu của duoc; bi_bac tới được khi X có mệnh đề cam (kể cả moi_chu_the): {len(cam_x)} X, trong đó chỉ {len(cam_x & duoc_x)} X cũng có mệnh đề duoc ({sum(x in cam_x for _, x in duoc_p)} đầu duoc); {len(duoc_p & cam_p)} đầu có cam CÙNG A")
print(f"  -duoc   : {len(duoc_x | cam_x)} khái niệm X; ket_luan_duoc tới được ở {len(cam_x)} X (có mệnh đề cam, kể cả moi_chu_the); bi_bac ở {len(duoc_x)} X (có mệnh đề duoc)")
print(f"  phai    : {len(phai_p | nphai_p)} đầu; ket_luan_duoc ở {len(phai_p)}; bi_bac ở {len(nphai_p)} (mệnh đề -phai cùng A, X); cả hai phía cùng có ở {len(phai_p & nphai_p)} đầu")
print(f"  -phai   : {len(phai_p | nphai_p)} đầu; ket_luan_duoc ở {len(nphai_p)}; bi_bac ở {len(phai_p)}")
print(f"  trang_thai: {len(pairs('trang_thai'))} đầu; không có phần bù: chỉ ket_luan_duoc hay chua_du_can_cu")
print(f"  muc, khoang: {len({h[1] for h in byhead if h[0] == 'muc'})} X và {len({h[1] for h in byhead if h[0] == 'khoang'})} chủ thể; bi_bac tới được qua so số trong Python (không qua phần bù s(CASP))")
print("  cam: không còn trong tập op của B1a (không có phần bù nên không bao giờ ra bi_bac)")
