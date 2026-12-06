"""Bước B1 đến B3: hỏi đáp trên chương trình s(CASP) của 1.9 (thẻ docs/design/question_answering.md, duyệt 02/12, A87).

Chuỗi (mỗi câu hỏi một tình huống, một tệp, một tiến trình swipl; không cắt lát, A84):
  xuat-a  <W>  --dau-vao eval_input.jsonl   dựng hộp cát B1a (mệnh đề sang op, A, X) ở <W>/a
  (chạy `python -X utf8 -I src/sandbox_api.py <W>/a [--lan K]` rồi)
  xuat-b  <W>                               kiểm cổng B1a, dựng hộp cát B1b (điều kiện đúng) ở <W>/b
  (chạy `python -X utf8 -I src/sandbox_api.py <W>/b [--lan K]` rồi)
  chay    <W>  --ra eval_pred.jsonl         cổng B1b, B2 (s(CASP)), B3 (nhãn), ghi eval_pred.jsonl và traces/

LLM chỉ chọn trong tập đóng (mã ứng viên), không viết logic; nhãn do máy gán. Khi chạy trên bộ giấu thêm `--giau`: thư mục làm việc phải ở ngoài
repo, cache và `_usage.json` ghi vào $KLTN_HELDOUT_DIR (sandbox_api.heldout_dir); agent không đọc thư mục đó. Chữ prompt chưa được chủ đề tài duyệt
(PROMPT_SHA256 rỗng) thì `xuat-*` từ chối chạy. Chỉ dùng thư viện chuẩn."""
import argparse
import collections
import datetime
import hashlib
import itertools
import json
import os
import re
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I không tự thêm thư mục script
import concept_selection as cs  # noqa: E402
import pattern_selection as ps  # noqa: E402
import sandbox_api  # noqa: E402
import scasp_compile as sc  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
_COUNTER = itertools.count(1)  # tên tệp truy vấn duy nhất mỗi lần gọi (nhiều luồng cùng đích và dữ kiện không được ghi chung một tệp)
DOC = "BLLD_45-2019"
PL_SHA16 = "d6a20ca3853940c3"  # băm chương trình 1.9 sau dựng lại vòng 1 có phương án (c) (A99; trước đó 6a80dc744c711663, A83)
KB_DIR = ROOT / "data/processed/scasp_compile"
OPS = ["duoc", "-duoc", "phai", "-phai", "trang_thai", "muc", "khoang", "khong_co"]  # không có cam: cam không có phần bù nên không bao giờ ra bi_bac; "không được/bị cấm X" là -duoc (qua tiên đề)
K_A, K_X, K_COND = int(os.environ.get("KLTN_K_A", 10)), int(os.environ.get("KLTN_K_X", 15)), 20  # [thẻ] đặt trước, không chỉnh theo kết quả; KLTN_K_A/KLTN_K_X chỉ để THỬ (06/12), mặc định 10/15
K_XM = 5  # [THÊM, A99 vòng 1] số chỗ thêm cho đại lượng của mệnh đề `muc` khi câu hỏi có con số: kho X trộn hành vi (duoc/phai) và đại lượng (muc), 15 chỗ đầu hầu như toàn hành vi
N_A_PHO_BIEN = 2  # [THÊM] số chỗ trong K_A dành cho chủ thể hay gặp nhất của bảng mệnh đề (người sử dụng lao động 125, người lao động 90): tình huống nói "anh B" thì TF-IDF và embedding không đưa được "người lao động" lên
MAX_GOALS = 8  # [THÊM] số đích tối đa mỗi câu (mỗi đích hai truy vấn swipl)
HIEU_LUC_TU = datetime.date(2021, 1, 1)  # BLLĐ 2019 có hiệu lực
G_TIMEOUT = 150
KHUNG = ("ngày", "tuần", "tháng", "năm")
# Prompt (chữ do chủ đề tài duyệt 02/12, A89). Băm rỗng = chưa duyệt: `xuat-*` từ chối; băm lệch = chữ bị sửa: từ chối (sửa chữ thì nâng phiên bản và duyệt lại).
PROMPTS = {
    "a": {"path": ROOT / "src/prompts/question_translation.txt", "version": "dich-cau-hoi-1", "sha256": "f65ff90aef9f5df13ffd0aeb675043d6996bc4ae7b2a8d51881ff7269cb90696"},
    "b": {"path": ROOT / "src/prompts/condition_selection.txt", "version": "chon-dieu-kien-1", "sha256": "cfde006a4d960185644977dca6056b60cb80ea5292c8020069d024cb57e51ca4"},
}
SCHEMA_A = {"type": "object", "properties": {"op": {"type": "string", "enum": OPS}, "A": {"type": ["string", "null"]}, "X": {"type": ["string", "null"]}},
            "required": ["op", "A", "X"]}
SCHEMA_B = {"type": "object", "properties": {"dung": {"type": "array", "items": {"type": "string"}}}, "required": ["dung"]}


# ---------------------------------------------------------------------------------------------------------------------
# Kho tri thức: chương trình 1.9 và hai bảng của nó
# ---------------------------------------------------------------------------------------------------------------------

def parse_lit(lit):
    """'not cam(S,a,b)' -> (neg, pred, [a, b]) (bỏ đối số tình huống S đầu tiên)."""
    m = re.match(r"(not )?(-?\w+)\((.*)\)$", lit.strip())
    if not m:
        return None
    args = [a.strip() for a in re.split(r",(?![^()]*\))", m.group(3))]
    return bool(m.group(1)), m.group(2), args[1:]


class KB:
    def __init__(self, kb_dir=KB_DIR, check_hash=True):
        kb_dir = Path(kb_dir)
        pl = kb_dir / f"scasp_{DOC}.pl"
        self.pl_path = pl
        self.program = pl.read_text(encoding="utf-8")
        if check_hash and hashlib.sha256(pl.read_bytes()).hexdigest()[:16] != PL_SHA16:
            raise SystemExit(f"LỖI: băm chương trình {pl.name} lệch {PL_SHA16}; dừng (dựng lại 1.9 theo status.md)")
        self.noi_khop = os.environ.get("KLTN_NOI_KHOP", "")  # thử nghiệm nới khớp đầu (xem matching); rỗng = tắt
        self.atoms = {}
        for line in (kb_dir / f"scasp_atoms_{DOC}.jsonl").open(encoding="utf-8"):
            d = json.loads(line)
            self.atoms[d["atom"]] = d["khai_niem"]
        self.clauses = []
        for line in (kb_dir / f"scasp_clauses_{DOC}.jsonl").open(encoding="utf-8"):
            c = json.loads(line)
            _, pred, args = parse_lit(c["dau"])
            c["pred"], c["args"] = pred, args
            c["body"] = [parse_lit(x) for x in c["than"] if not x.startswith("tinh_huong")]
            self.clauses.append(c)
        self.by_head = collections.defaultdict(list)
        for c in self.clauses:
            self.by_head[(c["pred"],) + tuple(c["args"])].append(c)

    def units_of(self, atom):
        """Các đơn vị luật (don_vi) có atom này trong đầu hoặc thân mệnh đề (để bộ chấm biết đơn vị gold dùng khái niệm nào)."""
        if not hasattr(self, "_ui"):
            self._ui = collections.defaultdict(set)
            for c in self.clauses:
                for a in c["args"]:
                    self._ui[a].add(c["don_vi"])
                for _, _, args in c["body"]:
                    for a in args:
                        self._ui[a].add(c["don_vi"])
        return sorted(self._ui.get(atom, ()))

    def text(self, atom):
        return self.atoms.get(atom) or atom.replace("_", " ")

    # --- Kho ứng viên, gắn kiểu theo cách bảng mệnh đề dùng atom
    def pools(self):
        A, X = set(), set()
        for c in self.clauses:
            p, a = c["pred"], c["args"]
            if p in ("duoc", "phai", "-phai", "cam", "trang_thai"):
                A.add(a[0])
                X.add(a[1])
            elif p == "muc":
                X.add(a[0])
            elif p == "khoang":
                A.add(a[0])
        A.discard("moi_chu_the")
        return sorted(A), sorted(X)

    def pool_muc(self):
        """Đại lượng (X) của các mệnh đề `muc`: kho riêng để câu hỏi có con số luôn thấy vài đại lượng (K_XM)."""
        return sorted({c["args"][0] for c in self.clauses if c["pred"] == "muc"})

    # --- Chứng minh bằng Python (dùng cho can_cu và đối chiếu với s(CASP); KB một bước)
    def holds(self, pred, args, facts, depth=0):
        if depth > 6:
            return False
        if pred == "tinh_huong":
            return True
        if pred in ("dk", "thuc_hien", "ap_gia_dinh"):
            return (pred,) + tuple(args) in facts
        if any(self.body_holds(c, facts, depth + 1) for c in self.by_head.get((pred,) + tuple(args), [])):
            return True
        return pred == "-duoc" and self.holds("cam", args, facts, depth + 1)  # tiên đề: cấm thì không được

    def body_holds(self, clause, facts, depth=0):
        for neg, pred, args in clause["body"]:
            if self.holds(pred, args, facts, depth) == neg:
                return False
        return True

    def supporters(self, goal, facts):
        """Mệnh đề (đã được dữ kiện chứng minh thân) làm đích `goal` (chuỗi dạng pred(s1,a,b)) đúng: căn cứ của nhãn. -duoc đúng nhờ mệnh đề cam cùng X."""
        _, pred, args = parse_lit(goal)
        if pred == "-duoc":
            cands = [c for c in self.clauses if c["pred"] == "cam" and c["args"][1] == args[1]]
        else:
            cands = self.by_head.get((pred,) + tuple(args), [])
        return [c for c in cands if self.body_holds(c, facts)]

    def matching(self, op, A, X, _strict=False):
        """Mệnh đề có đầu khớp (op, A, X) (A, X rỗng = mọi giá trị); gồm cả mệnh đề phía bù (để biết "có đầu"); cam tính cả moi_chu_the."""
        own = {"duoc": ["duoc", "cam"], "-duoc": ["duoc", "cam"], "phai": ["phai", "-phai"], "-phai": ["phai", "-phai"], "cam": ["cam"],
               "trang_thai": ["trang_thai"], "muc": ["muc"], "khoang": ["khoang"]}.get(op, [])
        out = []
        for c in self.clauses:
            if c["pred"] not in own:
                continue
            a = c["args"]
            if op == "muc":
                ok = X is None or a[0] == X
            elif op == "khoang":
                ok = A is None or a[0] == A
            else:
                ok = (A is None or a[0] == A or (c["pred"] == "cam" and a[0] == "moi_chu_the")) and (X is None or a[1] == X)
            if ok:
                out.append(c)
        if not out and not _strict and self.noi_khop and A is not None and X is not None and op in ("duoc", "-duoc", "phai", "-phai", "cam", "trang_thai"):
            # THỬ NGHIỆM (06/12, chủ đề tài cho thử; mặc định TẮT): khớp chặt (op, A, X) ra rỗng thì nới. bo_A: bỏ A, giữ op và X.
            # bo_X8: bỏ X, giữ op và A, chỉ khi số mệnh đề khớp không quá MAX_GOALS (tránh tràn). Chưa phải quy tắc của dự án.
            if "bo_A" in self.noi_khop:
                out = self.matching(op, None, X, _strict=True)
            if not out and "bo_X8" in self.noi_khop:
                cand = self.matching(op, A, None, _strict=True)
                out = cand if len(cand) <= MAX_GOALS else []
        return out

    def goals(self, op, A, X):
        """[(phi, bù hoặc None, [mệnh đề đầu khớp])]; mỗi đích là một chuỗi s(CASP) với tình huống s1 (tối đa MAX_GOALS)."""
        pred_of = {"duoc": "duoc", "-duoc": "-duoc", "phai": "phai", "-phai": "-phai", "cam": "cam", "trang_thai": "trang_thai"}
        comp_of = {"duoc": "-duoc", "-duoc": "duoc", "phai": "-phai", "-phai": "phai"}
        seen, out = {}, []
        for c in self.matching(op, A, X):
            a = c["args"]
            if op in pred_of and c["pred"] in ("duoc", "phai", "-phai", "cam", "trang_thai"):
                key = (a[0], a[1])
                seen.setdefault(key, []).append(c)
        for (a0, a1), cls in sorted(seen.items()):
            head = pred_of[op]
            phi = f"{head}(s1,{a0},{a1})"
            comp = f"{comp_of[op]}(s1,{a0},{a1})" if op in comp_of else None
            out.append((phi, comp, cls))
        return out[:MAX_GOALS]

    # --- Danh sách điều kiện cho B1b (cách A, A86): thân luật cùng đầu, phía bù, thân ap_dung của ngoại lệ
    def conditions(self, op, A, X):
        cls = list(self.matching(op, A, X))
        comp = {"duoc": "cam", "-duoc": "cam", "phai": "-phai", "-phai": "phai"}.get(op)
        if comp:
            cls += [c for c in self.clauses if c["pred"] == comp and (X is None or c["args"][1] == X)]
        out = {}

        def add(pred, args):
            if pred == "dk":
                out[("dk", args[0])] = self.text(args[0])
            elif pred == "thuc_hien":
                out[("thuc_hien",) + tuple(args)] = f"{self.text(args[0])} đã làm: {self.text(args[1])}"

        ex = set()
        for c in cls:
            for neg, pred, args in c["body"]:
                add(pred, args)
                if pred == "ap_dung" and neg:
                    ex.add(args[0])
        for w in sorted(ex):
            for c in self.by_head.get(("ap_dung", w), []):
                for _, pred, args in c["body"]:
                    add(pred, args)
        return [(k, t) for k, t in sorted(out.items(), key=lambda kv: (kv[0], kv[1]))]


# ---------------------------------------------------------------------------------------------------------------------
# Lấy ứng viên: TF-IDF cộng embedding như 1.7 (A85); mã ngắn A1.., X1.. để LLM không thấy tên atom
# ---------------------------------------------------------------------------------------------------------------------

def norm_text(s):
    return re.sub(r"[^\w\s%]", " ", s.lower()).split()


def retrieve(kb, pool, query, k, emb=None):
    """k atom: xen kẽ danh sách TF-IDF và danh sách cosine embedding (nếu có), bỏ trùng, tất định."""
    if not pool:
        return []
    texts = {a: " ".join(norm_text(kb.text(a))) for a in pool}
    lex = cs.Lexical(sorted(set(texts.values())))
    by_text = collections.defaultdict(list)
    for a, t in texts.items():
        by_text[t].append(a)
    q = " ".join(norm_text(query))
    r_lex = [a for _, t in lex.top(q, k * 2, 0.0) for a in sorted(by_text[t])]
    r_emb = []
    if emb is not None:
        qv = emb.unit(query)
        if qv is not None:
            sc_ = []
            for a, t in texts.items():
                u = emb.unit(kb.text(a))
                if u is not None:
                    sc_.append((sum(x * y for x, y in zip(qv, u)), a))
            r_emb = [a for _, a in sorted(sc_, key=lambda x: (-x[0], x[1]))[: k * 2]]
    out = []
    for i in range(max(len(r_lex), len(r_emb))):
        for lst in (r_lex, r_emb):
            if i < len(lst) and lst[i] not in out:
                out.append(lst[i])
    return out[:k]


# ---------------------------------------------------------------------------------------------------------------------
# B1a / B1b: dựng lô, cổng hình dạng
# ---------------------------------------------------------------------------------------------------------------------

def build_b1a_user(row, kb, poolA, poolX, emb=None, poolM=None):
    q = row["tinh_huong"] + " " + row["menh_de"]
    freq = collections.Counter(c["args"][0] for c in kb.clauses if c["pred"] in ("duoc", "phai", "-phai", "cam", "trang_thai") and c["args"][0] != "moi_chu_the")
    common = [a for a, _ in sorted(freq.items(), key=lambda kv: (-kv[1], kv[0])) if a in poolA][:N_A_PHO_BIEN]
    ca = retrieve(kb, poolA, q, K_A - N_A_PHO_BIEN, emb)
    ca += [a for a in common if a not in ca]
    cx = retrieve(kb, poolX, row["menh_de"], K_X, emb)  # A99 R2.3: X lấy theo MỆNH ĐỀ cần kiểm (tình huống kể chuyện làm loãng); A vẫn theo tình huống + mệnh đề
    if poolM and has_number(row["menh_de"]):  # câu về số: thêm đại lượng gần nhất của `muc` (cùng danh sách ung_vien_X, chữ lời nhắc không đổi)
        cx += [a for a in retrieve(kb, poolM, row["menh_de"], K_XM, emb) if a not in cx]
    amap = {f"A{i + 1}": a for i, a in enumerate(ca)}
    xmap = {f"X{i + 1}": a for i, a in enumerate(cx)}
    user = {"tinh_huong": row["tinh_huong"], "menh_de": row["menh_de"],
            "ung_vien_A": [{"ma": m, "chu": kb.text(a)} for m, a in amap.items()],
            "ung_vien_X": [{"ma": m, "chu": kb.text(a)} for m, a in xmap.items()]}
    return json.dumps(user, ensure_ascii=False, indent=1), {"A": amap, "X": xmap}


def has_number(text):
    return re.search(r"\d", text) is not None


def gate_b1a(out, maps, menh_de):
    """Lỗi hình dạng của đầu ra B1a (chuỗi mã lỗi hoặc None). Không kiểm nghĩa."""
    if not isinstance(out, dict) or set(out) != {"op", "A", "X"}:
        return "khuon"
    op, a, x = out["op"], out["A"], out["X"]
    if op not in OPS:
        return "op_ngoai_tap"
    if a is not None and a not in maps["A"]:
        return "ma_A_ngoai_tap"
    if x is not None and x not in maps["X"]:
        return "ma_X_ngoai_tap"
    if op == "khong_co" and (a is not None or x is not None):
        return "khong_co_kem_ma"
    if op in ("muc", "khoang") and not has_number(menh_de):
        return "thieu_so"
    return None


def gate_b1b(out, codes):
    if not isinstance(out, dict) or set(out) != {"dung"} or not isinstance(out["dung"], list):
        return "khuon"
    if any(not isinstance(c, str) or c not in codes for c in out["dung"]):
        return "ma_ngoai_tap"
    if len(set(out["dung"])) != len(out["dung"]):
        return "trung"
    return None


# ---------------------------------------------------------------------------------------------------------------------
# B2: chạy s(CASP) (mỗi truy vấn một tệp và một tiến trình swipl, A33, L-029)
# ---------------------------------------------------------------------------------------------------------------------

def fact_lines(facts):
    lines = ["tinh_huong(s1)."]
    for f in sorted(facts):
        lines.append(f"{f[0]}(s1," + ",".join(f[1:]) + ").")
    return lines


def prove_swipl(program_path, facts, goal, workdir, timeout=G_TIMEOUT):
    """True/False, hoặc None nếu hết giờ/lỗi. Một tệp một tiến trình, tên tệp duy nhất mỗi lần gọi; xoá tệp sau khi chạy."""
    f = Path(workdir) / f"q_{next(_COUNTER)}.pl"
    f.write_text(Path(program_path).read_text(encoding="utf-8") + "\n% --- dữ kiện của tình huống ---\n" + "\n".join(fact_lines(facts)) + "\n", encoding="utf-8")
    g = f"findall(M,scasp(({goal}),[model(M)]),Ms), length(Ms,Nn), format('KQ:~w~n',[Nn]), halt"
    try:
        out, _ = sc.swipl_run(f, g, timeout=timeout)
    except Exception:
        return None
    finally:
        f.unlink(missing_ok=True)
    m = re.search(r"KQ:(\d+)", out)
    return (int(m.group(1)) > 0) if m else None


NUM_RE = re.compile(r"(?<![\w.,])(\d{1,3}(?:\.\d{3})+|\d+,\d+|\d+\.\d+|\d+)(?![\w])\s*(%|phần trăm)?")
REF_WORDS = ("điều", "khoản", "điểm", "mục", "chương")


def parse_numbers(text):
    """Mọi con số trong mệnh đề (regex; LLM không chép số), bỏ số dẫn chiếu ("Điều 105", "năm 2021"). Mỗi mục: số v, đơn vị, cụm so sánh gần nó, khung thời gian."""
    t = text.lower()
    out = []
    for m in NUM_RE.finditer(t):
        raw = m.group(1)
        prev = re.findall(r"[^\W\d_]+", t[:m.start()])[-1:] or [""]
        if prev[0] in REF_WORDS or (prev[0] == "năm" and len(raw) >= 4):
            continue
        if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", raw):
            v = float(raw.replace(".", ""))
        else:
            v = float(raw.replace(",", "."))
        if m.group(2):
            unit = "%"
        else:
            mu = re.match(r"\s*([^\W\d_]+)", t[m.end():])
            unit = mu.group(1) if mu else ""
        cmp_op, best = None, 0
        for phrase, op in ps.COMPARATORS.items():
            i = t.find(phrase)
            if i >= 0 and len(phrase) > best and (abs(i - m.start()) <= 30 or abs(i - m.end()) <= 30):
                cmp_op, best = op, len(phrase)
        rest = t[:m.start()] + " " + t[m.end() + len(unit):] if unit and unit != "%" and t[m.end():].lstrip().startswith(unit) else t  # "45 ngày": ngày là đơn vị, không phải khung
        out.append({"v": v, "unit": unit, "cmp": cmp_op, "khung": [k for k in KHUNG if k in rest]})
    return out


def unit_match(stmt_unit, clause_unit_text):
    return not stmt_unit or (bool(clause_unit_text) and (clause_unit_text.startswith(stmt_unit) or stmt_unit.startswith(clause_unit_text)))


def clause_unit(kb, atom, n):
    tx = kb.text(atom)
    ns = str(int(n)) if float(n) == int(float(n)) else str(n)
    if tx.startswith(ns):  # "30%" là đơn vị của mệnh đề: bỏ chữ N đứng đầu (3/43 mệnh đề, L-026)
        tx = tx[len(ns):].strip()
    return tx.lower()


def compare(v, op, n):
    return {"<=": v <= n, ">=": v >= n, "=": v == n}[op]


def numeric(kb, op, A, X, text, facts, prove):
    """Câu về số (thẻ, "Câu về số"). -> (nhan, ly_do, [mệnh đề đã dùng]). prove(goal) cho biết thân mệnh đề được chứng minh."""
    cands = parse_numbers(text)
    if not cands:
        return "chua_du_can_cu", "khong_co_so", []
    cl = kb.matching("khoang", A, None) if op == "khoang" else kb.matching("muc", None, X)
    utext = (lambda c: kb.text(c["args"][3]).lower()) if op == "khoang" else (lambda c: clause_unit(kb, c["args"][3], c["args"][2]))
    ok_units = [pn for pn in cands if any(unit_match(pn["unit"], utext(c)) for c in cl)]  # chọn con số có đơn vị khớp đơn vị của mệnh đề
    if len(ok_units) > 1:
        return "chua_du_can_cu", "nhieu_so", []
    if not ok_units:
        return "chua_du_can_cu", "don_vi_khong_khop", []
    pn = ok_units[0]
    cl = [c for c in cl if unit_match(pn["unit"], utext(c))]
    if op == "khoang":
        c = cl[0]
        lo, hi, bien = float(c["args"][1]), float(c["args"][2]), c["args"][4]
        inside = lo <= pn["v"] <= hi and (bien == "dong" or pn["v"] < hi)
        return ("ket_luan_duoc" if inside else "bi_bac"), "khoang_mot_truong_hop", [c]
    if pn["khung"]:
        cl = [c for c in cl if c["args"][4] == "khong" or any(k in kb.text(c["args"][4]) for k in pn["khung"])]  # T trống: không đặt khung
    if not cl:
        return "chua_du_can_cu", "khong_co_muc_khop", []
    if pn["cmp"] in ("<=", ">="):  # câu về MỨC TRẦN: so cả dấu lẫn số
        hit = [c for c in cl if c["args"][1].strip("'") == pn["cmp"] and float(c["args"][2]) == pn["v"]]
        return ("ket_luan_duoc", "muc_tran", hit) if hit else ("bi_bac", "muc_tran", cl)
    app = [c for c in cl if prove(c["dau"].replace("(S,", "(s1,", 1))]  # MỘT TRƯỜNG HỢP: thân phải được dữ kiện chứng minh
    if not app:
        return "chua_du_can_cu", "than_chua_du", cl
    ok = [compare(pn["v"], c["args"][1].strip("'"), float(c["args"][2])) for c in app]
    ly = "khung_khong_ro" if (len({c["args"][4] for c in app}) > 1 and not pn["khung"]) else ""
    if all(ok):
        strict = pn["cmp"] is None and all(pn["v"] != float(c["args"][2]) for c in app)
        return "ket_luan_duoc", ("so_nhap_nhang" if strict else ly), app
    return "bi_bac", ly, [c for c, o in zip(app, ok) if not o]


def answer(kb, row, b1a, amap, xmap, cond_map, dung, prove, today=None, hoan_tat=True):
    r = _answer(kb, row, b1a, amap, xmap, cond_map, dung, prove, today, hoan_tat)
    if r["nhan"] in ("ket_luan_duoc", "bi_bac") and not r["can_cu"]:
        return {**r, "nhan": "loi", "ly_do": "can_cu_rong"}  # không truy được căn cứ (thẻ): lệch giữa s(CASP) và bản mô phỏng Python
    return r


def _answer(kb, row, b1a, amap, xmap, cond_map, dung, prove, today=None, hoan_tat=True):
    """B2 + B3 cho một câu. b1a = dict {op, A, X} đã qua cổng; amap/xmap mã -> atom; dung = tập mã điều kiện B1b chọn. -> dict kết quả.
    hoan_tat (P4, A99): quy tắc có điều kiện được hiểu là "khi và chỉ khi" (hoàn tất phủ định): đích dương không chứng minh được, phía bù cũng không,
    mà có mệnh đề dương (duoc/phai) khớp đầu, thì phía dương không đúng (nhãn bi_bac cho câu duoc/phai, ket_luan_duoc cho câu -duoc/-phai), căn cứ là các mệnh đề dương đó."""
    today = today or datetime.date.today()
    A = amap.get(b1a["A"]) if b1a["A"] else None
    X = xmap.get(b1a["X"]) if b1a["X"] else None
    op = b1a["op"]
    r = {"mid": row["mid"], "op": op, "A": A, "X": X, "nhan": None, "can_cu": [], "ly_do": ""}
    ngay = row.get("ngay_hoi")
    d = datetime.date.fromisoformat(ngay) if ngay else today
    r["ngay_dung"] = d.isoformat()
    if op == "khong_co":
        return {**r, "nhan": "khong_tra_loi", "ly_do": "b1_khong_co"}
    if d < HIEU_LUC_TU:
        return {**r, "nhan": "khong_tra_loi", "ly_do": "truoc_hieu_luc"}
    if (A is None) if op == "khoang" else (X is None):
        return {**r, "nhan": "khong_tra_loi", "ly_do": "thieu_A" if op == "khoang" else "thieu_X"}  # thiếu khái niệm: không hỏi mọi mệnh đề cùng toán tử
    if not kb.matching(op, A, X):
        return {**r, "nhan": "khong_tra_loi", "ly_do": "khong_co_dau"}
    facts = {cond_map[c] for c in dung}
    if op in ("muc", "khoang"):
        nhan, ly, used = numeric(kb, op, A, X, row["menh_de"], facts, lambda g: prove(facts, g))
        return {**r, "nhan": nhan, "ly_do": ly, "can_cu": sorted({c["don_vi"] for c in used})}
    goals = kb.goals(op, A, X)
    phi_ok, comp_ok, used_phi, used_comp, loi = False, False, [], [], ""
    for phi, comp, cls in goals:
        res = prove(facts, phi)
        rc = prove(facts, comp) if comp else False
        if res is None or rc is None:
            loi = "het_gio"
            continue
        if res:
            phi_ok = True
            used_phi += kb.supporters(phi, facts)
        if rc:
            comp_ok = True
            used_comp += kb.supporters(comp, facts)
    if phi_ok and comp_ok:
        return {**r, "nhan": "loi", "ly_do": "xung_dot"}
    if loi and not (phi_ok or comp_ok):
        return {**r, "nhan": "loi", "ly_do": loi}
    if phi_ok:
        return {**r, "nhan": "ket_luan_duoc", "can_cu": sorted({c["don_vi"] for c in used_phi})}
    if comp_ok:
        return {**r, "nhan": "bi_bac", "can_cu": sorted({c["don_vi"] for c in used_comp})}
    pos = {"duoc": "duoc", "-duoc": "duoc", "phai": "phai", "-phai": "phai"}.get(op)
    cls = [c for _, _, cs_ in goals for c in cs_ if c["pred"] == pos] if pos else []
    if hoan_tat and cls and not loi:
        return {**r, "nhan": "bi_bac" if op in ("duoc", "phai") else "ket_luan_duoc", "ly_do": "hoan_tat", "can_cu": sorted({c["don_vi"] for c in cls})}
    return {**r, "nhan": "chua_du_can_cu", "ly_do": "than_chua_du"}


def back_translate(kb, res, facts_txt):
    """Dịch ngược tiếng Việt của đích và dữ kiện, để chủ đề tài đọc (AGENT_RULES 5.6)."""
    a = kb.text(res["A"]) if res.get("A") else "(mọi chủ thể)"
    x = kb.text(res["X"]) if res.get("X") else "(không rõ)"
    return f"[{res['op']}] [{a}] / [{x}]; dữ kiện được nêu: " + ("; ".join(facts_txt) if facts_txt else "(không)")


# ---------------------------------------------------------------------------------------------------------------------
# Giao diện dòng lệnh: xuat-a, xuat-b, chay
# ---------------------------------------------------------------------------------------------------------------------

def need_outside_repo(path, giau):
    p = Path(path).resolve()
    if p == ROOT or ROOT in p.parents:
        raise SystemExit(f"LỖI: {p} nằm trong repo; thư mục làm việc của hỏi đáp phải ở ngoài repo (bộ giấu không được lọt vào git)")
    if giau:
        try:
            h = sandbox_api.heldout_dir(p)  # KLTN_HELDOUT_DIR; ném HeldoutRefused nếu lệch
        except sandbox_api.HeldoutRefused as e:
            raise SystemExit(str(e))
        if p != h and h not in p.parents:
            raise SystemExit(f"LỖI: chạy bộ giấu thì {p} phải nằm trong {h} ($KLTN_HELDOUT_DIR), để đổi máy chỉ chép một thư mục")
    return p


def prompt_bytes(which, allow_unapproved=False):
    pr = PROMPTS[which]
    if not pr["path"].exists():
        raise SystemExit(f"LỖI: chưa có {pr['path']}")
    b = pr["path"].read_bytes()
    if not allow_unapproved:
        if not pr["sha256"]:
            raise SystemExit(f"LỖI: prompt {pr['version']} chưa được chủ đề tài duyệt (PROMPT_SHA256 rỗng); dừng, không gọi API")
        if hashlib.sha256(b).hexdigest() != pr["sha256"]:
            raise SystemExit(f"LỖI: sha256 của {pr['path'].name} lệch bản đã duyệt; sửa chữ thì phải nâng phiên bản và duyệt lại")
    return b


def write_box(d, which, lots, mapping, giau, allow_unapproved=False, lan=None, extra=None):
    d = Path(d)
    if (d / "lo").exists() and any((d / "lo").iterdir()):
        raise SystemExit(f"LỖI: {d} đã có lô; không ghi đè")
    (d / "lo").mkdir(parents=True, exist_ok=True)
    (d / "system.txt").write_bytes(prompt_bytes(which, allow_unapproved))
    (d / "schema.json").write_text(json.dumps(SCHEMA_A if which == "a" else SCHEMA_B, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    (d / "cau_hinh.json").write_text(json.dumps({"model": ps.api_model(), "effort": "khong_co", "nhiet_do": 0, "heldout": bool(giau), "lan": lan,
                                                  "prompt_version": PROMPTS[which]["version"], **(extra or {})}, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    for n, user in enumerate(lots, 1):
        (d / "lo" / f"{n:03d}.json").write_text(user + "\n", encoding="utf-8", newline="\n")
    (d / "ban_do.json").write_text(json.dumps(mapping, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def read_rows(path):
    rows = [json.loads(x) for x in Path(path).open(encoding="utf-8") if x.strip()]
    for r in rows:
        if not all(k in r for k in ("mid", "tinh_huong", "menh_de")):
            raise SystemExit("LỖI: eval_input.jsonl thiếu mid/tinh_huong/menh_de")
    return rows


def load_emb(W, fetch=cs.fetch_ckey):
    """Embedding cộng như 1.7 (A85): vector chữ khái niệm đọc (chỉ đọc) từ cache có sẵn của repo; vector chữ câu hỏi ghi vào <W>/embeddings (ngoài repo,
    không bao giờ vào data/llm_cache/embeddings/ của repo, vì file đó được git theo dõi)."""
    base = cs.Embeddings()
    emb = cs.Embeddings(path=Path(W) / "embeddings" / cs.EMBED_PATH.name, fetch=fetch)
    emb.vec.update(base.vec)
    return emb


def cmd_xuat_a(args, kb=None, emb="auto", allow_unapproved=False):
    W = need_outside_repo(args.thu_muc, args.giau)
    rows = read_rows(args.dau_vao)
    bo_ngay = bool(getattr(args, "bo_ngay_hoi", False))
    if bo_ngay:  # coi mọi ngay_hoi là null (= ngày chạy): KB chỉ có BLLĐ 2019; B2 chỉ chặn ngày < 2021-01-01 (khong_tra_loi/truoc_hieu_luc), bỏ ngày thì không chặn (A91)
        rows = [{**r, "ngay_hoi": None} for r in rows]
    kb = kb or KB()
    poolA, poolX = kb.pools()
    if emb == "auto":
        emb = None if args.khong_embedding else load_emb(W)
        if emb is not None:
            emb.ensure(sorted({kb.text(a) for a in poolA + poolX} | {r["tinh_huong"] + " " + r["menh_de"] for r in rows}))
    lots, mapping = [], {}
    for n, row in enumerate(rows, 1):
        user, maps = build_b1a_user(row, kb, poolA, poolX, emb, kb.pool_muc())
        lots.append(user)
        mapping[f"{n:03d}"] = {"mid": row["mid"], **maps}
    write_box(W / "a", "a", lots, mapping, args.giau, allow_unapproved, lan=args.lan, extra={"bo_ngay_hoi": bo_ngay})
    (W / "eval_input.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8", newline="\n")
    lan_opt = f" --lan {args.lan}" if args.lan else ""
    print(f"đã dựng {len(lots)} lô B1a ở {W / 'a'}; chạy: python -X utf8 -I src/sandbox_api.py {W / 'a'}{lan_opt}  (MỘT thư mục <W> cho MỖI lần chạy lặp; --lan K đổi khoá cache, không có nó thì lần chạy 2 chỉ phát lại lần 1)")


def cmd_xuat_b(args, kb=None, allow_unapproved=False):
    W = need_outside_repo(args.thu_muc, args.giau)
    kb = kb or KB()
    rows = {r["mid"]: r for r in read_rows(W / "eval_input.jsonl")}
    amap = json.loads((W / "a/ban_do.json").read_text(encoding="utf-8"))
    lan = json.loads((W / "a/cau_hinh.json").read_text(encoding="utf-8")).get("lan")
    lots, mapping, early = [], {}, {}
    for n, info in sorted(amap.items()):
        f = W / "a/out" / f"{n}.json"
        row = rows[info["mid"]]
        if not f.exists():
            early[info["mid"]] = {"loi": "thieu_dau_ra_b1a"}
            continue
        out = json.loads(f.read_text(encoding="utf-8"))
        err = gate_b1a(out, info, row["menh_de"])
        if err:
            early[info["mid"]] = {"loi": "cong_b1a:" + err}
            continue
        A = info["A"].get(out["A"]) if out["A"] else None
        X = info["X"].get(out["X"]) if out["X"] else None
        early[info["mid"]] = {"b1a": out}
        if out["op"] == "khong_co" or ((A is None) if out["op"] == "khoang" else (X is None)) or not kb.matching(out["op"], A, X):
            continue
        conds = kb.conditions(out["op"], A, X)
        for k in range(0, len(conds), K_COND):  # luật chia (AGENT_RULES 4.4): danh sách dài hơn K thì nhiều lời gọi độc lập
            chunk = conds[k:k + K_COND]
            codes = {f"D{i + 1}": list(key) for i, (key, _) in enumerate(chunk)}
            user = {"tinh_huong": row["tinh_huong"], "dieu_kien": [{"ma": f"D{i + 1}", "chu": t} for i, (_, t) in enumerate(chunk)]}
            lots.append(json.dumps(user, ensure_ascii=False, indent=1))
            mapping[f"{len(lots):03d}"] = {"mid": info["mid"], "ma": codes}
    (W / "ket_qua_a.json").write_text(json.dumps(early, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    if lots:
        write_box(W / "b", "b", lots, mapping, args.giau, allow_unapproved, lan=lan)
        print(f"đã dựng {len(lots)} lô B1b ở {W / 'b'}; chạy: python -X utf8 -I src/sandbox_api.py {W / 'b'}" + (f" --lan {lan}" if lan else ""))
    else:
        print("không có lô B1b nào cần gọi")


def cmd_chay(args, kb=None, prove=None):
    W = need_outside_repo(args.thu_muc, args.giau)
    kb = kb or KB()
    rows = {r["mid"]: r for r in read_rows(W / "eval_input.jsonl")}
    early = json.loads((W / "ket_qua_a.json").read_text(encoding="utf-8"))
    amap = json.loads((W / "a/ban_do.json").read_text(encoding="utf-8"))
    by_mid = {v["mid"]: v for v in amap.values()}
    bmap = json.loads((W / "b/ban_do.json").read_text(encoding="utf-8")) if (W / "b/ban_do.json").exists() else {}
    acfg = json.loads((W / "a/cau_hinh.json").read_text(encoding="utf-8"))
    lan, bo_ngay = acfg.get("lan"), bool(acfg.get("bo_ngay_hoi"))
    if bmap and json.loads((W / "b/cau_hinh.json").read_text(encoding="utf-8")).get("lan") != lan:
        raise SystemExit("LỖI: nhãn lần chạy (lan) của hộp cát a và b lệch nhau; một <W> cho một lần chạy")
    dung = collections.defaultdict(list)  # mid -> [khoá điều kiện]
    bad_b = {}
    for n, info in sorted(bmap.items()):
        f = W / "b/out" / f"{n}.json"
        if not f.exists():
            bad_b[info["mid"]] = "thieu_dau_ra_b1b"
            continue
        out = json.loads(f.read_text(encoding="utf-8"))
        err = gate_b1b(out, info["ma"])
        if err:
            bad_b[info["mid"]] = "cong_b1b:" + err
            continue
        dung[info["mid"]] += [tuple(info["ma"][c]) for c in out["dung"]]
    tmpdir = tempfile.TemporaryDirectory(prefix="qa_")
    work = Path(tmpdir.name)
    if prove is None:
        def prove(facts, goal):
            return prove_swipl(kb.pl_path, facts, goal, work)
    (W / "traces").mkdir(exist_ok=True)

    def one(mid):
        row, e = rows[mid], early[mid]
        if "loi" in e:
            return {"mid": mid, "nhan": "loi", "can_cu": [], "ly_do": e["loi"]}, {"mid": mid, "ly_do": e["loi"]}
        if mid in bad_b:
            return {"mid": mid, "nhan": "loi", "can_cu": [], "ly_do": bad_b[mid]}, {"mid": mid, "ly_do": bad_b[mid]}
        info = by_mid[mid]
        facts = {k for k in dung.get(mid, [])}
        facts = {(k[0],) + tuple(k[1:]) for k in facts}
        cond_map = {f"c{i}": k for i, k in enumerate(sorted(facts))}
        res = answer(kb, row, e["b1a"], info["A"], info["X"], cond_map, list(cond_map), prove, hoan_tat=not getattr(args, "khong_hoan_tat", False))
        facts_txt = [kb.text(k[1]) if k[0] == "dk" else f"{kb.text(k[1])} đã làm: {kb.text(k[2])}" for k in sorted(facts)]
        cand = lambda mp: {m: {"atom": a, "chu": kb.text(a), "don_vi": kb.units_of(a)} for m, a in mp.items()}  # noqa: E731
        trace = {**res, "lan": lan, "ung_vien_A": cand(info["A"]), "ung_vien_X": cand(info["X"]),
                 "b1a": e["b1a"], "dung": [list(k) for k in sorted(facts)], "dich_nguoc": back_translate(kb, res, facts_txt),
                 "dau_khop": sorted({c["don_vi"] for c in kb.matching(res["op"], res["A"], res["X"])}) if res["op"] != "khong_co" else []}
        return {"mid": mid, "nhan": res["nhan"], "can_cu": res["can_cu"], "ly_do": res["ly_do"]}, trace

    try:
        with ThreadPoolExecutor(max_workers=args.song_song) as ex:
            results = list(ex.map(one, sorted(rows)))
    finally:
        tmpdir.cleanup()
    with (W / args.ra).open("w", encoding="utf-8", newline="\n") as fo:
        for pred, trace in results:
            (W / "traces" / f"{pred['mid']}.json").write_text(json.dumps(trace, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
            fo.write(json.dumps({**pred, "lan": lan, "bo_ngay_hoi": bo_ngay, "trace": f"traces/{pred['mid']}.json"}, ensure_ascii=False) + "\n")
    cnt = collections.Counter(p["nhan"] for p, _ in results)
    print("nhãn:", dict(cnt), "| ghi", W / args.ra)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="lenh", required=True)
    for name in ("xuat-a", "xuat-b", "chay"):
        p = sub.add_parser(name)
        p.add_argument("thu_muc", help="thư mục làm việc <W> NGOÀI repo")
        p.add_argument("--giau", action="store_true", help="chạy bộ giấu: cache/usage ghi vào $KLTN_HELDOUT_DIR")
        if name == "xuat-a":
            p.add_argument("--dau-vao", required=True, help="eval_input.jsonl")
            p.add_argument("--khong-embedding", action="store_true", help="chỉ TF-IDF (không gọi embedding)")
            p.add_argument("--bo-ngay-hoi", action="store_true", help="coi mọi ngay_hoi là null (= ngày chạy); ghi vào cau_hinh.json và eval_pred")
            p.add_argument("--lan", type=int, default=None, help="lần chạy lặp K (1, 2, 3): chạy sandbox_api với cùng --lan K; ghi vào cau_hinh.json và eval_pred")
        if name == "chay":
            p.add_argument("--ra", default="eval_pred.jsonl")
            p.add_argument("--song-song", type=int, default=4)
            p.add_argument("--khong-hoan-tat", action="store_true", help="tắt hoàn tất phủ định (P4) để đo riêng phần tăng của nó trên cùng đầu ra B1")
    args = ap.parse_args(argv)
    {"xuat-a": cmd_xuat_a, "xuat-b": cmd_xuat_b, "chay": cmd_chay}[args.lenh](args)


if __name__ == "__main__":
    main()
