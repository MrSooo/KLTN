"""Rút danh sách xáo các đơn vị luật Chương III để người đọc tay (A70, docs/decisions.md).

Không lọc, không gợi ý, không điền sẵn: mẫu số và phép đo là của người đọc. Seed ghi cố định
trước khi rút để không chỉnh theo kết quả. Tất định: chạy lại ra file giống hệt.
Chạy: python -I utils/sample_units.py
"""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRIPLES = ROOT / "data/processed/parse/parse_triples_BLLD_45-2019.jsonl"
OUT_DIR = ROOT / "data/processed/sample_units"
OUT = OUT_DIR / "sample_units_BLLD_45-2019_CIII.tsv"
DOC = "BLLD_45-2019"
CHAPTER = f"{DOC}.CIII"
SEED = 20261130
EXPECTED = {"dieu": 10, "khoan": 132, "diem": 85}
LEAD_MAX = 300
HEADER = ["stt", "ma_don_vi", "tieu_de_dieu", "cau_dan", "chu", "co_quy_tac", "mau", "ghi_chu"]


def flat(s):
    """Thay tab, xuống dòng bằng một dấu cách để mỗi đơn vị nằm trên một dòng TSV."""
    return " ".join(str(s).split()) if s is not None else ""


def load_nodes():
    nodes = {}
    with open(TRIPLES, encoding="utf-8") as f:
        for line in f:
            t = json.loads(line)
            nodes.setdefault(t["s"], {})[t["p"]] = t["o"]
    return nodes


def under_chapter(nodes, s):
    seen = set()
    while s in nodes and s not in seen:
        seen.add(s)
        s = nodes[s].get("parent")
        if s == CHAPTER:
            return True
    return False


def enclosing_dieu(nodes, s):
    while s in nodes:
        if nodes[s].get("type") == "dieu":
            return s
        s = nodes[s].get("parent")
    return None


def build_rows():
    nodes = load_nodes()
    units = sorted(s for s, a in nodes.items() if "text" in a and under_chapter(nodes, s))
    counts = {}
    for s in units:
        t = nodes[s].get("type")
        counts[t] = counts.get(t, 0) + 1
    if len(units) != 227 or counts != EXPECTED:
        sys.exit(f"LỖI: đếm được {len(units)} đơn vị {counts}, đặc tả A70 cần 227 {EXPECTED}; dừng, không đoán")
    random.Random(SEED).shuffle(units)
    rows = []
    for i, s in enumerate(units, 1):
        d = enclosing_dieu(nodes, s)
        parent = nodes[s].get("parent")
        lead = ""
        if parent in nodes and "text" in nodes[parent]:
            lead = flat(nodes[parent]["text"])[:LEAD_MAX]
        rows.append([str(i), s.removeprefix(DOC + "."), flat(nodes[d].get("heading")) if d else "",
                     lead, flat(nodes[s]["text"]), "", "", ""])
    return rows


GUIDE = """# Hướng dẫn đọc mẫu câu v1 (Chương III, 227 đơn vị, thứ tự đã xáo)

Mở `sample_units_BLLD_45-2019_CIII.tsv`. Đi từ dòng `stt` = 1 xuống, đọc `chu` (có `tieu_de_dieu` và `cau_dan` để hiểu ngữ cảnh). Điền ba cột cuối:
- `co_quy_tac`: `c` nếu đơn vị đặt một quy tắc (quyền, nghĩa vụ, cấm, mức số, định nghĩa có kết luận...); `k` nếu không (chính sách, giao Chính phủ quy định, liệt kê nội dung, cơ cấu tổ chức, câu dẫn thuần).
- `mau`: chỉ điền khi `c`; mã mẫu ở bảng dưới. Khớp nhiều mẫu thì nối bằng `+` (ví dụ `Q1+MS`). Có phần không mẫu nào chứa thì ghi `KH` (kèm lý do ở `ghi_chu`).
- `ghi_chu`: tuỳ ý.
Dừng khi đủ 60 đơn vị có quy tắc (`c`); không cần đọc hết 227 dòng. Không bỏ dòng, không đọc nhảy.

| Mã | Mẫu (`.claude/QUY_UOC.md`) |
|---|---|
| Q1 | A có quyền X [khi Z] |
| Q2 | ... nhưng phải Y / A phải Y [khi Z] |
| Q4 | ... không cần Y trong trường hợp Z |
| Q5 | A không được X / cấm X / "chỉ được X khi Y" |
| Q8 | Định nghĩa ("X là ...") |
| Q9 | Câu dẫn thuần, chỉ giới thiệu danh sách |
| TT | Sự kiện dẫn tới trạng thái (mục 4 QUY_UOC) |
| MS | Mức số: không quá / tối đa / ít nhất / đúng N <đơn vị> (mục 4 QUY_UOC) |
| KH | Khác: có quy tắc nhưng không mẫu nào đúng |

Q6 (trừ trường hợp) và Q7 (điều khoản giao) do máy lấy, người đọc không ghi.
Luật tính (`python -I utils/sample_units_score.py <tsv đã điền>`): lấy 60 đơn vị `c` đầu tiên; "khớp" khi `mau` không rỗng, mọi mã thuộc {Q1,Q2,Q4,Q5,Q8,Q9,TT,MS}, không có KH. X = khớp/60. Ngưỡng 80% và việc chọn (a)/(b) là của chủ đề tài (A67, A70).
"""


def main():
    rows = build_rows()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(HEADER) + "\n")
        for r in rows:
            f.write("\t".join(r) + "\n")
    with open(OUT_DIR / "sample_units_huong_dan.md", "w", encoding="utf-8", newline="\n") as f:
        f.write(GUIDE)
    print(f"seed={SEED} số đơn vị={len(rows)}")
    print(OUT)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
