"""Bộ chấm hỏi đáp (thẻ docs/design/question_answering.md, mục "Bộ chấm và quy lỗi về tầng"; AGENT_RULES 6.4, 8.2).

Chủ đề tài tự chạy trên gold thật ở NGOÀI repo. Chỉ in SỐ TỔNG HỢP: không in mid, không in chữ của tình huống/mệnh đề/khái niệm, không in
giá trị trường theo từng câu. Nhãn nhan_* và ly_do chỉ được in khi thuộc tập đã biết (ngoài tập in là "khac"); pham_vi và loai là nhãn phân loại của
chủ đề tài, in theo mọi giá trị có trong file nếu là chuỗi một dòng <= 30 ký tự và <= 8 giá trị khác nhau (vượt thì gộp thành "khac", không in tên).
--bo-nhan bld2019 (mặc định): nhan_neu_ap_BLLD2019, can_cu_BLLD2019_tuong_ung, pham_vi_neu_ap_BLLD2019; theo_ngay: nhan_dung, can_cu_dung, pham_vi.

Dùng:  python -X utf8 -I utils/question_answering_score.py --pred eval_pred.jsonl [--pred eval_pred_lan2.jsonl ...] --dap-an <dap_an.jsonl>
           [--bo-nhan bld2019|theo_ngay] [--chia chia_dev_test.json --tap dev|test] [--kb-dir data/processed/scasp_compile]
Từ chối (thoát mã 2) nếu --dap-an, --pred hay --chia nằm trong gốc repo."""
import argparse
import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))  # -I không tự thêm thư mục script

GOLD_LABELS = ["đúng", "sai", "không đủ căn cứ"]
SYS_LABELS = ["ket_luan_duoc", "bi_bac", "chua_du_can_cu"]
UNANSWERED = ["khong_tra_loi", "loi"]
MAP = {"ket_luan_duoc": "đúng", "bi_bac": "sai", "chua_du_can_cu": "không đủ căn cứ"}
MAX_NHAN_LEN = 30
MAX_NHAN_KHAC_NHAU = 8
BO_KHOA = {"bld2019": ("nhan_neu_ap_BLLD2019", "can_cu_BLLD2019_tuong_ung", "pham_vi_neu_ap_BLLD2019"),
           "theo_ngay": ("nhan_dung", "can_cu_dung", "pham_vi")}
LY_DO_RIENG = ["xung_dot", "so_nhap_nhang", "khung_khong_ro", "nhieu_so", "can_cu_rong", "thieu_X", "khong_co_dau"]
TANG = ["tim_ung_vien", "dich_cau_hoi", "KB", "ngoai_BLLD2019_khong_can_cu", "khac"]
KB_DIR_MAC_DINH = ROOT / "data" / "processed" / "scasp_compile"


def in_repo(p):
    p = Path(p).resolve()
    return p == ROOT or ROOT in p.parents


def safe(v, allowed):
    return v if v in allowed else "khac"


def label_ok(v):
    return isinstance(v, str) and 0 < len(v) <= MAX_NHAN_LEN and v.isprintable()


def label_groups(gold, key):
    """Trả {mid: nhãn đã làm sạch}: chuỗi một dòng hợp lệ giữ nguyên; sai dạng hoặc quá 8 giá trị khác nhau thì "khac"."""
    vals = {g[key] for g in gold.values() if label_ok(g.get(key))}
    if len(vals) > MAX_NHAN_KHAC_NHAU:
        return {m: "khac" for m in gold}
    return {m: (g[key] if label_ok(g.get(key)) else "khac") for m, g in gold.items()}


def prepare_gold(rows, bo):
    """Chuẩn hoá gold về khoá nội bộ _nhan, _cc, _pv, _loai theo bộ nhãn đã chọn; ném ValueError nếu sai lược đồ."""
    k_nhan, k_cc, k_pv = BO_KHOA[bo]
    gold = {}
    for r in rows:
        ok = (isinstance(r.get("mid"), str) and r.get(k_nhan) in GOLD_LABELS and isinstance(r.get(k_cc), list)
              and all(isinstance(u, str) for u in r[k_cc]))
        if not ok:
            raise ValueError(k_nhan)
        gold.setdefault(r["mid"], {**r, "_nhan": r[k_nhan], "_cc": r[k_cc], "_pv_raw": r.get(k_pv), "_loai_raw": r.get("loai")})
    pv, lo = label_groups({m: {"x": g["_pv_raw"]} for m, g in gold.items()}, "x"), label_groups({m: {"x": g["_loai_raw"]} for m, g in gold.items()}, "x")
    for m, g in gold.items():
        g["_pv"], g["_loai"] = pv[m], lo[m]
    return gold


def read_jsonl(path):
    rows = []
    with Path(path).open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def unit_match(gold_unit, unit):
    """Đơn vị gold 'D10' khớp 'D10' và mọi đơn vị bắt đầu bằng 'D10.'; so theo tiền tố đã cắt ở dấu chấm, nên D1 không khớp D10."""
    return unit == gold_unit or unit.startswith(gold_unit + ".")


def any_match(gold_units, units):
    return any(unit_match(g, u) for g in gold_units for u in units)


def gold_atoms(kb, gold_units):
    """Atom xuất hiện ở đầu hay thân của mệnh đề có don_vi khớp một đơn vị gold."""
    out = set()
    for c in kb.clauses:
        if any_match(gold_units, [c["don_vi"]]):
            out.update(c["args"])
            for _, _, args in c["body"]:
                out.update(args)
    return out


def tier(kb, gold_units, trace):
    if trace is None:
        return "khac"
    cand = set()
    for key in ("ung_vien_A", "ung_vien_X"):
        for v in (trace.get(key) or {}).values():
            cand.add(v.get("atom"))
    if not (gold_atoms(kb, gold_units) & cand):
        return "tim_ung_vien"
    if not any_match(gold_units, trace.get("dau_khop") or []):
        return "dich_cau_hoi"
    return "KB"


def load_trace(pred_path, rel):
    if not rel:
        return None
    base = Path(pred_path).resolve().parent
    p = (base / rel).resolve()
    if base not in p.parents or not p.is_file():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def ly_do_key(s):
    """Chỉ phần trước dấu ':' và chỉ khi trông như mã (chữ thường, số, gạch dưới); còn lại là 'khac' (ly_do có thể mang chữ lấy từ câu hỏi)."""
    k = str(s or "").split(":")[0]
    return k if re.fullmatch(r"[A-Za-z0-9_]{1,40}", k) else "khac"


def score_run(pred_path, gold, kb):
    """Trả dict số tổng hợp cho một lần chạy; gold: {mid: dict}."""
    preds = {}
    for r in read_jsonl(pred_path):
        preds.setdefault(r.get("mid"), r)
    res = {"n": len(gold), "sys": {}, "ly_do": collections.Counter(), "tang": collections.Counter()}
    for mid, g in gold.items():
        p = preds.get(mid)
        if p is None:
            lab, ly = "khong_tra_loi", "thieu_pred"
        else:
            lab, ly = p.get("nhan"), ly_do_key(p.get("ly_do"))
            if lab not in SYS_LABELS + UNANSWERED:
                lab = "khong_tra_loi"
        mapped = MAP.get(lab)  # None nếu chưa trả lời
        res["sys"][mid] = mapped
        if mapped is None:
            res["ly_do"][ly] += 1
        elif mapped != g["_nhan"] and not g["_cc"]:
            res["tang"]["ngoai_BLLD2019_khong_can_cu"] += 1  # không có đơn vị gold để so
        elif mapped != g["_nhan"] and kb is not None:
            res["tang"][tier(kb, g["_cc"], load_trace(pred_path, p.get("trace")))] += 1
        elif mapped != g["_nhan"]:
            res["tang"]["khac"] += 1
    return res


def pct(a, b):
    return f"{a}/{b} = {100.0 * a / b:.1f}%" if b else f"{a}/0"


def report_run(res, gold, head):
    n = res["n"]
    ans = {m for m, v in res["sys"].items() if v is not None}
    print(f"== {head} ==")
    print(f"(1) số câu: {n}; đã trả lời: {len(ans)}; độ phủ chung: {pct(len(ans), n)}")
    pvs = sorted({g["_pv"] for g in gold.values()})
    los = sorted({g["_loai"] for g in gold.values()})
    for pv in pvs:
        ms = [m for m in gold if gold[m]["_pv"] == pv]
        print(f"    phủ pham_vi={pv}: {pct(sum(m in ans for m in ms), len(ms))}")
    print("(2) ma trận nhầm lẫn (hàng: gold, cột: hệ thống), nghiêm:")
    cols = SYS_LABELS + ["chua_tra_loi"]
    print("    " + "gold \\ hệ thống".ljust(18) + "".join(c.rjust(16) for c in cols))
    mat = collections.Counter()
    for m, g in gold.items():
        v = res["sys"][m]
        col = {"đúng": "ket_luan_duoc", "sai": "bi_bac", "không đủ căn cứ": "chua_du_can_cu"}[v] if v else "chua_tra_loi"
        mat[(g["_nhan"], col)] += 1
    for gl in GOLD_LABELS:
        print("    " + gl.ljust(18) + "".join(str(mat[(gl, c)]).rjust(16) for c in cols))
    ok = lambda ms: sum(res["sys"][m] == gold[m]["_nhan"] for m in ms)  # noqa: E731
    print(f"    độ đúng nghiêm chung: {pct(ok(gold), n)}")
    for pv in pvs:
        ms = [m for m in gold if gold[m]["_pv"] == pv]
        print(f"    độ đúng nghiêm pham_vi={pv}: {pct(ok(ms), len(ms))}")
    for lo in los:
        ms = [m for m in gold if gold[m]["_loai"] == lo]
        print(f"    độ đúng nghiêm loai={lo}: {pct(ok(ms), len(ms))}")
    kl = [m for m, g in gold.items() if "khop_luat_su" in g and g["khop_luat_su"] is not True]
    kl_sai = sum(res["sys"][m] is not None and res["sys"][m] != gold[m]["_nhan"] for m in kl)
    print(f"    số câu có khop_luat_su khác true: {len(kl)}; trong đó hệ thống trả lời sai nhãn: {kl_sai}")
    print(f"    RIÊNG ô gold sai -> hệ thống chua_du_can_cu: {mat[('sai', 'chua_du_can_cu')]}")
    print("(3) nhóm chưa trả lời/lỗi theo ly_do:")
    for k, v in sorted(res["ly_do"].items(), key=lambda kv: (-kv[1], kv[0])):
        print(f"    {k}: {v}")
    if not res["ly_do"]:
        print("    (không có)")
    print("    các ly_do riêng: " + ", ".join(f"{k}={res['ly_do'].get(k, 0)}" for k in LY_DO_RIENG))
    wrong = sum(res["tang"].values())
    print(f"(4) quy lỗi về tầng cho {wrong} câu đã trả lời sai nhãn:")
    for t in TANG:
        print(f"    {t}: {res['tang'].get(t, 0)}")


def report_runs(runs, gold):
    print("(5) các lần chạy lặp:")
    if len(runs) < 2:
        print("    một lần chạy: chưa có khoảng nhiễu")
        return
    accs = []
    for i, r in enumerate(runs, 1):
        k = sum(r["sys"][m] == gold[m]["_nhan"] for m in gold)
        accs.append(100.0 * k / len(gold) if gold else 0.0)
        print(f"    lần {i}: độ đúng nghiêm {pct(k, len(gold))}")
    print(f"    trung bình: {sum(accs) / len(accs):.1f}%; độ lệch (cao nhất trừ thấp nhất): {max(accs) - min(accs):.1f} điểm phần trăm")
    changed = sum(len({r["sys"][m] for r in runs}) > 1 for m in gold)
    print(f"    số câu đổi nhãn giữa các lần: {changed}/{len(gold)}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--pred", action="append", required=True)
    ap.add_argument("--dap-an", required=True)
    ap.add_argument("--bo-nhan", choices=sorted(BO_KHOA), default="bld2019")
    ap.add_argument("--chia")
    ap.add_argument("--tap", choices=["dev", "test"])
    ap.add_argument("--kb-dir", default=str(KB_DIR_MAC_DINH))
    a = ap.parse_args(argv)
    for p in [a.dap_an, *a.pred] + ([a.chia] if a.chia else []):
        if in_repo(p):
            print("từ chối: file đáp án, dự đoán hay chia nằm trong gốc repo (AGENT_RULES 8.1); đặt ngoài repo")
            return 2
    if bool(a.chia) != bool(a.tap):
        print("từ chối: --chia và --tap đi cùng nhau")
        return 2
    try:
        gold = prepare_gold(read_jsonl(a.dap_an), a.bo_nhan)
    except ValueError:
        print("từ chối: một dòng đáp án sai lược đồ (mid, nhãn, hay danh sách căn cứ của bộ đã chọn); không in dòng đó")
        return 2
    if a.chia:
        keep = set(json.loads(Path(a.chia).read_text(encoding="utf-8"))[a.tap])
        gold = {m: g for m, g in gold.items() if m in keep}
    if not gold:
        print("từ chối: không có câu nào để chấm")
        return 2
    import question_answering as qa
    try:
        kb = qa.KB(a.kb_dir, check_hash=False)
    except (OSError, ValueError):
        kb = None
        print("cảnh báo: không đọc được KB; mục (4) quy hết về 'khac'")
    runs = [score_run(p, gold, kb) for p in a.pred]
    for i, r in enumerate(runs, 1):
        report_run(r, gold, f"lần chạy {i}" if len(runs) > 1 else "một lần chạy")
    report_runs(runs, gold)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
