"""Khảo sát THỐNG KÊ hai file của bộ giấu (đầu vào câu hỏi + đáp án), để chủ đề tài dán đầu ra cho agent mà không lộ nội dung.

Chủ đề tài tự chạy trên file thật ở NGOÀI repo (AGENT_RULES mục 8). Script này KHÔNG BAO GIỜ in chữ lấy từ nội dung file:
- Không in tinh_huong, menh_de, trường chữ tự do, mã căn cứ thật, mid cụ thể (chỉ dải số thứ tự).
- Chỉ in: số đếm; tên khoá nếu là định danh ngắn; giá trị của trường phân loại nếu MỌI giá trị là nhãn ngắn (hoặc nằm trong NHAN_BIET, hằng của script);
  dạng trừu tượng của căn cứ (số thành <n>, chữ thường đơn lẻ thành <c>); tiền tố mid/căn cứ nếu là định danh ngắn.
Dùng:  python -X utf8 -I utils/question_answering_survey_gold.py --dau-vao <eval_input.jsonl> --dap-an <dap_an.jsonl>
Thoát: 0 xong; 2 từ chối chạy (đường dẫn trong repo, tham số hay file không đọc được).
Chạy được trên Python 3.9 (chỉ thư viện chuẩn).
"""
import argparse
import collections
import datetime
import json
import re
import sys
import unicodedata
from pathlib import Path

KHOA_MONG_DOI_DAU_VAO = ("mid", "tinh_huong", "menh_de", "ngay_hoi")
KHOA_MONG_DOI_DAP_AN = ("mid", "nhan_dung", "can_cu_dung", "pham_vi", "loai", "ngay_tra_loi")
NHAN_BIET = ("đúng", "sai", "không đủ căn cứ")  # hằng của script: được in dù có dấu cách hay dấu tiếng Việt
LIET_KE_TOI_DA = 15  # chỉ liệt kê khi số giá trị khác nhau < 15
NHAN_RE = re.compile(r"^[A-Za-z0-9_\-.]{1,30}$")
TEN_KHOA_RE = re.compile(r"^[A-Za-z0-9_\-.]{1,40}$")
TIEN_TO_RE = re.compile(r"^[A-Za-z]+(_[A-Za-z0-9]+)*(-[0-9]{4})?$")  # tiền tố văn bản của căn cứ
TIEN_TO_MID_RE = re.compile(r"^[A-Za-z0-9_.]{1,20}$")
MID_RE = re.compile(r"^(.+)-([0-9]{1,9})([A-Za-z]{0,3})$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
KHOANG_MID = 25
IN_TOI_DA_DANG = 40
REPO_ROOTS = (Path("/Users/tu/Documents/KLTN"), Path(__file__).resolve().parent.parent)


def in_repo(path):
    p = Path(path).resolve()
    for root in REPO_ROOTS:
        r = root.resolve()
        if p == r or r in p.parents:
            return True
    return False


def valid_date(v):
    if not isinstance(v, str) or not DATE_RE.match(v):
        return False
    try:
        datetime.date.fromisoformat(v)
    except ValueError:
        return False
    return True


def read_rows(path):
    """Trả (rows, stats). rows: list (chỉ_số_dòng, dict). stats: dòng vật lý, dòng trắng, dòng hỏng."""
    rows = []
    st = {"vat_ly": 0, "trang": 0, "hong": 0}
    with open(path, "rb") as f:
        for i, raw in enumerate(f, 1):
            st["vat_ly"] += 1
            try:
                text = raw.decode("utf-8-sig" if i == 1 else "utf-8")
            except UnicodeDecodeError:
                st["hong"] += 1
                continue
            if not text.strip():
                st["trang"] += 1
                continue
            try:
                obj = json.loads(text)
            except ValueError:
                st["hong"] += 1
                continue
            if not isinstance(obj, dict):
                st["hong"] += 1
                continue
            rows.append((i, obj))
    st["doi_tuong"] = len(rows)
    return rows, st


def type_name(v):
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "bool"
    if isinstance(v, (int, float)):
        return "so"
    if isinstance(v, str):
        return "chuoi"
    if isinstance(v, list):
        return "danh_sach"
    if isinstance(v, dict):
        return "doi_tuong"
    return "khac"


def median_low(xs):
    s = sorted(xs)
    return s[(len(s) - 1) // 2]


def abstract_code(s):
    """Dạng trừu tượng của mã căn cứ, hoặc None nếu không theo dạng (khi đó KHÔNG được in)."""
    if not isinstance(s, str):
        return None
    parts = s.split(".")
    if len(parts) < 2 or len(parts[0]) > 40 or not TIEN_TO_RE.match(parts[0]):
        return None
    out = [parts[0]]
    for p in parts[1:]:
        m = re.match(r"^([A-Z]{1,3})[0-9]{1,6}$", p)
        if m:
            out.append(m.group(1) + "<n>")
        elif re.match(r"^[a-z]$", p):
            out.append("<c>")
        elif p == "dd":
            out.append("dd")
        else:
            return None
    return ".".join(out)


def printable_value(v):
    """Giá trị phân loại được phép in: số, bool, nhãn ngắn không giống mã căn cứ, hoặc hằng NHAN_BIET."""
    if isinstance(v, bool) or isinstance(v, (int, float)):
        return True
    if isinstance(v, str):
        if v in NHAN_BIET:
            return True
        return bool(NHAN_RE.match(v)) and abstract_code(v) is None
    return False


def show_value(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, str):
        return v
    return repr(v)


def parse_mid(mid):
    """(tiền tố, số, hậu tố) hoặc None."""
    if not isinstance(mid, str):
        return None
    m = MID_RE.match(mid)
    if not m:
        return None
    return m.group(1), int(m.group(2)), m.group(3)


def safe_prefix(p):
    return p if TIEN_TO_MID_RE.match(p) else "<tien_to_la>"


class File:
    def __init__(self, name, path, expected):
        self.name = name
        self.expected = expected
        self.rows, self.stats = read_rows(path)
        self.keys = sorted({k for _, r in self.rows for k in r})
        self.display = {}
        n = 0
        for k in self.keys:
            if TEN_KHOA_RE.match(k):
                self.display[k] = k
            else:
                n += 1
                self.display[k] = "khoa_la_%d" % n

    def col(self, key):
        return [(i, r[key]) for i, r in self.rows if key in r]

    def is_date_field(self, key):
        if "ngay" in key.lower():
            return True
        return any(isinstance(v, str) and DATE_RE.match(v) for _, v in self.col(key))


def has_cc_value(v):
    return isinstance(v, list) and len(v) > 0


def build_cc_map(files):
    m = {}
    for f in files:
        if "can_cu_dung" not in f.keys:
            continue
        for _, r in f.rows:
            mid = r.get("mid")
            if isinstance(mid, str):
                m[mid] = m.get(mid, False) or has_cc_value(r.get("can_cu_dung"))
    return m


def cc_status(f, row, cc_map):
    """True/False hoặc None (không xác định)."""
    if "can_cu_dung" in f.keys:
        return has_cc_value(row.get("can_cu_dung"))
    mid = row.get("mid")
    if isinstance(mid, str) and mid in cc_map:
        return cc_map[mid]
    return None


def length_stats(strs):
    if not strs:
        return "khong co gia tri chuoi"
    ls = [len(s) for s in strs]
    return "do dai ky tu min/trung vi/max = %d/%d/%d; dong rong=%d" % (min(ls), median_low(ls), max(ls), sum(1 for s in strs if not s.strip()))


HIEM_NGUONG = 2  # giá trị xuất hiện < 2 dòng bị gộp thành <gia_tri_hiem> (chữ tự do hay trùng dạng nhãn nhưng hiếm khi lặp)
NHAN_HIEM = "<gia_tri_hiem>"


def label_map(f, k):
    """Trả (cnt, ánh xạ (kiểu,giá trị) -> nhãn in được) cho trường k, hoặc None nếu không phải trường phân loại in được.
    Giá trị in được: số/bool/nhãn ngắn xuất hiện >= HIEM_NGUONG dòng; giá trị hiếm gộp thành NHAN_HIEM (không kiểm, không in)."""
    if k in ("mid", "can_cu_dung") or f.is_date_field(k):
        return None
    vals = [v for _, v in f.col(k) if v is not None]
    if not vals or any(isinstance(v, (list, dict)) for v in vals):
        return None
    raw = collections.Counter((type_name(v), v) for v in vals)
    if len(raw) >= LIET_KE_TOI_DA:
        return None
    mapping = {}
    cnt = collections.Counter()
    for kv, c in raw.items():
        if c < HIEM_NGUONG and kv[1] not in NHAN_BIET:  # hằng NHAN_BIET của script thì không phải chữ từ file
            mapping[kv] = NHAN_HIEM
        elif printable_value(kv[1]):
            mapping[kv] = show_value(kv[1])
        else:
            return None
        cnt[mapping[kv]] += c
    return cnt, mapping


def categorical_fields(f):
    """key -> (Counter nhãn in được, ánh xạ) cho các trường phân loại ngắn (mục 2)."""
    out = {}
    for k in f.keys:
        r = label_map(f, k)
        if r is not None:
            out[k] = r
    return out


def section1(f, out):
    s = f.stats
    out.append("-- [%s] muc 1: dong va khoa" % f.name)
    out.append("so dong vat ly=%d; dong trang=%d; dong JSON hong (khong phai doi tuong)=%d; so doi tuong=%d" % (s["vat_ly"], s["trang"], s["hong"], s["doi_tuong"]))
    n = len(f.rows)
    for k in f.keys:
        col = f.col(k)
        types = collections.Counter(type_name(v) for _, v in col)
        out.append("khoa %s: kieu %s; thieu=%d; null=%d" % (f.display[k], ", ".join("%s=%d" % (t, c) for t, c in sorted(types.items())), n - len(col), types.get("null", 0)))
    out.append("khoa mong doi khong co trong file: %s" % (", ".join(k for k in f.expected if k not in f.keys) or "(khong)"))
    extra = [k for k in f.keys if k not in f.expected]
    out.append("khoa ngoai danh sach mong doi: %s" % (", ".join(f.display[k] for k in extra) or "(khong)"))


def section2(f, out):
    out.append("-- [%s] muc 2: tap gia tri (chi nhan ngan)" % f.name)
    cats = categorical_fields(f)
    for k in f.keys:
        if k in ("mid", "can_cu_dung"):
            continue
        d = f.display[k]
        col = f.col(k)
        nulls = sum(1 for _, v in col if v is None)
        vals = [v for _, v in col if v is not None]
        if f.is_date_field(k):
            out.append("truong %s: truong ngay, xem muc 6" % d)
        elif k in cats:
            items = sorted(cats[k][0].items(), key=lambda kv: (-kv[1], kv[0]))
            out.append("truong %s: %d nhan; %s; null=%d" % (d, len(items), ", ".join("%s=%d" % (v, c) for v, c in items), nulls))
        else:
            strs = [v for v in vals if isinstance(v, str)]
            nums = [v for v in vals if type_name(v) == "so"]
            lists = [v for v in vals if isinstance(v, (list, dict))]
            distinct = len({(type_name(v), v if not isinstance(v, (list, dict)) else id(v)) for v in vals})
            parts = ["so gia tri khac nhau=%d (KHONG in gia tri)" % distinct]
            if strs:
                parts.append("chu: " + length_stats(strs))
            if nums:
                parts.append("so: min=%s max=%s" % (min(nums), max(nums)))
            if lists:
                ls = [len(v) for v in lists]
                parts.append("danh sach/doi tuong: so phan tu min/trung vi/max=%d/%d/%d" % (min(ls), median_low(ls), max(ls)))
            out.append("truong %s: %s; null=%d" % (d, "; ".join(parts), nulls))


def section3(f, out):
    if "can_cu_dung" not in f.keys:
        return
    out.append("-- [%s] muc 3: can_cu_dung" % f.name)
    col = f.col("can_cu_dung")
    n = len(f.rows)
    types = collections.Counter(type_name(v) for _, v in col)
    out.append("kieu: %s; thieu=%d; null=%d; danh sach rong=%d" % (", ".join("%s=%d" % (t, c) for t, c in sorted(types.items())), n - len(col), types.get("null", 0), sum(1 for _, v in col if v == [])))
    lists = [v for _, v in col if isinstance(v, list)]
    dist = collections.Counter(len(v) for v in lists)
    out.append("phan bo so phan tu moi dong: %s" % (", ".join("%d phan tu=%d dong" % (k, c) for k, c in sorted(dist.items())) or "(khong)"))
    forms = collections.Counter()
    nonform = 0
    for v in lists:
        for e in v:
            a = abstract_code(e)
            if a is None:
                nonform += 1
            else:
                forms[a] += 1
    items = sorted(forms.items(), key=lambda kv: (-kv[1], kv[0]))
    out.append("so dang tru tuong khac nhau=%d" % len(items))
    for a, c in items[:IN_TOI_DA_DANG]:
        out.append("dang %s: %d phan tu" % (a, c))
    if len(items) > IN_TOI_DA_DANG:
        out.append("(con %d dang khong in)" % (len(items) - IN_TOI_DA_DANG))
    out.append("phan tu khong theo dang ma (KHONG in): %d" % nonform)


def section4(files, cc_map, out):
    out.append("== muc 4: bang dem cheo voi co/khong can_cu_dung")
    if not any("can_cu_dung" in f.keys for f in files):
        out.append("khong file nao co can_cu_dung: bo qua")
        return
    for f in files:
        out.append("-- [%s]" % f.name)
        cats = categorical_fields(f)
        fields = []
        for k in f.keys:
            if k in cats:
                fields.append((k, "phan loai"))
            elif "nhan" in k.lower() and not f.is_date_field(k) and k not in ("mid", "can_cu_dung"):
                fields.append((k, "nhan-giong"))
        for k, tag in fields:
            tab = collections.defaultdict(lambda: [0, 0, 0])
            anon = dict(cats[k][1]) if k in cats else {}
            if k not in cats:  # nhãn không in được: ẩn danh theo thứ tự tần suất
                vals = [v for _, v in f.col(k) if v is not None and not isinstance(v, (list, dict))]
                cnt = collections.Counter((type_name(v), v) for v in vals)
                if len(cnt) >= LIET_KE_TOI_DA:
                    out.append("truong %s (%s): >= %d gia tri, bo qua" % (f.display[k], tag, LIET_KE_TOI_DA))
                    continue
                for j, (kv, _) in enumerate(sorted(cnt.items(), key=lambda x: (-x[1], x[0][0], str(x[0][1]))), 1):
                    anon[kv] = "gia_tri_la_%d" % j
            for _, r in f.rows:
                if k not in r or r[k] is None or isinstance(r[k], (list, dict)):
                    continue
                key = (type_name(r[k]), r[k])
                label = anon.get(key, "<khac>")
                st = cc_status(f, r, cc_map)
                tab[label][0 if st is True else 1 if st is False else 2] += 1
            out.append("truong %s (%s): gia tri -> co_can_cu / khong_can_cu / khong_xac_dinh" % (f.display[k], tag))
            for label in sorted(tab):
                a, b, c = tab[label]
                out.append("  %s: %d / %d / %d" % (label, a, b, c))
        if "can_cu_dung" in f.keys:
            nums = []
            buckets = collections.Counter()
            unparsed = 0
            for _, r in f.rows:
                if has_cc_value(r.get("can_cu_dung")):
                    continue
                p = parse_mid(r.get("mid"))
                if p is None:
                    unparsed += 1
                    continue
                nums.append(p[1])
                buckets[(safe_prefix(p[0]), p[1] // KHOANG_MID * KHOANG_MID)] += 1
            out.append("dong khong co can_cu: %d (mid khong theo dang: %d)" % (len(nums) + unparsed, unparsed))
            if nums:
                out.append("dai so thu tu mid cua dong khong can_cu: min=%d max=%d" % (min(nums), max(nums)))
                for (pre, b0), c in sorted(buckets.items()):
                    out.append("  khoang %s-[%d..%d]: %d dong" % (pre, b0, b0 + KHOANG_MID - 1, c))


def section5(f, out):
    if "mid" not in f.keys:
        return
    out.append("-- [%s] muc 5: cau truc mid" % f.name)
    mids = [r["mid"] for _, r in f.rows if isinstance(r.get("mid"), str)]
    parsed = [parse_mid(m) for m in mids]
    ok = [p for p in parsed if p]
    out.append("mid dang chuoi=%d; theo dang <tien_to>-<so><hau_to>=%d; khong theo dang=%d" % (len(mids), len(ok), len(mids) - len(ok)))
    prefixes = collections.Counter(safe_prefix(p[0]) for p in ok)
    out.append("tien to: %s" % (", ".join("%s=%d" % (k, c) for k, c in sorted(prefixes.items())) or "(khong)"))
    sufs = collections.Counter(p[2] for p in ok)
    out.append("dong khong hau to=%d; dong co hau to=%d" % (sufs.get("", 0), sum(c for s, c in sufs.items() if s)))
    if len(sufs) < LIET_KE_TOI_DA:
        out.append("hau to: %s" % (", ".join("%s=%d" % (s or "(rong)", c) for s, c in sorted(sufs.items())) or "(khong)"))
    else:
        out.append("hau to: %d gia tri khac nhau (khong liet ke)" % len(sufs))
    groups = collections.Counter()
    for p in ok:
        if p[2]:
            groups[(p[0], p[1])] += 1
    size = collections.Counter(groups.values())
    out.append("so nhom cung so goc theo so dong hau to: %s" % (", ".join("%d dong hau to=%d nhom" % (k, c) for k, c in sorted(size.items())) or "(khong)"))
    by_prefix = collections.defaultdict(set)
    for p in ok:
        by_prefix[p[0]].add(p[1])
    gaps = 0
    for pre, nums in sorted(by_prefix.items()):
        g = max(nums) - min(nums) + 1 - len(nums)
        gaps += g
        out.append("dai so thu tu tien to %s: %d..%d, %d so khac nhau, khoang trong=%d" % (safe_prefix(pre), min(nums), max(nums), len(nums), g))
    out.append("tong so khoang trong so thu tu=%d" % gaps)


def section6(files, out):
    out.append("== muc 6: menh_de va ngay")
    for f in files:
        if "menh_de" in f.keys:
            strs = [v for _, v in f.col("menh_de") if isinstance(v, str)]
            out.append("-- [%s] menh_de: %d chuoi; ket thuc dau cham=%d; co dau hoi=%d; ket thuc dau hoi=%d; %s" % (
                f.name, len(strs), sum(1 for s in strs if s.rstrip().endswith(".")), sum(1 for s in strs if "?" in s),
                sum(1 for s in strs if s.rstrip().endswith("?")), length_stats(strs)))
        for k in f.keys:
            if not f.is_date_field(k):
                continue
            col = f.col(k)
            n = len(f.rows)
            nulls = sum(1 for _, v in col if v is None)
            valid = [v for _, v in col if valid_date(v)]
            years = [int(v[:4]) for v in valid]
            bad = len(col) - nulls - len(valid)
            out.append("-- [%s] ngay %s: thieu=%d; null=%d; hop le=%d; khong hop le=%d; nam min/max=%s" % (
                f.name, f.display[k], n - len(col), nulls, len(valid), bad, ("%d/%d" % (min(years), max(years))) if years else "(khong)"))


def walk_strings(v):
    if isinstance(v, str):
        yield v
    elif isinstance(v, list):
        for e in v:
            for s in walk_strings(e):
                yield s
    elif isinstance(v, dict):
        for e in v.values():
            for s in walk_strings(e):
                yield s


def section7(files, out):
    out.append("== muc 7: co do")
    mid_sets = {}
    for f in files:
        mids = [r["mid"] for _, r in f.rows if isinstance(r.get("mid"), str)]
        cnt = collections.Counter(mids)
        dup = [m for m, c in cnt.items() if c > 1]
        mid_sets[f.name] = set(cnt)
        out.append("-- [%s] mid trung: %d mid bi lap, %d dong thua; mid khac nhau=%d" % (f.name, len(dup), sum(cnt[m] - 1 for m in dup), len(cnt)))
        empty, edge, ctrl = collections.Counter(), collections.Counter(), collections.Counter()
        for _, r in f.rows:
            for k, v in r.items():
                for s in walk_strings(v):
                    if not s.strip():
                        empty[k] += 1
                    elif s != s.strip():
                        edge[k] += 1
                    ctrl[k] += sum(1 for ch in s if unicodedata.category(ch) == "Cc")
        for label, c in (("chuoi rong/toan khoang trang", empty), ("chuoi co khoang trang thua dau/cuoi", edge), ("ky tu dieu khien", ctrl)):
            out.append("%s: tong=%d%s" % (label, sum(c.values()), "".join("; %s=%d" % (f.display[k], n) for k, n in sorted(c.items()) if n)))
    if len(files) == 2:
        a, b = files
        out.append("mid chi o %s: %d; mid chi o %s: %d; mid chung: %d" % (
            a.name, len(mid_sets[a.name] - mid_sets[b.name]), b.name, len(mid_sets[b.name] - mid_sets[a.name]), len(mid_sets[a.name] & mid_sets[b.name])))


def survey(dau_vao, dap_an):
    files = [File("dau_vao", dau_vao, KHOA_MONG_DOI_DAU_VAO), File("dap_an", dap_an, KHOA_MONG_DOI_DAP_AN)]
    cc_map = build_cc_map(files)
    out = ["KHAO SAT THONG KE (khong in chu tu file)"]
    for f in files:
        section1(f, out)
    for f in files:
        section2(f, out)
    for f in files:
        section3(f, out)
    section4(files, cc_map, out)
    for f in files:
        section5(f, out)
    section6(files, out)
    section7(files, out)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dau-vao", required=True)
    ap.add_argument("--dap-an", required=True)
    try:
        args = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    for p in (args.dau_vao, args.dap_an):
        if in_repo(p):
            print("TU CHOI: duong dan nam trong repo; gold phai o ngoai repo")
            return 2
    try:
        lines = survey(args.dau_vao, args.dap_an)
    except OSError:
        print("TU CHOI: khong doc duoc file")
        return 2
    sys.stdout.reconfigure(encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
