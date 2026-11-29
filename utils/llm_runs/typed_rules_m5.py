"""Đo M5: thử cổng độ phủ G4 của "luật lệ có kiểu" (src/typed_rules.py) trên luật lệ của KB cũ `tach2` (BLLD_45-2019), không gọi API.

Nguồn đoạn trích: luật lệ tach2 (data/processed_tach2/rules) KHÔNG mang trích. Ghép lại bằng cách biên dịch lại trong bộ nhớ đúng như
src/rules.py (compile_units, cùng dữ liệu 1.6A/1.6B đã nhập, KLTN_LLM_RUN=tach2), gắn mã đơn vị vào từng literal điều kiện/ngoại lệ,
rồi lấy `trich` của dòng 1.6A (cache propositions/BLLD_45-2019.tach2.json) mà literal đó đến từ. Trích của luật lệ = hợp trích của
(các dòng kết luận của đơn vị nguồn có cùng vị từ với đầu) + (mọi dòng điều kiện/ngoại lệ/con trỏ nằm trong thân). Kiểm: id, đơn vị,
đầu, đơn vị nguồn của luật lệ dựng lại phải trùng rules_BLLD_45-2019.jsonl; lệch thì dừng.
G4: dùng đúng HU_TU, am_tiet_noi_dung, cau_dan_cua của src/typed_rules.py; vòng lặp (a)/(b) chép từ chay_cong (không tách thành hàm ở đó).
Nguồn của luật lệ = r["unit"] (như "nguon" ở biểu diễn mới).
Chạy: python -I utils/llm_runs/typed_rules_m5.py   (chỉ đọc; ghi báo cáo máy vào docs/run_reports/typed_rules/typed_rules_m5_tach2.txt,
phần đọc tay phân loại thêm sau dòng "=== PHÂN LOẠI TAY ===" nên chạy lại sẽ ghi đè phần đó).
"""
import collections
import json
import os
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
os.environ["KLTN_LLM_RUN"] = "tach2"
sys.path.insert(0, str(ROOT / "src"))
import rules as R  # noqa: E402
import typed_rules as T  # noqa: E402

DOC = "BLLD_45-2019"
OUT = ROOT / "docs" / "run_reports" / "typed_rules" / "typed_rules_m5_tach2.txt"
DA_BIET = ["BLLD_45-2019.D175.K1.b", "BLLD_45-2019.D177.K4", "BLLD_45-2019.D162.K1", "BLLD_45-2019.D18.K2"]
SEED = 20260528
MARK = "=== PHÂN LOẠI TAY ==="


def build():
    a, pred_of, subj_of, kinds, order, _ = R.load(DOC)
    texts = {u: c.get("text") or "" for u, c in R.P.contexts(DOC).items()}
    orig = R.unit_groups

    def tagged(uid, rows, *args):
        groups, notes = orig(uid, rows, *args)
        for g in groups.values():
            for lits in (g["heads"], g["conds"], g["exc"], *g["or"].values()):
                for lit in lits:
                    lit["u"] = uid
        return groups, notes

    R.unit_groups = tagged
    rules, _ = R.compile_units(a, pred_of, subj_of, order, kinds, texts)
    R.unit_groups = orig
    return a, pred_of, rules


def trich_luat(a, pred_of, r):
    """-> (tập chuỗi trích, [mô tả dòng đã dùng])"""
    rows = set()
    for u in r["source_units"]:
        for i, d in enumerate(a[u]["dong"]):
            if d["loai"] == "menh_de" and d.get("vai") == "ket_luan" and pred_of.get((u, i), (None,))[0] == r["head"]["pred"]:
                rows.add((u, i))
    for lit in r["body"]:
        if lit["atom"] == "blocked" or "row" not in lit:
            continue
        if "u" in lit:
            rows.add((lit["u"], lit["row"]))
        elif lit.get("pointer"):  # literal con trỏ do add_pointers tạo, không có đơn vị: tìm dòng con_tro có đích trùng
            c = [(u, lit["row"]) for u in r["source_units"] if lit["row"] < len(a[u]["dong"])
                 and a[u]["dong"][lit["row"]]["loai"] == "con_tro" and lit["pointer"] in (a[u]["dong"][lit["row"]].get("targets") or [])]
            if len(c) != 1:
                raise SystemExit(f"không ghép được literal con trỏ {lit} của {r['id']}: {c}")
            rows.add(c[0])
        else:
            raise SystemExit(f"literal không có đơn vị: {lit} ({r['id']})")
    out = []
    for u, i in sorted(rows):
        out += [t for t in (a[u]["dong"][i].get("trich") or []) if isinstance(t, str)]
    return out, sorted(rows)


def tinh(units, co_chu, theo):
    flagged, khong_luat, so_b = {}, [], 0
    for u in co_chu:
        rs = theo.get(u, [])
        if not rs:
            khong_luat.append(u)
            continue
        tr = set()
        for r in rs:
            for t in r["trich"]:
                tr |= T.am_tiet(t)
        thieu = sorted(T.am_tiet_noi_dung(units[u]["text"]) - tr)
        cha = units[u].get("parent")
        cd = T.cau_dan_cua(units, cha)
        thieu_b = sorted(T.am_tiet_noi_dung(cd) - tr) if cd else []
        so_b += bool(cd)
        if thieu or thieu_b:
            flagged[u] = {"a": thieu, "b": thieu_b, "cha": cha}
    return flagged, khong_luat, so_b


# Chỉ ĐỀ XUẤT, đo độ nhạy (không đổi src/typed_rules.py): thêm tạm vào T.HU_TU rồi tính lại.
DE_XUAT = {
    "A": "phải được có quyền nghĩa vụ",
    "B": "phải được có quyền nghĩa vụ quy trường ngoài bao gồm loại",
}


def do_nhay(units, co_chu, theo):
    out, goc = [], T.HU_TU
    try:
        for k, ws in DE_XUAT.items():
            T.HU_TU = goc | frozenset(ws.split())
            f, _, _ = tinh(units, co_chu, theo)
            bien = [u for u in DA_BIET if u in f]
            out.append(f"  bộ {k} (+{ws}): bị báo {len(f)}; G4(a) {sum(1 for v in f.values() if v['a'])}; G4(b) {sum(1 for v in f.values() if v['b'])}; "
                       f"4 lỗi đã biết còn bị báo: {len(bien)}/4 {[u.split('.', 1)[1] for u in bien]}")
    finally:
        T.HU_TU = goc
    return out


def main():
    a, pred_of, rules = build()
    old = [json.loads(l) for l in open(ROOT / "data/processed_tach2/rules/rules_BLLD_45-2019.jsonl", encoding="utf-8")]
    if len(old) != len(rules) or any((o["id"], o["unit"], o["head"], o["source_units"]) != (r["id"], r["unit"], r["head"], r["source_units"])
                                     for o, r in zip(old, rules)):
        raise SystemExit("biên dịch lại không trùng rules_BLLD_45-2019.jsonl: dừng")
    pl = {}
    for line in open(ROOT / "data/processed_tach2/rules/rules_BLLD_45-2019.pl", encoding="utf-8"):
        if line.startswith("% r"):
            rid = line.split()[1]
        elif line.strip() and not line.startswith(("%", ":-")):
            pl[rid] = line.strip()
    theo = collections.defaultdict(list)
    for r in rules:
        r["trich"], r["dong_dung"] = trich_luat(a, pred_of, r)
        theo[r["unit"]].append(r)
    units = T.nap_don_vi(DOC)
    co_chu = sorted(u for u, i in units.items() if i.get("text") and T.dieu_cua(u))
    flagged, khong_luat, so_b = tinh(units, co_chu, theo)
    na = sum(1 for v in flagged.values() if v["a"])
    nb = sum(1 for v in flagged.values() if v["b"])
    both = sum(1 for v in flagged.values() if v["a"] and v["b"])
    L = [f"M5: cổng G4 (src/typed_rules.py) trên luật lệ tach2 {DOC}; không gọi API.", "",
         f"đơn vị có chữ (trong Điều): {len(co_chu)}; có luật lệ: {len(co_chu) - len(khong_luat)}; không có luật lệ (G4 sẽ đòi khong_quy_tac, KHÔNG tính vào số bị báo dưới đây): {len(khong_luat)}",
         f"luật lệ tach2: {len(rules)} (dựng lại trùng rules_{DOC}.jsonl về id, đơn vị, đầu, đơn vị nguồn); mọi luật lệ ghép được trích",
         f"đơn vị có luật lệ và có câu dẫn (xét G4(b)): {so_b}",
         f"BỊ BÁO: {len(flagged)}/{len(co_chu) - len(khong_luat)} đơn vị có luật lệ; G4(a): {na}; G4(b): {nb}; cả hai: {both}", ""]
    L.append("(i) 4 lỗi đã biết:")
    for u in DA_BIET:
        f = flagged.get(u)
        L.append(f"  {u}: có luật lệ={bool(theo.get(u))} " + ("KHÔNG BÁO" if not f else f"BÁO (a)={' '.join(f['a']) or '-'} | (b)={' '.join(f['b']) or '-'}"))
        L.append(f"    chữ: {units[u]['text'][:300]!r}")
        for r in theo.get(u, []):
            L.append(f"    {r['id']} [{r['how']}] {pl.get(r['id'], '?')[:300]}")
            L.append(f"      trích: {r['trich']}")
    L.append("")
    L.append("độ nhạy với hư từ đề xuất (thử tạm, KHÔNG sửa module):")
    L += do_nhay(units, co_chu, theo)
    L.append("")
    cnt = collections.Counter(w for v in flagged.values() for w in v["a"] + v["b"])
    L.append("âm tiết thiếu hay gặp nhất (số đơn vị bị báo có âm tiết đó, (a) và (b) cộng lại): " + ", ".join(f"{w}:{n}" for w, n in cnt.most_common(60)))
    L.append("")
    L.append(f"danh sách đơn vị bị báo ({len(flagged)}):")
    for u, v in sorted(flagged.items()):
        L.append(f"  {u} (a)={' '.join(v['a']) or '-'} | (b)={' '.join(v['b']) or '-'}")
    rng = random.Random(SEED)
    mau = sorted(rng.sample(sorted(flagged), min(20, len(flagged))))
    L += ["", f"MẪU 20 (random.Random({SEED}).sample trên danh sách bị báo đã sắp):"]
    for u in mau:
        v = flagged[u]
        L.append(f"- {u}")
        L.append(f"  chữ: {units[u]['text'][:400]!r}")
        cd = T.cau_dan_cua(units, v["cha"])
        if cd:
            L.append(f"  câu dẫn ({v['cha']}): {cd[:300]!r}")
        L.append(f"  thiếu (a): {' '.join(v['a']) or '-'} | thiếu (b): {' '.join(v['b']) or '-'}")
        for r in theo[u]:
            L.append(f"  {r['id']} [{r['how']}] {pl.get(r['id'], '?')[:300]}")
            L.append(f"    trích: {r['trich']}")
    old_txt = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
    tay = old_txt[old_txt.index(MARK):] if MARK in old_txt else ""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(L) + "\n" + (("\n" + tay) if tay else ""), encoding="utf-8")
    print("\n".join(L[:12]))
    print("ghi", OUT)


if __name__ == "__main__":
    main()
