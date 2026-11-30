"""Quét toàn kho (18 văn bản) để kiểm quy ước mẫu câu, KHÔNG dùng LLM, chỉ đọc data/processed (A77).
Dùng: python3.12 -I utils/pattern_scan.py [thư mục data/processed]
Ra: docs/run_reports/pattern_selection/pattern_scan_report.txt (tóm tắt) và pattern_scan_examples.tsv (3 ví dụ có seed mỗi mục, mỗi nhóm).

Mục đích (ghi trước khi chạy): chỉ để chỉnh hợp đồng ô của MẪU HIỆN CÓ, từ điển so sánh của Q11 và các dòng làm rõ trong prompt. Cái trông
như mẫu mới thì xếp vào danh sách cho đợt thêm mẫu duy nhất sau lần thử, KHÔNG thêm vào bảng. Mọi nhãn phụ ("không được" chia loại)
là đoán bằng regex, không phải mã hoá; không có con số độ chính xác nào trong báo cáo này.
Nhóm: doc_type của documents.jsonl (bo_luat, nghi_dinh, thong_tu, ...); VBHN_125 là bản hợp nhất nên CHỒNG với văn bản nó hợp nhất."""
import collections
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "data" / "processed"
OUT = Path(__file__).resolve().parent.parent / "docs" / "run_reports" / "pattern_selection"
SEED = 20261130

docs = [json.loads(l) for l in open(ROOT / "documents.jsonl", encoding="utf-8")]
GROUP = {d["doc_id"]: d.get("doc_type", "?") for d in docs}

# cạnh ngoại lệ: đơn vị là `o` của exception_of
exc_target = set()
for l in open(ROOT / "graph" / "graph_edges.jsonl", encoding="utf-8"):
    e = json.loads(l)
    if e["p"] == "exception_of":
        exc_target.add(e["o"])
deleg_units = set()
for l in open(ROOT / "delegation" / "delegation_clauses.jsonl", encoding="utf-8"):
    deleg_units.add(json.loads(l)["unit_id"])

# ---- đơn vị: mọi nút có text và mã có .D hay .Đ (cấp Điều trở xuống)
units = []  # (doc, uid, text, parent_text)
for d in docs:
    f = ROOT / "parse" / f"parse_triples_{d['doc_id']}.jsonl"
    P = collections.defaultdict(dict)
    for l in open(f, encoding="utf-8"):
        r = json.loads(l)
        P[r["s"]][r["p"]] = r["o"]
    for u, p in P.items():
        if "text" in p and re.search(r"\.D\d+", u):
            par = P.get(p.get("parent"), {}).get("text", "")
            units.append((d["doc_id"], u, p["text"].strip(), par.strip()))

# ---- mẫu quét
TRIG = {
    "có quyền": r"\bcó (các )?quyền\b", "được": r"\bđược\b", "không được": r"\bkhông được\b", "chỉ được": r"\bchỉ được\b",
    "phải": r"\bphải\b", "không phải": r"\bkhông phải\b", "không cần": r"\bkhông cần\b", "cấm/nghiêm cấm": r"\b(nghiêm )?cấm\b",
    "có trách nhiệm/nghĩa vụ": r"\bcó (trách nhiệm|nghĩa vụ)\b",
}
TRIG = {k: re.compile(v, re.I) for k, v in TRIG.items()}
LEX_CARD = re.compile(r"không quá|tối đa|ít nhất|tối thiểu|không thấp hơn|\bđúng\b", re.I)  # từ điển Q11 của thẻ hôm nay (không có "không được quá")
CMP_OTHER = {"không được quá": r"không được quá", "không vượt quá": r"không vượt quá", "không ít hơn": r"không ít hơn",
             "trở lên/trở xuống": r"trở (lên|xuống)", "dưới/trên N": r"\b(dưới|trên) \d", "từ N đến M": r"từ [^;.]{0,25}đến [^;.]{0,25}\d", "%": r"%"}
CMP_OTHER = {k: re.compile(v, re.I) for k, v in CMP_OTHER.items()}
HAS_DIGIT = re.compile(r"\d")
# số chỉ nằm trong dẫn chiếu Điều/khoản/điểm hay ngày/số hiệu văn bản (cổng phủ số của thẻ đòi khoảng phủ MỌI chữ số, kể cả các số này)
REF_STRIP = [re.compile(r"(Điều|khoản|điểm|mục|chương|tiểu mục|Phụ lục|phần)\s+[0-9IVXa-zđ]+(\s*(,|và|đến)\s*[0-9]+[a-zđ]?)*", re.I),
             re.compile(r"ngày\s+\d+\s+tháng\s+\d+\s+năm\s+\d+", re.I), re.compile(r"\d+/\d{4}/[\w\-ĐĐ]+|\d+/\d{4}"), re.compile(r"\d{1,2}/\d{1,2}/\d{4}")]


def digits_only_in_refs(text):
    t = text
    for rx in REF_STRIP:
        t = rx.sub(" ", t)
    return not HAS_DIGIT.search(t)

MODAL_ANY = re.compile("|".join(v.pattern for k, v in TRIG.items() if k != "được"), re.I)
TRU = re.compile(r"(?<![A-Za-zÀ-ỹ])(trừ|ngoại trừ)(?![A-Za-zÀ-ỹ])(?! đi)", re.I)  # bỏ khấu trừ, loại trừ, giảm trừ, "trừ đi"
KAD = re.compile(r"\bkhông (được )?(phải )?áp dụng\b", re.I)
CHI_KHI = re.compile(r"\bchỉ được\b[^.;:]*\b(khi|nếu|sau khi)\b", re.I)
DELEG = re.compile(r"(theo quy định của|do) (Chính phủ|Bộ trưởng|Thủ tướng|Ủy ban nhân dân|Bộ Lao động)[^.;]{0,40}quy định|Chính phủ quy định|theo quy định của Chính phủ", re.I)


def sub_khong_duoc(text, parent):
    m = re.search(r"\bkhông được\b\s*(\S+)?", text, re.I)
    nxt = (m.group(1) or "").lower().strip(".,;:")
    if nxt == "quá":
        return "trần số (không được quá)"
    if nxt in ("hưởng", "trợ", "nhận"):
        return "mất quyền hưởng"
    if re.match(r"không được", text, re.I) and parent.endswith(":"):
        return "đầu đơn vị dưới câu dẫn (điều kiện bị động?)"
    return "cấm (ứng viên)"


cnt = collections.defaultdict(collections.Counter)  # cnt[mục][nhóm]
ex = collections.defaultdict(list)  # ex[(mục, nhóm)]
tot = collections.Counter(GROUP[d] for d, *_ in units)


def hit(item, grp, rec):
    cnt[item][grp] += 1
    ex[(item, grp)].append(rec)


for doc, uid, text, parent in units:
    g = GROUP[doc]
    rec = (doc, uid.split(".", 1)[1], text[:160])
    for k, rx in TRIG.items():
        if rx.search(text):
            hit("1 " + k, g, rec)
    if TRIG["không được"].search(text):
        hit("1b không được → " + sub_khong_duoc(text, parent), g, rec)
    has_dig = bool(HAS_DIGIT.search(text))
    if has_dig:
        if LEX_CARD.search(text):
            hit("2 có số + từ điển thẻ", g, rec)
        else:
            others = [k for k, rx in CMP_OTHER.items() if rx.search(text)]
            for k in others:
                hit("2 số + cụm ngoài từ điển thẻ: " + k, g, rec)
            if not others:
                hit("2 có số, không cụm so sánh nào" + (": CHỈ số trong dẫn chiếu/ngày/số hiệu" if digits_only_in_refs(text) else ": còn số khác"), g, rec)
    if text.endswith(":"):
        hit("3 câu dẫn có từ khoá quyền/nghĩa vụ" if MODAL_ANY.search(text) else "3 câu dẫn không có từ khoá (thuần?)", g, rec)
    if CHI_KHI.search(text):
        hit("4 chỉ được … khi/nếu", g, rec)
    if KAD.search(text):
        hit("5 không áp dụng" + (" (có cạnh exception_of)" if uid in exc_target else " (KHÔNG có cạnh)"), g, rec)
    if TRU.search(text):
        hit("5 trừ/ngoại trừ" + (" (có cạnh exception_of)" if uid in exc_target else " (KHÔNG có cạnh)"), g, rec)
    if DELEG.search(text):
        hit("6 cụm giao quyền" + (" (có trong delegation_clauses)" if uid in deleg_units else " (KHÔNG có)"), g, rec)

groups = sorted(tot)
OUT.mkdir(parents=True, exist_ok=True)
lines = ["Quét toàn kho quy ước mẫu câu (không LLM, regex; nhãn phụ là đoán, không phải mã hoá). Lệnh: python3.12 -I utils/pattern_scan.py",
         f"Phạm vi: {len(docs)} văn bản, {len(units)} đơn vị có chữ; nhóm theo doc_type (VBHN_125 chồng với văn bản nó hợp nhất). Không có heldout.",
         "Đơn vị mỗi nhóm: " + ", ".join(f"{g} {tot[g]}" for g in groups), ""]
head = "mục".ljust(62) + "".join(g[:9].rjust(10) for g in groups) + "   tổng"
lines.append(head)
for item in sorted(cnt):
    row = item[:61].ljust(62) + "".join(str(cnt[item][g]).rjust(10) for g in groups) + str(sum(cnt[item].values())).rjust(8)
    lines.append(row)
(OUT / "pattern_scan_report.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
rng = random.Random(SEED)
rows = ["muc\tnhom\tdoc\tdon_vi\tchu"]
for (item, g), recs in sorted(ex.items()):
    for doc, u, t in rng.sample(recs, min(3, len(recs))):
        rows.append(f"{item}\t{g}\t{doc}\t{u}\t{t.replace(chr(9), ' ')}")
(OUT / "pattern_scan_examples.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8")
print("\n".join(lines))
