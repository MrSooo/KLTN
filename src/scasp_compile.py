"""Bước 1.9: biên dịch luật lệ trung gian của 1.8 sang s(CASP) (máy, không LLM). Thẻ: docs/design/scasp_compile.md (A83).

Chạy: python -X utf8 -I src/scasp_compile.py chay [--doc BLLD_45-2019]
Đầu vào: data/processed/rule_assembly (1.8), exceptions_general (1.5), graph_edges (refers_to), graph_nodes (hiệu lực).
Đầu ra: data/processed/scasp_compile/scasp_<doc>.pl, scasp_atoms_<doc>.jsonl, scasp_clauses_<doc>.jsonl; báo cáo ở docs/run_reports/scasp_compile/.
"""
import argparse
import collections
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DOC = "BLLD_45-2019"
IN_DIR = ROOT / "data/processed/rule_assembly"
OUT_DIR = ROOT / "data/processed/scasp_compile"
REPORT_DIR = ROOT / "docs/run_reports/scasp_compile"
SWIPL = "C:/Program Files/swipl/bin/swipl" if sys.platform == "win32" else "swipl"

MAX_ATOM = 40
STOP_DROPPED_RATE = 0.05
G5_TIMEOUT = 150
G5_WORKERS = 6
# Từ dành riêng của Prolog/s(CASP) và tên vị từ của chương trình: atom khái niệm trùng thì thêm tiền tố k_ (G6).
RESERVED = frozenset("""not is mod rem div xor abs min max true false fail dynamic discontiguous table module initialization use_module
tinh_huong dk thuc_hien ap_gia_dinh ap_dung duoc phai cam muc khoang trang_thai moi_chu_the khong dong nua_mo""".split())
PRED_ORDER = ["duoc", "phai", "-phai", "cam", "trang_thai", "muc", "khoang", "ap_dung"]
DYNAMIC = "tinh_huong/1, dk/2, thuc_hien/3, ap_gia_dinh/2, duoc/3, phai/3, cam/3, trang_thai/3, muc/6, khoang/6, ap_dung/2"
AXIOM = "-duoc(S,A,X) :- tinh_huong(S), cam(S,A,X)."
KIEU = {"[]": "dong", "[)": "nua_mo"}


# ---------------------------------------------------------------------------------------------------------------------
# Atom và mã đơn vị
# ---------------------------------------------------------------------------------------------------------------------

def slug(text):
    """Chữ tiếng Việt sang [a-z0-9_]. đ/Đ ánh xạ riêng vì NFD không tách."""
    s = text.strip().lower().replace("đ", "d")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")


def safe_tail(atom):
    """s(CASP) coi atom kết thúc bằng _<số> (vd s_12, k_30, a_1) như biến đã đánh số: truy vấn trên nó luôn sai. Đo thật 02/12: thêm hậu tố chữ."""
    return atom + "x" if re.search(r"_\d+$", atom) else atom


class Atoms:
    """Bảng khái niệm (chữ chuẩn hóa) -> atom, hai chiều. Quy tắc 2 của thẻ: cắt 40 ký tự + băm khi bị cắt hoặc va chạm."""

    def __init__(self):
        self.by_text, self.by_atom = {}, {}
        self.truncated = self.collisions = 0

    def get(self, text):
        text = " ".join(text.split())
        if text in self.by_text:
            return self.by_text[text]
        base = slug(text)
        if not base or base[0].isdigit() or base in RESERVED:
            base = "k_" + base if base else "k"
        atom, need_hash = base, False
        if len(base) > MAX_ATOM:
            atom, need_hash = base[:MAX_ATOM].rstrip("_"), True
            self.truncated += 1
        if not need_hash and atom in self.by_atom:
            need_hash = True
            self.collisions += 1
        if need_hash:
            h = hashlib.sha1(text.encode("utf-8")).hexdigest()
            n = 6
            while f"{atom}_{h[:n]}" in self.by_atom and self.by_atom[f"{atom}_{h[:n]}"] != text:
                n += 2
            atom = f"{atom}_{h[:n]}"
        atom = safe_tail(atom)
        self.by_text[text] = atom
        self.by_atom[atom] = text
        return atom


def unit_atom(unit):
    """BLLD_45-2019.D36.K1.b -> d36_k1_b."""
    return safe_tail(slug(unit.split(".", 1)[1] if "." in unit else unit))


def unit_prefixes(unit):
    """Mọi tiền tố mã đơn vị từ Điều: D36, D36.K1, D36.K1.b (dạng đầy đủ có tiền tố văn bản)."""
    doc, rest = unit.split(".", 1)
    parts = rest.split(".")
    return [doc + "." + ".".join(parts[:i]) for i in range(1, len(parts) + 1)]


def is_ancestor_or_self(w, u):
    return u == w or u.startswith(w + ".")


# ---------------------------------------------------------------------------------------------------------------------
# Luật -> mệnh đề
# ---------------------------------------------------------------------------------------------------------------------

def parse_n(x):
    x = str(x).strip()
    return int(x) if re.fullmatch(r"\d+", x) else None


def compile_rule(r, atoms):
    """-> (clause, None) hoặc (None, lý do bỏ) hoặc (None, 'q8') cho Q8. clause: {pred, head, pos, neg, goc}.

    pos có tinh_huong(S) đầu thân (an toàn biến khi thân trống). goc = literal dương trừ tinh_huong (thân gốc cho ap_dung, không có not).
    """
    o, loai = r["o"], r["loai"]
    if loai == "dinh_nghia":
        return None, "q8"
    one = lambda slot: atoms.get(o[slot][0]) if o.get(slot) else None
    for slot in ("A", "X", "Y", "D", "S", "E"):
        if len(o.get(slot, [])) > 1:
            return None, "o_nhieu_khoang"
    conds = [f"dk(S,{atoms.get(z)})" for z in (o.get("Z") or []) + (r.get("Z_cau_dan") or [])]
    A, X, Y = one("A"), one("X"), one("Y")
    neg, goc = [], list(conds)
    if loai == "duoc":
        if not (A and X):
            return None, "thieu_vai"
        pred, head = "duoc", f"duoc(S,{A},{X})"
        neg = [f"not cam(S,{A},{X})", f"not cam(S,moi_chu_the,{X})"]
    elif loai == "phai":
        if not (A and Y):
            return None, "thieu_vai"
        pred, head = "phai", f"phai(S,{A},{Y})"
        if X:
            goc = [f"thuc_hien(S,{A},{X})"] + goc
    elif loai == "khong_phai":
        if not (A and Y):
            return None, "thieu_vai"
        pred, head = "-phai", f"-phai(S,{A},{Y})"
    elif loai == "cam":
        if not X:
            return None, "thieu_vai"
        pred, head = "cam", f"cam(S,{A or 'moi_chu_the'},{X})"
        neg = [f"not dk(S,{atoms.get(c)})" for c in o.get("chi_khi", [])]
    elif loai == "trang_thai":
        D, St = one("D"), one("S")
        if not (D and St and o.get("E")):
            return None, "thieu_vai"
        pred, head = "trang_thai", f"trang_thai(S,{D},{St})"
        goc = [f"dk(S,{atoms.get(e)})" for e in o["E"]] + goc
    elif loai == "muc":
        so = r.get("so") or {}
        n = parse_n(so.get("N", ""))
        if not X or n is None or so.get("op") not in ("<=", ">=", "="):
            return None, "so_khong_doc_duoc"
        pred = "muc"
        head = f"muc(S,{X},'{so['op']}',{n},{atoms.get(so['don_vi']) if so.get('don_vi') else 'khong'},{atoms.get(so['T']) if so.get('T') else 'khong'})"
    elif loai == "khoang":
        so = r.get("so") or {}
        n, m = parse_n(so.get("N", "")), parse_n(so.get("M", ""))
        if not X or n is None or m is None or so.get("kieu") not in KIEU:
            return None, "so_khong_doc_duoc"
        pred = "khoang"
        head = f"khoang(S,{X},{n},{m},{atoms.get(so['don_vi']) if so.get('don_vi') else 'khong'},{KIEU[so['kieu']]})"
    else:
        return None, "loai_la"
    return {"pred": pred, "head": head, "pos": ["tinh_huong(S)"] + goc, "neg": neg, "goc": goc, "don_vi": r["don_vi"], "ma_luat": r["ma_luat"]}, None


def render(c):
    body = c["pos"] + c["neg"]
    return c["head"] + (" :- " + ", ".join(body) if body else "") + "."


# ---------------------------------------------------------------------------------------------------------------------
# Ngoại lệ Q6 từ 1.5
# ---------------------------------------------------------------------------------------------------------------------

TU_KHOA_THOA_THUAN = ("thỏa thuận", "quy định khác", "điều ước quốc tế")
NHOM_DIEU_KIEN = ("dieu_kien_thuc_chat", "danh_tu")  # nhóm cạnh ngoại lệ không nối được mà A99 biên dịch thành `not dk` (phương án (c), A93)


def nhom_ngoai_le(rule, text):
    """Nhóm hình chữ của một cạnh ngoại lệ 1.5 không nối (chỉ để đếm và chọn nhóm biên dịch, không phán nghĩa). `text` đã hạ chữ thường."""
    if rule.endswith("_noun"):
        return "danh_tu"
    if any(k in text for k in TU_KHOA_THOA_THUAN):
        return "thoa_thuan_hoac_luat_khac"
    if "chương" in text or " mục " in f" {text} ":
        return "tham_chieu_chuong_muc"
    if text.startswith("sau đây"):
        return "nghi_loi_ranh_gioi"
    return "dieu_kien_thuc_chat"


def load_exception_pairs(doc):
    """-> (pairs {(w, o)}, stats). Cạnh *_ref: s là đơn vị w. Cạnh nút điều kiện: w là các đơn vị refers_to của o có chữ dẫn chiếu nằm trong chữ điều kiện."""
    base = ROOT / "data/processed"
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
    pairs, st = set(), collections.Counter()
    cond_exc = collections.defaultdict(list)  # đơn vị đích o -> [chữ điều kiện] của cạnh không nối thuộc NHOM_DIEU_KIEN (A99)
    direct = {(e["s"], e["o"]) for e in edges if e["rule"].endswith("_ref")}
    direct_o = {o for _, o in direct}
    for e in edges:
        o = e["o"]
        st["canh"] += 1
        if e["rule"].endswith("_ref"):
            pairs.add((e["s"], o))
            st["canh_noi_thang"] += 1
            continue
        c = cond.get(e["s"])
        text = c["text"].lower() if c else ""
        hit = [h for h in refs.get(o, []) if h["evidence"] and (h["evidence"].lower() in text or text in h["evidence"].lower())]
        if hit:
            st["canh_noi_qua_refers_to"] += 1
            pairs.update((h["o"], o) for h in hit)
        else:
            st["canh_khong_noi"] += 1
            st["canh_khong_noi_ma_o_co_canh_ref"] += o in direct_o
            if text and nhom_ngoai_le(e["rule"], text) in NHOM_DIEU_KIEN and text not in cond_exc[o]:
                cond_exc[o].append(text)
                st["ngoai_le_dieu_kien_canh"] += 1
    st["cap_khac_nhau"] = len(pairs)
    st["cap_moi_qua_refers_to"] = len(pairs - direct)
    return pairs, st, dict(cond_exc)


# ---------------------------------------------------------------------------------------------------------------------
# Lắp chương trình
# ---------------------------------------------------------------------------------------------------------------------

def compile_all(rules, pairs, interval_of=None, cond_exc=None):
    atoms = Atoms()
    st = collections.Counter()
    clauses, dropped = [], collections.Counter()
    for r in sorted(rules, key=lambda x: x["ma_luat"]):
        c, why = compile_rule(r, atoms)
        if c is None:
            if why == "q8":
                st["q8"] += 1
            else:
                dropped[why] += 1
            continue
        clauses.append(c)
        st["mau:" + c["pred"]] += 1
    # Q6: not ap_dung(S, w) cho luật ở đơn vị o hoặc con cháu của o; không tự chặn (w là tổ tiên hoặc chính đơn vị luật)
    by_o = collections.defaultdict(set)
    for w, o in pairs:
        by_o[o].add(w)
    skipped_pairs = set()
    for c in clauses:
        for o, ws in by_o.items():
            if not is_ancestor_or_self(o, c["don_vi"]):
                continue
            for w in sorted(ws):
                if is_ancestor_or_self(w, c["don_vi"]):
                    skipped_pairs.add((w, o))
                    st["luat_bo_cap_tu_chan"] += 1
                    continue
                lit = f"not ap_dung(S,{unit_atom(w)})"
                if lit not in c["neg"]:
                    c["neg"].append(lit)
                    st["luat_nhan_ngoai_le"] += 1
    st["cap_loai_vi_tu_chan"] = len(skipped_pairs)
    # phương án (c) (A93, A99): điều kiện thật của cạnh ngoại lệ không nối -> not dk(S, atom) ở mọi mệnh đề của đơn vị đích và con cháu
    for o, texts in sorted((cond_exc or {}).items()):
        hit = False
        for c in clauses:
            if is_ancestor_or_self(o, c["don_vi"]):
                for tx in texts:
                    lit = f"not dk(S,{atoms.get(tx)})"
                    if lit not in c["neg"]:
                        c["neg"].append(lit)
                        st["ngoai_le_dieu_kien_menh_de"] += 1
                        hit = True
        st["ngoai_le_dieu_kien_don_vi_co_luat" if hit else "ngoai_le_dieu_kien_don_vi_khong_luat"] += 1
    # ap_dung theo mọi tiền tố mã đơn vị; thân gốc trống -> ap_gia_dinh
    ap = collections.OrderedDict()
    for c in clauses:
        for p in unit_prefixes(c["don_vi"]):
            u = unit_atom(p)
            body = ["tinh_huong(S)"] + c["goc"] if c["goc"] else ["tinh_huong(S)", f"ap_gia_dinh(S,{u})"]
            key = (u, tuple(body))
            if key in ap:
                ap[key]["ma_luat"].append(c["ma_luat"])
            else:
                ap[key] = {"pred": "ap_dung", "head": f"ap_dung(S,{u})", "pos": body, "neg": [], "goc": [], "don_vi": p, "ma_luat": [c["ma_luat"]]}
    have_ap = {u for u, _ in ap}
    for c in clauses:
        c["ma_luat"] = [c["ma_luat"]]
    targets = {w for w, _ in pairs}
    with_rules = without_rules = 0
    for w in sorted(targets):
        u = unit_atom(w)
        if u in have_ap:
            with_rules += 1
        else:
            without_rules += 1
            ap[(u, ("tinh_huong(S)", f"ap_gia_dinh(S,{u})"))] = {"pred": "ap_dung", "head": f"ap_dung(S,{u})", "pos": ["tinh_huong(S)", f"ap_gia_dinh(S,{u})"],
                                                             "neg": [], "goc": [], "don_vi": w, "ma_luat": [f"ngoai_le:{w}"]}
    st["dich_co_luat"], st["dich_chi_ap_gia_dinh"] = with_rules, without_rules - 0
    st["ap_dung_ap_gia_dinh"] = sum(1 for v in ap.values() if any("ap_gia_dinh" in l for l in v["pos"])) - without_rules
    all_clauses = clauses + list(ap.values())
    if interval_of:
        for c in all_clauses:
            c["hieu_luc"] = interval_of.get(c["don_vi"])
    # đo: luật duoc có chung atom hành vi X với một luật cam
    cam_x = {re.match(r"cam\(S,[^,]+,(.+)\)", c["head"]).group(1) for c in clauses if c["pred"] == "cam"}
    st["duoc_chung_x_voi_cam"] = sum(1 for c in clauses if c["pred"] == "duoc" and re.match(r"duoc\(S,[^,]+,(.+)\)", c["head"]).group(1) in cam_x)
    return {"clauses": all_clauses, "atoms": atoms, "stats": st, "dropped": dropped}


def program_text(clauses):
    L = [":- use_module(library(scasp)).", f":- dynamic {DYNAMIC}.", "% Sinh bởi src/scasp_compile.py (bước 1.9, A83); mỗi mệnh đề có dòng '% <ma_luat>' để truy căn cứ.", "",
         "% tiên đề (máy thêm, A64 (a)): cấm thì không được", AXIOM, ""]
    for pred in PRED_ORDER:
        group = [c for c in clauses if c["pred"] == pred]
        if not group:
            continue
        L.append(f"% --- {pred} ---")
        for c in group:
            L += ["% " + ", ".join(c["ma_luat"]), render(c)]
        L.append("")
    return "\n".join(L)


# ---------------------------------------------------------------------------------------------------------------------
# Cổng
# ---------------------------------------------------------------------------------------------------------------------

def pred_of(lit):
    lit = lit.strip()
    if lit.startswith("not "):
        lit = lit[4:]
    m = re.match(r"(-?)([a-z_0-9]+)", lit)
    return m.group(1) + m.group(2)


def gate_g2(clauses):
    """Mỗi biến ở đầu và trong literal `not` xuất hiện trong literal dương của thân. Trả danh sách mệnh đề vi phạm."""
    bad = []
    var = lambda s: set(re.findall(r"(?<![A-Za-z0-9_'])[A-Z][A-Za-z0-9_]*", re.sub(r"'[^']*'", "", s)))
    for c in clauses:
        pos_vars = set().union(*[var(p) for p in c["pos"]]) if c["pos"] else set()
        need = var(c["head"]).union(*[var(n) for n in c["neg"]]) if c["neg"] else var(c["head"])
        if not need <= pos_vars:
            bad.append(c["head"])
    return bad


def gate_g3(clauses):
    """Phân tầng: không có cạnh phủ định nằm trong vòng phụ thuộc vị từ. Trả danh sách cạnh phủ định trong vòng."""
    edges, neg_edges = collections.defaultdict(set), []
    for c in clauses:
        h = pred_of(c["head"])
        for lit in c["pos"]:
            edges[h].add(pred_of(lit))
        for lit in c["neg"]:
            edges[h].add(pred_of(lit))
            neg_edges.append((h, pred_of(lit)))
    edges["-duoc"].add("cam")
    def reach(a, b):
        seen, stack = set(), [a]
        while stack:
            x = stack.pop()
            if x == b:
                return True
            if x in seen:
                continue
            seen.add(x)
            stack.extend(edges.get(x, ()))
        return False
    return sorted({(a, b) for a, b in neg_edges if reach(b, a)})


def co_swipl():
    try:
        subprocess.run([SWIPL, "--version"], capture_output=True, check=True)
        return True
    except (OSError, subprocess.CalledProcessError):
        return False


def swipl_run(path, goal, timeout=600):
    out = subprocess.run([SWIPL, "-q", "-g", goal, "-t", "halt(1)", str(path)], capture_output=True, text=True, encoding="utf-8", timeout=timeout)
    return out.stdout, out.stderr


def gate_g1(program, workdir):
    f = Path(workdir) / "g1.pl"
    f.write_text(program, encoding="utf-8")
    t0 = time.time()
    out, err = swipl_run(f, "halt")
    bad = [x for x in (out + err).splitlines() if x.startswith(("Warning", "ERROR")) or "Warning:" in x]
    return bad, time.time() - t0


def g5_cases(clauses):
    """Ca thử khói chọn tất định theo ma_luat. Mỗi ca có dữ kiện RIÊNG và một truy vấn: trên chương trình nhỏ, một tình huống xung đột
    (cùng suy ra p và -p) làm hỏng truy vấn của tình huống khác trong cùng tệp (đo 02/12), trên chương trình đầy đủ thì không; tách tệp để khỏi phụ thuộc vào điều chưa rõ."""
    cases = []
    chosen = collections.defaultdict(list)
    for c in sorted((c for c in clauses if c["pred"] != "ap_dung"), key=lambda x: x["ma_luat"]):
        if len(chosen[c["pred"]]) < 2:
            chosen[c["pred"]].append(c)

    def facts_of(c, s):
        return [f"tinh_huong({s})"] + [lit.replace("(S,", f"({s},", 1) for lit in c["goc"]]

    def q_of(c, s, neg=False):
        return ("-" if neg else "") + c["head"].replace("(S,", f"({s},", 1)

    def add(nhan, facts, q, expect):
        cases.append({"nhan": nhan, "facts": facts, "truy_van": q, "ky_vong": expect})

    for pred in ("duoc", "phai", "-phai", "cam", "trang_thai", "muc", "khoang"):
        for c in chosen.get(pred, []):
            add(f"co_{pred}:{c['ma_luat'][0]}", facts_of(c, "s1"), q_of(c, "s1"), True)
    for c in chosen.get("duoc", [])[:1]:
        m = re.match(r"duoc\(S,([^,]+),(.+)\)", c["head"])
        f = facts_of(c, "s1") + [f"cam(s1,{m.group(1)},{m.group(2)})"]
        add(f"cam_chan_duoc:{c['ma_luat'][0]}", f, q_of(c, "s1"), False)
        add(f"cam_suy_ra_khong_duoc:{c['ma_luat'][0]}", f, q_of(c, "s1", True), True)
    # ngoại lệ: luật có not ap_dung (ưu tiên duoc vì truy vấn duoc chạy nhanh); có ca đối chứng không có dữ kiện ap_dung
    cand = [c for c in sorted(clauses, key=lambda x: x["ma_luat"]) if c["pred"] in ("duoc", "phai") and any(n.startswith("not ap_dung") for n in c["neg"])]
    for c in sorted(cand, key=lambda x: (x["pred"] != "duoc", x["ma_luat"]))[:1]:
        lit = next(n for n in c["neg"] if n.startswith("not ap_dung"))
        add(f"ngoai_le_doi_chung:{c['ma_luat'][0]}", facts_of(c, "s1"), q_of(c, "s1"), True)
        add(f"ngoai_le_chan:{c['ma_luat'][0]}", facts_of(c, "s1") + [lit[4:].replace("(S,", "(s1,", 1)], q_of(c, "s1"), False)
    # xung đột phai / -phai (đo, không kỳ vọng); tình huống s2 là kẻ ngoài cuộc: một luật phai khác, không xung đột
    ph = chosen.get("phai", [])
    if ph:
        m = re.match(r"phai\(S,([^,]+),(.+)\)", ph[0]["head"])
        f = facts_of(ph[0], "s1") + [f"-phai(s1,{m.group(1)},{m.group(2)})"]
        if len(ph) > 1:
            f += facts_of(ph[1], "s2")
        add(f"xung_dot_phai:{ph[0]['ma_luat'][0]}", f, q_of(ph[0], "s1"), None)
        add(f"xung_dot_khong_phai:{ph[0]['ma_luat'][0]}", f, q_of(ph[0], "s1", True), None)
        if len(ph) > 1:
            add(f"xung_dot_ke_ngoai_cuoc:{ph[1]['ma_luat'][0]}", f, q_of(ph[1], "s2"), True)
    return cases


def gate_g5(program, clauses, workdir):
    cases = g5_cases(clauses)
    # Mỗi ca một tệp và một tiến trình swipl (gọi scasp/2 lần thứ hai trong cùng tiến trình thất bại, A33, đo lại 02/12), chạy song song có hạn giờ:
    # s(CASP) trên cả chương trình mất 35-50 giây mỗi truy vấn (nạp 0.5 giây), nên hết giờ là kết quả đo, không phải lỗi mã.
    def one(item):
        i, case = item
        f = Path(workdir) / f"g5_{i}.pl"
        facts = collections.defaultdict(list)
        for x in case["facts"]:
            facts[re.match(r"-?[a-z_]+", x).group(0)].append(x)
        f.write_text(program + "\n% --- G5: dữ kiện thử ---\n" + "".join(f"{x}.\n" for k in sorted(facts) for x in sorted(facts[k])), encoding="utf-8")
        goal = f"findall(M,scasp(({case['truy_van']}),[model(M)]),Ms), length(Ms,Nn), format('KQ:~w~n',[Nn]), halt"
        try:
            out, err = swipl_run(f, goal, timeout=G5_TIMEOUT)
        except subprocess.TimeoutExpired:
            return None, "het_gio", []
        errs = [x for x in err.splitlines() if x.startswith("ERROR")]
        for line in out.splitlines():
            m = re.match(r"KQ:(\d+)", line.strip())
            if m:
                return int(m.group(1)) > 0, None, errs
        return None, "khong_co_dau_ra", errs
    with ThreadPoolExecutor(max_workers=G5_WORKERS) as ex:
        results = list(ex.map(one, enumerate(cases)))
    errors = [e for r in results for e in r[2]]
    res = [{"nhan": c["nhan"], "truy_van": c["truy_van"], "ket_qua": r[0], "ky_vong": c["ky_vong"], "ly_do": r[1]} for c, r in zip(cases, results)]
    return res, errors


# ---------------------------------------------------------------------------------------------------------------------
# Chạy
# ---------------------------------------------------------------------------------------------------------------------

def load_rules(doc):
    return [json.loads(l) for l in open(IN_DIR / f"rule_assembly_rules_{doc}.jsonl", encoding="utf-8")]


def load_intervals(doc):
    out = {}
    for l in open(ROOT / "data/processed/graph/graph_nodes.jsonl", encoding="utf-8"):
        n = json.loads(l)
        if n.get("doc") == doc and n.get("intervals"):
            out[n["id"]] = n["intervals"]
    return out


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]


def run(doc):
    rules = load_rules(doc)
    pairs, est, cond_exc = load_exception_pairs(doc)
    res = compile_all(rules, pairs, load_intervals(doc), cond_exc)
    clauses, atoms, st = res["clauses"], res["atoms"], res["stats"]
    program = program_text(clauses)
    need = len(rules) - st["q8"]
    dropped_n = sum(res["dropped"].values())
    errors = []
    g2, g3 = gate_g2(clauses), gate_g3(clauses)
    if g2:
        errors.append(f"G2 biến không an toàn ở {len(g2)} mệnh đề: {g2[:3]}")
    if g3:
        errors.append(f"G3 cạnh phủ định trong vòng: {g3}")
    if dropped_n / max(need, 1) > STOP_DROPPED_RATE:
        errors.append(f"bỏ {dropped_n}/{need} luật > {STOP_DROPPED_RATE:.0%}: dừng (thẻ, Khi trượt)")
    g1_bad, g1_time, g5, g5_err = None, None, None, []
    if co_swipl():
        with tempfile.TemporaryDirectory() as d:
            g1_bad, g1_time = gate_g1(program, d)
            if g1_bad:
                errors.append(f"G1 swipl báo {len(g1_bad)} dòng: {g1_bad[:3]}")
            g5, g5_err = gate_g5(program, clauses, d)
            if g5_err:
                errors.append(f"G5 swipl báo lỗi: {g5_err[:3]}")
            for x in g5:
                if x["ky_vong"] is not None and x["ket_qua"] != x["ky_vong"]:
                    errors.append(f"G5 {x['nhan']}: kỳ vọng {x['ky_vong']}, được {x['ket_qua']}")
    else:
        errors.append("không có swipl: G1 và G5 chưa chạy")
    # G4 truy vết
    n_comment = sum(1 for l in program.splitlines() if l.startswith("% ") and not l.startswith("% ---") and not l.startswith("% Sinh") and not l.startswith("% tiên"))
    if n_comment != len(clauses):
        errors.append(f"G4 dòng chú thích {n_comment} khác số mệnh đề {len(clauses)}")
    write_outputs(doc, res, program, errors, est, need, g1_bad, g1_time, g5)
    return 1 if errors else 0


def write_outputs(doc, res, program, errors, est, need, g1_bad, g1_time, g5):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    clauses, atoms, st = res["clauses"], res["atoms"], res["stats"]
    (OUT_DIR / f"scasp_{doc}.pl").write_text(program, encoding="utf-8", newline="\n")
    with open(OUT_DIR / f"scasp_atoms_{doc}.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for a in sorted(atoms.by_atom):
            f.write(json.dumps({"atom": a, "khai_niem": atoms.by_atom[a]}, ensure_ascii=False) + "\n")
    with open(OUT_DIR / f"scasp_clauses_{doc}.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for c in clauses:
            f.write(json.dumps({"ma_luat": c["ma_luat"], "don_vi": c["don_vi"], "dau": c["head"], "than": c["pos"] + c["neg"], "hieu_luc": c.get("hieu_luc")}, ensure_ascii=False) + "\n")
    by_pred = collections.Counter(c["pred"] for c in clauses)
    dropped = sum(res["dropped"].values())
    L = [f"Bước 1.9 biên dịch s(CASP), {doc} (lệnh: python -X utf8 -I src/scasp_compile.py chay); thẻ docs/design/scasp_compile.md, A83",
         f"Luật vào: {st['q8'] + dropped + sum(v for k, v in st.items() if k.startswith('mau:'))}; Q8 không ra mệnh đề: {st['q8']}; cần biên dịch: {need}; bỏ vì lỗi thật: {dropped} = {dropped / max(need, 1):.1%} {dict(res['dropped'])}",
         f"Mệnh đề luật theo đầu: " + str({k[4:]: v for k, v in sorted(st.items()) if k.startswith('mau:')}) + f"; mệnh đề ap_dung: {by_pred['ap_dung']} (trong đó qua ap_gia_dinh vì thân gốc trống hoặc đích không có luật: {st['ap_dung_ap_gia_dinh'] + st['dich_chi_ap_gia_dinh']})",
         f"Atom khái niệm: {len(atoms.by_atom)}; bị cắt: {atoms.truncated}; va chạm (thêm băm): {atoms.collisions}",
         f"Ngoại lệ Q6: {est['canh']} cạnh 1.5 (nối thẳng {est['canh_noi_thang']}, nối qua refers_to {est['canh_noi_qua_refers_to']}, không nối {est['canh_khong_noi']}); cặp (w, o) khác nhau: {est['cap_khac_nhau']} (cặp mới nhờ refers_to ngoài các cạnh nối thẳng: {est['cap_moi_qua_refers_to']}; cạnh không nối mà đơn vị o đã có cạnh nối thẳng: {est['canh_khong_noi_ma_o_co_canh_ref']}); "
         f"đích có luật {st['dich_co_luat']} / đích chỉ ap_gia_dinh {st['dich_chi_ap_gia_dinh']}; luật nhận not ap_dung: {st['luat_nhan_ngoai_le']} lượt; loại vì tự chặn: {st['luat_bo_cap_tu_chan']} lượt luật, {st['cap_loai_vi_tu_chan']} cặp",
         f"Cấm thắng được (A64 (a)): luật duoc có chung atom hành vi X với một luật cam: {st['duoc_chung_x_voi_cam']} trên {by_pred['duoc']} luật duoc",
         f"KB một bước (không luật nào kết luận dk/2; đầu trang_thai, muc, khoang không dùng trong thân): chuỗi suy diễn bắc cầu = 0 theo cấu tạo",
         "Không làm (thẻ): Q7 điều khoản giao (1.3), QD-013 ưu tiên/cụ thể thắng chung, lọc mốc τ; chữ luật 1.8 giữ nguyên, kể cả lỗi L-026, L-027",
         "",
         f"G1 swipl nạp chương trình: " + ("chưa chạy" if g1_bad is None else (f"{'qua' if not g1_bad else 'TRƯỢT ' + str(g1_bad[:3])}; thời gian nạp {g1_time:.1f} giây")),
         "G2 an toàn biến, G3 phân tầng, G4 truy vết: xem lỗi bên dưới (không lỗi nghĩa là qua)"]
    if g5 is not None:
        L.append("G5 thử khói (s(CASP) thật):")
        for x in g5:
            L.append(f"  {x['nhan']}: {x['truy_van']} -> {x['ket_qua']}" + (f" (kỳ vọng {x['ky_vong']})" if x["ky_vong"] is not None else " (đo, không kỳ vọng)") + (f" [{x['ly_do']}]" if x.get("ly_do") else ""))
    L += ["", "LỖI: " + ("không" if not errors else "")] + [f"  {e}" for e in errors]
    L += ["", f"Băm đầu ra: pl {sha(OUT_DIR / f'scasp_{doc}.pl')}, atoms {sha(OUT_DIR / f'scasp_atoms_{doc}.jsonl')}, clauses {sha(OUT_DIR / f'scasp_clauses_{doc}.jsonl')}"]
    (REPORT_DIR / f"scasp_compile_report_{doc}.txt").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("chay")
    p.add_argument("--doc", default=DEFAULT_DOC)
    a = ap.parse_args(argv)
    return run(a.doc)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
