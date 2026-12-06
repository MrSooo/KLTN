"""Bước 1.6: chọn mẫu câu và khoảng chữ (thẻ docs/design/pattern_selection.md, A70-A75 ở docs/decisions.md). Phần MÃ TẤT ĐỊNH.

Việc của module: (1) tách âm tiết bằng MỘT bộ tách; (2) dựng chữ user cho một đơn vị luật (tiêu đề Điều, câu dẫn của mọi tổ tiên có chữ,
chữ đơn vị) đúng khuôn trong src/prompts/pattern_selection.txt; (3) kiểm đầu ra của LLM qua cổng hình dạng, theo đúng thứ tự A74;
(4) máy lấy cụm Q6/Q7, gióng vào chuỗi âm tiết rồi CẮT phần chồng khỏi khoảng của LLM (A73); (5) lấy chữ từng ô.
Module KHÔNG gọi LLM, không chạm mạng: lời gọi đi qua sandbox_api.py trên thư mục do `xuat` dựng; `nhap` đọc `out/` về.

Chạy:
  python -I src/pattern_selection.py xuat <thư mục> [--don-vi ID ...] [--chuong CIII] [--doc DOC]
  python -I src/pattern_selection.py nhap <thư mục> [--doc DOC] [--ra <thư mục đầu ra>]
  python -I src/pattern_selection.py cong-lai [--doc DOC] [--ra <thư mục đầu ra>]                  (chạy lại cổng trên đầu ra thô đã lưu, không LLM)
  python -I src/pattern_selection.py do-gion <doc> [--chuong CIII]     (đo gióng cụm Q6/Q7, không cần LLM)
"""
import argparse
import copy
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
PROMPT_VERSION = "chon-mau-4"
TOKENIZER_VERSION = "tach-cach-trang-1"
PROMPT_PATH = ROOT / "src/prompts/pattern_selection.txt"
PROMPT_SHA256 = "458ac9008bb401fc71f68ab2297db31c8263c73f791a917e54b3c08a16e50a35"
DEFAULT_DOC = "BLLD_45-2019"
PARSE_DIR = ROOT / "data/processed/parse"
EXC_DIR = ROOT / "data/processed/exceptions_general"
DELEGATION_FILE = ROOT / "data/processed/delegation/delegation_clauses.jsonl"
OUT_DIR = ROOT / "data/processed/pattern_selection"
REPORT_DIR = ROOT / "docs/run_reports/pattern_selection"

NHIET_DO = 0  # [30/11, chủ đề tài chọn sau khi đo] nhiệt độ gửi ở mọi lượt 1.6; ghi vào cau_hinh.json, vào khoá cache và vào bản ghi
MAX_MUC = 4  # chủ đề tài chốt ở A72
MAX_TOKENS_IN = 400  # trần vào của thẻ ([ĐỀ XUẤT]): đơn vị vượt bị loại khỏi hộp cát và ghi vào vuot_tran.tsv (A78), không chia đơn vị
GATE3_EXEMPT_SLOTLESS = True  # A75/A78: khong_quy_tac không có ô nên miễn cổng phủ số; đổi cờ này để bỏ miễn
MAX_GHI_CHU_WORDS = 20  # A78: ghi_chu của khac quá số từ này thì cắt và cảnh báo
PUNCT_END = ".,;:"
PATTERNS = ("Q1", "Q2", "Q4", "Q5", "Q8", "Q10", "Q11", "Q12", "khac", "khong_quy_tac")
SLOTLESS = ("khong_quy_tac",)
# mẫu -> (ô bắt buộc, ô tuỳ chọn), đúng bảng của thẻ (Q5: A tuỳ chọn, A65-A73)
SLOTS = {
    "Q1": (("A", "X"), ("Z",)),
    "Q2": (("A", "Y"), ("X", "Z")),
    "Q4": (("A", "Y", "Z"), ()),
    "Q5": (("X",), ("A", "Z", "chi_khi")),
    "Q8": (("thuat_ngu", "dinh_nghia"), ()),
    "Q10": (("D", "S", "E"), ()),
    "Q11": (("X", "cum_so_sanh", "N", "don_vi"), ("T", "Z")),
    "Q12": (("X", "cum_so_sanh", "N", "M", "don_vi"), ("T", "Z")),  # [30/11, chủ đề tài "thêm mẫu này luôn"] khoảng số "từ N đến M"
}
CONDITION_SLOTS = ("Z", "chi_khi")  # [30/11, ủy quyền chủ đề tài] luật sở hữu 3b(b): đơn vị con chỉ mang ô điều kiện của chính nó vẫn được giữ
# Op KHÔNG do LLM chọn; ngoài từ điển thì cổng loại (thẻ, mục Đầu ra)
COMPARATORS = {"không quá": "<=", "không được quá": "<=", "không vượt quá": "<=", "tối đa": "<=", "trở xuống": "<=",
               "ít nhất": ">=", "tối thiểu": ">=", "không thấp hơn": ">=", "không ít hơn": ">=", "trở lên": ">=", "đúng": "=",
               # [30/11] chỉ thêm biến thể mặt chữ của toán tử đã có (rà toàn kho): "từ ... trở lên" ghép từ hai khoảng, token nối bằng một dấu cách
               "tối đa là": "<=", "nhiều nhất": "<=", "nhiều nhất là": "<=", "tối đa không quá": "<=", "không được vượt quá": "<=",
               "ít nhất là": ">=", "không được thấp hơn": ">=", "từ trở lên": ">=", "từ đủ trở lên": ">=",
               # [04/12, QUY_UOC v3] "ít nhất bằng 200%": biến thể mặt chữ của ">="
               "ít nhất bằng": ">="}
# Q12: cụm so sánh của khoảng (chữ đã nối bằng một dấu cách, casefold); kiểu "[]" đóng hai đầu, "[)" nửa mở (đến dưới / đến chưa đủ)
RANGE_COMPARATORS = {"từ đến": "[]", "từ đủ đến": "[]", "từ đến dưới": "[)", "từ đủ đến dưới": "[)", "từ đến chưa đủ": "[)", "từ đủ đến chưa đủ": "[)"}
Q10_POINTER_E = ("sau đây", "như sau", "sau")  # ô E của Q10 chỉ là con trỏ tới danh sách con, không phải sự kiện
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


def list_units_ex(doc, chuong=None):
    """Đơn vị = nút có `text` nằm dưới (hoặc chính là) một nút type=dieu (A70, A78), theo thứ tự tài liệu; có chuong thì chỉ nút thuộc chương đó.
    Nút có chữ mà không dưới Điều nào (hàng Phụ lục kiểu ND_90-2019.PL_1.R1) bị bỏ qua. -> (đơn vị, số nút bị bỏ)."""
    nodes = load_nodes(doc)
    anc = f"{doc}.{chuong}" if chuong else None
    units, skipped = [], 0
    for s, a in nodes.items():
        if "text" not in a or (anc is not None and not under(nodes, s, anc)):
            continue
        t, seen, ok = s, set(), False
        while t in nodes and t not in seen:
            seen.add(t)
            if nodes[t].get("type") == "dieu":
                ok = True
                break
            t = nodes[t].get("parent")
        if ok:
            units.append(s)
        else:
            skipped += 1
    return units, skipped


def list_units(doc, chuong=None):
    return list_units_ex(doc, chuong)[0]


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
            if set(m) - {"ghi_chu"} != {"mau", "khoang"} or not _spans_shape(m["khoang"]):
                raise GateFail(1, f"mục {i}: khac cần đúng khoang: [[dau,cuoi],...] không rỗng (và ghi_chu tuỳ chọn)")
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
        raise GateFail(1, "khong_quy_tac không đi cùng mẫu khác")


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


def normalize_ghi_chu(obj, warns):
    """A78: ghi_chu của khac chỉ để lưu. Quá MAX_GHI_CHU_WORDS từ thì cắt; không phải chuỗi thì bỏ khoá; cả hai chỉ cảnh báo, không loại đơn vị.
    -> bản sao đã chuẩn hoá (obj gốc, là đầu ra thô của LLM, giữ nguyên)."""
    out = {"muc": []}
    for i, m in enumerate(obj["muc"]):
        m2 = dict(m)
        if "ghi_chu" in m2:
            g = m2["ghi_chu"]
            if not isinstance(g, str):
                del m2["ghi_chu"]
                warns.append(f"mục {i}: ghi_chu không phải chuỗi, đã bỏ")
            elif len(g.split()) > MAX_GHI_CHU_WORDS:
                m2["ghi_chu"] = " ".join(g.split()[:MAX_GHI_CHU_WORDS])
                warns.append(f"mục {i}: ghi_chu quá {MAX_GHI_CHU_WORDS} từ, đã cắt")
        out["muc"].append(m2)
    return out


# ---- cổng 3: cụm so sánh Q11 và phủ số (trên khoảng THÔ)
_REF_ITEM = r"(?:\d+(?:\.\d+)*[a-zđ]?|[a-zđ])(?![\w%])"
_REF_RE = re.compile(r"(?<!\w)(?:điều|khoản|điểm|mục|chương|tiểu mục|phụ lục|phần)\s+" + _REF_ITEM + r"(?:\s*(?:,|và|hoặc)\s*" + _REF_ITEM + r")*",
                     re.IGNORECASE)
_DATE_RES = (re.compile(r"(?<!\w)ngày\s+\d{1,2}\s+tháng\s+\d{1,2}\s+năm\s+\d{4}(?!\d)", re.IGNORECASE),
             re.compile(r"(?<!\d)\d{1,2}/\d{1,2}/\d{4}(?!\d)"))
_DOCNO_RE = re.compile(r"(?<!\d)\d+/\d{4}/[A-ZĐ][A-ZĐ0-9]*(?:-[A-ZĐ0-9]+)*")
# [30/11] che thêm (rà toàn kho; mỗi cái có test): mẫu số, ngày tháng không có năm, năm đứng riêng, số hiệu không có năm, kỳ họp thứ N
_EXTRA_MASK_RES = (re.compile(r"(?<!\w)mẫu số\s+\S+", re.IGNORECASE),
                   re.compile(r"(?<!\w)ngày\s+\d{1,2}\s+tháng\s+\d{1,2}(?!\d)", re.IGNORECASE),
                   re.compile(r"(?<!\w)năm\s+\d{4}(?!\d)", re.IGNORECASE),
                   re.compile(r"(?<!\d)\d+/[A-ZĐ][A-ZĐ0-9]*(?:-[A-ZĐ0-9]+)+"),
                   re.compile(r"(?<!\w)kỳ họp thứ\s+\d+", re.IGNORECASE))


def masked_tokens(built):
    """A78: số âm tiết ([chu]) có chữ số nhưng nằm trong dẫn chiếu Điều/khoản/..., ngày hay số hiệu văn bản thì không bắt buộc phải nằm trong khoảng nào.
    Regex chạy trên chữ [chu] (token nối bằng một dấu cách); token nào chạm vùng che thì miễn."""
    text, pos = "", []
    for t in built.chu:
        if text:
            text += " "
        pos.append((len(text), len(text) + len(t[2]), t[0]))
        text += t[2]
    spans = [m.span() for r in (_REF_RE, *_DATE_RES, _DOCNO_RE, *_EXTRA_MASK_RES) for m in r.finditer(text)]
    return {n for a, b, n in pos if any(a < e and s < b for s, e in spans)}


def _in_chu(built, span):
    return built.names[built.table[span[0] - 1][1]] == "chu"


def is_cau_dan(built):
    """Câu dẫn = đơn vị có [chu] kết thúc bằng dấu hai chấm (A78)."""
    return bool(built.chu) and built.chu[-1][2].rstrip().endswith(":")


def gate_ownership(built, obj):
    """A78, luật sở hữu nội dung, kiểm sau cổng phủ số, trước cắt Q6/Q7, trên khoảng thô. -> (obj chỉ còn mục giữ, chỉ số cũ của mục giữ, muc_bo)."""
    cd = is_cau_dan(built)
    keep, idx, bo = [], [], []
    for i, m in enumerate(obj["muc"]):
        mau, why = m["mau"], None
        if mau not in SLOTLESS:
            if mau == "khac":
                if not any(_in_chu(built, s) for s in m["khoang"]):
                    why = "a" if cd else "b"
            elif cd:  # (a) mọi ô bắt buộc lấy từ khoảng nằm hoàn toàn trong [chu]
                if any(not all(_in_chu(built, s) for s in m["o"][k]) for k in SLOTS[mau][0]):
                    why = "a"
            elif not any(_in_chu(built, s) for k in SLOTS[mau][0] + CONDITION_SLOTS for s in m["o"].get(k, [])):  # (b) ô bắt buộc HOẶC ô điều kiện (Z, chi_khi) của [chu]
                why = "b"
        if why:
            bo.append({"muc": i, "mau": mau, "ly_do": why,
                       "chu_thich": "câu dẫn: ô bắt buộc không nằm hết trong [chu]" if why == "a" and cd else "không có ô bắt buộc hay ô điều kiện (hay khoảng khac) nào trong [chu]"})
        else:
            keep.append(m)
            idx.append(i)
    return {"muc": keep}, idx, bo
def _slot_text(built, spans):
    return " ".join(built.text_of(d, c) for d, c in spans)


# [04/12, QUY_UOC v3] hợp đồng ô X của Q11/Q12: đại lượng là một cụm danh từ, không gồm chữ so sánh, con số, và không đè ô khác (nguyên tắc 1.3: con số không nằm trong tên khái niệm)
X_BOUNDARY_WORDS = {"không", "ít", "nhất", "tối", "đa", "thiểu", "quá", "trở", "lên", "xuống", "nhiều", "đủ", "từ", "đến", "dưới", "chưa"}
X_FORBIDDEN_PHRASES = tuple(c.split() for c in list(COMPARATORS) + list(RANGE_COMPARATORS) if c != "đúng")


def check_x_slot(built, m, i):
    o = m["o"]
    X = {n for d, c in o.get("X", []) for n in range(d, c + 1)}
    others = {n for k in ("cum_so_sanh", "N", "M", "don_vi") for d, c in o.get(k, []) for n in range(d, c + 1)}
    if X & others:
        raise GateFail(3, f"mục {i}: ô X của {m['mau']} đè lên ô cum_so_sanh/N/M/don_vi")
    xt = [norm_tok(t) for t in re.findall(r"\S+", _slot_text(built, o["X"]))]
    if any(ch.isdigit() for t in xt for ch in t):
        raise GateFail(3, f"mục {i}: ô X của {m['mau']} chứa con số ({_slot_text(built, o['X'])!r})")
    if xt and (xt[0] in X_BOUNDARY_WORDS or xt[-1] in X_BOUNDARY_WORDS):
        raise GateFail(3, f"mục {i}: ô X của {m['mau']} bắt đầu hay kết thúc bằng chữ so sánh ({_slot_text(built, o['X'])!r})")
    for ph in X_FORBIDDEN_PHRASES:
        if any(xt[k:k + len(ph)] == ph for k in range(len(xt) - len(ph) + 1)):
            raise GateFail(3, f"mục {i}: ô X của {m['mau']} chứa cụm so sánh {' '.join(ph)!r}")



def gate_numbers(built, obj):
    ops = {}
    for i, m in enumerate(obj["muc"]):
        if m["mau"] == "Q11":
            cmp_ = strip_end(_slot_text(built, m["o"]["cum_so_sanh"])).casefold()
            if cmp_ not in COMPARATORS:
                raise GateFail(3, f"mục {i}: cum_so_sanh {cmp_!r} ngoài từ điển")
            if not any(ch.isdigit() for ch in _slot_text(built, m["o"]["N"])):
                raise GateFail(3, f"mục {i}: ô N không có chữ số")
            check_x_slot(built, m, i)
            ops[i] = COMPARATORS[cmp_]
        elif m["mau"] == "Q12":
            cmp_ = strip_end(_slot_text(built, m["o"]["cum_so_sanh"])).casefold()
            if cmp_ not in RANGE_COMPARATORS:
                raise GateFail(3, f"mục {i}: cum_so_sanh {cmp_!r} của Q12 ngoài từ điển khoảng")
            for k in ("N", "M"):
                if not any(ch.isdigit() for ch in _slot_text(built, m["o"][k])):
                    raise GateFail(3, f"mục {i}: ô {k} của Q12 không có chữ số")
            check_x_slot(built, m, i)
            ops[i] = RANGE_COMPARATORS[cmp_]
        elif m["mau"] == "Q10" and strip_end(_slot_text(built, m["o"]["E"])).casefold() in Q10_POINTER_E:
            raise GateFail(3, f"mục {i}: ô E của Q10 chỉ là con trỏ {_slot_text(built, m['o']['E'])!r}, không phải sự kiện")
    if GATE3_EXEMPT_SLOTLESS and all(m["mau"] in SLOTLESS for m in obj["muc"]):
        return ops
    covered = {n for m in obj["muc"] for d, c in _all_spans(m) for n in range(d, c + 1)} | masked_tokens(built)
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


# ---- sửa ranh giới cụm so sánh (A96/A99, thẻ vòng 1 mục 1) và cô lập L-020 (mục 2)
MAX_MO_RONG = 2  # số token tối đa mở rộng một khoảng của ô cum_so_sanh sang mỗi bên


def _cmp_dict(mau):
    return COMPARATORS if mau == "Q11" else RANGE_COMPARATORS


def _slot_cmp_text(built, spans):
    return strip_end(_slot_text(built, spans)).casefold()


def repair_comparator_boundaries(built, obj, da_sua):
    """Mục Q11/Q12 có cum_so_sanh ngoài từ điển: thử mở rộng MỘT khoảng của ô sang trái/phải tối đa MAX_MO_RONG token (cùng phần, không đè khoảng khác của mục).
    Chấp nhận khi có đúng MỘT cách mở rộng NGẮN NHẤT cho ra chữ trong từ điển; hoà hay không có thì để nguyên (cổng 3 từ chối như cũ). Chạy sau cổng 2 (khoảng đã hợp lệ).
    Không đổi từ điển, không đổi cổng. -> obj mới (mục sửa là bản sao sâu; đầu ra thô của LLM không bị đụng); ghi {muc, truoc, sau} vào da_sua."""
    out = {"muc": []}
    for i, m in enumerate(obj["muc"]):
        if m["mau"] not in ("Q11", "Q12") or _slot_cmp_text(built, m["o"]["cum_so_sanh"]) in _cmp_dict(m["mau"]):
            out["muc"].append(m)
            continue
        slot = m["o"]["cum_so_sanh"]
        others = {n for k, v in m["o"].items() for j, (d, c) in enumerate(v) if k != "cum_so_sanh" for n in range(d, c + 1)}
        cands = []
        for j, (d, c) in enumerate(slot):
            part = built.table[d - 1][1]
            used_self = {n for jj, (dd, cc) in enumerate(slot) if jj != j for n in range(dd, cc + 1)}
            for a in range(MAX_MO_RONG + 1):
                for b in range(MAX_MO_RONG + 1):
                    if a + b == 0:
                        continue
                    d2, c2 = d - a, c + b
                    if d2 < 1 or c2 > built.total or built.table[d2 - 1][1] != part or built.table[c2 - 1][1] != part:
                        continue
                    if any(n in others or n in used_self for n in range(d2, c2 + 1)):  # khoảng MỚI không được chạm ô khác (kể cả phần LLM đã lấn sẵn: dấu hiệu lệch cả ô X)
                        continue
                    new = [list(s) for s in slot]
                    new[j] = [d2, c2]
                    if _slot_cmp_text(built, new) in _cmp_dict(m["mau"]):
                        cands.append((a + b, j, new))
        best = [x for x in cands if cands and x[0] == min(y[0] for y in cands)]
        if len(best) != 1:
            out["muc"].append(m)
            continue
        m2 = copy.deepcopy(m)
        m2["o"]["cum_so_sanh"] = best[0][2]
        da_sua.append({"muc": i, "o": "cum_so_sanh", "truoc": [list(s) for s in slot], "sau": best[0][2]})
        out["muc"].append(m2)
    return out


def isolate_exhausted_q4(built, obj, muc, ops, da_cat, muc_loi):
    """L-020: mục Q4 mà ô Z hết chữ SAU KHI máy cắt cụm Q6/Q7 (cụm 'trừ trường hợp quy định tại...' đã là cạnh ngoại lệ của 1.5) thì bỏ RIÊNG mục đó, giữ mục còn lại.
    Chỉ khi (1) còn ít nhất một mục, (2) mọi token có chữ số của [chu] vẫn nằm trong khoảng thô của mục giữ lại hay vùng che (kiểm phủ chữ số chạy lại; thiếu thì không cô lập).
    Mọi lỗi cổng khác vẫn từ chối cả đơn vị. -> (muc, ops, da_cat) đã ánh xạ lại chỉ số; ghi {muc, cong, ly_do} vào muc_loi."""
    drop = {i for i, m in enumerate(muc) if m["mau"] == "Q4" and not m["o"].get("Z") and any(d["muc"] == i and d["o"] == "Z" for d in da_cat)}
    if not drop or len(drop) == len(muc):
        return muc, ops, da_cat
    kept_raw = [m for i, m in enumerate(obj["muc"]) if i not in drop]
    covered = {n for m in kept_raw for d, c in _all_spans(m) for n in range(d, c + 1)} | masked_tokens(built)
    if any(any(ch.isdigit() for ch in t[2]) and t[0] not in covered for t in built.chu):
        return muc, ops, da_cat
    remap = {old: new for new, old in enumerate(i for i in range(len(muc)) if i not in drop)}
    for i in sorted(drop):
        muc_loi.append({"muc": i, "cong": 5, "ly_do": "Q4: ô Z hết chữ sau khi cắt cụm Q6/Q7; nội dung đã ở cạnh ngoại lệ của 1.5"})
    return ([m for i, m in enumerate(muc) if i not in drop], {remap[k]: v for k, v in ops.items() if k in remap},
            [dict(d, muc=remap[d["muc"]]) for d in da_cat if d["muc"] in remap])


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
            if m["mau"] == "Q12":
                if strip_end(_slot_text(built, m["o"]["cum_so_sanh"])).casefold() not in RANGE_COMPARATORS:
                    raise GateFail(5, f"mục {i}: cum_so_sanh của Q12 sau khi cắt ngoài từ điển khoảng")
                for k in ("N", "M"):
                    if not any(ch.isdigit() for ch in _slot_text(built, m["o"][k])):
                        raise GateFail(5, f"mục {i}: ô {k} của Q12 sau khi cắt không còn chữ số")
    for m in muc:  # ô tuỳ chọn hết khoảng thì bỏ ô
        if "o" in m:
            m["o"] = {k: v for k, v in m["o"].items() if v}


# ---- cổng 6: lấy chữ
def gate_text(built, muc, ops):
    out = []
    for i, m in enumerate(muc):
        if m["mau"] == "khac":
            row = {"mau": "khac", "khoang": [built.text_of(d, c) for d, c in m["khoang"]]}
            if "ghi_chu" in m:
                row["ghi_chu"] = m["ghi_chu"]  # chỉ lưu, không dùng ở đâu khác (A78)
            out.append(row)
        elif "o" in m:
            row = {"mau": m["mau"], "o": {k: [built.text_of(d, c) for d, c in v] for k, v in m["o"].items()}}
            if m["mau"] == "Q11":
                row["op"] = ops[i]
                row["N"] = NUMBER_RE.search(_slot_text(built, m["o"]["N"]))[0]
            elif m["mau"] == "Q12":
                row["kieu"] = ops[i]
                row["N"] = NUMBER_RE.search(_slot_text(built, m["o"]["N"]))[0]
                row["M"] = NUMBER_RE.search(_slot_text(built, m["o"]["M"]))[0]
            out.append(row)
        else:
            out.append({"mau": m["mau"]})
    return out


def run_gates(built, raw, phrases=None):
    """Chạy cổng theo thứ tự A74 cho một đầu ra của LLM (đối tượng hoặc chuỗi). Tất định.
    -> dict: trang_thai ok|tu_choi|co_lap, cong_truot, ly_do, cong (kết quả từng cổng), muc (đã cắt), chu_o, da_cat, canh_bao, khong_gion, parse."""
    res = {"ma_don_vi": built.unit, "trang_thai": "ok", "cong_truot": None, "ly_do": "", "cong": [], "muc": [], "chu_o": [], "da_cat": [],
           "canh_bao": [], "khong_gion": [], "gion": [], "parse": None, "muc_bo": [], "da_sua": [], "muc_loi": []}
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
        obj = normalize_ghi_chu(obj, res["canh_bao"])  # từ đây là bản sao; res["parse"] giữ đầu ra thô
        gate(2, gate_spans, built, obj)
        obj = repair_comparator_boundaries(built, obj, res["da_sua"])
        ops = gate(3, gate_numbers, built, obj)
        obj, idx, res["muc_bo"] = gate_ownership(built, obj)
        if not obj["muc"]:
            res["trang_thai"] = "bo_het"
            return res
        ops = {new: ops[old] for new, old in enumerate(idx) if old in ops}
        muc, res["da_cat"] = gate(4, gate_cut, obj, covered)
        muc, ops, res["da_cat"] = isolate_exhausted_q4(built, obj, muc, ops, res["da_cat"], res["muc_loi"])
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
    """-> (đơn vị, số nút có chữ bị bỏ vì không dưới Điều nào; 0 khi chọn bằng --don-vi)."""
    if ids:
        return [full_id(doc, u) for u in ids], 0
    return list_units_ex(doc, chuong)


def _write_text(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:  # không bao giờ CRLF, kể cả trên Windows
        f.write(text)


def api_model():
    """Model của vai `api` (khoá `api.model` trong docs/llm_config.md), đọc bằng regex để không phụ thuộc llm_client."""
    m = re.search(r"^api\.model\s*=\s*(\S+)", (ROOT / "docs/llm_config.md").read_text(encoding="utf-8"), re.M)
    if not m:
        raise SystemExit("LỖI: không thấy khoá api.model trong docs/llm_config.md")
    return m.group(1)


def cmd_xuat(a):
    check_prompt()
    d = Path(a.thu_muc)
    if d.exists() and any(d.iterdir()):
        raise SystemExit(f"LỖI: {d} đã có file; không ghi đè, dùng thư mục trống")
    units, skipped = _sel_units(a.doc, a.don_vi, a.chuong)
    if not units:
        raise SystemExit("LỖI: không có đơn vị nào")
    built = [build_unit(a.doc, u) for u in units]
    over = [(b.unit, b.total) for b in built if b.total > MAX_TOKENS_IN]  # A78: loại khỏi hộp cát, không dừng cả văn bản
    built = [b for b in built if b.total <= MAX_TOKENS_IN]
    if not built:
        raise SystemExit(f"LỖI: mọi đơn vị đều vượt trần vào {MAX_TOKENS_IN} âm tiết ({len(over)})")
    (d / "lo").mkdir(parents=True, exist_ok=True)
    (d / "system.txt").write_bytes(prompt_bytes())  # nguyên văn, từng byte (không qua text mode: không bao giờ ra CRLF)
    rows = []
    for n, b in enumerate(built, 1):
        (d / "lo" / f"{n:03d}.json").write_bytes(b.user.encode("utf-8"))  # KHÔNG bọc JSON: sandbox_api đọc read_text và gửi nguyên văn
        rows.append(f"{n:03d}\t{b.unit}\t{TOKENIZER_VERSION}")
    _write_text(d / "ban_do.tsv", "\n".join(rows) + "\n")
    # sandbox_api (expected_model) đòi cau_hinh.json cho hộp cát lô độc lập; thiếu thì nó đòi hop_cat.model của cấu hình (Sonnet) và dừng
    _write_text(d / "cau_hinh.json", json.dumps({"model": api_model(), "effort": "khong_co", "nhiet_do": NHIET_DO}, ensure_ascii=False) + "\n")
    if over:
        _write_text(d / "vuot_tran.tsv", "".join(f"{u}\t{n}\n" for u, n in over))
    print(f"đã dựng {len(built)} lô ở {d} (không có schema.json, không có out/); chạy: python -I src/sandbox_api.py {d}")
    print(f"vượt trần {MAX_TOKENS_IN} âm tiết, đã loại khỏi hộp cát: {len(over)}" + (" (xem vuot_tran.tsv)" if over else ""))
    if not a.don_vi:
        print(f"nút có chữ không dưới Điều nào, bị bỏ qua: {skipped}")
    return 0


def row_from(r):
    """Dòng của pattern_selection_<doc>.jsonl; da_sua, muc_loi chỉ ghi khi không rỗng: hàng không đổi giữ nguyên byte (thẻ vòng 1, luật nhận b)."""
    row = {k: r[k] for k in ("ma_don_vi", "trang_thai", "cong_truot", "ly_do", "muc", "chu_o", "da_cat", "canh_bao", "muc_bo", "khong_gion", "lo",
                             "prompt_version", "tokenizer_version")}
    row.update({k: r[k] for k in ("da_sua", "muc_loi") if r[k]})
    return row


def trace_from(b, r, raw, model, dau_vao):
    trace = {"ma_don_vi": b.unit, "prompt_version": PROMPT_VERSION, "tokenizer_version": TOKENIZER_VERSION, "model": model,
             "dau_vao": dau_vao, "dau_ra_tho": raw, "parse": r["parse"], "cong": r["cong"], "gion": r["gion"], "khong_gion": r["khong_gion"],
             "da_cat": r["da_cat"], "muc_bo": r["muc_bo"], "canh_bao": r["canh_bao"], "trang_thai": r["trang_thai"]}
    trace.update({k: r[k] for k in ("da_sua", "muc_loi") if r[k]})
    return trace


def cmd_cong_lai(a):
    """Chạy lại các cổng (đã đổi mã) trên `dau_ra_tho` đã lưu ở traces/, không LLM, không hộp cát. Chỉ ghi lại đơn vị mà kết quả đổi (trạng thái, mục hay chữ ô);
    đơn vị không đổi giữ nguyên byte. Giữ `lo` của dòng cũ và `dau_vao`, `model` của trace cũ."""
    check_prompt()
    ra, doc = Path(a.ra) if a.ra else OUT_DIR, a.doc or DEFAULT_DOC
    out_file = ra / f"pattern_selection_{doc}.jsonl"
    old = {json.loads(l)["ma_don_vi"]: json.loads(l) for l in out_file.read_text(encoding="utf-8").splitlines()}
    phrases = load_phrases(doc)
    new_rows, changed = {}, []
    for uid, o in sorted(old.items()):
        tf = ra / "traces" / f"{uid}.json"
        tr = json.loads(tf.read_text(encoding="utf-8"))
        b = build_unit(doc, uid)
        r = run_gates(b, tr["dau_ra_tho"], phrases.get(uid, []))
        r.update(lo=o["lo"], prompt_version=o["prompt_version"], tokenizer_version=o["tokenizer_version"])
        row = row_from(r)
        if row != o:
            changed.append((uid, o["trang_thai"], r["trang_thai"]))
            _write_text(tf, json.dumps(trace_from(b, r, tr["dau_ra_tho"], tr.get("model"), tr["dau_vao"]), ensure_ascii=False, indent=1) + "\n")
        new_rows[uid] = row
    _write_text(out_file, "".join(json.dumps(new_rows[k], ensure_ascii=False) + "\n" for k in sorted(new_rows)))
    cnt = {}
    for _, x, y in changed:
        cnt[(x, y)] = cnt.get((x, y), 0) + 1
    print(f"chạy lại cổng trên {len(old)} đơn vị; đổi {len(changed)}: {cnt}")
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
        trace = trace_from(b, r, raw, model, b.user)
        _write_text(ra / "traces" / f"{b.unit}.json", json.dumps(trace, ensure_ascii=False, indent=1) + "\n")
    out_file = ra / f"pattern_selection_{doc}.jsonl"
    old = {}
    if out_file.exists():  # gộp theo mã đơn vị: nhập một phần không làm mất dòng của lần nhập trước
        for line in out_file.read_text(encoding="utf-8").splitlines():
            old[json.loads(line)["ma_don_vi"]] = line
    for r, _, _, _ in results:
        row = row_from(r)
        old[r["ma_don_vi"]] = json.dumps(row, ensure_ascii=False)
    _write_text(out_file, "".join(old[k] + "\n" for k in sorted(old)))
    cnt = {k: 0 for k in ("ok", "tu_choi", "co_lap", "bo_het")}
    bo = {"a": 0, "b": 0}
    for r, _, _, _ in results:
        cnt[r["trang_thai"]] = cnt.get(r["trang_thai"], 0) + 1
        for x in r["muc_bo"]:
            bo[x["ly_do"]] += 1
    print(f"đã nhập {len(results)}/{len(rows)} lô: {cnt}; thiếu out/: {missing}; ghi {out_file}")
    print(f"trượt cổng (tu_choi/tổng): {cnt['tu_choi']}/{len(results)} = {cnt['tu_choi'] / len(results):.1%}" if results else "trượt cổng: không có lô nào")
    print(f"mục bị bỏ theo luật sở hữu nội dung: tổng {bo['a'] + bo['b']} (a câu dẫn: {bo['a']}, b không có ô bắt buộc từ [chu]: {bo['b']})")
    print(f"model (nhat_ky.tsv): {sorted(set(m for _, _, _, m in results if m)) or 'không có'}")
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
    units, skipped = list_units_ex(doc, chuong)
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
             f"Số đơn vị có chữ (dưới Điều): {len(units)}; nút có chữ không dưới Điều nào, bị bỏ qua: {skipped}"]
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
    _write_text(REPORT_DIR / f"pattern_selection_alignment_{a.doc}.txt", text)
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
    c = sub.add_parser("cong-lai", help="chạy lại các cổng trên dau_ra_tho đã lưu ở traces/ (không LLM), ghi lại đơn vị đổi kết quả")
    c.add_argument("--doc", default=None)
    c.add_argument("--ra", default=None)
    g = sub.add_parser("do-gion", help="đo gióng cụm Q6/Q7, không cần LLM")
    g.add_argument("doc", nargs="?", default=DEFAULT_DOC)
    g.add_argument("--chuong", default=None)
    a = ap.parse_args(argv)
    return {"xuat": cmd_xuat, "nhap": cmd_nhap, "cong-lai": cmd_cong_lai, "do-gion": cmd_do_gion}[a.lenh](a)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
