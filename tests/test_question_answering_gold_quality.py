"""Test utils/question_answering_gold_quality.py trên file BỊA trong thư mục tạm: số tổng, không rò chuỗi nhạy cảm, chỉ đọc dev khi không có --gom-test,
bắt nhóm nằm ở cả hai bên, bắt trùng gần giống. KHÔNG báo độ chính xác thật (AGENT_RULES 8.5). Không mạng, không LLM."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I không tự thêm thư mục script
import _harness  # noqa: E402

ROOT = _harness.ROOT
SECRET = "XANHTIM_KHONG_DUOC_IN"
PREFIX = "BLLD_45-2019."


def world(tmp, dup_text=False):
    """6 mid: X-001a, X-001b, X-002a (dev); X-003a, X-004a, X-005a (test). Hai câu dev ở HAI NHÓM khác nhau có chữ giống hệt nếu dup_text."""
    mids = ["X-001a", "X-001b", "X-002a", "X-003a", "X-004a", "X-005a"]
    text = {m: SECRET + " " + " ".join(f"tu{i}_{k}" for k in range(10)) for i, m in enumerate(mids)}  # mỗi câu một bộ từ riêng
    if dup_text:
        text["X-002a"] = text["X-001a"]
    inp = [{"mid": m, "tinh_huong": text[m], "menh_de": "co duoc khong"} for m in mids]
    nhan = {"X-001a": "đúng", "X-001b": "sai", "X-002a": "sai", "X-003a": "đúng", "X-004a": "sai", "X-005a": "đúng"}
    cc = {"X-001a": [PREFIX + "D10"], "X-001b": [], "X-002a": [PREFIX + "D12"], "X-003a": [PREFIX + "D10.K1"], "X-004a": [PREFIX + "D99"], "X-005a": []}
    ans = [{"mid": m, "nhan_neu_ap_BLLD2019": nhan[m], "can_cu_BLLD2019_tuong_ung": cc[m], "pham_vi_neu_ap_BLLD2019": "chỉ luật A", "loai": "mot_buoc",
            "khop_luat_su": True, "ma_cau_hoi": SECRET} for m in mids]
    d = Path(tmp)
    (d / "in.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in inp) + "\n", encoding="utf-8")
    (d / "ans.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in ans) + "\n", encoding="utf-8")
    (d / "chia.json").write_text(json.dumps({"dev": mids[:3], "test": mids[3:]}), encoding="utf-8")
    return d


def cli(d, *extra):
    r = subprocess.run([sys.executable, "-X", "utf8", "-I", str(ROOT / "utils" / "question_answering_gold_quality.py"), "--dau-vao", str(d / "in.jsonl"),
                        "--dap-an", str(d / "ans.jsonl"), "--chia", str(d / "chia.json"), *extra], capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout, r.stderr


def test_dev_only_totals_and_no_leak():
    d = world(tempfile.mkdtemp())
    rc, out, err = cli(d)
    assert rc == 0, err
    assert SECRET not in out and SECRET not in err and "X-00" not in out, out
    assert "[dev] số câu: 3" in out and "[test]" not in out, out
    assert "nhãn: đúng=1, sai=2, không đủ căn cứ=0" in out, out
    assert "căn cứ rỗng: 1; khop_luat_su khác true: 0" in out, out
    assert "số nhóm: 2" in out, out  # X-001 (a, b) và X-002


def test_with_test_overlap_and_split_integrity():
    d = world(tempfile.mkdtemp())
    rc, out, err = cli(d, "--gom-test")
    assert rc == 0, err
    assert SECRET not in out and "[test] số câu: 3" in out and "nhóm nằm ở cả dev và test: 0 (phải 0)" in out, out
    # test X-003a có căn cứ D10.K1 giao D10 của dev; X-004a (D99) không; X-005a rỗng -> 1/2. Dev: X-001a (D10) giao D10.K1 của test; X-002a (D12) không -> 1/2
    assert "câu test có căn cứ giao với căn cứ dev: 1/2" in out and "câu dev có căn cứ giao với căn cứ test: 1/2" in out, out


def test_near_duplicate_detected_and_leaky_group_flagged():
    d = world(tempfile.mkdtemp(), dup_text=True)
    rc, out, err = cli(d)
    assert rc == 0 and "số câu có bạn >= 0,8: 2" in out, out  # X-001a và X-002a (khác nhóm) giống hệt nhau
    # nhóm bị tách: đưa X-001b sang test
    (d / "chia.json").write_text(json.dumps({"dev": ["X-001a", "X-002a"], "test": ["X-001b", "X-003a", "X-004a", "X-005a"]}), encoding="utf-8")
    rc, out, err = cli(d, "--gom-test")
    assert rc == 0 and "nhóm nằm ở cả dev và test: 1 (phải 0)" in out, out


def test_refuses_repo_paths_and_mismatched_mids():
    d = Path(tempfile.mkdtemp())
    d = world(d)
    (d / "chia.json").write_text(json.dumps({"dev": ["X-001a", "X-999z"], "test": []}), encoding="utf-8")
    rc, out, err = cli(d)
    assert rc == 2 and "không khớp" in out, (rc, out)
    r = subprocess.run([sys.executable, "-X", "utf8", "-I", str(ROOT / "utils" / "question_answering_gold_quality.py"), "--dau-vao", str(ROOT / "README.md"),
                        "--dap-an", str(d / "ans.jsonl"), "--chia", str(d / "chia.json")], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 2 and "gốc repo" in r.stdout


_harness.run(globals())
