"""Thử nghiệm "luật lệ có kiểu": cổng kiểm bằng máy, dịch sang s(CASP), hỏi đáp và chấm cho một lát Điều của BLLĐ.

Thay tầng ngữ nghĩa 1.6A-1.9 (vị từ một ngôi, tên tự do) bằng biểu diễn có vai, có toán tử duoc/phai/cam, con số là giá trị, bộ khái niệm
đóng. Giữ nguyên 1.1-1.5 (đơn vị, dẫn chiếu, ngoại lệ ghi rõ) và s(CASP). Module này KHÔNG gọi LLM: nó chỉ kiểm, dịch, suy luận và chấm
đầu ra do người hay LLM viết (concepts.json, rules.json, khong_quy_tac.json, facts.json); mọi đầu ra đi qua cổng máy G1-G6.

Vào:
  - <thu_muc>/concepts.json, rules.json, khong_quy_tac.json (định dạng: hợp đồng biểu diễn, mục 1, 2, 6). khong_quy_tac.json là danh sách
    {"don_vi": id, "ly_do": chữ} (nhận cả từ điển id -> lý do).
  - data/processed_tach2/parse/parse_triples_<doc>.jsonl (chữ đơn vị, tiêu đề, cha), exceptions_general|explicit/*_edges_<doc>.jsonl (1.5).
  - facts.json (chỉ khi hỏi): danh sách {"id", "phi", "su_kien", "trich"}; data/eval_dev/blld_questions.json (nhãn và căn cứ chuẩn).
Ra: báo cáo chữ (in ra, ghi file khi có --ghi). Không ghi vào data/.
Chạy:
  python3 -I src/typed_rules.py kiem <thu_muc> [--dieu 34 35 ...] [--ghi file]
  python3 -I src/typed_rules.py hoi <thu_muc_luat> <facts.json> [--dieu ...] [--ghi file]

Vì sao máy tự thêm ba thứ khi dịch: (1) "not cam(A, X)" vào cuối thân luật lệ có đầu duoc, để cấm thắng quyền nếu không có ngoại lệ
ghi rõ; (2) tiên đề -duoc(A, X) :- cam(A, X); (3) ap_dung(x) cho mỗi đơn vị có luật lệ (và mọi tiền tố mã của nó), để ngoại lệ
"trừ trường hợp quy định tại x" là một literal "not ap_dung(x)" mà không cần tên vị từ riêng cho từng điều kiện của x.
"""
import argparse
import collections
import json
import re
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC_MAC_DINH = "BLLD_45-2019"
DIEU_MAC_DINH = ["34", "35", "36", "37", "99", "154", "175", "177"]
SWIPL = "C:/Program Files/swipl/bin/swipl" if sys.platform == "win32" else "swipl"
CAU_HOI_MAC_DINH = ROOT / "data" / "eval_dev" / "blld_questions.json"

# Phần phụ thuộc ngôn ngữ DUY NHẤT của cổng G4: âm tiết tiếng Việt chỉ làm khung câu (liên từ, giới từ, từ chỉ số hiệu dẫn chiếu), không
# mang điều kiện hay kết luận nên không buộc phải nằm trong trích. Cố ý ngắn: từ mang nghĩa phủ định/ngoại lệ ("không", "trừ"), từ chỉ
# vai và điều kiện đều KHÔNG nằm ở đây. Thêm từ vào đây là nới G4: phải ghi quyết định.
HU_TU = frozenset("""và hoặc của là các những một cho theo trong về với khi do bởi tại này đó thì mà để như từ đến trên dưới
điều khoản điểm mục chương bộ luật sau đây đã sẽ cũng rằng nên bằng qua ra vào lên tới cả mỗi""".split())

PHAN_LOAI = ("vai", "doi_tuong", "hanh_vi", "thuoc_tinh", "quan_he", "so_do", "ket_luan")
MAY_CAP = {"duoc": 2, "phai": 2, "cam": 2, "ap_dung": 1}  # khái niệm do máy cấp: tên -> số đối số
KIEU_DEON_TIC = ("duoc", "phai", "cam")
SO_SANH = ("#>=", "#=<", "#\\=", "#>", "#<", "#=")  # thứ tự thử: dài trước ngắn
NHAN = ("ket_luan_duoc", "bi_bac", "chua_du_can_cu", "khong_tra_loi")
TEN_RE = re.compile(r"^[a-z][A-Za-z0-9_]*$")
ID_RE = re.compile(r"^[a-z][a-z0-9_]*$")


# ---------------------------------------------------------------------------------------------------------------------
# 1. Bộ phân tích literal
# ---------------------------------------------------------------------------------------------------------------------
# Hạng: ("v", tên) biến | ("c", tên) hằng | ("i", n) số nguyên | ("f", tên, (đối số, ...)) hạng ghép.

class LoiCuPhap(ValueError):
    """Literal không đúng cú pháp hợp đồng."""


class Lit:
    """Một literal của thân/đầu. loai = "atom" (naf, neg, hạng) hoặc "so_sanh" (op, trai, phai)."""

    def __init__(self, loai, naf=False, neg=False, term=None, op=None, trai=None, phai=None):
        self.loai, self.naf, self.neg, self.term, self.op, self.trai, self.phai = loai, naf, neg, term, op, trai, phai

    def __repr__(self):
        return f"Lit({self.chuoi()})"

    def chuoi(self):
        if self.loai == "so_sanh":
            return f"{hang_chuoi(self.trai)} {self.op} {hang_chuoi(self.phai)}"
        return ("not " if self.naf else "") + ("-" if self.neg else "") + hang_chuoi(self.term)

    def ten_so(self):
        """-> (tên vị từ, số đối số) của literal nguyên tử."""
        t = self.term
        return (t[1], 0) if t[0] == "c" else (t[1], len(t[2]))


def hang_chuoi(t):
    if t[0] in ("v", "c"):
        return t[1]
    if t[0] == "i":
        return str(t[1])
    return f"{t[1]}({', '.join(hang_chuoi(a) for a in t[2])})"


def hang_bien(t):
    if t[0] == "v":
        return {t[1]}
    if t[0] == "f":
        return set().union(*(hang_bien(a) for a in t[2])) if t[2] else set()
    return set()


def hang_so(t):
    if t[0] == "i":
        return {t[1]}
    if t[0] == "f":
        return set().union(*(hang_so(a) for a in t[2])) if t[2] else set()
    return set()


_TOKEN = re.compile(r"\s*(?:(?P<so>\d+)|(?P<ten>[A-Za-z_][A-Za-z0-9_]*)|(?P<op>#>=|#=<|#\\=|#>|#<|#=)|(?P<p>[(),\-]))")


def _tach(text):
    toks, pos = [], 0
    while True:
        while pos < len(text) and text[pos].isspace():
            pos += 1
        if pos >= len(text):
            return toks
        m = _TOKEN.match(text, pos)
        if not m:
            raise LoiCuPhap(f"ký tự lạ tại vị trí {pos}: {text[pos:pos + 10]!r} trong {text!r}")
        kind = m.lastgroup
        toks.append((kind, m.group(kind), m.start(kind)))
        pos = m.end()


class _Parser:
    def __init__(self, text):
        self.text, self.toks, self.i = text, _tach(text), 0

    def loi(self, msg):
        raise LoiCuPhap(f"{msg} trong {self.text!r}")

    def peek(self):
        return self.toks[self.i] if self.i < len(self.toks) else (None, None, None)

    def next(self):
        t = self.peek()
        self.i += 1
        return t

    def expect(self, val):
        t = self.next()
        if t[1] != val:
            self.loi(f"cần {val!r}, gặp {t[1]!r}")

    def hang(self):
        kind, val, _ = self.next()
        if kind is None:
            self.loi("hết chữ khi cần một hạng")
        if kind == "p" and val == "-":  # số âm
            k2, v2, _ = self.next()
            if k2 != "so":
                self.loi("dấu '-' trong hạng chỉ đứng trước số nguyên")
            return ("i", -int(v2))
        if kind == "so":
            return ("i", int(val))
        if kind != "ten":
            self.loi(f"không phải một hạng: {val!r}")
        if val[0].isupper() or val[0] == "_":
            return ("v", val)
        if not TEN_RE.match(val):
            self.loi(f"tên không hợp lệ {val!r} (chữ thường đầu, chỉ chữ-số-gạch dưới)")
        if self.peek()[1] == "(":
            self.next()
            args = [self.hang()]
            while self.peek()[1] == ",":
                self.next()
                args.append(self.hang())
            self.expect(")")
            return ("f", val, tuple(args))
        return ("c", val)


def phan_tich(text):
    """Phân tích một literal của thân hoặc đầu -> Lit. Ném LoiCuPhap, kèm chữ gốc, khi sai."""
    if not isinstance(text, str) or not text.strip():
        raise LoiCuPhap(f"literal rỗng hoặc không phải chuỗi: {text!r}")
    s = text.strip()
    naf = False
    m = re.match(r"not\s+(?=\S)", s)
    if m:
        naf, s = True, s[m.end():]
    p = _Parser(s)
    if p.peek()[1] == "-" and p.i + 1 < len(p.toks) and p.toks[p.i + 1][0] == "ten":  # "-nguyên tử" (phủ định cổ điển)
        p.next()
        t = p.hang()
        if p.i != len(p.toks):
            p.loi("thừa chữ sau literal")
        if t[0] not in ("c", "f"):
            p.loi("literal phải là nguyên tử")
        return Lit("atom", naf=naf, neg=True, term=t)
    t = p.hang()
    nxt = p.peek()
    if nxt[0] == "op":
        p.next()
        r = p.hang()
        if p.i != len(p.toks):
            p.loi("thừa chữ sau phép so sánh")
        if naf:
            p.loi("không đặt 'not' trước phép so sánh")
        if t[0] not in ("v", "i") or r[0] not in ("v", "i"):
            p.loi("phép so sánh chỉ giữa biến và số nguyên")
        return Lit("so_sanh", op=nxt[1], trai=t, phai=r)
    if p.i != len(p.toks):
        p.loi("thừa chữ sau literal")
    if t[0] not in ("c", "f"):
        p.loi("literal phải là nguyên tử (tên hoặc tên(đối số, ...)) hoặc phép so sánh")
    return Lit("atom", naf=naf, term=t)


def ma_don_vi(unit_id):
    """BLLD_45-2019.D36.K1.b -> d36_k1_b (bỏ tiền tố văn bản, thường hoá, chấm thành gạch dưới)."""
    return unit_id.split(".", 1)[1].lower().replace(".", "_") if "." in unit_id else unit_id.lower()


def dieu_cua(unit_id):
    """BLLD_45-2019.D36.K1.b -> '36'; đơn vị không thuộc Điều nào -> None."""
    m = re.match(r"^[^.]+\.D(\d+)(?:\.|$)", unit_id)
    return m.group(1) if m else None


# ---------------------------------------------------------------------------------------------------------------------
# 2. Nạp dữ liệu và chữ đơn vị
# ---------------------------------------------------------------------------------------------------------------------

def doc_cua(units_or_ids):
    return next(iter(units_or_ids)).split(".")[0] if units_or_ids else DOC_MAC_DINH


def nap_don_vi(doc=DOC_MAC_DINH):
    """-> {unit_id: {"text", "heading", "parent", "type"}} từ parse_triples của 1.1."""
    p = ROOT / "data" / "processed_tach2" / "parse" / f"parse_triples_{doc}.jsonl"
    units = collections.defaultdict(dict)
    with open(p, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                t = json.loads(line)
                if t["p"] in ("text", "heading", "parent", "type"):
                    units[t["s"]][t["p"]] = t["o"]
    return dict(units)


def nap_canh_ngoai_le(doc=DOC_MAC_DINH):
    """-> [(s, o)]: s exception_of o, từ 1.5 (chung + tường minh). Đọc hướng: s là đơn vị ngoại lệ, o là quy định chung bị chặn."""
    out = []
    for step, name in (("exceptions_general", "exceptions_general_edges"), ("exceptions_explicit", "exceptions_explicit_edges")):
        p = ROOT / "data" / "processed_tach2" / step / f"{name}_{doc}.jsonl"
        if p.exists():
            with open(p, encoding="utf-8") as f:
                out += [(e["s"], e["o"]) for e in map(json.loads, filter(str.strip, f)) if e.get("p") == "exception_of"]
    return out


def nap_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def nap_bo_luat(thu_muc):
    d = Path(thu_muc)
    concepts, rules = nap_json(d / "concepts.json"), nap_json(d / "rules.json")
    kq = d / "khong_quy_tac.json"
    return concepts, rules, chuan_khong_quy_tac(nap_json(kq) if kq.exists() else [])


def chuan_khong_quy_tac(kq):
    """Nhận danh sách {"don_vi"|"id", "ly_do"} hoặc từ điển id -> lý do; -> {id: lý do}."""
    if isinstance(kq, dict):
        return {k: v for k, v in kq.items()}
    out = {}
    for x in kq:
        if isinstance(x, dict):
            out[x.get("don_vi") or x.get("unit_id") or x.get("id")] = x.get("ly_do", "")
        else:
            out[x] = ""
    return out


def chu_cha(units, uid):
    """Các chữ mà trích của đơn vị uid được phép lấy: chữ chính nó, câu dẫn (cha, đi lên mọi cấp) và tiêu đề Điều của nó."""
    out, cur, seen = [], uid, set()
    while cur and cur in units and cur not in seen:
        seen.add(cur)
        u = units[cur]
        out += [x for x in (u.get("text"), u.get("heading")) if x]
        cur = u.get("parent")
    return out


def cau_dan_cua(units, cha):
    """Câu dẫn của đơn vị con = chữ đơn vị cha từ đầu tới hết dòng ĐẦU TIÊN kết thúc bằng ':'; cha không có dòng như vậy thì cả chữ cha.
    Vì sao: bước 1.1 có thể gán nhầm đoạn đuôi của đơn vị con lên cha (dòng sau dòng ':'), đoạn đó không phải câu dẫn. G3 vẫn cho trích
    từ toàn bộ chữ cha (chu_cha)."""
    text = units.get(cha, {}).get("text") if cha else None
    if not text:
        return None
    out = []
    for dong in text.split("\n"):
        out.append(dong)
        if dong.rstrip().endswith(":"):
            break
    return "\n".join(out)


def nfc(s):
    return unicodedata.normalize("NFC", s)


def am_tiet(text):
    """Tách âm tiết theo khoảng trắng và dấu câu, thường hoá, NFC -> tập âm tiết."""
    return {w for w in re.findall(r"\w+", nfc(text).lower())}


def am_tiet_noi_dung(text):
    """Âm tiết mang nội dung: bỏ hư từ, bỏ token có chữ số (G5 lo) và token một ký tự (a, b, đ: số thứ tự điểm)."""
    return {w for w in am_tiet(text) if w not in HU_TU and not any(c.isdigit() for c in w) and len(w) > 1}


DAN_CHIEU_RE = re.compile(r"(?:điều|khoản|điểm|mục|chương|năm|các khoản|các điểm|các điều)\s+(\d+(?:\s*(?:,|và|hoặc)\s*\d+)*)", re.I)


def so_can_phu(text):
    """Số nguyên viết bằng chữ số mà luật lệ phải có, bỏ số hiệu dẫn chiếu (Điều 36, khoản 1, năm 2019, số 45/2019/QH14)."""
    t = nfc(text)
    mien = set()
    for m in DAN_CHIEU_RE.finditer(t):
        mien.update(range(m.start(1), m.end(1)))
    for m in re.finditer(r"\d+(?:/[\w\-]+)+", t):  # số hiệu văn bản
        mien.update(range(m.start(), m.end()))
    return {int(m.group()) for m in re.finditer(r"\d+", t) if m.start() not in mien}


# ---------------------------------------------------------------------------------------------------------------------
# 3. Cổng G1-G6
# ---------------------------------------------------------------------------------------------------------------------

def bang_khai_niem(concepts):
    """-> {id: khái niệm} gồm cả khái niệm do máy cấp (loai "may")."""
    tab = {c["id"]: c for c in concepts if isinstance(c, dict) and isinstance(c.get("id"), str)}
    return tab


def kiem_khai_niem(concepts, units):
    """Kiểm bản thân concepts.json (cấu trúc, id duy nhất, kiểu đối số, trích). -> [lỗi chữ]; không cô lập luật lệ nào."""
    errs, seen = [], set()
    ids = {c.get("id") for c in concepts if isinstance(c, dict)}
    for c in concepts:
        cid = c.get("id") if isinstance(c, dict) else None
        if not isinstance(cid, str) or not ID_RE.match(cid):
            errs.append(f"khái niệm id không phải ASCII snake_case: {cid!r}")
            continue
        if cid in seen:
            errs.append(f"{cid}: id trùng")
        seen.add(cid)
        if cid in MAY_CAP:
            errs.append(f"{cid}: trùng khái niệm do máy cấp")
        if c.get("loai") not in PHAN_LOAI:
            errs.append(f"{cid}: loai {c.get('loai')!r} không thuộc {PHAN_LOAI}")
        for k in c.get("doi_so", []):
            if k not in ("so", "hanh_vi") and k not in ids:
                errs.append(f"{cid}: kiểu đối số {k!r} không phải khái niệm, 'so' hay 'hanh_vi'")
        for k in c.get("doi_so", []):
            if k in ids and k not in ("so", "hanh_vi"):
                loai = next(x.get("loai") for x in concepts if x.get("id") == k)
                if loai not in ("vai", "doi_tuong"):
                    errs.append(f"{cid}: kiểu đối số {k!r} phải là khái niệm loai vai hoặc doi_tuong")
        nguon = c.get("nguon") or []
        trich = c.get("trich") or []
        if not trich or not nguon:
            errs.append(f"{cid}: thiếu trich hoặc nguon")
        for tr in trich:
            if not any(nfc(tr) in nfc(x) for u in nguon for x in chu_cha(units, u)):
                errs.append(f"{cid}: trích không phải chuỗi con của chữ nguồn: {tr[:50]!r}")
    return errs


def kiem_hang(t, kieu, tab, loi, cho_phep_bien=True):
    """Kiểm hạng t theo kiểu đối số `kieu` ("so", "hanh_vi", hoặc id vai/đối tượng). Thêm lỗi chữ vào `loi`."""
    if t[0] == "v":
        if not cho_phep_bien:
            loi.append(f"dữ kiện không được có biến: {t[1]}")
        return
    if kieu == "so":
        if t[0] != "i":
            loi.append(f"đối số phải là số nguyên: {hang_chuoi(t)}")
    elif kieu == "hanh_vi":
        if t[0] not in ("c", "f"):
            loi.append(f"đối số phải là một hạng hành vi: {hang_chuoi(t)}")
        else:
            kiem_nguyen_tu(t, tab, loi, cho_phep_bien, can_loai="hanh_vi")
    else:  # vai / đối tượng: hằng
        if t[0] != "c":
            loi.append(f"đối số kiểu {kieu} phải là biến hoặc hằng, gặp {hang_chuoi(t)}")


def kiem_nguyen_tu(t, tab, loi, cho_phep_bien=True, can_loai=None):
    """Vị từ có trong concepts (hoặc do máy cấp), đúng số đối số, đúng kiểu đối số."""
    name, n = (t[1], 0) if t[0] == "c" else (t[1], len(t[2]))
    args = () if t[0] == "c" else t[2]
    if name in MAY_CAP and can_loai is None:
        if n != MAY_CAP[name]:
            loi.append(f"{name} cần {MAY_CAP[name]} đối số, gặp {n}")
            return
        if name == "ap_dung":
            if args[0][0] != "c":
                loi.append(f"ap_dung cần một hằng mã đơn vị, gặp {hang_chuoi(args[0])}")
            return
        kiem_hang(args[0], "vai", tab, loi, cho_phep_bien)
        if args[0][0] == "c" and not cho_phep_bien is False and False:
            pass
        kiem_hang(args[1], "hanh_vi", tab, loi, cho_phep_bien)
        return
    c = tab.get(name)
    if c is None:
        loi.append(f"vị từ {name!r} không có trong concepts.json")
        return
    if can_loai and c.get("loai") != can_loai:
        loi.append(f"{name} phải là khái niệm loai {can_loai}, là {c.get('loai')}")
    ds = c.get("doi_so", [])
    if len(ds) != n:
        loi.append(f"{name} cần {len(ds)} đối số, gặp {n}")
        return
    for a, k in zip(args, ds):
        kiem_hang(a, k, tab, loi, cho_phep_bien)


def kiem_an_toan(dau, than):
    """G1: biến ở đầu, literal `not`, phép so sánh phải xuất hiện trong một literal dương (nguyên tử không `not`) của thân."""
    duong = set()
    for l in than:
        if l.loai == "atom" and not l.naf:
            duong |= hang_bien(l.term)
    loi = []
    for l in than:
        v = (hang_bien(l.term) if l.loai == "atom" else hang_bien(l.trai) | hang_bien(l.phai)) if (l.naf or l.loai == "so_sanh") else set()
        for x in sorted(v - duong):
            loi.append(f"biến {x} trong '{l.chuoi()}' không có trong literal dương nào của thân")
    for x in sorted(hang_bien(dau.term) - duong):
        loi.append(f"biến {x} ở đầu không có trong literal dương nào của thân")
    return loi


def phan_tich_luat(r):
    """-> (đầu: Lit, thân: [Lit]) hoặc ném LoiCuPhap. Kiểm khuôn của đầu (nguyên tử, không `not`)."""
    dau = phan_tich(r["dau"])
    if dau.loai != "atom" or dau.naf:
        raise LoiCuPhap(f"đầu phải là một nguyên tử (có thể có '-'): {r['dau']!r}")
    return dau, [phan_tich(x) for x in r["than"]]


def gop_loi(errors, don_vi, cong, msg):
    errors.append({"don_vi": don_vi, "cong": cong, "loi": msg})


def ap_dung_khong_dinh_nghia(luat_tot, parsed):
    """Mã x trong `ap_dung(x)` (mọi literal thân) mà không luật lệ sống nào của x hay đơn vị con của x định nghĩa: ngoại lệ đó coi như không
    bao giờ áp dụng (đơn vị bị cô lập, ngoài lát hoặc khong_quy_tac). Vẫn chạy được trong s(CASP) nhờ `:- dynamic`, nhưng phải được nhìn thấy.
    -> {mã: [id luật lệ dùng nó]}."""
    co = set()
    for r in luat_tot:
        parts = r["nguon"].split(".")
        co |= {ma_don_vi(".".join(parts[:i])) for i in range(2, len(parts) + 1)}
    out = collections.defaultdict(list)
    for r in luat_tot:
        for l in parsed[r["id"]][1]:
            if l.loai == "atom" and l.term[0] == "f" and l.term[1] == "ap_dung" and l.term[2][0][0] == "c" and l.term[2][0][1] not in co:
                out[l.term[2][0][1]].append(r["id"])
    return dict(out)


def chay_cong(concepts, rules, khong_quy_tac, units, edges, dieu):
    """Chạy G1-G6 trên một bộ luật cho lát Điều `dieu` (danh sách chuỗi số Điều).

    -> {"errors": [{"don_vi", "cong", "loi"}], "co_lap": {đơn vị bị cô lập}, "luat_tot": [luật không bị cô lập], "ghi_chu": [...],
        "khai_niem": [lỗi bản thân concepts]}. Lỗi của một luật lệ (G1-G3) cô lập cả đơn vị nguồn của nó: một đơn vị chỉ vào chương trình
    khi mọi luật lệ của nó qua và độ phủ G4-G6 của nó đạt, vì luật lệ thiếu một điều kiện là luật lệ sai chứ không phải luật lệ chậm.
    """
    dieu = set(map(str, dieu))
    tab = bang_khai_niem(concepts)
    errors, ghi_chu = [], []
    kn_loi = kiem_khai_niem(concepts, units)
    parsed, ids = {}, set()
    # G1-G3 theo từng luật lệ
    for r in rules:
        rid = r.get("id", "?") if isinstance(r, dict) else "?"
        nguon = r.get("nguon") if isinstance(r, dict) else None
        if not isinstance(r, dict) or not all(k in r for k in ("id", "nguon", "dau", "than", "trich")) or not isinstance(r["than"], list) \
                or not isinstance(r["trich"], list):
            gop_loi(errors, nguon or "?", "G1", f"{rid}: thiếu hoặc sai kiểu trường (cần id, nguon, dau, than[], trich[])")
            continue
        if rid in ids:
            gop_loi(errors, nguon, "G1", f"{rid}: id luật lệ trùng")
        ids.add(rid)
        try:
            dau, than = phan_tich_luat(r)
        except LoiCuPhap as e:
            gop_loi(errors, nguon, "G1", f"{rid}: {e}")
            continue
        for m in kiem_an_toan(dau, than):
            gop_loi(errors, nguon, "G1", f"{rid}: {m}")
        parsed[rid] = (dau, than)
        # G2: khái niệm
        loi = []
        for l in [dau] + than:
            if l.loai == "atom":
                kiem_nguyen_tu(l.term, tab, loi)
        dn, _ = dau.ten_so() if dau.loai == "atom" else (None, 0)
        if dn not in KIEU_DEON_TIC and dn not in MAY_CAP and tab.get(dn, {}).get("loai") != "ket_luan":
            loi.append(f"đầu {dn!r} phải là duoc/phai/cam hoặc khái niệm loai ket_luan")
        if dn == "ap_dung":
            loi.append("đầu không được là ap_dung (do máy sinh)")
        if dn in KIEU_DEON_TIC and dau.neg and False:
            pass
        for m in sorted(set(loi)):
            gop_loi(errors, nguon, "G2", f"{rid}: {m}")
        # G3: trích
        if nguon not in units:
            gop_loi(errors, nguon, "G3", f"{rid}: nguon {nguon!r} không có trong bảng đơn vị")
        elif dieu_cua(nguon) not in dieu:
            gop_loi(errors, nguon, "G3", f"{rid}: nguon ngoài lát Điều {sorted(dieu)}")
        else:
            cho = [nfc(x) for x in chu_cha(units, nguon)]
            if not r["trich"]:
                gop_loi(errors, nguon, "G3", f"{rid}: trich rỗng")
            for tr in r["trich"]:
                if not isinstance(tr, str) or not tr.strip() or not any(nfc(tr) in x for x in cho):
                    gop_loi(errors, nguon, "G3", f"{rid}: trích không phải chuỗi con nguyên văn của đơn vị, câu dẫn hay tiêu đề: {str(tr)[:60]!r}")
    # nhóm luật theo nguồn
    theo_nguon = collections.defaultdict(list)
    for r in rules:
        if isinstance(r, dict) and r.get("nguon"):
            theo_nguon[r["nguon"]].append(r)

    def trich_am_tiet(rs):
        s = set()
        for r in rs:
            for tr in r.get("trich", []):
                if isinstance(tr, str):
                    s |= am_tiet(tr)
        return s

    def so_trong_luat(rs):
        s = set()
        for r in rs:
            if r["id"] in parsed:
                dau, than = parsed[r["id"]]
                for l in [dau] + than:
                    s |= hang_so(l.term) if l.loai == "atom" else hang_so(l.trai) | hang_so(l.phai)
        return s

    # G4, G5: theo đơn vị có chữ trong lát
    for u in sorted(units):
        info = units[u]
        text = info.get("text")
        if not text or dieu_cua(u) not in dieu:
            continue
        rs = theo_nguon.get(u, [])
        if not rs:
            if u not in khong_quy_tac:
                gop_loi(errors, u, "G4", "đơn vị không có luật lệ và không nằm trong khong_quy_tac")
            elif not str(khong_quy_tac[u]).strip():
                gop_loi(errors, u, "G4", "khong_quy_tac thiếu lý do")
            continue
        if u in khong_quy_tac:
            gop_loi(errors, u, "G4", "đơn vị vừa có luật lệ vừa nằm trong khong_quy_tac")
        tr = trich_am_tiet(rs)
        thieu = sorted(am_tiet_noi_dung(text) - tr)
        if thieu:
            gop_loi(errors, u, "G4", f"(a) âm tiết của đơn vị chưa nằm trong trích: {' '.join(thieu)}")
        cha = info.get("parent")
        cau_dan = cau_dan_cua(units, cha)
        if cau_dan:
            thieu_b = sorted(am_tiet_noi_dung(cau_dan) - tr)
            if thieu_b:
                gop_loi(errors, u, "G4", f"(b) âm tiết của câu dẫn ({cha}) chưa nằm trong trích: {' '.join(thieu_b)}")
        # G5
        co = so_trong_luat(rs)
        can = so_can_phu(text) | (so_can_phu(cau_dan) if cau_dan else set())
        for n in sorted(can - co):
            gop_loi(errors, u, "G5", f"số {n} trong chữ đơn vị (hoặc câu dẫn) không xuất hiện như hằng số nguyên trong luật lệ")
    # G6: cạnh ngoại lệ. Cạnh (s, o) nghĩa s exception_of o: luật lệ của o (đích, quy định chung) phải có "not ap_dung(s)".
    for s, o in edges:
        if dieu_cua(s) not in dieu or dieu_cua(o) not in dieu:
            continue  # chỉ cạnh nằm trọn trong lát; nút điều kiện (X...) và Điều ngoài lát không có ap_dung đối chiếu
        rs_o = [r for u, rl in theo_nguon.items() if u == o or u.startswith(o + ".") for r in rl]
        if not rs_o:
            ghi_chu.append(f"G6 bỏ qua cạnh {s} -> {o}: {o} không có luật lệ (đã có báo ở G4 nếu thiếu)")
            continue
        co = f"ap_dung({ma_don_vi(s)})"
        ok = any(co == (l.term and hang_chuoi(l.term)).replace(" ", "") and l.naf
                 for r in rs_o if r["id"] in parsed for l in parsed[r["id"]][1] if l.loai == "atom")
        if not ok:
            gop_loi(errors, o, "G6", f"cạnh ngoại lệ 1.5 {s} -> {o}: không luật lệ nào của {o} có 'not {co}'")
    co_lap = {e["don_vi"] for e in errors if e["don_vi"] in theo_nguon}
    luat_tot = [r for r in rules if isinstance(r, dict) and r.get("id") in parsed and r.get("nguon") not in co_lap]
    return {"errors": errors, "co_lap": co_lap, "luat_tot": luat_tot, "ghi_chu": ghi_chu, "khai_niem": kn_loi,
            "ap_dung_thieu": ap_dung_khong_dinh_nghia(luat_tot, parsed)}


# ---------------------------------------------------------------------------------------------------------------------
# 4. Dịch sang s(CASP)
# ---------------------------------------------------------------------------------------------------------------------

def luat_chuoi(dau, than):
    return f"{dau.chuoi()} :- {', '.join(l.chuoi() for l in than)}." if than else f"{dau.chuoi()}."


def dich_sang_scasp(concepts, rules):
    """Chương trình s(CASP) từ các luật lệ ĐÃ QUA cổng. Máy thêm: not cam(A, X) cho đầu duoc, tiên đề -duoc :- cam, ap_dung(x).

    Vì sao khai `:- dynamic` mọi vị từ: s(CASP) báo "predicate does not exist" cho vị từ chưa có mệnh đề nào (khái niệm không có dữ kiện lẫn
    luật lệ); khai dynamic để chúng chỉ là sai thay vì cảnh báo, và kết quả không đổi.
    """
    preds = sorted({f"{c['id']}/{len(c.get('doi_so', []))}" for c in concepts} | {f"{k}/{v}" for k, v in MAY_CAP.items()})
    # phủ định cổ điển -p cũng "không tồn tại" nếu không luật lệ nào có đầu -p (truy vấn -phi sẽ lỗi): thêm mệnh đề luôn sai, dựa vào
    # ap_dung chưa có mệnh đề nào, không đổi mô hình
    dau_cua = [phan_tich_luat(r)[0] for r in rules]
    co_neg = {l.ten_so() for l in dau_cua if l.neg} | {("duoc", 2)}
    co_pos = {l.ten_so() for l in dau_cua if not l.neg}

    def dummy(name, n, neg):
        return f"{'-' if neg else ''}{name}{'(' + ', '.join('_' for _ in range(n)) + ')' if n else ''} :- ap_dung(khong_co_dinh_nghia)."
    tat_ca = [(c["id"], len(c.get("doi_so", []))) for c in concepts] + list(MAY_CAP.items())
    gia = [dummy(k, n, True) for k, n in tat_ca if (k, n) not in co_neg]
    # p chỉ có mệnh đề -p (vd kết luận chỉ có luật lệ phủ định) cũng bị s(CASP) coi là không tồn tại khi hỏi p: thêm mệnh đề dương luôn sai
    gia += [dummy(k, n, False) for k, n in tat_ca if (k, n) not in co_pos and k != "ap_dung" and (k, n) not in co_pos]
    lines = [":- use_module(library(scasp)).", ":- dynamic " + ", ".join(preds) + ".",
             "% Sinh bởi src/typed_rules.py; mỗi luật lệ ghi '% <id> <nguon>' để truy căn cứ.", "",
             "% tiên đề (máy thêm): cấm thì không được", "-duoc(A, X) :- cam(A, X).", ""] + ["% -p luôn sai khi không có luật lệ đầu -p (máy thêm)"] + gia + [""]
    ap_dung = collections.OrderedDict()
    for r in rules:
        dau, than = phan_tich_luat(r)
        goc = list(than)
        them = list(than)
        if dau.loai == "atom" and not dau.neg and dau.term[0] == "f" and dau.term[1] == "duoc":
            them = them + [phan_tich(f"not cam({hang_chuoi(dau.term[2][0])}, {hang_chuoi(dau.term[2][1])})")]
        lines += [f"% {r['id']} {r['nguon']}", luat_chuoi(dau, them)]
        parts = r["nguon"].split(".")
        for i in range(2, len(parts) + 1):  # mọi tiền tố mã (D36, D36.K1, D36.K1.b): đơn vị con cũng làm ap_dung của đơn vị cha đúng
            x = ".".join(parts[:i])
            ap_dung.setdefault(x, []).append((r["id"], r["nguon"], goc))
    lines += ["", "% ap_dung(x): thân gốc của từng luật lệ của x và của đơn vị con (máy sinh)"]
    for x, bodies in ap_dung.items():
        for rid, nguon, b in bodies:
            lines += [f"% {rid} {nguon}", f"ap_dung({ma_don_vi(x)})" + (f" :- {', '.join(l.chuoi() for l in b)}." if b else ".")]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------------------------------------------------
# 5. Hỏi đáp
# ---------------------------------------------------------------------------------------------------------------------

def co_swipl():
    try:
        subprocess.run([SWIPL, "--version"], capture_output=True, check=True)
        return True
    except (OSError, subprocess.CalledProcessError):
        return False


def scasp_hoi(chuong_trinh, truy_van):
    """-> (True, mô hình [chuỗi]) | (False, []) | (None, đầu ra thô) khi đầu ra lạ. Chép ý answering.scasp_query để module này đứng riêng."""
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "q.pl"
        f.write_text(chuong_trinh, encoding="utf-8")
        goal = (f"consult('{f.as_posix()}'), (scasp({truy_van}, [model(M)]) -> (write('KQ:yes'), nl, forall(member(T, M), (print(T), nl))) "
                f"; (write('KQ:no'), nl)), halt")
        out = subprocess.run([SWIPL, "-q", "-g", goal, "-t", "halt(1)"], capture_output=True, text=True, encoding="utf-8").stdout
    lines = out.splitlines()
    marks = [i for i, x in enumerate(lines) if x.strip() in ("KQ:yes", "KQ:no")]
    if len(marks) != 1:
        return None, out
    i = marks[0]
    if lines[i].strip() == "KQ:no":
        return False, []
    return True, [x.strip() for x in lines[i + 1:] if x.strip()]


def kiem_du_kien(entry, concepts):
    """-> (danh sách dữ kiện Lit, [lỗi chữ]). Vị từ có trong concepts, đúng số đối số, không có p và -p cùng lúc, không có biến."""
    tab = bang_khai_niem(concepts)
    facts, loi = [], []
    for s in entry.get("su_kien") or []:
        try:
            l = phan_tich(s)
        except LoiCuPhap as e:
            loi.append(str(e))
            continue
        if l.loai != "atom" or l.naf:
            loi.append(f"dữ kiện phải là nguyên tử (có thể có '-'): {s!r}")
            continue
        name, _ = l.ten_so()
        if name in MAY_CAP:
            loi.append(f"dữ kiện không được dùng vị từ do máy cấp: {s!r}")
            continue
        sub = []
        kiem_nguyen_tu(l.term, tab, sub, cho_phep_bien=False)
        loi += [f"{s}: {m}" for m in sub]
        facts.append(l)
    pos = {hang_chuoi(l.term) for l in facts if not l.neg}
    for l in facts:
        if l.neg and hang_chuoi(l.term) in pos:
            loi.append(f"dữ kiện mâu thuẫn: {hang_chuoi(l.term)} và -{hang_chuoi(l.term)}")
    return facts, loi


def phu_dinh_phi(phi):
    return phi[1:].strip() if phi.strip().startswith("-") else "-" + phi.strip()


def _khop(mau, cu, bien):
    """Khớp một chiều hạng luật `mau` (có biến) với hạng đã cụ thể `cu`; cập nhật `bien` (dict) hoặc trả False."""
    if mau[0] == "v":
        if mau[1] in bien:
            return bien[mau[1]] == cu
        bien[mau[1]] = cu
        return True
    if mau[0] != cu[0] or mau[0] in ("c", "i") and mau[1] != cu[1]:
        return False
    if mau[0] == "f":
        if mau[1] != cu[1] or len(mau[2]) != len(cu[2]):
            return False
        return all(_khop(a, b, bien) for a, b in zip(mau[2], cu[2]))
    return True


def _thay(t, bien):
    if t[0] == "v":
        return bien.get(t[1], t)
    if t[0] == "f":
        return ("f", t[1], tuple(_thay(a, bien) for a in t[2]))
    return t


def _cu_the(t):
    return not hang_bien(t)


def luat_da_chay(rules, mo_hinh):
    """Luật lệ đã chạy trong mô hình: đầu và mọi literal dương của thân (kể cả '-p') khớp nguyên tử cụ thể trong mô hình, phép so sánh đúng
    khi đã có số, và mọi literal `not` đã cụ thể không nằm trong mô hình. Dòng mô hình có biến (not p(_1)...) bị bỏ qua."""
    atoms = set()
    for x in mo_hinh:
        try:
            l = phan_tich(x)
        except LoiCuPhap:
            continue
        if l.loai == "atom" and not l.naf and _cu_the(l.term):
            atoms.add((l.neg, l.term))
    out = []
    for r in rules:
        dau, than = phan_tich_luat(r)
        duong = [l for l in than if l.loai == "atom" and not l.naf]
        khac = [l for l in than if not (l.loai == "atom" and not l.naf)]

        def tim(i, bien):
            if i == len(duong):
                for l in khac:
                    if l.loai == "so_sanh":
                        a, b = _thay(l.trai, bien), _thay(l.phai, bien)
                        if a[0] == "i" and b[0] == "i" and not _so_sanh(l.op, a[1], b[1]):
                            return False
                    else:
                        t = _thay(l.term, bien)
                        if _cu_the(t) and (l.neg, t) in atoms:
                            return False
                return True
            for neg, t in atoms:
                if neg == duong[i].neg:
                    b2 = dict(bien)
                    if _khop(duong[i].term, t, b2) and tim(i + 1, b2):
                        return True
            return False

        for neg, t in atoms:
            if neg == dau.neg:
                b0 = {}
                if _khop(dau.term, t, b0) and tim(0, b0):
                    out.append(r)
                    break
        else:
            # ap_dung(x) máy sinh từ thân gốc của r mang nguồn của r: ap_dung(x) trong mô hình mà thân r đúng thì nguồn r là căn cứ
            parts = r["nguon"].split(".")
            if any((False, ("f", "ap_dung", (("c", ma_don_vi(".".join(parts[:i]))),))) in atoms for i in range(2, len(parts) + 1)) \
                    and tim(0, {}):
                out.append(r)
    return out


def _so_sanh(op, a, b):
    return {"#>=": a >= b, "#>": a > b, "#<": a < b, "#=<": a <= b, "#=": a == b, "#\\=": a != b}[op]


def tra_loi(chuong_trinh, rules, concepts, entry, hoi=scasp_hoi):
    """Một câu hỏi -> {"ket_qua": nhãn|"loi", "ly_do", "can_cu": [đơn vị]}. `hoi` thay được khi test."""
    phi = entry.get("phi")
    if phi is None:
        return {"ket_qua": "khong_tra_loi", "ly_do": "phi null: ngoài phạm vi bộ khái niệm", "can_cu": []}
    try:
        lphi = phan_tich(phi)
    except LoiCuPhap as e:
        return {"ket_qua": "loi", "ly_do": f"phi sai cú pháp: {e}", "can_cu": []}
    loi = []
    if lphi.loai != "atom" or lphi.naf:
        return {"ket_qua": "loi", "ly_do": f"phi phải là nguyên tử: {phi!r}", "can_cu": []}
    kiem_nguyen_tu(lphi.term, bang_khai_niem(concepts), loi, cho_phep_bien=False)
    if loi:
        return {"ket_qua": "loi", "ly_do": "phi: " + "; ".join(loi), "can_cu": []}
    facts, loi = kiem_du_kien(entry, concepts)
    if loi:
        return {"ket_qua": "loi", "ly_do": "dữ kiện: " + "; ".join(loi), "can_cu": []}
    prog = chuong_trinh + "\n% dữ kiện của câu hỏi\n" + "\n".join(f"{l.chuoi()}." for l in facts) + "\n"
    kq = {}
    for ten, q in (("pos", lphi.chuoi()), ("neg", phu_dinh_phi(lphi.chuoi()))):
        ok, mh = hoi(prog, q)
        if ok is None:
            return {"ket_qua": "loi", "ly_do": f"đầu ra s(CASP) lạ cho truy vấn {q}: {str(mh)[:120]!r}", "can_cu": []}
        kq[ten] = (ok, mh)

    def can_cu(mh):
        out = []
        for r in luat_da_chay(rules, mh):
            if r["nguon"] not in out:
                out.append(r["nguon"])
        return out
    p, n = kq["pos"][0], kq["neg"][0]
    if p and n:
        return {"ket_qua": "loi", "ly_do": "chứng minh được cả phi lẫn -phi", "can_cu": sorted(set(can_cu(kq["pos"][1]) + can_cu(kq["neg"][1])))}
    if p:
        return {"ket_qua": "ket_luan_duoc", "ly_do": "chứng minh được phi", "can_cu": can_cu(kq["pos"][1])}
    if n:
        return {"ket_qua": "bi_bac", "ly_do": "chứng minh được -phi", "can_cu": can_cu(kq["neg"][1])}
    return {"ket_qua": "chua_du_can_cu", "ly_do": "không chứng minh được phi lẫn -phi", "can_cu": []}


# ---------------------------------------------------------------------------------------------------------------------
# 6. Chấm
# ---------------------------------------------------------------------------------------------------------------------

def lien_quan(x, c):
    """Căn cứ in ra x khớp căn cứ chuẩn c chỉ khi đúng mã đơn vị (như src/answering.py), không nhận cha/con, để so được với điểm cũ."""
    return x == c


def cham(entries, ket_qua, chuan):
    """Chấm danh sách ket_qua (theo id) với chuẩn {id: {"dap_an", "can_cu"}}. -> (dòng từng câu, tổng kết dict)."""
    dong, dung, chat, in_ra, in_dung, nchuan = [], 0, 0, 0, 0, 0
    for e in entries:
        k, c = ket_qua[e["id"]], chuan.get(e["id"])
        if c is None:
            dong.append(f"{e['id']}: không có đáp án chuẩn trong bộ câu hỏi (không chấm)")
            continue
        nchuan += 1
        d = k["ket_qua"] == c["dap_an"]
        if c["dap_an"] in ("chua_du_can_cu", "khong_tra_loi"):
            ch = d
        else:
            ch = d and all(any(lien_quan(x, cc) for x in k["can_cu"]) for cc in c["can_cu"])
        dung += d
        chat += ch
        if k["can_cu"]:
            in_ra += len(k["can_cu"])
            in_dung += sum(1 for x in k["can_cu"] if any(lien_quan(x, cc) for cc in c["can_cu"]))
        dong.append(f"{e['id']}: chuẩn={c['dap_an']} ra={k['ket_qua']} {'ĐÚNG' if d else 'sai'}{'' if d == ch else ' (căn cứ thiếu)'} | "
                    f"căn cứ={k['can_cu']} | căn cứ chuẩn={c['can_cu']} | {k['ly_do']}")
    return dong, {"cham": nchuan, "dung": dung, "dung_chat": chat, "can_cu_in": in_ra, "can_cu_dung": in_dung}


def nap_chuan(path=CAU_HOI_MAC_DINH):
    return {q["id"]: {"dap_an": q["dap_an"], "can_cu": q["can_cu"]} for q in nap_json(path)["cau_hoi"]}


# ---------------------------------------------------------------------------------------------------------------------
# 7. Báo cáo và dòng lệnh
# ---------------------------------------------------------------------------------------------------------------------

def bao_cao_cong(kq, dieu):
    L = [f"cổng G1-G6, lát Điều {' '.join(dieu)}"]
    dem = collections.Counter(e["cong"] for e in kq["errors"])
    L.append("lỗi theo cổng: " + (", ".join(f"{k}={dem[k]}" for k in sorted(dem)) or "không có"))
    for e in sorted(kq["errors"], key=lambda e: (e["don_vi"], e["cong"])):
        L.append(f"  {e['cong']} {e['don_vi']}: {e['loi']}")
    L.append(f"đơn vị bị cô lập ({len(kq['co_lap'])}): {' '.join(sorted(kq['co_lap'])) or 'không'}")
    L.append(f"luật lệ vào chương trình: {len(kq['luat_tot'])}")
    for x, ids in sorted(kq["ap_dung_thieu"].items()):
        L.append(f"  CẢNH BÁO ap_dung({x}) không có định nghĩa (ngoại lệ không bao giờ áp dụng), dùng bởi {' '.join(ids)}")
    for m in kq["khai_niem"]:
        L.append(f"  KHÁI NIỆM {m}")
    L += [f"  ghi chú: {g}" for g in kq["ghi_chu"]]
    return L


def chay_ca_bo(thu_muc, dieu, doc=None):
    concepts, rules, kq_qt = nap_bo_luat(thu_muc)
    doc = doc or (rules[0]["nguon"].split(".")[0] if rules else DOC_MAC_DINH)
    units = nap_don_vi(doc)
    kq = chay_cong(concepts, rules, kq_qt, units, nap_canh_ngoai_le(doc), dieu)
    return concepts, kq


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(prog="typed_rules")
    sub = ap.add_subparsers(dest="lenh", required=True)
    a = sub.add_parser("kiem", help="chạy cổng G1-G6")
    a.add_argument("thu_muc")
    b = sub.add_parser("hoi", help="cổng + hỏi đáp + chấm")
    b.add_argument("thu_muc")
    b.add_argument("facts")
    b.add_argument("--cau_hoi", default=str(CAU_HOI_MAC_DINH))
    for p in (a, b):
        p.add_argument("--dieu", nargs="+", default=DIEU_MAC_DINH)
        p.add_argument("--ghi", default=None, help="ghi báo cáo chữ ra file này")
    args = ap.parse_args(argv)
    concepts, kq = chay_ca_bo(args.thu_muc, args.dieu)
    L = bao_cao_cong(kq, args.dieu)
    if args.lenh == "hoi":
        entries = nap_json(args.facts)
        if not co_swipl():
            L.append("BỎ QUA hỏi đáp: không có swipl")
        else:
            prog = dich_sang_scasp(concepts, kq["luat_tot"])
            kqs = {e["id"]: tra_loi(prog, kq["luat_tot"], concepts, e) for e in entries}
            dong, tk = cham(entries, kqs, nap_chuan(args.cau_hoi))
            L += ["", "hỏi đáp:"] + [f"  {x}" for x in dong]
            cx = f"{tk['can_cu_dung']}/{tk['can_cu_in']}" if tk["can_cu_in"] else "không có căn cứ in ra"
            L.append(f"đúng {tk['dung']}/{tk['cham']}; đúng chặt {tk['dung_chat']}/{tk['cham']}; độ chính xác căn cứ {cx}")
    text = "\n".join(L)
    print(text)
    if args.ghi:
        with open(args.ghi, "w", encoding="utf-8", newline="\n") as f:
            f.write(text + "\n")
    if args.lenh == "kiem" and (kq["errors"] or kq["khai_niem"]):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
