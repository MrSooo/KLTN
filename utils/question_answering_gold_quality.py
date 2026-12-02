"""Kiểm chất lượng bộ gold giấu (dev, và dev so với test) bằng SỐ TỔNG; chủ đề tài hay subagent được ủy quyền chạy (A93, A96). KHÔNG in mid, chữ,
mã căn cứ hay giá trị theo từng câu. Chỉ dùng thư viện chuẩn. Từ chối nếu file nằm trong repo.

Dùng:  python -X utf8 -I utils/question_answering_gold_quality.py --dau-vao <eval_input.jsonl> --dap-an <dap_an.jsonl> --chia <chia_dev_test.json> [--gom-test]
Mặc định CHỈ đọc dòng dev. `--gom-test` mới đọc thêm dòng test, chỉ để so phân bố và tính mức trùng gần giống dev-test (vẫn chỉ in số tổng); KHÔNG chạy hệ thống trên test.

Các kiểm (đều bằng máy; không phán đúng sai nhãn theo luật: việc đó thuộc chủ đề tài, AGENT_RULES 6.5, 8.1):
 1. phân bố nhãn, pham_vi, loai; số câu căn cứ rỗng; số câu `khop_luat_su` khác true; độ dài chữ (tình huống + mệnh đề);
 2. số nhóm (số gốc của mid) và cỡ nhóm; nhóm bị tách ở cả dev và test (phải 0);
 3. mức trùng gần giống (Jaccard trên tập từ, tình huống + mệnh đề) GIỮA CÁC NHÓM KHÁC NHAU trong dev, và dev-test (với --gom-test): số cặp từ ngưỡng 0,8 và 0,6;
 4. chồng lấn căn cứ: tỉ lệ câu test có căn cứ giao với căn cứ của dev (khớp hai chiều); và ngược lại (với --gom-test);
 5. cùng một mệnh đề (chữ chuẩn hoá) có nhãn khác nhau trong dev (mâu thuẫn nhãn nội bộ), đếm."""
import argparse
import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "utils"))
import question_answering_score as sc  # noqa: E402
import question_answering_check_gold as cg  # noqa: E402


def words(row):
    return set(re.findall(r"\w+", (str(row.get("tinh_huong", "")) + " " + str(row.get("menh_de", ""))).lower()))


def jac(a, b):
    return len(a & b) / len(a | b) if a and b else 0.0


def stats(name, mids, gold, inp):
    n = len(mids)
    print(f"[{name}] số câu: {n}")
    print(f"  nhãn: " + ", ".join(f"{l}={sum(gold[m]['_nhan'] == l for m in mids)}" for l in sc.GOLD_LABELS))
    for key, title in (("_pv", "pham_vi"), ("_loai", "loai")):
        c = collections.Counter(gold[m][key] for m in mids)
        print(f"  {title}: " + ", ".join(f"{k}={v}" for k, v in sorted(c.items())))
    print(f"  căn cứ rỗng: {sum(not gold[m]['_cc'] for m in mids)}; khop_luat_su khác true: {sum(('khop_luat_su' in gold[m] and gold[m]['khop_luat_su'] is not True) for m in mids)}")
    ln = sorted(len(words(inp[m])) for m in mids)
    print(f"  độ dài (số từ khác nhau, tình huống + mệnh đề): nhỏ nhất {ln[0]}, trung vị {ln[len(ln) // 2]}, lớn nhất {ln[-1]}")
    g = collections.Counter(cg.nhom_of(m) for m in mids)
    print(f"  số nhóm: {len(g)}; cỡ nhóm: " + ", ".join(f"{k} nhóm cỡ {v}" for v, k in sorted(collections.Counter(g.values()).items())))
    by_mj = collections.defaultdict(set)
    for m in mids:
        by_mj[" ".join(sorted(words(inp[m])))].add(gold[m]["_nhan"])
    print(f"  cùng chữ (tập từ) nhưng khác nhãn: {sum(len(v) > 1 for v in by_mj.values())}")


def near(a_mids, b_mids, inp, same_set):
    """Số câu của a có ít nhất một câu khác nhóm trong b với Jaccard >= 0,8 và >= 0,6."""
    w = {m: words(inp[m]) for m in set(a_mids) | set(b_mids)}
    c8 = c6 = 0
    for m in a_mids:
        best = max((jac(w[m], w[o]) for o in b_mids if o != m and (not same_set or cg.nhom_of(o) != cg.nhom_of(m))), default=0.0)
        c8 += best >= 0.8
        c6 += best >= 0.6
    return c8, c6


def overlap(a_mids, b_mids, gold):
    ub = [u for m in b_mids for u in gold[m]["_cc"]]
    return sum(bool(gold[m]["_cc"]) and sc.grounded_any(gold[m]["_cc"], ub) for m in a_mids)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dau-vao", required=True)
    ap.add_argument("--dap-an", required=True)
    ap.add_argument("--chia", required=True)
    ap.add_argument("--bo-nhan", default="bld2019", choices=sorted(sc.BO_KHOA))
    ap.add_argument("--gom-test", action="store_true")
    a = ap.parse_args(sys.argv[1:] if argv is None else argv)
    for p in (a.dau_vao, a.dap_an, a.chia):
        if sc.in_repo(p):
            print("từ chối: file nằm trong gốc repo (AGENT_RULES 8.1)")
            return 2
    chia = json.loads(Path(a.chia).read_text(encoding="utf-8"))
    dev = list(chia["dev"])
    test = list(chia["test"]) if a.gom_test else []
    want = set(dev) | set(test)
    gold = sc.prepare_gold([r for r in sc.read_jsonl(a.dap_an) if r.get("mid") in want], a.bo_nhan)
    inp = {r["mid"]: r for r in sc.read_jsonl(a.dau_vao) if r.get("mid") in want}
    if set(gold) != want or set(inp) != want:
        print(f"từ chối: gold {len(gold)} và đầu vào {len(inp)} không khớp {len(want)} mid yêu cầu")
        return 2
    stats("dev", dev, gold, inp)
    c8, c6 = near(dev, dev, inp, True)
    print(f"  trùng gần giống GIỮA CÁC NHÓM KHÁC NHAU trong dev: số câu có bạn >= 0,8: {c8}; >= 0,6: {c6}")
    if a.gom_test:
        stats("test", test, gold, inp)
        tg = {cg.nhom_of(m) for m in test}
        both = {cg.nhom_of(m) for m in dev} & tg
        print(f"nhóm nằm ở cả dev và test: {len(both)} (phải 0)")
        c8, c6 = near(test, dev, inp, False)
        print(f"trùng gần giống test -> dev: số câu test có câu dev >= 0,8: {c8}; >= 0,6: {c6}")
        print(f"chồng lấn căn cứ: câu test có căn cứ giao với căn cứ dev: {overlap(test, dev, gold)}/{sum(bool(gold[m]['_cc']) for m in test)}; "
              f"câu dev có căn cứ giao với căn cứ test: {overlap(dev, test, gold)}/{sum(bool(gold[m]['_cc']) for m in dev)}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
