"""Bước 1.8: lắp luật lệ (thẻ docs/design/rule_assembly.md, duyệt ở docs/decisions.md A81). Máy, KHÔNG LLM, KHÔNG mạng.

Mỗi mục mẫu câu của 1.6 (Q1, Q2, Q4, Q5, Q8, Q10, Q11, Q12) cộng khái niệm của 1.7 thành một hay nhiều bản ghi luật lệ trung gian có vai rõ.
Chưa phải s(CASP): cú pháp, biến tình huống, Q6, Q7, `ap_dung`, ưu tiên là việc của 1.9 (A81 câu 1, chọn a).

Chạy (python >= 3.10, -X utf8 trên Windows):
  python -X utf8 -I src/rule_assembly.py chay [--doc DOC]
Cần data/processed/pattern_selection/ (1.6), data/processed/concept_selection/links_<doc>.jsonl (1.7, dựng lại bằng
`concept_selection.py chay --llm replay`) và data/processed/parse/parse_triples_<doc>.jsonl.
Ghi: data/processed/rule_assembly/rule_assembly_{rules,isolated}_<doc>.jsonl, docs/run_reports/rule_assembly/rule_assembly_{report,backtranslation}_<doc>.txt.
"""
import argparse
import collections
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I không tự thêm thư mục script

import concept_selection as cs  # noqa: E402  (Parse, slot_loai: dùng lại, một nguồn cho "ô nào có khái niệm")

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DOC = "BLLD_45-2019"
PS_DIR = ROOT / "data/processed/pattern_selection"
LINKS_DIR = ROOT / "data/processed/concept_selection"
OUT_DIR = ROOT / "data/processed/rule_assembly"
REPORT_DIR = ROOT / "docs/run_reports/rule_assembly"

RULE_PATTERNS = ("Q1", "Q2", "Q4", "Q5", "Q8", "Q10", "Q11", "Q12")
LOAI = {"Q1": "duoc", "Q2": "phai", "Q4": "khong_phai", "Q5": "cam", "Q8": "dinh_nghia", "Q10": "trang_thai", "Q11": "muc", "Q12": "khoang"}
TACH_SLOTS = ("A", "X", "Y", "D")  # [THÊM 4a] nhiều khoảng: mỗi khoảng một luật; ô khác nhiều khoảng thì cô lập
# [THÊM 10] khoảng hành vi/nghĩa vụ đã mang chữ phủ định: đúng ba chỗ đã đo (Q5 X, Q4 Y, Q2 Y), danh sách đóng ba chữ ở ĐẦU khoảng
CUC_TINH_SLOTS = (("Q5", "X"), ("Q4", "Y"), ("Q2", "Y"))
CUC_TINH_WORDS = ("không", "chưa", "chẳng")
# đầu luật dùng để đo "con cùng câu dẫn có đầu khác mã" (chỉ đo, không là trường đầu ra)
HEAD_SLOTS = {"Q1": ("A", "X"), "Q2": ("A", "Y"), "Q4": ("A", "Y"), "Q5": ("A", "X"), "Q10": ("D", "S")}
STOP_ISOLATED_RATE = 0.20  # [THÊM 9] số của agent, chưa duyệt cho bước máy


def vi_tri(ma, i, slot, k):
    return f"{ma}#{i}.{slot}.{k}"


def norm_words(text):
    return " ".join(re.sub(r"[^\w\s]|_", " ", (text or "").lower()).split())


def chi_tro(text):
    """[THÊM 2, 5] Z chỉ trỏ: danh sách đóng (kết thúc bằng 'sau đây' hoặc 'như sau', hoặc chỉ là 'bao gồm')."""
    t = norm_words(text)
    return t.endswith("sau đây") or t.endswith("như sau") or t == "bao gồm"


def bat_dau_phu_dinh(text):
    w = norm_words(text).split()
    return bool(w) and w[0] in CUC_TINH_WORDS


# ---------------------------------------------------------------- lắp
class Item:
    """Một mục mẫu câu sau bước chuẩn bị: khoảng giữ lại, mã khái niệm, lý do cô lập đầu tiên (nếu có), các lý do chạm (đo)."""

    def __init__(self, u, i, m, c):
        self.u, self.i, self.m, self.c, self.mau = u, i, m, c, m["mau"]
        self.spans = {}  # ô -> [(k gốc, (dau, cuoi))] sau (d)
        self.codes = {}  # ô -> [mã khái niệm hoặc None] cùng thứ tự với spans
        self.reason = None
        self.hits = []  # mọi lý do chạm, theo thứ tự cố định (để đo; khác lý do ghi nhận)
        self.mixed = []  # ô có khoảng chép từ câu dẫn lẫn khoảng riêng (d)
        self.inherited = 0  # số khoảng đã dùng mã của câu dẫn [THÊM 3] mà khác mã của chính con
        self.head_before = self.head_after = None


def lap(rows, links, text, parent):
    """rows: các dòng 1.6 theo thứ tự tài liệu; links: {vi_tri: (khai_niem, cach)}; text, parent: {mã đơn vị: chữ / mã cha}.
    -> dict: rules (list), rule_text ({ma_luat: dict chữ gốc cho dịch ngược}), isolated (list), stats (Counter), extra (dict số đo)."""
    st = collections.Counter()
    iso = {}  # (thứ tự dòng, số mục hay -1) -> lý do
    ok_rows, order, idx = {}, [], {}
    for n, r in enumerate(rows):
        ma = r["ma_don_vi"]
        idx[ma] = n
        if r["trang_thai"] != "ok":
            iso[(n, -1)] = f"1.6_{r['trang_thai']}"
            st["don_vi_1.6_khong_ok"] += 1
        elif len(r["muc"]) != len(r["chu_o"]):
            iso[(n, -1)] = "muc_chu_o_lech"
            st["don_vi_muc_chu_o_lech"] += 1
        else:
            ok_rows[ma] = r
            order.append(ma)
    kids = collections.defaultdict(list)
    for c in order:
        p = parent.get(c)
        if p in ok_rows:
            kids[p].append(c)

    def is_leadin(ma):
        return ma in ok_rows and " ".join((text.get(ma) or "").split()).endswith(":")

    def code(vt):
        return links.get(vt, (None, None))[0]

    # ---- chuẩn bị từng mục
    items = {}
    for u in order:
        r = ok_rows[u]
        p = parent.get(u)
        lead_rows = ok_rows[p] if is_leadin(p) else None
        for i, (m, c) in enumerate(zip(r["muc"], r["chu_o"])):
            if m["mau"] not in RULE_PATTERNS:
                continue
            it = Item(u, i, m, c)
            items[(u, i)] = it
            o = m.get("o") or {}
            lead_items = []
            if lead_rows is not None:
                lead_items = [(j, mm) for j, mm in enumerate(lead_rows["muc"]) if mm["mau"] == m["mau"]]

            def lead_find(slot, sp):
                """(mục j, số thứ tự khoảng) của khoảng cùng vai, trùng đúng [dau, cuoi], ở mục cùng mẫu của câu dẫn; không có thì None."""
                for j, mm in lead_items:
                    for kk, lsp in enumerate((mm.get("o") or {}).get(slot, [])):
                        if tuple(lsp) == sp:
                            return j, kk
                return None
            raw = {slot: [(k, tuple(sp)) for k, sp in enumerate(lst)] for slot, lst in o.items()}
            # (d) ô của con vừa chép khoảng câu dẫn vừa có khoảng riêng: chỉ giữ khoảng riêng
            it.spans = {}
            for slot, lst in raw.items():
                if slot in TACH_SLOTS and len(lst) >= 2 and lead_items:
                    flags = [lead_find(slot, sp) is not None for _, sp in lst]
                    if any(flags) and not all(flags):
                        it.mixed.append(slot)
                        lst = [x for x, f in zip(lst, flags) if not f]
                it.spans[slot] = lst
            # [THÊM 3] mã khái niệm: khoảng trùng khoảng câu dẫn thì dùng mã của câu dẫn
            for slot, lst in it.spans.items():
                if cs.slot_loai(m["mau"], slot) is None:
                    continue
                cl = []
                for k, sp in lst:
                    own = code(vi_tri(u, i, slot, k))
                    hit = lead_find(slot, sp) if lead_items else None
                    lead_code = code(vi_tri(p, hit[0], slot, hit[1])) if hit else None
                    use = lead_code if lead_code is not None else own
                    if use is not None and use != own:
                        it.inherited += 1
                    cl.append(use)
                it.codes[slot] = cl
            if m["mau"] in HEAD_SLOTS:  # đo: đầu luật trước và sau (d) + [THÊM 3]
                it.head_before = (m["mau"],) + tuple(tuple(code(vi_tri(u, i, s, k)) for k in range(len(o.get(s, [])))) for s in HEAD_SLOTS[m["mau"]])
                it.head_after = (m["mau"],) + tuple(tuple(it.codes.get(s, [])) for s in HEAD_SLOTS[m["mau"]])
            # lý do cô lập, theo thứ tự cố định: thiếu khái niệm/số -> cực tính -> ô nhiều khoảng
            hits = []
            if any(x is None for cl in it.codes.values() for x in cl):
                hits.append("thieu_khai_niem")
            if m["mau"] == "Q11" and not (c.get("op") and c.get("N")):
                hits.append("so_khong_doc_duoc")
            if m["mau"] == "Q12" and not (c.get("kieu") and c.get("N") and c.get("M")):
                hits.append("so_khong_doc_duoc")
            for mau_s, slot in CUC_TINH_SLOTS:
                if m["mau"] == mau_s and any(bat_dau_phu_dinh(c["o"][slot][k]) for k, _ in it.spans.get(slot, [])):
                    hits.append("cuc_tinh")
                    break
            multi = [s for s, lst in it.spans.items() if cs.slot_loai(m["mau"], s) is not None and len(lst) >= 2]
            if len(multi) >= 2:
                hits.append("nhieu_o_nhieu_khoang")
            elif len(multi) == 1 and multi[0] not in TACH_SLOTS:
                hits.append("z_e_nhieu_khoang")
            it.hits = hits
            it.reason = hits[0] if hits else None
            # số đo thô (trước d): ô nhiều khoảng và khoảng phủ định
            raw_multi = [s for s, lst in raw.items() if cs.slot_loai(m["mau"], s) is not None and len(lst) >= 2]
            if raw_multi:
                st["muc_co_o_nhieu_khoang_tho"] += 1
            if len(raw_multi) >= 2:
                st["muc_>=2_o_nhieu_khoang_tho"] += 1
            for s in raw_multi:
                st[f"o_nhieu_khoang_tho:{m['mau']}.{s}"] += 1
                if s not in TACH_SLOTS:
                    st["o_Z_E_nhieu_khoang_tho"] += 1
            for mau_s, slot in CUC_TINH_SLOTS:
                if m["mau"] == mau_s:
                    st["khoang_phu_dinh_tho"] += sum(1 for t in c["o"].get(slot, []) if bat_dau_phu_dinh(t))
            if it.mixed:
                st["o_tron_khoang_chep_va_rieng"] += len(it.mixed)
            if it.inherited:
                st["khoang_dung_ma_cau_dan"] += it.inherited

    # ---- mục câu dẫn: bỏ khi con mang cùng mẫu [THÊM 2]; Z không chỉ trỏ của nó thành Z_cau_dan của các con
    dropped, zc = set(), {}
    groups, group_divergent_before, group_divergent_after = 0, 0, 0
    lead_with_group = set()
    for u in order:
        if not is_leadin(u):
            continue
        st["cau_dan_ok"] += 1
        own = [(j, m) for j, m in enumerate(ok_rows[u]["muc"]) if m["mau"] in RULE_PATTERNS]
        if own:
            st["cau_dan_co_muc_lap_duoc"] += 1
        for mau in sorted({m["mau"] for _, m in own}):
            kid_items = [(c, ci) for c in kids[u] for ci, mm in enumerate(ok_rows[c]["muc"]) if mm["mau"] == mau]
            if not kid_items:
                continue
            groups += 1
            lead_with_group.add(u)
            for j, m in own:
                if m["mau"] != mau:
                    continue
                it = items[(u, j)]
                zs = [(it.codes["Z"][n], it.c["o"]["Z"][k]) for n, (k, _) in enumerate(it.spans.get("Z", []))] if "Z" in it.spans else []
                real = [(cd, tx) for cd, tx in zs if not chi_tro(tx)]
                st["cau_dan_nhom_z_khong" if not zs else ("cau_dan_nhom_z_chi_tro" if not real else "cau_dan_nhom_z_con_lai")] += 1
                if it.reason is None:  # Z nhiều khoảng đã làm mục này tự cô lập (ô Z không tách được), nên ở đây Z còn lại có tối đa một khoảng thật
                    dropped.add((u, j))
                    if real:
                        zc.setdefault((u, mau), []).extend(real)
            if mau in HEAD_SLOTS:
                hb = {items[(c, ci)].head_before for c, ci in kid_items}
                ha = {items[(c, ci)].head_after for c, ci in kid_items}
                group_divergent_before += len(hb) > 1
                group_divergent_after += len(ha) > 1
    st["cau_dan_nhom_co_con_cung_mau"] = groups
    st["cau_dan_co_nhom"] = len(lead_with_group)
    st["nhom_dau_lech_ma_truoc"] = group_divergent_before
    st["nhom_dau_lech_ma_sau"] = group_divergent_after

    # ---- lắp từng mục
    rules, rule_text, seen_in_unit = [], {}, {}
    outcome = {}  # (u, i) -> ("luat", n) | ("co_lap", lý do) | ("bo", None) | ("khong_lap", lý do)
    for u in order:
        r = ok_rows[u]
        for i, (m, c) in enumerate(zip(r["muc"], r["chu_o"])):
            key = (u, i)
            if m["mau"] not in RULE_PATTERNS:
                outcome[key] = ("khong_lap", m["mau"])
                continue
            it = items[key]
            reason = it.reason
            p = parent.get(u)
            z_kt = zc.get((p, m["mau"])) if is_leadin(p) else None
            for h in it.hits:
                st[f"cham_ly_do:{h}"] += 1
            if reason:
                outcome[key] = ("co_lap", reason)
                continue
            if key in dropped:
                outcome[key] = ("bo", None)
                continue
            if isinstance(z_kt, list) and z_kt:
                # con đã chép đúng Z của câu dẫn vào ô Z của mình thì "Z và Z" là thừa: không thêm Z_cau_dan, chỉ đếm
                kept = [(cd, tx) for cd, tx in z_kt if cd not in it.codes.get("Z", [])]
                if not kept:
                    st["z_cau_dan_trung_z_cua_con"] += 1
                z_kt = kept
            made = lap_item(it, links, parent_z=z_kt if isinstance(z_kt, list) else None)
            n_new = 0
            for rule, txt in made:
                k2 = json.dumps({a: b for a, b in rule.items() if a not in ("ma_luat", "vi_tri")}, ensure_ascii=False, sort_keys=True)
                if k2 in seen_in_unit.setdefault(u, set()):
                    st["luat_trung_cung_don_vi_bi_gop"] += 1
                    continue
                seen_in_unit[u].add(k2)
                rules.append(rule)
                rule_text[rule["ma_luat"]] = txt
                n_new += 1
            outcome[key] = ("luat", max(n_new, 1))
    # mục câu dẫn bị bỏ mà mọi con cùng mẫu đều bị cô lập: không còn luật nào thay [THÊM 2]
    for (u, j) in sorted(dropped, key=lambda k: (idx[k[0]], k[1])):
        mau = items[(u, j)].mau
        ks = [(c, ci) for c in kids[u] for ci, mm in enumerate(ok_rows[c]["muc"]) if mm["mau"] == mau]
        if outcome[(u, j)][0] == "bo" and ks and all(outcome[k][0] == "co_lap" for k in ks):
            outcome[(u, j)] = ("co_lap", "con_cung_mau_bi_co_lap")
            st["cham_ly_do:con_cung_mau_bi_co_lap"] += 1
    # mục câu dẫn bị cô lập mà con vẫn ra luật: Z câu dẫn không được kế thừa, các con có thể quá rộng
    for u in lead_with_group:
        for j, m in enumerate(ok_rows[u]["muc"]):
            if m["mau"] not in RULE_PATTERNS or outcome[(u, j)][0] != "co_lap":
                continue
            ks = [(c, ci) for c in kids[u] for ci, mm in enumerate(ok_rows[c]["muc"]) if mm["mau"] == m["mau"]]
            if ks and any(outcome[k][0] == "luat" for k in ks):
                st["cau_dan_co_lap_con_van_co_luat"] += 1
                it = items[(u, j)]
                if any(not chi_tro(it.c["o"]["Z"][k]) for k, _ in it.spans.get("Z", [])):
                    st["cau_dan_co_lap_con_van_co_luat_z_that"] += 1

    # ---- sổ cô lập, đúng thứ tự tài liệu; cổng 3: bảo toàn số mục
    for (u, i), (kind, why) in outcome.items():
        if kind == "co_lap":
            iso[(idx[u], i)] = why
            st[f"co_lap:{why}"] += 1
    total_items = sum(len(ok_rows[u]["muc"]) for u in order)
    cnt = collections.Counter(k for k, _ in outcome.values())
    assert sum(cnt.values()) == total_items == len(outcome), f"vỡ bảo toàn số mục: {cnt} so với {total_items}"
    for (kind, why) in outcome.values():
        if kind == "khong_lap":
            st[f"khong_lap:{why}"] += 1
    st["muc_tong"], st["muc_ra_luat"], st["muc_co_lap"], st["muc_bo_cau_dan"], st["muc_khong_lap"] = total_items, cnt["luat"], cnt["co_lap"], cnt["bo"], cnt["khong_lap"]
    st["muc_lap_duoc"] = total_items - cnt["khong_lap"]
    isolated = []
    for (n, i), why in sorted(iso.items()):
        isolated.append({"don_vi": rows[n]["ma_don_vi"], "muc": None if i < 0 else i, "ly_do": why})
    rate_den = st["muc_lap_duoc"]
    st["tong_co_lap_muc"] = sum(1 for d in isolated if d["muc"] is not None)
    # ---- đo thêm trên luật đã lắp
    # khái niệm xuất hiện ở bao nhiêu Điều trong TOÀN BỘ links (kể cả khac): thước "luật có nối được sang Điều khác không". Mã `moi` là lần đầu thấy
    # một khái niệm chứ không là "chưa nối", nên không dùng cach để đo việc này.
    dieu_of = collections.defaultdict(set)
    for vt, (cd, _) in links.items():
        m_d = re.search(r"\.(D\d+)", vt)
        if m_d:
            dieu_of[cd].add(m_d.group(1))
    action_role = {"duoc": "X", "cam": "X", "muc": "X", "khoang": "X", "phai": "Y", "khong_phai": "Y", "trang_thai": "S"}
    for rl in rules:
        st[f"luat:{rl['loai']}"] += 1
        if "Z_cau_dan" in rl:
            st["luat_co_Z_cau_dan"] += 1
        zs = rl["o"].get("Z", [])
        if zs and any(chi_tro(t) for t in rule_text[rl["ma_luat"]].get("Z", [])):
            st["luat_z_chi_tro"] += 1
        if zs:
            st["luat_co_Z"] += 1
            if all(len(dieu_of[z]) == 1 for z in zs):
                st["luat_z_chi_o_mot_dieu"] += 1
        role = action_role.get(rl["loai"])
        if role and rl["o"].get(role):
            st["luat_co_hanh_vi"] += 1
            if all(len(dieu_of[x]) == 1 for x in rl["o"][role]):
                st["luat_hanh_vi_chi_o_mot_dieu"] += 1
        if rl["o"].get("A"):
            st["luat_co_chu_the"] += 1
            if all(len(dieu_of[x]) == 1 for x in rl["o"]["A"]):
                st["luat_chu_the_chi_o_mot_dieu"] += 1
    return {"rules": rules, "rule_text": rule_text, "isolated": isolated, "stats": st, "rate_den": rate_den}


def don_vi_text(c):
    """Chữ đơn vị của mục Q11/Q12: ô don_vi của 1.6 đôi khi mang cả con số ("30%" cùng N = "30", L-026 (2)). Chữ bắt đầu đúng bằng N rồi tới chữ khác
    thì cắt phần N và khoảng trắng liền sau ("30%" -> "%"); trùng hoàn toàn với N hay không bắt đầu bằng N thì giữ nguyên. Máy, tất định (A99 vòng 1 mục 7)."""
    text = " ".join(c["o"].get("don_vi", []))
    n = str(c["N"])
    if text.startswith(n) and len(text) > len(n) and not text[len(n)].isdigit():
        return text[len(n):].lstrip()
    return text


def lap_item(it, links, parent_z):
    """Một mục đã qua mọi lý do cô lập -> [(luật, chữ gốc)]; mỗi khoảng của ô A/X/Y/D nhiều khoảng một luật [THÊM 4a]."""
    m, c, u, i = it.m, it.c, it.u, it.i
    mau = m["mau"]
    tach = [s for s, lst in it.spans.items() if s in TACH_SLOTS and len(lst) >= 2 and cs.slot_loai(mau, s) is not None]
    tach = tach[0] if tach else None
    out = []
    for pick in (range(len(it.spans[tach])) if tach else [None]):
        o, vt, tx = {}, {}, {}
        for slot, lst in it.spans.items():
            if cs.slot_loai(mau, slot) is None:
                continue
            sel = [pick] if slot == tach else range(len(lst))
            o[slot] = [it.codes[slot][n] for n in sel]
            vt[slot] = [vi_tri(u, i, slot, lst[n][0]) for n in sel]
            tx[slot] = [c["o"][slot][lst[n][0]] for n in sel]
        rule = {"ma_luat": f"{u}#{i}" + (f".{it.spans[tach][pick][0]}" if tach else ""), "don_vi": u, "mau": mau, "loai": LOAI[mau], "o": o}
        if mau == "Q11":
            rule["so"] = {"op": c["op"], "N": c["N"], "don_vi": don_vi_text(c)}
        elif mau == "Q12":
            rule["so"] = {"kieu": c["kieu"], "N": c["N"], "M": c["M"], "don_vi": don_vi_text(c)}
        if mau in ("Q11", "Q12") and c["o"].get("T"):
            rule["so"]["T"] = " ".join(c["o"]["T"])
        rule["vi_tri"] = vt
        if parent_z:
            rule["Z_cau_dan"] = [cd for cd, _ in parent_z]
            tx["Z_cau_dan"] = [t for _, t in parent_z]
        if mau == "Q8":
            rule["dinh_nghia_text"] = " ".join(c["o"].get("dinh_nghia", []))
        out.append((rule, tx))
    return out


# ---------------------------------------------------------------- dịch ngược (A5), chỉ là báo cáo
def viet_lai(rule, tx):
    j = lambda role: " ; ".join(tx.get(role, []))
    z = j("Z")
    zc = j("Z_cau_dan")
    cond = " và ".join(x for x in (zc, z) if x)
    loai = rule["loai"]
    if loai == "duoc":
        s = f"[{j('A')}] có quyền [{j('X')}]"
    elif loai == "phai":
        s = f"[{j('A')}] phải [{j('Y')}]" + (f" (khi thực hiện [{j('X')}])" if tx.get("X") else "")
    elif loai == "khong_phai":
        s = f"[{j('A')}] không phải [{j('Y')}]"
    elif loai == "cam":
        s = (f"[{j('A')}] " if tx.get("A") else "") + f"không được [{j('X')}]" + (f" trừ khi [{j('chi_khi')}]" if tx.get("chi_khi") else "")
    elif loai == "trang_thai":
        s = f"[{j('D')}] {j('S')} khi [{j('E')}]"
        cond = ""
    elif loai == "muc":
        so = rule["so"]
        s = f"[{j('X')}] {so['op']} {so['N']} {so['don_vi']}" + (f" ({so['T']})" if so.get("T") else "")
    elif loai == "khoang":
        so = rule["so"]
        s = f"[{j('X')}] từ {so['N']} đến {so['M']} {so['don_vi']} kiểu {so['kieu']}" + (f" ({so['T']})" if so.get("T") else "")
    else:
        return f"[{j('thuat_ngu')}] là: {rule['dinh_nghia_text']}"
    return s + (f" khi [{cond}]" if cond else "")


# ---------------------------------------------------------------- chạy
def load(doc):
    rows = [json.loads(l) for l in open(PS_DIR / f"pattern_selection_{doc}.jsonl", encoding="utf-8")]
    links = {}
    for l in open(LINKS_DIR / f"links_{doc}.jsonl", encoding="utf-8"):
        r = json.loads(l)
        links[r["vi_tri"]] = (r["khai_niem"], r["cach"])
    p = cs.Parse(doc)
    return rows, links, p.text, p.par


def write_outputs(doc, res, stopped):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    for name, data in (("rules", res["rules"]), ("isolated", res["isolated"])):
        with open(OUT_DIR / f"rule_assembly_{name}_{doc}.jsonl", "w", encoding="utf-8", newline="\n") as f:
            for r in data:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    st = res["stats"]
    keys = lambda pre: {k[len(pre):]: v for k, v in sorted(st.items()) if k.startswith(pre)}
    L = [f"Bước 1.8 lắp luật lệ, {doc} (lệnh: python -X utf8 -I src/rule_assembly.py chay); thẻ docs/design/rule_assembly.md, A81",
         f"Mục trong đơn vị ok: {st['muc_tong']}; ra luật: {st['muc_ra_luat']}; bỏ vì câu dẫn (có con thay): {st['muc_bo_cau_dan']}; cô lập: {st['muc_co_lap']}; không lắp (khac, khong_quy_tac): {st['muc_khong_lap']}"
         + (f"; DỪNG: {stopped}" if stopped else ""),
         f"Đơn vị không vào lắp: 1.6 không ok {st['don_vi_1.6_khong_ok']}, mục và chữ lệch {st['don_vi_muc_chu_o_lech']} (ghi trong isolated, muc = null)",
         f"Luật: {len(res['rules'])}; theo loại: {keys('luat:')}",
         f"Mục lắp được (trừ khac, khong_quy_tac): {st['muc_lap_duoc']}; mục cô lập (không tính đơn vị): {st['tong_co_lap_muc']} = {st['tong_co_lap_muc'] / max(st['muc_lap_duoc'], 1):.1%}",
         f"Không lắp theo mẫu: {keys('khong_lap:')}",
         "",
         "LÝ DO CÔ LẬP: ghi nhận (lý do đầu theo thứ tự cố định: thiếu khái niệm/số -> cực tính -> ô nhiều khoảng -> bỏ câu dẫn mà con đều bị cô lập)",
         f"  {keys('co_lap:')}",
         "LÝ DO CÔ LẬP: mục chạm lý do đó (kể cả khi đã ghi nhận lý do trước, nên không cộng được)",
         f"  {keys('cham_ly_do:')}",
         "",
         "SỐ ĐO THÔ khớp số chạy khô trong thẻ (đếm trước (d), trước thứ tự lý do)",
         f"  mục có ô nhiều khoảng: {st['muc_co_o_nhieu_khoang_tho']} (mục có >= 2 ô nhiều khoảng: {st['muc_>=2_o_nhieu_khoang_tho']}); ô Z/E/ô khác không tách được nhiều khoảng: {st['o_Z_E_nhieu_khoang_tho']}; theo ô: {keys('o_nhieu_khoang_tho:')}",
         f"  khoảng phủ định ở đầu (Q5 X, Q4 Y, Q2 Y): {st['khoang_phu_dinh_tho']}",
         f"  ô trộn khoảng chép từ câu dẫn với khoảng riêng (d): {st['o_tron_khoang_chep_va_rieng']}",
         f"  khoảng dùng mã của câu dẫn khác mã của chính con ([THÊM 3]): {st['khoang_dung_ma_cau_dan']}",
         "CÂU DẪN",
         f"  câu dẫn ok {st['cau_dan_ok']}; có mục lắp được riêng {st['cau_dan_co_muc_lap_duoc']}; nhóm (câu dẫn, mẫu) có con cùng mẫu {st['cau_dan_nhom_co_con_cung_mau']} thuộc {st['cau_dan_co_nhom']} câu dẫn",
         f"  mục câu dẫn trong các nhóm đó: không Z {st['cau_dan_nhom_z_khong']}, Z chỉ trỏ {st['cau_dan_nhom_z_chi_tro']}, Z còn lại (thành Z_cau_dan nếu mục không bị cô lập) {st['cau_dan_nhom_z_con_lai']}",
         f"  nhóm có đầu luật khác mã giữa các con: trước {st['nhom_dau_lech_ma_truoc']} -> sau (d) và [THÊM 3] {st['nhom_dau_lech_ma_sau']}",
         f"  luật có Z_cau_dan: {st['luat_co_Z_cau_dan']} (con đã chép đúng Z của câu dẫn vào ô Z của mình nên không thêm: {st['z_cau_dan_trung_z_cua_con']}); luật có Z chỉ trỏ (cờ): {st['luat_z_chi_tro']}",
         f"  CÂU DẪN BỊ CÔ LẬP MÀ CON VẪN RA LUẬT (Z câu dẫn không được kế thừa, các con có thể quá rộng): {st['cau_dan_co_lap_con_van_co_luat']}; trong đó câu dẫn có Z không chỉ trỏ: {st['cau_dan_co_lap_con_van_co_luat_z_that']}",
         "  (chỉ kế thừa một tầng: câu dẫn lồng trong câu dẫn không chuyển Z lên các cháu)",
         "KHÁC",
         f"  luật trùng hoàn toàn TRONG CÙNG đơn vị bị gộp: {st['luat_trung_cung_don_vi_bi_gop']}; trùng xuyên đơn vị (giữ cả hai, hai trích dẫn): {res['cross_dup']}",
         "NỐI XUYÊN ĐIỀU: khái niệm xuất hiện ở bao nhiêu Điều trong toàn bộ links (kể cả khac). Chỉ đo việc luật KHÔNG nối được sang luật ở Điều khác (không luật nào ở Điều khác kết luận hay dùng chung khái niệm đó);",
         "  cận trên chứ không là tỉ lệ lỗi (có việc luật chỉ riêng một Điều); không nói luật có chạm dữ kiện câu hỏi hay không (B1 chọn trong mọi khái niệm của bộ)",
         f"  luật có hành vi (X/Y/S) mà khái niệm chỉ ở MỘT Điều: {st['luat_hanh_vi_chi_o_mot_dieu']} trên {st['luat_co_hanh_vi']}",
         f"  luật có chủ thể (A) mà khái niệm chỉ ở MỘT Điều: {st['luat_chu_the_chi_o_mot_dieu']} trên {st['luat_co_chu_the']}",
         f"  luật có Z mà mọi mã Z chỉ ở MỘT Điều: {st['luat_z_chi_o_mot_dieu']} trên {st['luat_co_Z']}"]
    (REPORT_DIR / f"rule_assembly_report_{doc}.txt").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    B = []
    for r in res["rules"]:
        B.append(f"{r['ma_luat']} [{r['loai']}] {viet_lai(r, res['rule_text'][r['ma_luat']])}" + (f"   <= {res['unit_text'].get(r['don_vi'], '')[:200]}" if res.get("unit_text") else ""))
    (REPORT_DIR / f"rule_assembly_backtranslation_{doc}.txt").write_text("\n".join(B) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L[:7]))


def run(doc):
    rows, links, text, parent = load(doc)
    res = lap(rows, links, text, parent)
    cross = collections.Counter()
    for r in res["rules"]:
        cross[json.dumps({a: b for a, b in r.items() if a not in ("ma_luat", "vi_tri", "don_vi")}, ensure_ascii=False, sort_keys=True)] += 1
    res["cross_dup"] = sum(v - 1 for v in cross.values() if v > 1)
    res["unit_text"] = {u: " ".join((text.get(u) or "").split()) for u in {r["don_vi"] for r in res["rules"]}}
    st = res["stats"]
    stopped = None
    if st["tong_co_lap_muc"] / max(res["rate_den"], 1) > STOP_ISOLATED_RATE:
        stopped = f"mục bị cô lập {st['tong_co_lap_muc']}/{res['rate_den']} > {STOP_ISOLATED_RATE:.0%}: dừng và báo (thẻ, Khi trượt)"
        print(stopped, file=sys.stderr)
    write_outputs(doc, res, stopped)
    return 1 if stopped else 0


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
