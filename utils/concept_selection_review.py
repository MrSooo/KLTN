"""Rà kết quả bước 1.7 (chọn khái niệm) bằng máy, KHÔNG gọi LLM, chỉ đọc data/processed (01/12, theo lời chủ đề tài: "đọc từng mẫu quá mất thời gian").
Dùng (python 3.10 trở lên):
  python -X utf8 -I utils/concept_selection_review.py do   [doc]   in số đo và ghi docs/run_reports/concept_selection/concept_selection_review_<doc>.txt
  python -X utf8 -I utils/concept_selection_review.py mau  [doc]   dựng bảng đánh nhãn docs/run_reports/concept_selection/concept_selection_review_sample_<doc>.md
  python -X utf8 -I utils/concept_selection_review.py cham <file.md đã đánh nhãn>   tính tỉ lệ gộp đúng từng nhóm và ước lượng từng chính sách
  python -X utf8 -I utils/concept_selection_review.py dem-so [doc]   in (không ghi file) số khoảng gộp LLM được giữ mà chuỗi chữ số của khoảng khác chuỗi chữ số của khái niệm (SO_LOI L-027 (iii)); chỉ đếm chữ số, không đếm số viết bằng chữ
Cần: data/processed/concept_selection/links_<doc>.jsonl và data/processed/pattern_selection/pattern_selection_<doc>.jsonl (cả hai bị gitignore;
dựng lại bằng runbook 1.6 rồi `concept_selection.py chay --llm replay`, xem docs/status.md). Riêng `cham` chỉ cần file .md.

Mục đích (ghi trước khi chạy): (1) cho chủ đề tài thấy 1.7 nối được bao nhiêu khái niệm xuyên Điều so với chỉ khớp nguyên chữ, theo từng loại ô;
(2) rút số lần gộp của LLM cần người đọc xuống vài chục dòng, lấy mẫu có phân tầng (hạt cố định) để ước tỉ lệ gộp đúng. Máy chỉ ĐẾM và phân nhóm theo
hình chữ; đúng hay sai theo nghĩa luật là việc của chủ đề tài (A65). Không có ngưỡng "đạt". Luật phân nhóm hình chữ và danh sách chữ chức năng: concept_selection.nhom_hinh_chu / CHUC_NANG (agent chọn tay, [THÊM]).
Ngoại lệ so với mô tả "khoảng" ở thẻ 1.7: quần thể đọc là cặp (chữ chuẩn hoá của khoảng, mã đích, loại ô) khác nhau, bỏ `cum_khac` (không dựng luật:
A71/A80 giữ nó cho nhận diện ở bước hỏi đáp) và bỏ đích thuần số hay đích một chữ mà khoảng dài hơn."""
import collections
import json
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
DEFAULT_DOC = "BLLD_45-2019"
REPORT_DIR = ROOT / "docs" / "run_reports" / "concept_selection"
SEED = 20261201
PER_STRATUM = 6
# Luật phân nhóm hình chữ (A_func, A_nd, B, C) và danh sách chữ chức năng nằm ở MỘT chỗ: concept_selection.nhom_hinh_chu / CHUC_NANG
# (thẻ bản sửa 1.7, 01/12). Danh sách FUNC cũ của script này (có "tổ chức", "tiến hành", "thực hiện", "sử dụng") đã bỏ; bảng mẫu 48 dòng đã
# chốt nhãn dựng bằng FUNC cũ và `cham` đọc nhóm từ tiêu đề file nên không đổi. KHÔNG chạy lại `mau`. Sau lọc: mục 1 của `do` (khái niệm xuyên Điều) có nghĩa trên links đã lọc; `mau` và mục 2 của `do` (lỗi máy thấy được, nhóm theo lần gộp LLM) chỉ còn đếm phần gộp được GIỮ.
NOTE = {"A_func": "khoảng = đích + chữ chức năng", "A_nd": "khoảng = đích + chữ có nội dung",
        "B": "khoảng nằm trong đích dài hơn", "C": "khác chữ, không bao nhau"}
KHONG_DUNG_LUAT = "cum_khac"


def dieu(vt):
    return re.search(r"\.(D\d+)", vt).group(1)


def dieu_khoan(vt):
    return re.search(r"\.(D\d+(?:\.K\d+)?)", vt).group(1)


def load(doc):
    import concept_selection as cs  # chỉ để dùng spans_of và normalize (cùng mã với bước 1.7)
    links, spans = {}, {}
    for l in open(ROOT / "data" / "processed" / "concept_selection" / f"links_{doc}.jsonl", encoding="utf-8"):
        r = json.loads(l)
        links[r["vi_tri"]] = r
    for l in open(ROOT / "data" / "processed" / "pattern_selection" / f"pattern_selection_{doc}.jsonl", encoding="utf-8"):
        row = json.loads(l)
        if row["trang_thai"] != "ok" or len(row["muc"]) != len(row["chu_o"]):
            continue
        for s in cs.spans_of(row)[0]:
            spans[s.vi_tri] = s
    if set(spans) != set(links):
        raise SystemExit(f"links ({len(links)}) và khoảng của 1.6 ({len(spans)}) không khớp: dựng lại links bằng `concept_selection.py chay --llm replay`")
    return links, spans


def group(spans, keyf, loais=None):
    g = collections.defaultdict(list)
    for vt, s in spans.items():
        if loais is None or s.loai in loais:
            g[keyf(vt, s)].append(vt)
    return g


def cross(g):
    """-> (số khái niệm có mặt ở >= 2 Điều, số khoảng nằm trong chúng)"""
    ks = [v for v in g.values() if len({dieu(x) for x in v}) >= 2]
    return len(ks), sum(len(v) for v in ks)


def phan_nhom(links, spans):
    """Nhóm hình chữ của từng lần gộp LLM. A: mã đích nằm trọn (theo ranh giới từ) trong chữ dài hơn của khoảng; B: khoảng nằm trọn trong đích; C: còn lại.
    Hậu tố K: loại ô của khoảng khác loại của các khoảng đã sinh ra mã đích."""
    import concept_selection as cs
    origin = collections.defaultdict(set)
    for vt, r in links.items():
        if r["cach"] != "llm":
            origin[r["khai_niem"]].add(spans[vt].loai)
    out = {}
    for vt, r in links.items():
        if r["cach"] != "llm":
            continue
        s, tg = spans[vt], r["khai_niem"]
        k = cs.nhom_hinh_chu(s.norm, tg)
        if s.loai not in origin.get(tg, {s.loai}):
            k += "K"
        out[vt] = k
    return out, origin


def quan_the(links, spans):
    """Cặp duy nhất cần đọc, và các lỗi máy thấy được. -> (danh sách vi_tri đại diện, lỗi thuần số, lỗi một chữ)"""
    llm = [vt for vt, r in links.items() if r["cach"] == "llm"]
    so = [vt for vt in llm if re.fullmatch(r"[\d\s.,]+", links[vt]["khai_niem"])]
    mot = [vt for vt in llm if len(links[vt]["khai_niem"].split()) == 1 and len(spans[vt].norm.split()) > 1 and vt not in so]
    bo = set(so) | set(mot)
    seen, pop = set(), []
    for vt in llm:
        if spans[vt].loai == KHONG_DUNG_LUAT or vt in bo:
            continue
        key = (spans[vt].norm, links[vt]["khai_niem"], spans[vt].loai)
        if key not in seen:
            seen.add(key)
            pop.append(vt)
    return pop, so, mot


def cmd_do(doc):
    links, spans = load(doc)
    L = []
    P = L.append
    P(f"Rà bước 1.7 bằng máy, {doc}: {len(spans)} khoảng, {sum(1 for r in links.values() if r['cach']=='llm')} lần gộp LLM (links dựng lại bằng replay 01/12 trên Mac).")
    P("Số đếm bằng máy; không phải phán đúng sai. Gộp sai cũng làm các số 'xuyên Điều' tăng.")
    P("")
    P("1. Khái niệm có mặt ở >= 2 Điều (số khái niệm, số khoảng): chỉ khớp nguyên chữ -> sau 1.7")
    for loai in ("chu_the", "hanh_vi", "dieu_kien", "trang_thai", "doi_tuong", "dai_luong", "thuat_ngu", KHONG_DUNG_LUAT):
        n = sum(1 for s in spans.values() if s.loai == loai)
        b = cross(group(spans, lambda vt, s: s.norm, {loai}))
        r = cross(group(spans, lambda vt, s: links[vt]["khai_niem"], {loai}))
        P(f"   {loai:11s} {n:4d} khoảng: {b} -> {r}")
    ml = {s.loai for s in spans.values()} - {KHONG_DUNG_LUAT}
    P(f"   tất cả trừ {KHONG_DUNG_LUAT}: {cross(group(spans, lambda vt, s: s.norm, ml))} -> {cross(group(spans, lambda vt, s: links[vt]['khai_niem'], ml))}")
    P(f"   tất cả (cả {KHONG_DUNG_LUAT}): {cross(group(spans, lambda vt, s: s.norm))} -> {cross(group(spans, lambda vt, s: links[vt]['khai_niem']))}")

    def chain(keyf):
        g = collections.defaultdict(list)
        for vt, s in spans.items():
            if s.loai != KHONG_DUNG_LUAT:
                g[keyf(vt, s)].append((vt, s.loai))
        return sum(1 for v in g.values() if len({dieu(x) for x, _ in v}) >= 2 and len({l for _, l in v}) >= 2)
    P(f"   khái niệm ở >= 2 Điều VÀ >= 2 loại ô khác nhau (kiểu nối cần cho 1.8/1.9), trừ {KHONG_DUNG_LUAT}: {chain(lambda vt, s: s.norm)} -> {chain(lambda vt, s: links[vt]['khai_niem'])}")
    P("")
    grp, origin = phan_nhom(links, spans)
    pop, so, mot = quan_the(links, spans)
    P("2. Lỗi máy thấy được (trên toàn bộ lần gộp LLM)")
    P(f"   đích thuần số: {len(so)} (ngoài {KHONG_DUNG_LUAT}: {sum(1 for v in so if spans[v].loai != KHONG_DUNG_LUAT)})")
    P(f"   đích một chữ mà khoảng dài hơn: {len(mot)} {collections.Counter(links[v]['khai_niem'] for v in mot).most_common(5)}")
    by = collections.defaultdict(set)
    for vt, s in spans.items():
        by[s.norm].add(links[vt]["khai_niem"])
    P(f"   chữ chuẩn hoá bị gắn vào hơn một khái niệm: {sum(1 for v in by.values() if len(v) > 1)}")
    P("")
    cnt = collections.Counter(grp[vt] for vt in pop)
    P(f"3. Quần thể cần đọc: {len(pop)} cặp (chữ khoảng, đích, loại ô) khác nhau, bỏ {KHONG_DUNG_LUAT} và lỗi ở mục 2. Theo nhóm hình chữ:")
    for k in sorted(cnt):
        P(f"   {k:8s} {cnt[k]}")
    P("   (A: đích nằm trọn trong chữ dài hơn; B: khoảng nằm trọn trong đích; C: khác chữ; K: khác loại ô; A_func/A_nd theo danh sách chữ FUNC của agent [THÊM])")
    P("")
    P("4. Nếu ép 0 (mỗi khoảng bị ép tự thành khái niệm riêng bằng chữ chuẩn hoá): khái niệm có mặt ở >= 2 Điều, không tính " + KHONG_DUNG_LUAT)
    for ten, f in (("không ép (hiện tại)", lambda k: False), ("ép 0 mọi nhóm A", lambda k: k.startswith("A")),
                   ("ép 0 A và mọi ca khác loại", lambda k: k.startswith("A") or k.endswith("K"))):
        g = collections.defaultdict(list)
        for vt, s in spans.items():
            if s.loai in ml:
                g[s.norm if (vt in grp and f(grp[vt])) else links[vt]["khai_niem"]].append(vt)
        P(f"   {ten:30s} {cross(g)}")
    text = "\n".join(L)
    print(text)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    (REPORT_DIR / f"concept_selection_review_{doc}.txt").write_text(text + "\n", encoding="utf-8")


HEADER = """# Đọc mẫu gộp bước 1.7: {n} dòng để đánh nhãn

## Bối cảnh (1 phút)
- Bước 1.6 cắt từ mỗi Điều luật ra các cụm chữ gọi tên một thứ: ai, làm gì, khi nào.
- Cùng một thứ bị viết khác nhau ở nhiều Điều (*đình công*, *tiến hành đình công*, *tổ chức đình công*). Muốn nối luật ở Điều này với luật ở Điều khác thì hai cụm phải trỏ về **cùng một khái niệm**.
- Bước 1.7 gán mã khái niệm cho từng cụm. Chữ giống hệt thì máy tự gán cùng mã. Chữ khác nhau thì LLM chọn "cụm này cùng nghĩa với khái niệm đã có nào đó". **Mỗi dòng trong bảng dưới là một lần LLM đã chọn như vậy.**

## Cách đọc một dòng
- **Chữ trong luật**: cụm chữ lấy từ Điều/khoản ghi ở cột *Điều*.
- **Nhập vào khái niệm**: khái niệm đã có mà LLM gộp cụm đó vào.
- Cột *Loại ô* và *Loại của đích* chỉ là phụ chú, không cần đoán.

## Câu hỏi cho mỗi dòng
> Trong luật này, hai bên có phải **cùng một thứ** không, để một luật gắn với bên phải được áp cho bên trái?

Điền vào cột **Nhãn**:

| Nhãn | Nghĩa |
|---|---|
| **Đ** | Đúng: cùng một thứ, hoặc chỉ khác chữ thừa |
| **S** | Sai: bên trái hẹp hơn, rộng hơn hoặc khác nghĩa bên phải (gộp sẽ làm luật áp nhầm chỗ) |
| **?** | Không đủ thông tin để biết |

Ví dụ minh hoạ (agent tự đọc, **không phải nhãn đã chấm**, không nằm trong bảng):

| Chữ trong luật | Nhập vào khái niệm | Nhãn | Vì sao |
|---|---|---|---|
| tiến hành đình công | đình công | Đ | chỉ thừa chữ "tiến hành" |
| lao động nữ | người lao động | S | luật riêng cho lao động nữ sẽ bị áp cho mọi người lao động |
| thời gian làm việc để tính trợ cấp thôi việc | thời gian | S | quá rộng, mất nghĩa |

Chấm xong: lưu file, chạy `python -X utf8 -I utils/concept_selection_review.py cham <file này>` (hoặc đưa file cho agent). Tên nhóm (A_func, A_nd, B, C, hậu tố K) chỉ để gom thống kê, bỏ qua khi đọc.
"""


def cmd_mau(doc):
    links, spans = load(doc)
    grp, origin = phan_nhom(links, spans)
    pop, _, _ = quan_the(links, spans)
    tang = collections.defaultdict(list)
    for vt in pop:
        tang[grp[vt]].append(vt)
    random.seed(SEED)
    body, n = "", 0
    for k in sorted(tang):
        vts = sorted(tang[k])
        random.shuffle(vts)
        base = k[:-1] if k.endswith("K") and k[:-1] in NOTE else k
        extra = " — đích khác loại ô với khoảng" if k != base else ""
        body += f"\n## Nhóm {k}: {NOTE[base]}{extra} (quần thể {len(tang[k])} cặp)\n\n| # | Nhãn | Điều | Chữ trong luật | Nhập vào khái niệm | Loại ô | Loại của đích |\n|---|---|---|---|---|---|---|\n"
        for vt in vts[:PER_STRATUM]:
            n += 1
            s, tg = spans[vt], links[vt]["khai_niem"]
            body += f"| {n:02d} |  | {dieu_khoan(vt)} | {s.norm} | **{tg}** | {s.loai} | {'/'.join(sorted(origin.get(tg, {'?'})))} |\n"
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    path = REPORT_DIR / f"concept_selection_review_sample_{doc}.md"
    path.write_text(HEADER.format(n=n) + body, encoding="utf-8")
    print(f"đã ghi {path.relative_to(ROOT)}: {n} dòng, {len(tang)} nhóm, hạt {SEED}, mỗi nhóm tối đa {PER_STRATUM}")


def wilson(k, n):
    if n == 0:
        return 0.0, 1.0
    z = 1.96
    p, d = k / n, 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def cmd_cham(path):
    pop, lab, cur = {}, collections.defaultdict(collections.Counter), None
    for l in open(path, encoding="utf-8"):
        m = re.match(r"## Nhóm (\S+?):.*\(quần thể (\d+) cặp\)", l)
        if m:
            cur = m.group(1)
            pop[cur] = int(m.group(2))
            continue
        m = re.match(r"\|\s*(\d+)\s*\|\s*\**\s*([ĐđSs?])\s*\**\s*\|", l)
        if m and cur:
            lab[cur][m.group(2).upper()] += 1
    print("nhóm      quần thể(cặp)  đã chấm   Đ  S  ?   tỉ lệ đúng (khoảng tin 95%, bỏ ?)")
    est = {}
    for k in pop:
        c = lab[k]
        n = c["Đ"] + c["S"]
        lo, hi = wilson(c["Đ"], n)
        est[k] = c["Đ"] / n if n else float("nan")
        print(f"{k:8s} {pop[k]:10d} {n + c['?']:10d} {c['Đ']:3d}{c['S']:3d}{c['?']:3d}   {est[k]:5.0%} ({lo:.0%} - {hi:.0%})")
    print(f"\nƯớc lượng cho {sum(pop.values())} cặp (suy ra từ mẫu, không phải đo toàn bộ; nhóm chưa chấm bị bỏ):")

    def cs(ten, giu):
        ks = [k for k in pop if giu(k) and est[k] == est[k]]
        d = sum(pop[k] * est[k] for k in ks)
        s = sum(pop[k] * (1 - est[k]) for k in ks)
        print(f"  {ten:42s} giữ ~{d:4.0f} cặp gộp đúng, ~{s:4.0f} cặp gộp sai (trong {sum(pop[k] for k in pop if giu(k))} cặp)")
    cs("giữ nguyên", lambda k: True)
    cs("ép 0 nhóm A_nd", lambda k: not k.startswith("A_nd"))
    cs("ép 0 mọi ca khác loại ô (hậu tố K)", lambda k: not k.endswith("K"))
    cs("ép 0 A_nd và mọi ca khác loại", lambda k: not k.startswith("A_nd") and not k.endswith("K"))
    cs("chỉ khớp nguyên chữ (bỏ mọi gộp LLM)", lambda k: False)
    print("\nGộp sai hẹp->rộng gây kết luận sai trong s(CASP); bỏ một gộp chỉ để lại phân mảnh. Hệ số đánh đổi do chủ đề tài đặt.")
    # đối chiếu bộ lọc của 1.7 (concept_selection.quyet_dinh_loc) với từng dòng đã nhãn; KHÔNG phải kiểm độc lập (danh sách chữ chức năng chọn sau khi thấy các dòng này)
    import concept_selection as cs
    kq, lech = collections.Counter(), []
    for l in open(path, encoding="utf-8"):
        m = re.match(r"\|\s*(\d+)\s*\|\s*([ĐS])\s*\|\s*(\S+)\s*\|\s*(.*?)\s*\|\s*\*\*(.*?)\*\*\s*\|", l)
        if m:
            giu = cs.quyet_dinh_loc(m.group(4), "x", m.group(5))[0]
            kq[(m.group(2), giu)] += 1
            if (m.group(2) == "Đ") != giu:
                lech.append(f"#{m.group(1)} {m.group(2)} {'giữ' if giu else 'bác'}")
    if kq:
        print(f"\nBộ lọc 1.7 trên {sum(kq.values())} dòng đã nhãn: giữ Đ {kq[('Đ', True)]}, bác S {kq[('S', False)]}, mất Đ (bác) {kq[('Đ', False)]}, lọt S (giữ) {kq[('S', True)]}"
              + (f"; lệch: {', '.join(lech)}" if lech else ""))


def cmd_dem_so(doc):
    """Đếm khoảng gắn bằng LLM (cach = llm) mà chuỗi chữ số của chữ khoảng khác chuỗi chữ số của khái niệm; chỉ đọc, chỉ in.
    Chỉ cách `llm` có thể lệch số: `exact` và `moi` lấy khái niệm từ chính chữ chuẩn hoá của khoảng, `loc` quay về chữ của khoảng."""
    links, spans = load(doc)
    num = lambda s: re.findall(r"\d+", s)  # noqa: E731
    llm = [(vt, spans[vt], links[vt]["khai_niem"]) for vt in links if links[vt]["cach"] == "llm"]
    lech = [(vt, s, k) for vt, s, k in llm if num(s.norm) != num(k)]
    print(f"{doc}: khoảng cach=llm: {len(llm)}; chuỗi chữ số khác nhau: {len(lech)}; theo loại ô: {dict(collections.Counter(s.loai for _, s, _ in lech))}")
    for vt, s, k in lech:
        print(f"  {vt} [{s.loai}] số khoảng {num(s.norm)} / số khái niệm {num(k)} | {s.norm[:70]} => {k[:90]}")


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if not a or a[0] not in ("do", "mau", "cham", "dem-so"):
        raise SystemExit(__doc__)
    if a[0] == "dem-so":
        return cmd_dem_so(a[1] if len(a) > 1 else DEFAULT_DOC)
    if a[0] == "cham":
        if len(a) < 2:
            raise SystemExit("cham cần đường dẫn file .md đã đánh nhãn")
        return cmd_cham(a[1])
    (cmd_do if a[0] == "do" else cmd_mau)(a[1] if len(a) > 1 else DEFAULT_DOC)


if __name__ == "__main__":
    main()
