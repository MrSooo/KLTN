"""Mệnh đề quyền/nghĩa vụ KHÔNG có điều kiện dương trong chương trình 1.9, đối chiếu với chữ luật gốc. CHỈ ĐỌC, chỉ in, không gọi LLM, không ghi file.

Dùng (từ gốc repo): python -X utf8 -I utils/scasp_compile_unconditional.py [doc]
Cần data/processed/scasp_compile/ (clauses) và data/processed/parse/parse_triples_<doc>.jsonl (chữ luật gốc; đều dựng bằng `run_all.py --llm off` và 1.6-1.9).

Vì sao có script này (chẩn đoán 02/12, A95): một mệnh đề `duoc(S,A,X)` hay `phai(S,A,X)` mà thân chỉ có `tinh_huong(S)` (và phần cấm thắng được/ngoại lệ phủ định) chứng minh được với 0 dữ kiện:
nếu chữ luật gốc thật ra có điều kiện (khi, nếu, trong trường hợp, theo quy định tại...), thì điều kiện đã mất ở một bước nào đó trước 1.9.
Nhóm theo từ khoá do agent chọn tay `[THÊM]`, chỉ để đếm: chữ của CHÍNH LUẬT 1.8 (ô A, X, Y) chứa dấu hiệu điều kiện hay không (so theo luật, không theo đơn vị: một đơn vị có thể có nhiều luật).
Đây là chỉ báo để đọc tiếp, không phải phán "sai"."""
import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DOC = "BLLD_45-2019"
DAU_HIEU = {
    "khi_neu": re.compile(r"\b(khi|nếu|trường hợp|trong thời gian|sau khi|trước khi|mà)\b", re.I),
    "theo_quy_dinh": re.compile(r"theo quy định|quy định tại|theo thỏa thuận|do .* thỏa thuận", re.I),
    "tru": re.compile(r"\b(trừ|ngoại trừ|không áp dụng)\b", re.I),
}


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    doc = a[0] if a else DEFAULT_DOC
    sys.path.insert(0, str(ROOT / "src"))
    import question_answering as qa  # noqa: E402  (parse_lit)

    text = {}
    for l in open(ROOT / f"data/processed/parse/parse_triples_{doc}.jsonl", encoding="utf-8"):
        r = json.loads(l)
        if r["p"] == "text":
            text[r["s"]] = r["o"]
    par = {}
    for l in open(ROOT / f"data/processed/parse/parse_triples_{doc}.jsonl", encoding="utf-8"):
        r = json.loads(l)
        if r["p"] == "parent":
            par[r["s"]] = r["o"]

    rules = {}
    for l in open(ROOT / f"data/processed/rule_assembly/rule_assembly_rules_{doc}.jsonl", encoding="utf-8"):
        r = json.loads(l)
        rules[r["ma_luat"]] = r
    rows = []
    for l in open(ROOT / f"data/processed/scasp_compile/scasp_clauses_{doc}.jsonl", encoding="utf-8"):
        c = json.loads(l)
        neg, pred, args = qa.parse_lit(c["dau"])
        if pred not in ("duoc", "phai"):
            continue
        pos = [x for x in c["than"] if not x.startswith("tinh_huong") and not x.startswith("not ")]
        if pos:
            continue
        u = c["don_vi"]
        # Chữ CỦA CHÍNH LUẬT (các ô A, X, Y của luật 1.8), không phải chữ cả đơn vị: một đơn vị có thể có nhiều luật, chỉ một luật có điều kiện.
        ma = c["ma_luat"][0]
        o = (rules.get(ma) or {}).get("o", {})
        own = " ".join(" ".join(o.get(s, [])) for s in ("A", "X", "Y"))
        flags = sorted(k for k, rx in DAU_HIEU.items() if rx.search(own))
        rows.append((pred, ma, flags, own))
    tot = collections.Counter(r[0] for r in rows)
    print(f"{doc}: mệnh đề duoc/phai không có điều kiện dương: {len(rows)} (theo vị từ: {dict(tot)})")
    n_flag = sum(1 for r in rows if r[2])
    print(f"  chữ của chính luật (ô A, X, Y) có dấu hiệu điều kiện/tham chiếu: {n_flag}; không dấu hiệu: {len(rows) - n_flag}")
    print("  theo dấu hiệu:", dict(collections.Counter(f for r in rows for f in r[2])))
    for pred, u, flags, own in sorted(rows, key=lambda r: (not r[2], r[1]))[:40]:
        print(f"  {pred} | {u} | {','.join(flags) or '-'} | {own[:150]}")


if __name__ == "__main__":
    main()
