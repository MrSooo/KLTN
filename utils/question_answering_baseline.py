"""Điểm nền hỏi đáp: chạy chuỗi B1a, B1b, B2, B3 ba lần (--lan 1 2 3) trên phần dev (hay test) của bộ gold GIẤU, rồi gọi bộ chấm. Chủ đề tài chạy.

Một lệnh:
  python3 -X utf8 -I utils/question_answering_baseline.py --dau-vao <eval_input.jsonl> --dap-an <dap_an.jsonl> --chia <chia_dev_test.json> [--tap dev]
Cần: biến môi trường KLTN_HELDOUT_DIR (thư mục NGOÀI repo; mọi thứ của bộ giấu nằm ở đó, chép cả thư mục khi đổi máy) và CKEY_API_KEY.
Mỗi lần chạy lặp một thư mục <KLTN_HELDOUT_DIR>/<tap>_lan<K> (từ chối nếu đã có, trừ khi --tiep: bỏ qua bước đã dựng, sandbox_api tự làm tiếp lô còn thiếu).
Mặc định bỏ ngày hỏi (--bo-ngay-hoi của question_answering: KB chỉ có BLLĐ 2019; giữ ngày thì câu hỏi ngày < 2021-01-01 bị B2 trả khong_tra_loi/truoc_hieu_luc, A91); --giu-ngay-hoi để giữ ngày thật.
Đầu ra chỉ là SỐ TỔNG: số lô, số nhãn hệ thống mỗi lần chạy, rồi đầu ra tổng hợp của bộ chấm. Nhật ký chi tiết của từng bước ghi vào <W>/nhat_ky_*.txt (trong thư mục bộ giấu), không in ra màn hình.
Chạy được bằng Python 3.9 (bước con tự dùng Python >= 3.10, xem --python). Chỉ dùng thư viện chuẩn."""
import argparse
import collections
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY_UNG_VIEN = ["/opt/homebrew/bin/python3.12", "/opt/homebrew/bin/python3.11", "/opt/homebrew/bin/python3.10", "python3.12", "python3.11", "python3.10"]


def in_repo(p):
    p = Path(p).resolve()
    return p == ROOT or ROOT in p.parents


def tim_python(chon):
    import shutil
    for c in ([chon] if chon else PY_UNG_VIEN):
        w = c if os.path.isabs(c) else shutil.which(c)
        if w and os.path.exists(w):
            return w
    return None


def run_step(py, argv, env, log_path, ten):
    """Chạy một bước con, ghi toàn bộ đầu ra vào log (trong thư mục bộ giấu), trả (mã thoát, đầu ra)."""
    p = subprocess.run([py, "-X", "utf8", "-I"] + argv, cwd=str(ROOT), env=env, capture_output=True, text=True, encoding="utf-8")
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(f"=== {ten} (mã thoát {p.returncode})\n{p.stdout}\n{p.stderr}\n")
    return p.returncode, p.stdout


def main(argv=None):
    ap = argparse.ArgumentParser(description="Điểm nền hỏi đáp ba lần trên bộ giấu (chủ đề tài chạy).")
    ap.add_argument("--dau-vao", required=True, help="eval_input.jsonl")
    ap.add_argument("--dap-an", required=True, help="file đáp án .jsonl")
    ap.add_argument("--chia", required=True, help="chia_dev_test.json do utils/question_answering_check_gold.py ghi")
    ap.add_argument("--tap", default="dev", choices=["dev", "test"])
    ap.add_argument("--bo-nhan", default="bld2019", choices=["bld2019", "theo_ngay"], help="bộ nhãn gold dùng khi chấm (A91)")
    ap.add_argument("--lan", type=int, nargs="+", default=[1, 2, 3])
    ap.add_argument("--giu-ngay-hoi", action="store_true", help="giữ ngày hỏi thật (mặc định bỏ: coi như null)")
    ap.add_argument("--tiep", action="store_true", help="làm tiếp một thư mục lần chạy đã có (bỏ qua bước đã dựng)")
    ap.add_argument("--python", default=None, help="Python >= 3.10 cho các bước con")
    ap.add_argument("--do-p4", action="store_true", help="chạy thêm `chay --khong-hoan-tat` trên cùng đầu ra B1 và chấm riêng, để đo phần tăng của hoàn tất phủ định (P4)")
    args = ap.parse_args(sys.argv[1:] if argv is None else argv)

    held = os.environ.get("KLTN_HELDOUT_DIR")
    if not held or not os.path.isabs(held) or not Path(held).is_dir():
        print("từ chối: đặt KLTN_HELDOUT_DIR là đường dẫn tuyệt đối của một thư mục đã có, NGOÀI repo (vd export KLTN_HELDOUT_DIR=$HOME/kltn_heldout)")
        return 2
    held = Path(held).resolve()
    if in_repo(held) or any(in_repo(x) for x in (args.dau_vao, args.dap_an, args.chia)):
        print("từ chối: KLTN_HELDOUT_DIR và ba file gold phải nằm ngoài repo")
        return 2
    if not os.environ.get("CKEY_API_KEY"):
        print("từ chối: chưa có CKEY_API_KEY trong môi trường (đặt bằng export ở terminal, không ghi vào file)")
        return 2
    py = tim_python(args.python)
    if not py:
        print("từ chối: không tìm thấy Python >= 3.10 (dùng --python <đường dẫn>)")
        return 2

    chia = json.loads(Path(args.chia).read_text(encoding="utf-8"))
    mids = set(chia[args.tap])
    rows = [x for x in Path(args.dau_vao).read_text(encoding="utf-8").splitlines() if x.strip()]
    keep = [x for x in rows if json.loads(x).get("mid") in mids]
    if len(keep) != len(mids):
        print(f"từ chối: file chia có {len(mids)} mid {args.tap} nhưng khớp {len(keep)} dòng trong file đầu vào")
        return 2
    in_path = held / f"in_{args.tap}.jsonl"
    with open(in_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(keep) + "\n")
    print(f"phần {args.tap}: {len(keep)} câu; bộ nhãn gold: {args.bo_nhan}; ngày hỏi: {'giữ' if args.giu_ngay_hoi else 'bỏ'}")

    env = dict(os.environ)
    qa, sb = "src/question_answering.py", "src/sandbox_api.py"
    preds, preds_off = [], []
    for k in args.lan:
        W = held / f"{args.tap}_lan{k}"
        if W.exists() and not args.tiep:
            print(f"từ chối: {W.name} đã có (một thư mục cho một lần chạy). Xoá nó hoặc dùng --tiep để làm tiếp.")
            return 2
        W.mkdir(parents=True, exist_ok=True)
        log = W / "nhat_ky_chay.txt"
        steps = []
        if not (W / "a" / "lo").exists():
            cmd = [qa, "xuat-a", str(W), "--giau", "--lan", str(k), "--dau-vao", str(in_path)]
            steps.append(("xuat-a", cmd + ([] if args.giu_ngay_hoi else ["--bo-ngay-hoi"])))
        steps.append(("B1a (ckey)", [sb, str(W / "a"), "--lan", str(k)]))
        steps.append(("xuat-b", None))
        for ten, cmd in steps:
            if ten == "xuat-b":
                if not (W / "b" / "lo").exists():
                    code, _ = run_step(py, [qa, "xuat-b", str(W), "--giau"], env, log, ten)
                    if code != 0:
                        print(f"lan {k}: bước {ten} lỗi (mã {code}); xem {log.name} trong thư mục bộ giấu")
                        return 1
                if (W / "b" / "lo").exists():
                    code, _ = run_step(py, [sb, str(W / "b"), "--lan", str(k)], env, log, "B1b (ckey)")
                    if code != 0:
                        print(f"lan {k}: bước B1b lỗi (mã {code}); chạy lại với --tiep; xem {log.name}")
                        return 1
                continue
            code, _ = run_step(py, cmd, env, log, ten)
            if code != 0:
                print(f"lan {k}: bước {ten} lỗi (mã {code}); chạy lại với --tiep nếu là lỗi tuyến; xem {log.name} trong thư mục bộ giấu")
                return 1
        code, out = run_step(py, [qa, "chay", str(W), "--giau", "--song-song", "4"], env, log, "chay")
        if code != 0:
            print(f"lan {k}: bước chay lỗi (mã {code}); xem {log.name}")
            return 1
        pred = W / "eval_pred.jsonl"
        cnt = collections.Counter(json.loads(x)["nhan"] for x in pred.read_text(encoding="utf-8").splitlines() if x.strip())
        print(f"lan {k}: " + ", ".join(f"{n}={c}" for n, c in sorted(cnt.items())))
        preds.append(str(pred))
        if args.do_p4:
            code, _ = run_step(py, [qa, "chay", str(W), "--giau", "--song-song", "4", "--khong-hoan-tat", "--ra", "eval_pred_khong_p4.jsonl"], env, log, "chay (P4 tắt)")
            if code != 0:
                print(f"lan {k}: bước chay (P4 tắt) lỗi (mã {code}); xem {log.name}")
                return 1
            preds_off.append(str(W / "eval_pred_khong_p4.jsonl"))

    cmd = ["utils/question_answering_score.py"] + sum((["--pred", p] for p in preds), []) + [
        "--dap-an", args.dap_an, "--chia", args.chia, "--tap", args.tap, "--bo-nhan", args.bo_nhan]
    p = subprocess.run([py, "-X", "utf8", "-I"] + cmd, cwd=str(ROOT), env=env, capture_output=True, text=True, encoding="utf-8")
    print("\n===== BỘ CHẤM (chỉ số tổng hợp) =====")
    print(p.stdout)
    if p.returncode != 0:
        print(f"bộ chấm thoát mã {p.returncode}")
    if preds_off:
        cmd0 = ["utils/question_answering_score.py"] + sum((["--pred", x] for x in preds_off), []) + [
            "--dap-an", args.dap_an, "--chia", args.chia, "--tap", args.tap, "--bo-nhan", args.bo_nhan]
        p0 = subprocess.run([py, "-X", "utf8", "-I"] + cmd0, cwd=str(ROOT), env=env, capture_output=True, text=True, encoding="utf-8")
        print("\n===== BỘ CHẤM, P4 TẮT (cùng đầu ra B1) =====")
        print(p0.stdout)
    return p.returncode


if __name__ == "__main__":
    raise SystemExit(main())
