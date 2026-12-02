"""Phân loại các cạnh ngoại lệ 1.5 mà bước 1.9 không nối được (SO_LOI L-028 (4)). CHỈ ĐỌC, chỉ in, không gọi LLM, không ghi file.

Dùng (từ gốc repo): python -X utf8 -I utils/scasp_compile_exceptions.py [doc]
Cần data/processed/exceptions_general/ và data/processed/graph/graph_edges.jsonl (dựng bằng `run_all.py --llm off`).

Cách tìm cạnh không nối: sao đúng luật của `scasp_compile.load_exception_pairs` (cạnh `*_ref` nối thẳng; cạnh nút điều kiện nối khi chữ dẫn chiếu
của đơn vị đích nằm trong chữ điều kiện); cạnh còn lại là "không nối". Nhóm theo hình chữ bằng từ khoá do agent chọn tay `[THÊM]`, chỉ để
đếm, không phải phán nghĩa:
  thoa_thuan_hoac_luat_khac   chữ điều kiện có "thỏa thuận", "quy định khác" hay "điều ước quốc tế"
  danh_tu                     cạnh `general_except_noun` (ngoại lệ là một danh từ/cụm danh từ)
  tham_chieu_chuong_muc       chữ điều kiện dẫn tới "chương" hay "mục" (1.2 chưa nhận dẫn chiếu Chương, Mục; status.md mục 2, dòng 1.2)
  nghi_loi_ranh_gioi          chữ điều kiện mở đầu bằng "sau đây" (nghi 1.5 cắt sai ranh giới: ngoại lệ nằm ở các điểm con đứng sau)
  dieu_kien_thuc_chat         còn lại
Nhóm "dieu_kien_thuc_chat" là các điều kiện thật nằm trong cùng đơn vị (ví dụ sự đồng ý của người lao động); nếu câu hỏi nêu đúng dữ kiện đó,
luật chung vẫn áp phẳng vì không có cạnh chặn."""
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DOC = "BLLD_45-2019"
TU_KHOA_THOA_THUAN = ("thỏa thuận", "quy định khác", "điều ước quốc tế")


def nhom(rule, text):
    if rule.endswith("_noun"):
        return "danh_tu"
    if any(k in text for k in TU_KHOA_THOA_THUAN):
        return "thoa_thuan_hoac_luat_khac"
    if "chương" in text or " mục " in f" {text} ":
        return "tham_chieu_chuong_muc"
    if text.startswith("sau đây"):
        return "nghi_loi_ranh_gioi"
    return "dieu_kien_thuc_chat"


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    doc = a[0] if a else DEFAULT_DOC
    base = ROOT / "data" / "processed"
    edges = [json.loads(l) for l in open(base / f"exceptions_general/exceptions_general_edges_{doc}.jsonl", encoding="utf-8")]
    cond = {}
    for l in open(base / f"exceptions_general/exceptions_general_conditions_{doc}.jsonl", encoding="utf-8"):
        c = json.loads(l)
        cond[c["id"]] = c
    refs = collections.defaultdict(list)
    for l in open(base / "graph/graph_edges.jsonl", encoding="utf-8"):
        e = json.loads(l)
        if e["p"] == "refers_to" and e["s"].startswith(doc + "."):
            refs[e["s"]].append(e)
    rows = []
    for e in edges:
        if e["rule"].endswith("_ref"):
            continue
        o = e["o"]
        c = cond.get(e["s"])
        text = c["text"].lower() if c else ""
        if any(h["evidence"] and (h["evidence"].lower() in text or text in h["evidence"].lower()) for h in refs.get(o, [])):
            continue
        rows.append((nhom(e["rule"], text), "co_refers_to_khac_chu" if refs.get(o) else "dich_khong_co_refers_to", o, text))
    print(f"{doc}: cạnh ngoại lệ không nối: {len(rows)}")
    print("theo nhóm hình chữ:", dict(collections.Counter(r[0] for r in rows)))
    print("theo lý do không nối:", dict(collections.Counter(r[1] for r in rows)))
    for r in sorted(rows):
        print(f"  {r[0]} | {r[1]} | {r[2]} | {r[3][:90]}")


if __name__ == "__main__":
    main()
