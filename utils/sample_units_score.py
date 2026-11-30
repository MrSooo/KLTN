"""Tính X từ TSV người đã điền (A70): chỉ đọc file, không ghi. Ngưỡng 80% và quyết định (a)/(b) là của chủ đề tài.
Chạy: python -I utils/sample_units_score.py <tsv đã điền>
"""
import sys
from collections import Counter

NEED = 60
VALID = {"Q1", "Q2", "Q4", "Q5", "Q8", "Q9", "Q10", "Q11", "Q12", "TT", "MS"}  # TT, MS là tên cũ của Q10, Q11 (bản đánh A70)
THRESHOLD = 0.80


def score(path):
    """Trả về dict kết quả; không in."""
    with open(path, encoding="utf-8") as f:
        lines = f.read().split("\n")
    header = lines[0].split("\t")
    idx = {n: header.index(n) for n in ("stt", "ma_don_vi", "co_quy_tac", "mau")}
    rows = []
    for ln in lines[1:]:
        if ln.strip():
            c = ln.split("\t")
            c += [""] * (len(header) - len(c))
            rows.append(c)
    rows.sort(key=lambda c: int(c[idx["stt"]]))
    read = has = match = 0
    dist = Counter()
    miss, warn = [], []
    for c in rows:
        read += 1
        if c[idx["co_quy_tac"]].strip().lower() != "c":
            continue
        has += 1
        stt, ma = c[idx["stt"]], c[idx["ma_don_vi"]]
        codes = [x.strip() for x in c[idx["mau"]].strip().split("+")] if c[idx["mau"]].strip() else []
        ok = bool(codes) and all(x in VALID for x in codes)
        if not codes:
            warn.append(f"stt {stt} ({ma}): có quy tắc nhưng cột mau rỗng")
        elif not ok:
            bad = [x for x in codes if x not in VALID and x != "KH"]
            if bad:
                warn.append(f"stt {stt} ({ma}): mã lạ {bad}")
        for x in codes:
            dist[x] += 1
        if ok:
            match += 1
        else:
            miss.append(ma)
        if has == NEED:
            break
    denom = NEED if has >= NEED else has
    return dict(read=read, has=has, match=match, x=(match / denom if denom else 0.0),
                denom=denom, dist=dist, miss=miss, warn=warn, enough=has >= NEED)


def main(argv):
    if len(argv) != 2:
        sys.exit("dùng: python -I utils/sample_units_score.py <tsv đã điền>")
    r = score(argv[1])
    print(f"số dòng đã đọc (tới chỗ dừng): {r['read']}")
    print(f"số đơn vị có quy tắc: {r['has']}")
    if not r["enough"]:
        print(f"CHƯA ĐỦ {NEED} đơn vị có quy tắc (mới có {r['has']}); X dưới đây tính trên {r['denom']}")
    print(f"số khớp mẫu: {r['match']}")
    print(f"X = {r['match']}/{r['denom']} = {r['x']:.1%}")
    print("phân bố mã: " + (", ".join(f"{k}={v}" for k, v in sorted(r["dist"].items())) or "(trống)"))
    for w in r["warn"]:
        print("CẢNH BÁO " + w)
    print("không khớp: " + (", ".join(r["miss"]) or "(không)"))
    print(f"so ngưỡng {THRESHOLD:.0%}: X {'>=' if r['x'] >= THRESHOLD else '<'} ngưỡng. "
          "Ngưỡng và quyết định (a)/(b) là của chủ đề tài; chương trình chỉ in số.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv)
