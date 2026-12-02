"""Test utils/question_answering_baseline.py: các từ chối (thiếu biến, đường dẫn trong repo, khóa API, chia lệch) và một lần chạy với bước con GIẢ.
Không gọi API; file bịa trong thư mục tạm ngoài repo."""
import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I không tự thêm thư mục script
import _harness  # noqa: E402

spec = importlib.util.spec_from_file_location("qa_baseline", _harness.ROOT / "utils" / "question_answering_baseline.py")
bl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bl)


class Env:
    def __init__(self, **kv):
        self.kv, self.old = kv, {}

    def __enter__(self):
        for k, v in self.kv.items():
            self.old[k] = os.environ.get(k)
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def __exit__(self, *a):
        for k, v in self.old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def files(tmp, mids=("X-001a", "X-001b", "X-002")):
    inp, ans, chia = tmp / "in.jsonl", tmp / "ans.jsonl", tmp / "chia.json"
    inp.write_text("\n".join(json.dumps({"mid": m, "tinh_huong": "t", "menh_de": "m", "ngay_hoi": "2020-01-01"}) for m in mids) + "\n", encoding="utf-8")
    ans.write_text("{}\n", encoding="utf-8")
    chia.write_text(json.dumps({"dev": list(mids), "test": []}), encoding="utf-8")
    return ["--dau-vao", str(inp), "--dap-an", str(ans), "--chia", str(chia)]


def test_refuses_without_heldout_env_or_key_or_python():
    tmp = Path(tempfile.mkdtemp())
    a = files(tmp)
    with Env(KLTN_HELDOUT_DIR=None, CKEY_API_KEY="x"):
        assert bl.main(a) == 2
    with Env(KLTN_HELDOUT_DIR=str(tmp / "chua_co"), CKEY_API_KEY="x"):
        assert bl.main(a) == 2
    held = Path(tempfile.mkdtemp())
    with Env(KLTN_HELDOUT_DIR=str(held), CKEY_API_KEY=None):
        assert bl.main(a) == 2
    with Env(KLTN_HELDOUT_DIR=str(held), CKEY_API_KEY="x"):
        assert bl.main(a + ["--python", "/khong/co/python"]) == 2


def test_refuses_heldout_dir_or_gold_inside_repo():
    tmp = Path(tempfile.mkdtemp())
    a = files(tmp)
    with Env(KLTN_HELDOUT_DIR=str(_harness.ROOT / "docs"), CKEY_API_KEY="x"):
        assert bl.main(a) == 2
    held = Path(tempfile.mkdtemp())
    inside = ["--dau-vao", str(_harness.ROOT / "README.md"), "--dap-an", a[3], "--chia", a[5]]
    with Env(KLTN_HELDOUT_DIR=str(held), CKEY_API_KEY="x"):
        assert bl.main(inside) == 2


def test_refuses_when_chia_does_not_match_input():
    tmp = Path(tempfile.mkdtemp())
    a = files(tmp)
    Path(a[5]).write_text(json.dumps({"dev": ["X-001a", "X-999"], "test": []}), encoding="utf-8")
    held = Path(tempfile.mkdtemp())
    with Env(KLTN_HELDOUT_DIR=str(held), CKEY_API_KEY="x"):
        assert bl.main(a + ["--python", sys.executable]) == 2


def test_fake_steps_run_three_lans_filter_input_and_refuse_existing_dir():
    tmp = Path(tempfile.mkdtemp())
    a = files(tmp)
    Path(a[5]).write_text(json.dumps({"dev": ["X-001a", "X-001b"], "test": ["X-002"]}), encoding="utf-8")
    held = Path(tempfile.mkdtemp()).resolve()  # macOS: /var là liên kết tới /private/var; mã runner dùng đường dẫn đã resolve
    calls = []

    def fake_run_step(py, argv, env, log, ten):
        calls.append((ten, argv))
        W = Path([x for x in argv if x.startswith(str(held))][0])
        if ten == "xuat-a":
            (W / "a" / "lo").mkdir(parents=True)
            (W / "a" / "lo" / "001.json").write_text("{}", encoding="utf-8")
        if ten == "chay":
            (W / "eval_pred.jsonl").write_text("\n".join(json.dumps({"mid": m, "nhan": n}) for m, n in (("X-001a", "ket_luan_duoc"), ("X-001b", "chua_du_can_cu"))) + "\n", encoding="utf-8")
        return 0, ""

    real_run = bl.run_step
    real_sub = bl.subprocess.run
    bl.run_step = fake_run_step
    bl.subprocess.run = lambda *x, **k: type("P", (), {"stdout": "chấm giả\n", "stderr": "", "returncode": 0})()
    try:
        with Env(KLTN_HELDOUT_DIR=str(held), CKEY_API_KEY="x"):
            assert bl.main(a + ["--python", sys.executable]) == 0
            kept = (held / "in_dev.jsonl").read_text(encoding="utf-8").splitlines()
            assert [json.loads(x)["mid"] for x in kept] == ["X-001a", "X-001b"], "chỉ phần dev"
            xa = [c for c in calls if c[0] == "xuat-a"]
            assert len(xa) == 3 and all("--bo-ngay-hoi" in c[1] and "--giau" in c[1] for c in xa)
            assert [c[1][c[1].index("--lan") + 1] for c in xa] == ["1", "2", "3"]
            assert bl.main(a + ["--python", sys.executable]) == 2, "thư mục lần chạy đã có: từ chối"
    finally:
        bl.run_step = real_run
        bl.subprocess.run = real_sub


_harness.run(globals())
