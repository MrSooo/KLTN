"""Kiểm kê độ phủ bảng mẫu câu (A67). Dùng: python -X utf8 -I utils/pattern_coverage.py data/processed [rong] [file_xuat.tsv]; KLTN_DOC=<doc_id> để đổi văn bản.
Kiểm kê độ phủ của bảng mẫu câu Q1-Q9 trên BLLĐ, CÓ tính câu dẫn của từng đơn vị. Chỉ đọc data/processed, in ra terminal.
Đây là regex do agent viết, KHÔNG phải mã hoá đúng: nó cho biết HÌNH DẠNG của phần chưa phủ, không cho biết độ chính xác."""
import collections
import json
import random
import re
import sys
from pathlib import Path

root = Path(sys.argv[1])
import os
doc = os.environ.get("KLTN_DOC", "BLLD_45-2019")
props = collections.defaultdict(dict)
for l in (root / "parse" / f"parse_triples_{doc}.jsonl").read_text(encoding="utf-8").splitlines():
    r = json.loads(l)
    props[r["s"]][r["p"]] = r["o"]
label = {}
for l in (root / "article_type" / "article_type_labels.jsonl").read_text(encoding="utf-8").splitlines():
    r = json.loads(l)
    if r["id"].startswith(doc + "."):
        label[r["id"]] = r["label"]


def dieu_of(uid):
    return doc + "." + uid.split(".")[1]


units = [u for u, p in props.items() if "text" in p and re.search(r"\.D\d+", u)]
T = {  # cụm của các mẫu trong bảng v0 (Q8 tính theo nhãn Điều, không theo chữ "là"; Q3 chỉ "ít nhất/tối thiểu")
    "Q1 có quyền": r"có quyền",
    "Q2 phải": r"\bphải\b",
    "Q3 ít nhất/tối thiểu": r"ít nhất|tối thiểu",
    "Q4 không cần": r"không cần",
    "Q5 không được/cấm": r"không được|\bcấm\b",
    "Q6 trừ trường hợp": r"trừ (các )?trường hợp",
    "Q7 theo QĐ Chính phủ": r"quy định của Chính phủ",
}
if len(sys.argv) > 2 and sys.argv[2] == "rong":  # thêm biến thể hiển nhiên của CÙNG ý mẫu: "có các quyền", "có các nghĩa vụ", "nghiêm cấm"
    T["Q1 có quyền"] = r"có (các )?quyền"
    T["Q2 phải"] = r"\bphải\b|có (các )?(nghĩa vụ|trách nhiệm)"
    T["Q5 không được/cấm"] = r"không được|\bcấm\b|nghiêm cấm|bị cấm"
print("CHẾ ĐỘ:", "RỘNG (thêm biến thể)" if len(sys.argv) > 2 and sys.argv[2] == "rong" else "CHẶT (đúng chữ bảng, không phân biệt hoa thường)")
T = {k: re.compile(v, re.I) for k, v in T.items()}
GAP = [  # nhãn cho phần KHÔNG khớp bảng, theo thứ tự ưu tiên
    ("nghĩa vụ/trách nhiệm không dùng 'phải'", r"có trách nhiệm|có nghĩa vụ|trách nhiệm|nghĩa vụ"),
    ("giới hạn số (tối đa, không quá, N ngày/tháng...)", r"không quá|tối đa|\d+\s*(ngày|tháng|năm|giờ|%|lần)|không (thấp|ít) hơn|dưới \d|trên \d"),
    ("quyền/được không dùng 'có quyền'", r"\bđược\b|quyền"),
    ("điều kiện/trường hợp (Khi, Nếu, Trường hợp, thì)", r"^(\d+\.|[a-zđ]\))\s*(Khi|Nếu|Trường hợp)|\bthì\b"),
    ("thẩm quyền/trách nhiệm của cơ quan", r"Chính phủ|Bộ Lao động|Ủy ban nhân dân|Nhà nước|Bộ trưởng|cơ quan"),
    ("chỉ dẫn chiếu/áp dụng", r"quy định tại|theo quy định|áp dụng"),
]
GAP = [(k, re.compile(v)) for k, v in GAP]

rows = []
for u in units:
    d = dieu_of(u)
    if label.get(d) != "substantive":
        continue
    own = props[u]["text"].strip()
    parent = props[u].get("parent")
    lead = (props.get(parent, {}).get("text") or "").strip() if parent else ""
    is_item = bool(lead) and lead.endswith(":")
    rows.append((u, own, lead if is_item else "", is_item))

stat = collections.Counter()
gap_ct = collections.Counter()
residual = []
by_gap = collections.defaultdict(list)
for u, own, lead, is_item in rows:
    if own.endswith(":"):
        stat["câu dẫn thuần (Q9)"] += 1
        continue
    if any(r.search(own) for r in T.values()):
        stat["khớp bảng bằng chữ của chính nó"] += 1
        continue
    if is_item and any(r.search(lead) for r in T.values()):
        stat["mục con: nghĩa nằm ở câu dẫn (khớp bảng qua câu dẫn)"] += 1
        continue
    tag = next((k for k, r in GAP if r.search(own)), None)
    if is_item and tag is None:
        tag = "mục con của câu dẫn KHÔNG có cụm nào của bảng"
    tag = tag or "không rõ (không cụm nào)"
    stat["CHƯA PHỦ"] += 1
    gap_ct[tag] += 1
    by_gap[tag].append((u, own, lead))

n = len(rows)
print(f"Điều substantive: {sum(1 for v in label.values() if v == 'substantive')}/{len(label)}; đơn vị có chữ thuộc Điều substantive: {n}")
for k, v in stat.most_common():
    print(f"  {v:4d} ({100 * v / n:4.0f}%)  {k}")
print("\nPhần CHƯA PHỦ, chia theo hình dạng (do regex của agent, một dòng một nhãn):")
for k, v in gap_ct.most_common():
    print(f"  {v:4d}  {k}")
random.seed(11)
for k in ("không rõ (không cụm nào)", "mục con của câu dẫn KHÔNG có cụm nào của bảng"):
    rs = by_gap.get(k, [])
    print(f"\n--- mẫu ngẫu nhiên (seed 11) của nhãn '{k}' ({len(rs)} dòng); câu dẫn kèm theo nếu có:")
    for u, own, lead in random.sample(rs, min(14, len(rs))):
        print(f"  [{u.split('.', 1)[1]}] {own[:150]}" + (f"\n        câu dẫn: {lead[:110]}" if lead else ""))


# ---- xuất file cho người đọc độc lập (tham số thứ 3 = đường dẫn đầu ra) ----
if len(sys.argv) > 3:
    heading = lambda uid: props.get(dieu_of(uid), {}).get("heading", "")
    covered_rows = []
    for u, own, lead, is_item in rows:
        if own.endswith(":"):
            continue
        if any(r.search(own) for r in T.values()) or (is_item and any(r.search(lead) for r in T.values())):
            covered_rows.append((u, own, lead))
    random.seed(23)
    out = ["# PHẦN A: đơn vị CHƯA khớp cụm nào của bảng Q1-Q9 (chế độ rộng). Cột: mã đơn vị | tiêu đề Điều | câu dẫn | chữ của đơn vị"]
    for tag, items in by_gap.items():
        for u, own, lead in items:
            out.append(f"A\t{u.split('.', 1)[1]}\t{heading(u)}\t{lead[:200]}\t{own[:380]}")
    out.append("# PHẦN B: 60 đơn vị ĐÃ khớp cụm (mẫu ngẫu nhiên, seed 23) để dò khớp nhầm")
    for u, own, lead in random.sample(covered_rows, min(60, len(covered_rows))):
        out.append(f"B\t{u.split('.', 1)[1]}\t{heading(u)}\t{lead[:200]}\t{own[:380]}")
    Path(sys.argv[3]).write_text("\n".join(out) + "\n", encoding="utf-8")
    print("đã ghi", sys.argv[3], len(out), "dòng")
