"""Điều tra theo TỪNG văn bản (luật dừng AGENT_RULES 10 tính trên văn bản/lượt chạy, không theo doc_type), không LLM, regex (30/11).
Dùng: python3.12 -I utils/pattern_scan_perdoc.py [thư mục data/processed]
Ra: docs/run_reports/pattern_selection/pattern_scan_perdoc.txt (bảng) và pattern_scan_perdoc_examples.tsv (mẫu có seed).
Mục đích (ghi trước khi chạy): cho một lượt rà quy ước duy nhất trước khi đóng băng prompt chon-mau-3: tách nhóm "từ N đến M" theo loại
(ngày, dẫn chiếu, phạt tiền, tiền, tuổi, thời gian, khác), các dạng khoảng liên quan, câu dẫn "sau đây:/như sau:", đơn vị mở đầu bằng cụm so sánh,
và phần dư (không có từ khoá nào). Nhãn là đoán bằng regex, mọi số là cận trên hay đếm hình dạng chữ, KHÔNG phải tỉ lệ lỗi hay độ chính xác."""
import collections
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "data" / "processed"
OUT = Path(__file__).resolve().parent.parent / "docs" / "run_reports" / "pattern_selection"
SEED = 20261130

LEX = re.compile(r"không quá|không được quá|không vượt quá|tối đa|trở xuống|ít nhất|tối thiểu|không thấp hơn|không ít hơn|trở lên|\bđúng\b", re.I)
RANGE = re.compile(r"\btừ\b[^;.]{0,40}?\bđến\b[^;.]{0,40}", re.I)
DATE = re.compile(r"\b(ngày|tháng|năm)\b[^;.]{0,12}\d|\d{1,2}/\d{1,2}(/\d{4})?|\d{4}", re.I)
REF = re.compile(r"\btừ\s+(Điều|khoản|điểm|mục|chương|Phụ lục)\b", re.I)
RULE = {
    "TRIG": re.compile(r"\bcó (các )?quyền\b|\bđược\b|\bphải\b|\bkhông (được|cần|phải)\b|\b(nghiêm )?cấm\b|\bcó (trách nhiệm|nghĩa vụ)\b|\bchỉ được\b", re.I),
    "Q8": re.compile(r"\b(là|được hiểu là|được gọi là|có nghĩa là)\b", re.I),
    "Q10": re.compile(r"chấm dứt|tạm hoãn|hết hiệu lực|vô hiệu|có hiệu lực|bị hủy|bị huỷ|bị thu hồi", re.I),
    "EXC": re.compile(r"\b(trừ|ngoại trừ)\b|không áp dụng", re.I),
    "DELEG": re.compile(r"quy định|hướng dẫn", re.I),
}
CMP_START = re.compile(r"^\W*(không được quá|không quá|không vượt quá|tối đa|tối thiểu|ít nhất|không thấp hơn|không ít hơn)\b", re.I)
SHAPE = {"đến dưới": r"đến dưới", "từ trên": r"\btừ trên\b", "dưới N": r"\bdưới\s+\d", "trên N": r"\btrên\s+\d", "%": r"%|phần trăm"}
SHAPE = {k: re.compile(v, re.I) for k, v in SHAPE.items()}
UNIT_AFTER = re.compile(r"\d[\d.,]*\s*(ngày|tháng|năm|giờ|phút|tuần)\b", re.I)


def range_kind(text, ctx):
    if REF.search(text):
        return "dẫn chiếu (từ Điều..đến)"
    if re.search(r"\btừ\s+(ngày|tháng|năm)\b|\btừ\s+\d{1,2}/\d{1,2}", text, re.I) and DATE.search(text):
        return "ngày/tháng/năm"
    if re.search(r"phạt tiền|mức phạt", ctx, re.I):
        return "phạt tiền (ngữ cảnh)"
    if re.search(r"đồng|\d\s*triệu|VNĐ", text, re.I):
        return "tiền"
    if re.search(r"\btuổi\b", text, re.I):
        return "tuổi"
    if UNIT_AFTER.search(text):
        return "thời gian"
    return "khác"


docs = [json.loads(l) for l in open(ROOT / "documents.jsonl", encoding="utf-8")]
units = []  # (doc, uid, text, parent_text, grand_text)
for d in docs:
    P = collections.defaultdict(dict)
    for l in open(ROOT / "parse" / f"parse_triples_{d['doc_id']}.jsonl", encoding="utf-8"):
        r = json.loads(l)
        P[r["s"]][r["p"]] = r["o"]
    for u, p in P.items():
        if "text" in p and re.search(r"\.D\d+", u):
            par = P.get(p.get("parent"), {})
            gp = P.get(par.get("parent"), {}) if par else {}
            units.append((d["doc_id"], u, p["text"].strip(), par.get("text", "").strip(), gp.get("text", "").strip()))
        # tiêu đề Điều làm ngữ cảnh: chưa có trường riêng, dùng cha và ông

cnt = collections.defaultdict(collections.Counter)
tot = collections.Counter()
ex = collections.defaultdict(list)


def hit(item, doc, rec):
    cnt[item][doc] += 1
    ex[item].append((doc,) + rec)


for doc, uid, text, par, gp in units:
    tot[doc] += 1
    short = uid.split(".", 1)[1]
    rec = (short, text[:170])
    ctx = text + " " + par + " " + gp
    m = RANGE.search(text)
    if m and not LEX.search(text):
        hit("R0 'từ..đến' ngoài từ điển (tất cả)", doc, rec)
        hit("R1 " + range_kind(text, ctx), doc, rec)
    for k, rx in SHAPE.items():
        if rx.search(text) and not LEX.search(text):
            hit("S " + k + " (không cụm trong từ điển)", doc, rec)
    if text.endswith(":") and re.search(r"(sau đây|như sau):$", text, re.I):
        hit("L1 câu dẫn 'sau đây:/như sau:'" + (" + có từ khoá quyền/nghĩa vụ" if RULE["TRIG"].search(text) else " không từ khoá"), doc, rec)
    if CMP_START.match(text):
        hit("C1 đơn vị MỞ ĐẦU bằng cụm so sánh", doc, rec)
    if re.search(r"phạt tiền", par + " " + gp, re.I) and text.rstrip().endswith((";", ".")) and not RANGE.search(text):
        hit("P1 đơn vị con dưới câu dẫn 'phạt tiền' (hành vi, số nằm ở cha)", doc, rec)
    if not (RULE["TRIG"].search(text) or re.search(r"\d", text) or RULE["Q8"].search(text) or RULE["Q10"].search(text) or RULE["EXC"].search(text)
            or text.endswith(":") or RULE["DELEG"].search(text)):
        hit("X0 dư: không từ khoá, không số, không câu dẫn", doc, rec)

order = sorted(tot)
items = sorted(cnt)
lines = ["Điều tra theo từng văn bản (không LLM, regex, nhãn là đoán, đếm hình dạng chữ, KHÔNG phải tỉ lệ lỗi). Lệnh: python3.12 -I utils/pattern_scan_perdoc.py",
         f"Phạm vi: {len(docs)} văn bản, {len(units)} đơn vị có chữ (mọi nút dưới Điều có chữ). VBHN_125 chồng với văn bản nó hợp nhất. Không có heldout.",
         "Đơn vị mỗi văn bản: " + ", ".join(f"{d} {tot[d]}" for d in order), ""]
for i in items:
    per = ", ".join(f"{d} {cnt[i][d]} ({100 * cnt[i][d] / tot[d]:.1f}%)" for d in order if cnt[i][d])
    lines.append(f"{i}: tổng {sum(cnt[i].values())}")
    lines.append("    " + (per or "(không có)"))
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "pattern_scan_perdoc.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
rng = random.Random(SEED)
rows = ["muc\tdoc\tdon_vi\tchu"]
for i in items:
    recs = ex[i]
    for doc, u, t in rng.sample(recs, min(12, len(recs))):
        rows.append(f"{i}\t{doc}\t{u}\t{t.replace(chr(9), ' ')}")
(OUT / "pattern_scan_perdoc_examples.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8")
print("\n".join(lines))
