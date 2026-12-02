"""Kiểm lược đồ hai file của bộ giấu (đầu vào câu hỏi + đáp án) và chia dev/test tất định.

Chủ đề tài tự chạy trên file thật ở NGOÀI repo (AGENT_RULES mục 8: agent không được thấy gold). Vì thế script này KHÔNG BAO GIỜ in chữ lấy từ nội dung file:
chỉ in số lượng và dòng `mid:tên_trường:mã_lỗi` (mã lỗi là từ khoá cố định). Một mid không phải chuỗi ngắn an toàn thì được thay bằng `dong<N>` (N là chỉ số dòng, từ 1).
Giá trị lạ của nhãn đúng/sai chỉ tính vào lỗi `ngoai_tap`; pham_vi và loai chỉ cần là chuỗi không rỗng.
Chia dev/test theo nhóm (số gốc của mid), phân tầng theo pham_vi của bộ nhãn được chọn bằng --bo-nhan.
Dùng:  python -X utf8 -I utils/question_answering_check_gold.py --dau-vao <eval_input.jsonl> --dap-an <dap_an.jsonl> [--bo-nhan bld2019|theo_ngay] [--hat-giong N] [--ty-le-dev 0.5] [--liet-ke-truong a,b]
Thoát: 0 không lỗi; 1 có lỗi lược đồ; 2 từ chối chạy (đường dẫn trong repo, tham số hay file không đọc được).
"""
import argparse
import collections
import datetime
import json
import random
import re
import sys
from pathlib import Path

NHAN_DUNG = ("đúng", "sai", "không đủ căn cứ")
CAN_CU_RE = re.compile(r"^BLLD_45-2019\.D\d+(\.K\d+(\.(dd|[a-z]))?)?$")
MID_AN_TOAN_RE = re.compile(r"^[A-Za-z0-9_.\-]{1,40}$")
NHOM_RE = re.compile(r"^(.*?\d+)[A-Za-z]*$")  # X-001a, X-001b -> nhóm X-001
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
HAT_GIONG_MAC_DINH = 20261202
TY_LE_DEV_MAC_DINH = 0.5
TEN_FILE_CHIA = "chia_dev_test.json"
LIET_KE_TOI_DA = 8
NHAN_DAI_TOI_DA = 30
TRUONG_CAM_LIET_KE = ("ghi_chu", "nguon_url", "ma_cau_hoi", "tinh_huong", "menh_de", "mid")
# bộ trường: (nhãn đúng/sai, căn cứ, phạm vi)
BO_TRUONG = {
    "bld2019": ("nhan_neu_ap_BLLD2019", "can_cu_BLLD2019_tuong_ung", "pham_vi_neu_ap_BLLD2019"),
    "theo_ngay": ("nhan_dung", "can_cu_dung", "pham_vi"),
}
REPO_ROOTS = (Path("/Users/tu/Documents/KLTN"), Path(__file__).resolve().parent.parent)


def in_repo(path):
    p = Path(path).resolve()
    for root in REPO_ROOTS:
        r = root.resolve()
        if p == r or r in p.parents:
            return True
    return False


def valid_date(v):
    if not DATE_RE.match(v):
        return False
    try:
        datetime.date.fromisoformat(v)
    except ValueError:
        return False
    return True


def read_rows(path):
    """Trả (rows, bad): rows là list (chỉ_số_dòng, dict); bad là list chỉ số dòng không phải JSON object hợp lệ. Bỏ qua dòng trắng."""
    rows, bad = [], []
    with open(path, "rb") as f:
        for i, raw in enumerate(f, 1):
            try:
                text = raw.decode("utf-8-sig" if i == 1 else "utf-8")
            except UnicodeDecodeError:
                bad.append(i)
                continue
            if not text.strip():
                continue
            try:
                obj = json.loads(text)
            except ValueError:
                bad.append(i)
                continue
            if not isinstance(obj, dict):
                bad.append(i)
                continue
            rows.append((i, obj))
    return rows, bad


class Report:
    def __init__(self):
        self.lines = []
        self.codes = collections.Counter()

    def add(self, label, field, code):
        self.lines.append(f"{label}:{field}:{code}")
        self.codes[code] += 1


def label_of(line_no, row):
    mid = row.get("mid")
    return mid if isinstance(mid, str) and MID_AN_TOAN_RE.match(mid) else f"dong{line_no}"


def check_mid_unique(rows, rep):
    """Kiểm trường mid (có, là chuỗi không rỗng, duy nhất). Trả dict mid -> chỉ số dòng đầu tiên."""
    seen = {}
    for i, row in rows:
        lab = label_of(i, row)
        mid = row.get("mid")
        if "mid" not in row or mid is None or mid == "":
            rep.add(lab, "mid", "thieu")
        elif not isinstance(mid, str):
            rep.add(lab, "mid", "sai_kieu")
        elif mid in seen:
            rep.add(lab, "mid", "trung_mid")
        else:
            seen[mid] = i
    return seen


def check_text(row, lab, field, rep):
    if field not in row or row[field] is None:
        rep.add(lab, field, "thieu")
    elif not isinstance(row[field], str):
        rep.add(lab, field, "sai_kieu")
    elif not row[field].strip():
        rep.add(lab, field, "thieu")


def check_date(row, lab, field, rep, allow_none=True):
    if field not in row:
        rep.add(lab, field, "thieu")
    elif row[field] is None:
        if not allow_none:
            rep.add(lab, field, "thieu")
    elif not isinstance(row[field], str):
        rep.add(lab, field, "sai_kieu")
    elif not valid_date(row[field]):
        rep.add(lab, field, "sai_dang")


def check_enum(row, lab, field, allowed, rep):
    """Trả giá trị nếu thuộc tập, ngược lại báo lỗi và trả None."""
    if field not in row or row[field] is None:
        rep.add(lab, field, "thieu")
    elif not isinstance(row[field], str):
        rep.add(lab, field, "sai_kieu")
    elif row[field] not in allowed:
        rep.add(lab, field, "ngoai_tap")
    else:
        return row[field]
    return None


def check_nonempty_str(row, lab, field, rep):
    """Trả chuỗi nếu không rỗng, ngược lại báo lỗi và trả None."""
    if field not in row or row[field] is None:
        rep.add(lab, field, "thieu")
    elif not isinstance(row[field], str):
        rep.add(lab, field, "sai_kieu")
    elif not row[field].strip():
        rep.add(lab, field, "thieu")
    else:
        return row[field]
    return None


def check_can_cu(row, lab, field, rep):
    """Trả (hợp lệ, rỗng). Danh sách rỗng là bình thường (căn cứ ngoài BLLĐ 2019); chỉ thiếu khoá, sai kiểu, sai dạng mới là lỗi."""
    cc = row.get(field, None)
    if field not in row or cc is None:
        rep.add(lab, field, "thieu")
    elif not isinstance(cc, list) or any(not isinstance(x, str) for x in cc):
        rep.add(lab, field, "sai_kieu")
    elif any(not CAN_CU_RE.match(x) for x in cc):
        rep.add(lab, field, "sai_dang")
    else:
        return True, not cc
    return False, False


def check_input(rows, rep):
    mids = check_mid_unique(rows, rep)
    for i, row in rows:
        lab = label_of(i, row)
        check_text(row, lab, "tinh_huong", rep)
        check_text(row, lab, "menh_de", rep)
        check_date(row, lab, "ngay_hoi", rep, allow_none=False)
    return mids


def check_answers(rows, rep, bo):
    """Kiểm cả hai bộ trường: bộ được chọn bắt buộc, bộ kia chỉ kiểm khi khoá có mặt.
    Trả (mids, dist_nhan, pham_vi_of, thong_ke); pham_vi_of: mid -> pham_vi (bộ được chọn)."""
    mids = check_mid_unique(rows, rep)
    dist_nhan = collections.Counter()
    pham_vi_of = {}
    stats = {"can_cu_rong": 0, "khop_khac_true": 0}
    for i, row in rows:
        lab = label_of(i, row)
        for name, (f_nhan, f_cc, f_pv) in BO_TRUONG.items():
            chosen = name == bo
            if chosen or f_nhan in row:
                nhan = check_enum(row, lab, f_nhan, NHAN_DUNG, rep)
                if chosen and nhan is not None:
                    dist_nhan[nhan] += 1
            if chosen or f_pv in row:
                pv = check_nonempty_str(row, lab, f_pv, rep)
                if chosen and pv is not None and isinstance(row.get("mid"), str):
                    pham_vi_of.setdefault(row["mid"], pv)
            if chosen or f_cc in row:
                ok, empty = check_can_cu(row, lab, f_cc, rep)
                if chosen and ok and empty:
                    stats["can_cu_rong"] += 1
        check_nonempty_str(row, lab, "loai", rep)
        check_date(row, lab, "ngay_tra_loi", rep)
        if row.get("khop_luat_su") is not True:
            stats["khop_khac_true"] += 1
    return mids, dist_nhan, pham_vi_of, stats


def nhom_of(mid):
    m = NHOM_RE.match(mid)
    return m.group(1) if m else mid


def short_label(v):
    """Nhãn ngắn được phép in: chuỗi một dòng, dài tối đa 30 ký tự, không phải mã căn cứ hay ngày."""
    return (isinstance(v, str) and 0 < len(v) <= NHAN_DAI_TOI_DA and "\n" not in v and "\r" not in v
            and not CAN_CU_RE.match(v) and not DATE_RE.match(v) and v == v.strip())


def split_dev_test(pham_vi_of, seed, ty_le):
    """Chia THEO NHÓM (số gốc của mid), phân tầng theo pham_vi của dòng đầu (mid sắp tăng) của nhóm; mỗi tầng sắp nhóm rồi xáo bằng một Random(seed);
    round-half-up(ty_le * n) nhóm đầu làm dev. Trả (dev, test, per) với per: list [(tầng, số nhóm dev, số nhóm test)] theo thứ tự tầng đã sắp."""
    rng = random.Random(seed)
    group_pv, group_mids = {}, collections.defaultdict(list)
    for mid in sorted(pham_vi_of):
        g = nhom_of(mid)
        group_mids[g].append(mid)
        group_pv.setdefault(g, pham_vi_of[mid])
    strata = collections.defaultdict(list)
    for g, pv in group_pv.items():
        strata[pv].append(g)
    dev_g, test_g, per = [], [], []
    for pv in sorted(strata):
        gs = sorted(strata[pv])
        rng.shuffle(gs)
        n_dev = int(len(gs) * ty_le + 0.5)
        dev_g += gs[:n_dev]
        test_g += gs[n_dev:]
        per.append((pv, n_dev, len(gs) - n_dev))
    assert not set(dev_g) & set(test_g), "nhóm nằm ở cả dev và test"
    dev = sorted(m for g in dev_g for m in group_mids[g])
    test = sorted(m for g in test_g for m in group_mids[g])
    assert not set(dev) & set(test)
    return dev, test, per


def parse_args(argv):
    ap = argparse.ArgumentParser(description="Kiểm lược đồ bộ giấu và chia dev/test (không in nội dung file).")
    ap.add_argument("--dau-vao", required=True, help="file eval_input .jsonl")
    ap.add_argument("--dap-an", required=True, help="file đáp án .jsonl")
    ap.add_argument("--hat-giong", type=int, default=HAT_GIONG_MAC_DINH)
    ap.add_argument("--ty-le-dev", type=float, default=TY_LE_DEV_MAC_DINH)
    ap.add_argument("--bo-nhan", choices=sorted(BO_TRUONG), default="bld2019", help="bộ trường dùng để kiểm, chia và thống kê")
    ap.add_argument("--liet-ke-truong", default="", help="tên các trường (cách nhau dấu phẩy) cần in TẬP GIÁ TRỊ; chỉ in khi tối đa 8 giá trị khác nhau, mỗi giá trị là nhãn một dòng dài tối đa 30 ký tự (không phải mã căn cứ, không phải ngày)")
    return ap.parse_args(argv)


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    args = parse_args(sys.argv[1:] if argv is None else argv)
    if not 0.0 <= args.ty_le_dev <= 1.0:
        print("từ chối: --ty-le-dev phải trong [0, 1]")
        return 2
    if in_repo(args.dau_vao) or in_repo(args.dap_an):
        print("từ chối: file bộ giấu không được nằm trong repo")
        return 2
    try:
        in_rows, in_bad = read_rows(args.dau_vao)
        an_rows, an_bad = read_rows(args.dap_an)
    except OSError:
        print("từ chối: không đọc được một trong hai file")
        return 2

    rep = Report()
    for i in in_bad:
        rep.add(f"dong{i}", "json", "sai_json")
    in_mids = check_input(in_rows, rep)
    n_in_bad = len(rep.lines)
    for i in an_bad:
        rep.add(f"dong{i}", "json", "sai_json")
    an_mids, dist_nhan, pham_vi_of, stats = check_answers(an_rows, rep, args.bo_nhan)
    for only, line_of in ((sorted(set(in_mids) - set(an_mids)), in_mids), (sorted(set(an_mids) - set(in_mids)), an_mids)):
        for m in only:
            rep.add(m if MID_AN_TOAN_RE.match(m) else f"dong{line_of[m]}", "mid", "mid_khong_khop")
    in_mids, an_mids = set(in_mids), set(an_mids)

    print(f"dong dau_vao: {len(in_rows) + len(in_bad)} (hop le JSON: {len(in_rows)})")
    print(f"dong dap_an: {len(an_rows) + len(an_bad)} (hop le JSON: {len(an_rows)})")
    print(f"mid chi co o dau_vao: {len(in_mids - an_mids)}; mid chi co o dap_an: {len(an_mids - in_mids)}")
    for line in rep.lines:
        print(line)
    print(f"tong loi: {len(rep.lines)}")
    for code in sorted(rep.codes):
        print(f"loi {code}: {rep.codes[code]}")
    for field in [f.strip() for f in args.liet_ke_truong.split(",") if f.strip()]:
        if field in TRUONG_CAM_LIET_KE:
            print(f"gia tri {field}: tu choi (truong khong bao gio duoc liet ke)")
            continue
        vals = collections.Counter(r.get(field) if isinstance(r.get(field), str) else None for _, r in an_rows)
        if len(vals) <= LIET_KE_TOI_DA and all(short_label(v) for v in vals):
            print(f"gia tri {field}: " + ", ".join(f"{v}={n}" for v, n in sorted(vals.items())))
        else:
            print(f"gia tri {field}: {len(vals)} gia tri khac nhau (qua nhieu, hay khong phai nhan ngan mot dong): khong in")
    ten_pv, ten_loai = BO_TRUONG[args.bo_nhan][2], "loai"
    print(f"bo nhan: {args.bo_nhan}")
    print(f"phan bo {BO_TRUONG[args.bo_nhan][0]}: " + ", ".join(f"{v}={dist_nhan[v]}" for v in NHAN_DUNG))
    print(f"so dong can_cu rong ({BO_TRUONG[args.bo_nhan][1]}): {stats['can_cu_rong']}")
    print(f"so dong khop_luat_su khac true: {stats['khop_khac_true']}")
    print(f"so gia tri khac nhau cua {ten_pv}: {len(set(pham_vi_of.values()))}")

    if rep.lines:
        return 1
    dev, test, per = split_dev_test(pham_vi_of, args.hat_giong, args.ty_le_dev)
    so_nhom = {}
    for k, (pv, nd, nt) in enumerate(per):
        so_nhom[pv if short_label(pv) else f"tang{k + 1}"] = {"dev": nd, "test": nt}
    out = Path(args.dau_vao).resolve().parent / TEN_FILE_CHIA
    out.write_text(json.dumps({"hat_giong": args.hat_giong, "ty_le_dev": args.ty_le_dev, "theo_nhom": True, "bo_nhan": args.bo_nhan,
                               "tang_theo": ten_pv, "so_nhom_theo_tang": so_nhom, "dev": dev, "test": test}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"chia theo nhom: dev={len(dev)} mid, test={len(test)} mid; da ghi {TEN_FILE_CHIA} canh file dau_vao")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
