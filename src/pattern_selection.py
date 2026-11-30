"""Bước 1.6: chọn mẫu câu và khoảng chữ (thẻ docs/design/pattern_selection.md, A70-A75 ở docs/decisions.md). Phần MÃ TẤT ĐỊNH.

Việc của module: (1) tách âm tiết bằng MỘT bộ tách; (2) dựng chữ user cho một đơn vị luật (tiêu đề Điều, câu dẫn của mọi tổ tiên có chữ,
chữ đơn vị) đúng khuôn trong src/prompts/pattern_selection.txt; (3) kiểm đầu ra của LLM qua cổng hình dạng, theo đúng thứ tự A74;
(4) máy lấy cụm Q6/Q7, gióng vào chuỗi âm tiết rồi CẮT phần chồng khỏi khoảng của LLM (A73); (5) lấy chữ từng ô.
Module KHÔNG gọi LLM, không chạm mạng: lời gọi đi qua sandbox_api.py trên thư mục do `xuat` dựng; `nhap` đọc `out/` về.

Chạy:
  python -I src/pattern_selection.py xuat <thư mục> [--don-vi ID ...] [--chuong CIII] [--doc DOC]
  python -I src/pattern_selection.py nhap <thư mục> [--doc DOC] [--ra <thư mục đầu ra>]
  python -I src/pattern_selection.py do-gion <doc> [--chuong CIII]     (đo gióng cụm Q6/Q7, không cần LLM)
"""
import argparse
import functools
import hashlib
import json
import re
import shutil
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I không tự thêm thư mục script

ROOT = Path(__file__).resolve().parent.parent
PROMPT_VERSION = "chon-mau-1"
TOKENIZER_VERSION = "tach-cach-trang-1"
PROMPT_PATH = ROOT / "src/prompts/pattern_selection.txt"
PROMPT_SHA256 = "043e635ddc613261aaf95217d9d4045f59d8def972c8252df72262d3192c33a1"
DEFAULT_DOC = "BLLD_45-2019"
PARSE_DIR = ROOT / "data/processed/parse"
EXC_DIR = ROOT / "data/processed/exceptions_general"
DELEGATION_FILE = ROOT / "data/processed/delegation/delegation_clauses.jsonl"
OUT_DIR = ROOT / "data/processed/pattern_selection"
REPORT_DIR = ROOT / "docs/run_reports/pattern_selection"

MAX_MUC = 4  # chủ đề tài chốt ở A72
MAX_TOKENS_IN = 400  # trần vào của thẻ ([ĐỀ XUẤT], chốt sau lần thử 5 đơn vị): vượt thì DỪNG và báo, không chia đơn vị
GATE3_EXEMPT_SLOTLESS = True  # A75 [ĐỀ XUẤT AGENT, chờ chủ đề tài]: Q9/khong_quy_tac không có ô nên miễn cổng phủ số; đổi cờ này để bỏ miễn
PUNCT_END = ".,;:"
PATTERNS = ("Q1", "Q2", "Q4", "Q5", "Q8", "Q9", "Q10", "Q11", "khac", "khong_quy_tac")
SLOTLESS = ("Q9", "khong_quy_tac")
# mẫu -> (ô bắt buộc, ô tuỳ chọn), đúng bảng của thẻ (Q5: A tuỳ chọn, A65-A73)
SLOTS = {
    "Q1": (("A", "X"), ("Z",)),
    "Q2": (("A", "Y"), ("X", "Z")),
    "Q4": (("A", "Y", "Z"), ()),
    "Q5": (("X",), ("A", "Z")),
    "Q8": (("thuat_ngu", "dinh_nghia"), ()),
    "Q10": (("D", "S", "E"), ()),
    "Q11": (("X", "cum_so_sanh", "N", "don_vi"), ("T", "Z")),
}
# Op KHÔNG do LLM chọn; ngoài từ điển thì cổng loại (thẻ, mục Đầu ra)
COMPARATORS = {"không quá": "<=", "tối đa": "<=", "ít nhất": ">=", "tối thiểu": ">=", "không thấp hơn": ">=", "đúng": "="}
NUMBER_RE = re.compile(r"\d+(?:[.,]\d+)*")


# ---------------------------------------------------------------- prompt
def prompt_bytes():
    return PROMPT_PATH.read_bytes()


def prompt_sha256():
    return hashlib.sha256(prompt_bytes()).hexdigest()


def check_prompt():
    """Chữ prompt đã duyệt (A75) không được đổi thầm lặng: sai băm thì dừng. Sửa chữ thì phải nâng PROMPT_VERSION và băm cùng lúc."""
    got = prompt_sha256()
    if got != PROMPT_SHA256:
        raise SystemExit(f"LỖI: sha256 của {PROMPT_PATH.name} là {got}, mã mong {PROMPT_SHA256}; dừng (sửa prompt phải nâng PROMPT_VERSION)")


# ---------------------------------------------------------------- bộ tách âm tiết (DUY NHẤT)
def tokenize(text):
    """NFC rồi tách theo khoảng trắng. Dấu câu dính (`động.`, `sau:`) và số (`06`, `85%`) ở lại trong token. Dùng cho cả dựng prompt lẫn lấy chữ.
    Không dùng textutil.text_norm (nó xoá khoảng trắng, chỉ là khoá so sánh)."""
    return unicodedata.normalize("NFC", text or "").split()


def strip_end(s):
    return s.rstrip(PUNCT_END)


def build_user(parts):
    """parts = [(tên phần, chữ)] theo thứ tự tieu_de, cau_dan..., chu. -> (chuỗi user, bảng token, tên các phần).
    Bảng token là danh sách (số âm tiết, chỉ số phần, token); số liên tục từ 1 qua các phần; dòng nối bằng "\\n", không dòng trống cuối."""
    lines, table, names, n = [], [], [], 0
    for pi, (name, text) in enumerate(parts):
        toks = tokenize(text)
        names.append(name)
        lines.append(f"[{name}] " + " ".join(f"{n + i + 1}:{w}" for i, w in enumerate(toks)))
        table.extend((n + i + 1, pi, w) for i, w in enumerate(toks))
        n += len(toks)
    return "\n".join(lines), table, names


class Built:
    """Đầu vào đã dựng của một đơn vị."""

    def __init__(self, unit, parts):
        self.unit = unit
        self.parts = parts  # [(tên phần, chữ gốc)]
        self.user, self.table, self.names = build_user(parts)
        self.total = len(self.table)
        self.chu = [t for t in self.table if self.names[t[1]] == "chu"]

    def text_of(self, dau, cuoi):
        """Chữ của khoảng: nối token bằng một dấu cách rồi cắt dấu câu `.,;:` ở cuối."""
        return strip_end(" ".join(t[2] for t in self.table[dau - 1:cuoi]))


# ---------------------------------------------------------------- dữ liệu parse
@functools.lru_cache(maxsize=None)
def load_nodes(doc):
    """{id: {thuộc tính: giá trị}} theo thứ tự xuất hiện trong parse_triples (dùng làm thứ tự tài liệu)."""
    nodes = {}
    with open(PARSE_DIR / f"parse_triples_{doc}.jsonl", encoding="utf-8") as f:
        for line in f:
            t = json.loads(line)
            nodes.setdefault(t["s"], {})[t["p"]] = t["o"]
    return nodes


def full_id(doc, uid):
    return uid if uid.startswith(doc + ".") else f"{doc}.{uid}"


def under(nodes, s, anc):
    seen = set()
    while s in nodes and s not in seen:
        seen.add(s)
        s = nodes[s].get("parent")
        if s == anc:
            return True
    return False


def list_units(doc, chuong=None):
    """Đơn vị = mọi nút có `text` (A70), theo thứ tự tài liệu; có chuong thì chỉ nút thuộc chương đó."""
    nodes = load_nodes(doc)
    anc = f"{doc}.{chuong}" if chuong else None
    return [s for s, a in nodes.items() if "text" in a and (anc is None or under(nodes, s, anc))]


def build_unit(doc, uid):
    """Ngữ cảnh một đơn vị: [tieu_de] = tiêu đề của Điều chứa nó; [cau_dan] = chữ của MỌI tổ tiên có chữ, từ ngoài vào trong, mỗi tổ tiên một dòng
    (kể cả chữ của chính Điều nếu Điều có chữ trực tiếp); [chu] = chữ đơn vị. Đơn vị cấp Điều thì chữ của nó là [chu], không có [cau_dan]."""
    nodes = load_nodes(doc)
    uid = full_id(doc, uid)
    if uid not in nodes or "text" not in nodes[uid]:
        raise SystemExit(f"LỖI: {uid} không phải đơn vị có chữ trong parse_triples_{doc}")
    chain, s, seen = [], nodes[uid].get("parent"), set()
    while s in nodes and s not in seen:
        seen.add(s)
        chain.append(s)
        s = nodes[s].get("parent")
    chain.reverse()  # ngoài vào trong
    dieu = [s for s in [uid] + chain[::-1] if nodes[s].get("type") == "dieu"]
    if not dieu:
        raise SystemExit(f"LỖI: {uid} không nằm dưới Điều nào; dừng, không đoán tiêu đề")
    parts = [("tieu_de", nodes[dieu[0]].get("heading", ""))]
    parts += [("cau_dan", nodes[s]["text"]) for s in chain if "text" in nodes[s]]
    parts.append(("chu", nodes[uid]["text"]))
    return Built(uid, parts)


# ---------------------------------------------------------------- cụm Q6/Q7
@functools.lru_cache(maxsize=None)
def load_phrases(doc):
    """{đơn vị: [(Q6|Q7, cụm)]}. Q6: cạnh exception_of của chính bước 1.5 chung (exceptions_general_edges_<doc>.jsonl; trường evidence là câu
    "trừ trường hợp ...", o là đơn vị bị ngoại trừ, giữ cạnh có o trong doc này). Q7: delegation_clauses.jsonl (phrase, unit_id)."""
    out = {}
    f = EXC_DIR / f"exceptions_general_edges_{doc}.jsonl"
    if f.exists():
        for line in open(f, encoding="utf-8"):
            e = json.loads(line)
            if e.get("p") == "exception_of" and e["o"].startswith(doc + ".") and e.get("evidence"):
                if ("Q6", e["evidence"]) not in out.setdefault(e["o"], []):  # general_except và general_except_ref cho cùng evidence: đếm và cắt một lần
                    out[e["o"]].append(("Q6", e["evidence"]))
    if DELEGATION_FILE.exists():
        for line in open(DELEGATION_FILE, encoding="utf-8"):
            c = json.loads(line)
            if c["unit_id"].startswith(doc + ".") and c.get("phrase"):
                out.setdefault(c["unit_id"], []).append(("Q7", c["phrase"]))
    return out


def norm_tok(t):
    return strip_end(t).casefold()


def align_phrases(built, phrases):
    """Gióng mỗi cụm vào chuỗi token của [chu] (so dãy token sau khi bỏ dấu câu cuối và casefold). Cụm nhận vị trí xuất hiện trống đầu tiên
    (đặc tả im lặng khi cụm xuất hiện nhiều lần: mỗi cụm chiếm một chỗ riêng, hết chỗ trống thì dùng lại chỗ đầu).
    -> (số âm tiết bị phủ, [{loai, cum, dau, cuoi}], [{loai, cum}] không gióng được). Không gióng được thì không lỗi."""
    chu = built.chu
    keys = [norm_tok(t[2]) for t in chu]
    covered, ok, miss, used = set(), [], [], set()
    for loai, cum in phrases:
        want = [norm_tok(w) for w in tokenize(cum)]
        hits = [i for i in range(len(keys) - len(want) + 1) if want and keys[i:i + len(want)] == want]
        if not hits:
            miss.append({"loai": loai, "cum": cum})
            continue
        i = next((h for h in hits if h not in used), hits[0])
        used.add(i)
        dau, cuoi = chu[i][0], chu[i + len(want) - 1][0]
        covered.update(range(dau, cuoi + 1))
        ok.append({"loai": loai, "cum": cum, "dau": dau, "cuoi": cuoi})
    return covered, ok, miss


# ---------------------------------------------------------------- phân tích đầu ra
def parse_output(raw):
    """raw là đối tượng đã parse (dict) hoặc chuỗi (có thể bọc rào ```json). -> (đối tượng, đã bóc rào). Ném ValueError nếu không phải JSON."""
    if isinstance(raw, dict):
        return raw, False
    if not isinstance(raw, str):
        raise ValueError(f"đầu ra là {type(raw).__name__}, không phải đối tượng JSON")
    text, fenced = raw, False
    m = re.match(r"^\s*```[A-Za-z]*[ \t]*\n(.*)\n```\s*$", raw, re.S)  # một đường duy nhất, không phụ thuộc llm_client (không nạp được ở Python 3.9)
    if m:
        text, fenced = m[1], True
    try:
        obj = json.loads(text)
    except json.JSONDecodeError as e:
        raise ValueError(f"không phải JSON: {e}") from e
    if not isinstance(obj, dict):
        raise ValueError(f"đầu ra là {type(obj).__name__}, không phải đối tượng JSON")
    return obj, fenced


def _is_int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _spans_shape(v):
    return isinstance(v, list) and v and all(isinstance(p, list) and len(p) == 2 for p in v)


def _all_spans(m):
    """Mọi khoảng của một mục (theo thứ tự ô)."""
    if m["mau"] == "khac":
        return list(m["khoang"])
    return [s for v in m.get("o", {}).values() for s in v]


class GateFail(Exception):
    def __init__(self, cong, ly_do):
        super().__init__(ly_do)
        self.cong, self.ly_do = cong, ly_do


# ---- cổng 1: lược đồ
def gate_schema(obj):
    if not isinstance(obj, dict) or set(obj) != {"muc"} or not isinstance(obj["muc"], list):
        raise GateFail(1, 'đối tượng phải đúng dạng {"muc":[...]}')
    muc = obj["muc"]
    if not 1 <= len(muc) <= MAX_MUC:
        raise GateFail(1, f"số mục {len(muc)} ngoài 1..{MAX_MUC}")
    for i, m in enumerate(muc):
        if not isinstance(m, dict) or m.get("mau") not in PATTERNS:
            raise GateFail(1, f"mục {i}: mau {m.get('mau') if isinstance(m, dict) else m!r} ngoài tập đóng")
        mau = m["mau"]
        if mau in SLOTLESS:
            if set(m) != {"mau"}:
                raise GateFail(1, f"mục {i}: {mau} không có ô")
        elif mau == "khac":
            if set(m) != {"mau", "khoang"} or not _spans_shape(m["khoang"]):
                raise GateFail(1, f"mục {i}: khac cần đúng khoang: [[dau,cuoi],...] không rỗng")
        else:
            if set(m) != {"mau", "o"} or not isinstance(m["o"], dict):
                raise GateFail(1, f"mục {i}: {mau} cần đúng o: {{ô: [[dau,cuoi],...]}}")
            must, opt = SLOTS[mau]
            bad = [k for k in m["o"] if k not in must + opt]
            if bad:
                raise GateFail(1, f"mục {i}: {mau} có ô lạ {bad}")
            miss = [k for k in must if k not in m["o"]]
            if miss:
                raise GateFail(1, f"mục {i}: {mau} thiếu ô bắt buộc {miss}")
            for k, v in m["o"].items():
                if not _spans_shape(v):
                    raise GateFail(1, f"mục {i}: ô {k} phải là danh sách khoảng [[dau,cuoi],...] không rỗng")
    if any(m["mau"] in SLOTLESS for m in muc) and len(muc) > 1:
        raise GateFail(1, "Q9/khong_quy_tac không đi cùng mẫu khác")


# ---- cổng 2: khoảng hợp lệ
def gate_spans(built, obj):
    for i, m in enumerate(obj["muc"]):
        for s in _all_spans(m):
            if not (_is_int(s[0]) and _is_int(s[1])):
                raise GateFail(2, f"mục {i}: khoảng {s} không phải hai số nguyên")
            d, c = s
            if not 1 <= d <= c <= built.total:
                raise GateFail(2, f"mục {i}: khoảng {s} ngoài 1..{built.total} hoặc dau > cuoi")
            if built.table[d - 1][1] != built.table[c - 1][1]:
                raise GateFail(2, f"mục {i}: khoảng {s} vắt qua hai phần")


# ---- cổng 3: cụm so sánh Q11 và phủ số (trên khoảng THÔ)
def _slot_text(built, spans):
    return " ".join(built.text_of(d, c) for d, c in spans)


def gate_numbers(built, obj):
    ops = {}
    for i, m in enumerate(obj["muc"]):
        if m["mau"] == "Q11":
            cmp_ = strip_end(_slot_text(built, m["o"]["cum_so_sanh"])).casefold()
            if cmp_ not in COMPARATORS:
                raise GateFail(3, f"mục {i}: cum_so_sanh {cmp_!r} ngoài từ điển")
            if not any(ch.isdigit() for ch in _slot_text(built, m["o"]["N"])):
                raise GateFail(3, f"mục {i}: ô N không có chữ số")
            ops[i] = COMPARATORS[cmp_]
    if GATE3_EXEMPT_SLOTLESS and all(m["mau"] in SLOTLESS for m in obj["muc"]):
        return ops
    covered = {n for m in obj["muc"] for d, c in _all_spans(m) for n in range(d, c + 1)}
    miss = [t[0] for t in built.chu if any(ch.isdigit() for ch in t[2]) and t[0] not in covered]
    if miss:
        raise GateFail(3, f"token có chữ số của [chu] không nằm trong khoảng nào: {miss}")
    return ops


# ---- cổng 4: cắt cụm Q6/Q7
def _cut_span(span, covered):
    d, c = span
    runs, cur = [], None
    for n in range(d, c + 1):
        if n in covered:
            cur = None
        elif cur is None:
            cur = [n, n]
            runs.append(cur)
        else:
            cur[1] = n
    return runs


def gate_cut(obj, covered):
    """-> (các mục đã cắt, danh sách đoạn bị cắt). Ô nào hết khoảng thì ghi danh sách rỗng (cổng 5 xét ô bắt buộc)."""
    cut_log, out = [], []
    for i, m in enumerate(obj["muc"]):
        m2 = dict(m)
        key = "khoang" if m["mau"] == "khac" else "o"
        if m["mau"] in SLOTLESS:
            out.append(m2)
            continue
        groups = {"khoang": m["khoang"]} if key == "khoang" else m["o"]
        new = {}
        for k, spans in groups.items():
            kept = []
            for s in spans:
                runs = _cut_span(s, covered)
                if runs != [list(s)]:
                    cut_log.append({"muc": i, "o": k, "truoc": list(s), "sau": runs})
                kept.extend(runs)
            new[k] = kept
        m2[key] = new["khoang"] if key == "khoang" else new
        out.append(m2)
    return out, cut_log


# ---- cổng 5: ô bắt buộc còn chữ
def gate_required(built, muc):
    for i, m in enumerate(muc):
        if m["mau"] == "khac":
            if not m["khoang"]:
                raise GateFail(5, f"mục {i}: khac hết khoảng sau khi cắt")
        elif m["mau"] in SLOTS:
            for k in SLOTS[m["mau"]][0]:
                if not m["o"].get(k):
                    raise GateFail(5, f"mục {i}: ô bắt buộc {k} của {m['mau']} hết chữ sau khi cắt")
            if m["mau"] == "Q11":  # chữ còn lại vẫn phải là cụm trong từ điển và có chữ số, nếu không Op/N sai so với chữ gốc
                if strip_end(_slot_text(built, m["o"]["cum_so_sanh"])).casefold() not in COMPARATORS:
                    raise GateFail(5, f"mục {i}: cum_so_sanh sau khi cắt ngoài từ điển")
                if not any(ch.isdigit() for ch in _slot_text(built, m["o"]["N"])):
                    raise GateFail(5, f"mục {i}: ô N sau khi cắt không còn chữ số")
    for m in muc:  # ô tuỳ chọn hết khoảng thì bỏ ô
        if "o" in m:
            m["o"] = {k: v for k, v in m["o"].items() if v}


# ---- cổng 6: lấy chữ
def gate_text(built, muc, ops):
    out = []
    for i, m in enumerate(muc):
        if m["mau"] == "khac":
            out.append({"mau": "khac", "khoang": [built.text_of(d, c) for d, c in m["khoang"]]})
        elif "o" in m:
            row = {"mau": m["mau"], "o": {k: [built.text_of(d, c) for d, c in v] for k, v in m["o"].items()}}
            if m["mau"] == "Q11":
                row["op"] = ops[i]
                row["N"] = NUMBER_RE.search(_slot_text(built, m["o"]["N"]))[0]
            out.append(row)
        else:
            out.append({"mau": m["mau"]})
    return out


def run_gates(built, raw, phrases=None):
    """Chạy cổng theo thứ tự A74 cho một đầu ra của LLM (đối tượng hoặc chuỗi). Tất định.
    -> dict: trang_thai ok|tu_choi|co_lap, cong_truot, ly_do, cong (kết quả từng cổng), muc (đã cắt), chu_o, da_cat, canh_bao, khong_gion, parse."""
    res = {"ma_don_vi": built.unit, "trang_thai": "ok", "cong_truot": None, "ly_do": "", "cong": [], "muc": [], "chu_o": [], "da_cat": [],
           "canh_bao": [], "khong_gion": [], "gion": [], "parse": None}
    covered, res["gion"], res["khong_gion"] = align_phrases(built, phrases or [])

    def gate(k, fn, *a):
        try:
            r = fn(*a)
        except GateFail as e:
            res["cong"].append({"cong": k, "dat": False, "ly_do": e.ly_do})
            raise
        res["cong"].append({"cong": k, "dat": True})
        return r

    try:
        try:
            obj, res["boc_rao"] = parse_output(raw)
        except ValueError as e:
            raise GateFail(1, str(e)) from e
        res["parse"] = obj
        gate(1, gate_schema, obj)
        gate(2, gate_spans, built, obj)
        ops = gate(3, gate_numbers, built, obj)
        muc, res["da_cat"] = gate(4, gate_cut, obj, covered)
        res["muc"] = muc
        gate(5, gate_required, built, muc)
        res["chu_o"] = gate(6, gate_text, built, muc, ops)
    except GateFail as e:
        res["cong_truot"], res["ly_do"] = e.cong, e.ly_do
        res["trang_thai"] = "co_lap" if e.cong == 5 else "tu_choi"
        return res
    chu_text = " ".join(t[2] for t in built.chu)
    raw_spans = [sp for m in obj["muc"] for v in (m.get("o") or {m.get("mau"): m.get("khoang") or []}).values() for sp in v]
    in_span = {i for a, b in raw_spans for i in range(a, b + 1)}
    has_neg = any(norm_tok(t[2]) == "không" and t[0] not in in_span for t in built.chu)  # thẻ: cảnh báo chỉ khi "không" không có khoảng phủ
    if has_neg and not any(m["mau"] in ("Q4", "Q5", "khac") for m in obj["muc"]):
        res["canh_bao"].append('chữ đơn vị có "không" mà không có mục Q4/Q5/khac: ' + chu_text[:80])
    return res


# ---------------------------------------------------------------- CLI: xuat
def _sel_units(doc, ids, chuong):
    if ids:
        return [full_id(doc, u) for u in ids]
    return list_units(doc, chuong)


def cmd_xuat(a):
    check_prompt()
    d = Path(a.thu_muc)
    if d.exists() and any(d.iterdir()):
        raise SystemExit(f"LỖI: {d} đã có file; không ghi đè, dùng thư mục trống")
    units = _sel_units(a.doc, a.don_vi, a.chuong)
    if not units:
        raise SystemExit("LỖI: không có đơn vị nào")
    built = [build_unit(a.doc, u) for u in units]
    over = [(b.unit, b.total) for b in built if b.total > MAX_TOKENS_IN]
    if over:
        raise SystemExit(f"DỪNG: đơn vị vượt trần vào {MAX_TOKENS_IN} âm tiết: {over}; không chia giữa đơn vị, không ghi gì")
    (d / "lo").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(PROMPT_PATH, d / "system.txt")  # nguyên văn, từng byte
    rows = []
    for n, b in enumerate(built, 1):
        (d / "lo" / f"{n:03d}.json").write_bytes(b.user.encode("utf-8"))  # KHÔNG bọc JSON: sandbox_api đọc read_text và gửi nguyên văn
        rows.append(f"{n:03d}\t{b.unit}\t{TOKENIZER_VERSION}")
    (d / "ban_do.tsv").write_bytes(("\n".join(rows) + "\n").encode("utf-8"))
    print(f"đã dựng {len(built)} lô ở {d} (không có schema.json, không có out/); chạy: python -I src/sandbox_api.py {d}")
    return 0


# ---------------------------------------------------------------- CLI: nhap
def read_ban_do(d):
    rows = []
    for line in (d / "ban_do.tsv").read_text(encoding="utf-8").splitlines():
        n, uid, tv = line.split("\t")
        if tv != TOKENIZER_VERSION:
            raise SystemExit(f"LỖI: ban_do.tsv ghi bộ tách {tv}, mã là {TOKENIZER_VERSION}; dựng lại hộp cát")
        rows.append((n, uid))
    return rows


def read_models(d):
    m = {}
    f = d / "nhat_ky.tsv"
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            p = line.split("\t")
            if len(p) >= 2:
                m[p[0]] = p[1]  # dòng SAU CÙNG của mỗi lô (sandbox_api.redo giữ dòng cũ); chỉ chép tên model
    return m


def cmd_nhap(a):
    check_prompt()
    d = Path(a.thu_muc)
    ra = Path(a.ra) if a.ra else OUT_DIR
    rows, models = read_ban_do(d), read_models(d)
    doc = a.doc or rows[0][1].split(".")[0]
    phrases = load_phrases(doc)
    results, redo, missing = [], [], []
    for n, uid in rows:
        b = build_unit(doc, uid)
        if (d / "lo" / f"{n}.json").read_bytes() != b.user.encode("utf-8"):
            raise SystemExit(f"LỖI: lo/{n}.json khác chữ dựng lại của {uid}; dữ liệu parse hoặc bộ tách đã đổi, dựng lại hộp cát")
        f = d / "out" / f"{n}.json"
        if not f.exists():
            missing.append(n)
            continue
        raw = f.read_text(encoding="utf-8")
        try:
            raw = json.loads(raw)
        except json.JSONDecodeError:
            pass  # chuỗi thô (có thể bọc rào): parse_output lo
        r = run_gates(b, raw, phrases.get(uid, []))
        r.update(lo=n, prompt_version=PROMPT_VERSION, tokenizer_version=TOKENIZER_VERSION)
        results.append((r, b, raw, models.get(n)))
        if r["trang_thai"] == "tu_choi":
            redo.append(n)
    (ra / "traces").mkdir(parents=True, exist_ok=True)
    for r, b, raw, model in results:
        trace = {"ma_don_vi": b.unit, "prompt_version": PROMPT_VERSION, "tokenizer_version": TOKENIZER_VERSION, "model": model,
                 "dau_vao": b.user, "dau_ra_tho": raw, "parse": r["parse"], "cong": r["cong"], "gion": r["gion"], "khong_gion": r["khong_gion"],
                 "da_cat": r["da_cat"], "trang_thai": r["trang_thai"]}
        (ra / "traces" / f"{b.unit}.json").write_bytes((json.dumps(trace, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    out_file = ra / f"pattern_selection_{doc}.jsonl"
    old = {}
    if out_file.exists():  # gộp theo mã đơn vị: nhập một phần không làm mất dòng của lần nhập trước
        for line in out_file.read_text(encoding="utf-8").splitlines():
            old[json.loads(line)["ma_don_vi"]] = line
    for r, _, _, _ in results:
        row = {k: r[k] for k in ("ma_don_vi", "trang_thai", "cong_truot", "ly_do", "muc", "chu_o", "da_cat", "canh_bao", "khong_gion", "lo",
                                 "prompt_version", "tokenizer_version")}
        old[r["ma_don_vi"]] = json.dumps(row, ensure_ascii=False)
    out_file.write_bytes("".join(old[k] + "\n" for k in sorted(old)).encode("utf-8"))  # write_bytes: Python 3.9 chưa có newline= ở write_text
    cnt = {}
    for r, _, _, _ in results:
        cnt[r["trang_thai"]] = cnt.get(r["trang_thai"], 0) + 1
    print(f"đã nhập {len(results)}/{len(rows)} lô: {cnt}; thiếu out/: {missing}; ghi {out_file}")
    for r, _, _, _ in results:
        if r["trang_thai"] != "ok":
            print(f"  {r['lo']} {r['ma_don_vi']}: {r['trang_thai']} (cổng {r['cong_truot']}): {r['ly_do']}")
    if redo or missing:
        print("lô bị từ chối, chạy lại bằng: python -I src/sandbox_api.py " + f"{d} --lam-lai " + ",".join(str(int(x)) for x in redo + missing))
    return 0


# ---------------------------------------------------------------- CLI: do-gion
def measure_alignment(doc, chuong=None):
    """Đo gióng cụm Q6/Q7 vào âm tiết [chu] trên mọi đơn vị (không cần LLM). -> (các dòng báo cáo)."""
    phrases = load_phrases(doc)
    units = list_units(doc, chuong)
    tot = {"Q6": [0, 0], "Q7": [0, 0]}  # [gióng được, không]
    miss_ex, q6_digit_units, units_with = [], 0, {"Q6": 0, "Q7": 0}
    for u in units:
        ph = phrases.get(u, [])
        if not ph:
            continue
        b = build_unit(doc, u)
        _, ok, miss = align_phrases(b, ph)
        for e in ok:
            tot[e["loai"]][0] += 1
        for e in miss:
            tot[e["loai"]][1] += 1
            miss_ex.append((u, e["loai"], e["cum"]))
        for k in ("Q6", "Q7"):
            if any(p[0] == k for p in ph):
                units_with[k] += 1
        if any(p[0] == "Q6" and any(ch.isdigit() for ch in p[1]) for p in ph):
            q6_digit_units += 1
    lines = [f"Đo gióng cụm Q6/Q7 (không LLM), doc {doc}, {'chương ' + chuong if chuong else 'cả văn bản'}; bộ tách {TOKENIZER_VERSION}",
             f"Nguồn Q6: exceptions_general_edges_{doc}.jsonl (cạnh exception_of, evidence, o trong {doc}); nguồn Q7: delegation_clauses.jsonl (phrase)",
             f"Số đơn vị có chữ: {len(units)}"]
    for k in ("Q6", "Q7"):
        g, m = tot[k]
        lines.append(f"{k}: {g + m} cụm ở {units_with[k]} đơn vị; gióng được {g}, không gióng được {m}")
    lines.append(f"Đơn vị có chữ số trong cụm Q6: {q6_digit_units}")
    lines.append(f"Cụm không gióng được (tối đa 10 / {len(miss_ex)}):")
    for u, k, c in miss_ex[:10]:
        lines.append(f"  {u} [{k}] {c}")
    return lines


def cmd_do_gion(a):
    lines = measure_alignment(a.doc, a.chuong)
    text = "\n".join(lines) + "\n"
    print(text, end="")
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    (REPORT_DIR / f"pattern_selection_alignment_{a.doc}.txt").write_bytes(text.encode("utf-8"))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="lenh", required=True)
    x = sub.add_parser("xuat", help="dựng thư mục hộp cát (system.txt, lo/NNN.json, ban_do.tsv)")
    x.add_argument("thu_muc")
    x.add_argument("--don-vi", nargs="+", default=None, help="mã đơn vị (D16.K2 hoặc đủ tiền tố doc)")
    x.add_argument("--chuong", default=None, help="ví dụ CIII")
    x.add_argument("--doc", default=DEFAULT_DOC)
    n = sub.add_parser("nhap", help="đọc out/NNN.json, chạy cổng, ghi kết quả và trace")
    n.add_argument("thu_muc")
    n.add_argument("--doc", default=None)
    n.add_argument("--ra", default=None, help=f"thư mục đầu ra (mặc định {OUT_DIR.relative_to(ROOT)})")
    g = sub.add_parser("do-gion", help="đo gióng cụm Q6/Q7, không cần LLM")
    g.add_argument("doc", nargs="?", default=DEFAULT_DOC)
    g.add_argument("--chuong", default=None)
    a = ap.parse_args(argv)
    return {"xuat": cmd_xuat, "nhap": cmd_nhap, "do-gion": cmd_do_gion}[a.lenh](a)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
