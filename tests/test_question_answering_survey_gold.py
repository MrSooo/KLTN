"""Test utils/question_answering_survey_gold.py trên file BỊA (AGENT_RULES 8.5): chỉ kiểm số liệu tính tay, không rò chữ, từ chối đường dẫn trong repo, không crash; không đo độ chính xác gì.
Thư mục tạm nằm ngoài repo (tempfile).
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I không tự thêm thư mục script
import _harness  # noqa: E402

SCRIPT = _harness.ROOT / "utils" / "question_answering_survey_gold.py"
SECRET = "XANHTIM_KHONG_DUOC_IN"
MIDS = ["BQ-0001", "BQ-0002a", "BQ-0002b", "BQ-0004", "BQ-0027a", "BQ-0027b", "BQ-0027c"]
CC = [["BLLD_45-2019.D5.K2"], ["BLLD_45-2019.D10.K1.a", "ND_145-2020.D3"], [], None, ["BLLD_45-2019.D5.K2"], [], [SECRET]]
NHAN = ["đúng", "sai", "không đủ căn cứ", "đúng", "sai", "đúng", "đúng"]


def inputs():
    return [{"mid": m, "tinh_huong": "tình huống bịa " + m, "menh_de": "x?" if i % 2 else "y.", "ngay_hoi": "2026-01-15" if i % 2 else None} for i, m in enumerate(MIDS)]


def answers():
    return [{"mid": m, "nhan_dung": NHAN[i], "can_cu_dung": CC[i], "pham_vi": "chi_BLLD"} for i, m in enumerate(MIDS)]


def write(path, rows):
    path.write_text("".join((r if isinstance(r, str) else json.dumps(r, ensure_ascii=False)) + "\n" for r in rows), encoding="utf-8")


def run(d, inp, ans):
    write(d / "eval_input.jsonl", inp)
    write(d / "dap_an.jsonl", ans)
    p = subprocess.run([sys.executable, "-X", "utf8", "-I", str(SCRIPT), "--dau-vao", str(d / "eval_input.jsonl"), "--dap-an", str(d / "dap_an.jsonl")],
                       capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout, p.stderr


def section(out, header, exact=False):
    """Các dòng của một mục, từ dòng header tới dòng '--' hay '==' kế tiếp (mục '==' chạy tới '==' kế tiếp)."""
    lines = out.splitlines()
    i = next(k for k, ln in enumerate(lines) if (ln == header if exact else ln.startswith(header)))
    stops = ("==",) if header.startswith("==") else ("--", "==")
    res = []
    for ln in lines[i + 1:]:
        if ln.startswith(stops):
            break
        res.append(ln)
    return res


def test_question_answering_survey_gold_hand_counted_numbers_on_small_example():
    with tempfile.TemporaryDirectory() as t:
        code, out, err = run(Path(t), inputs(), answers())
        assert code == 0, out + err
        s5 = section(out, "-- [dap_an] muc 5")
        assert "dong khong hau to=2; dong co hau to=5" in s5, s5
        assert "so nhom cung so goc theo so dong hau to: 2 dong hau to=1 nhom, 3 dong hau to=1 nhom" in s5, s5
        assert "dai so thu tu tien to BQ: 1..27, 4 so khac nhau, khoang trong=23" in s5, s5
        s3 = section(out, "-- [dap_an] muc 3")
        assert "phan bo so phan tu moi dong: 0 phan tu=2 dong, 1 phan tu=3 dong, 2 phan tu=1 dong" in s3, s3
        assert "dang BLLD_45-2019.D<n>.K<n>: 2 phan tu" in s3
        assert "dang BLLD_45-2019.D<n>.K<n>.<c>: 1 phan tu" in s3
        assert "dang ND_145-2020.D<n>: 1 phan tu" in s3
        assert "phan tu khong theo dang ma (KHONG in): 1" in s3
        assert any("danh sach rong=2" in ln and "null=1" in ln for ln in s3), s3
        s4 = section(out, "-- [dap_an]", exact=True)  # mục 4 của đáp án (dòng '-- [dap_an]' trần)
        assert "  đúng: 2 / 2 / 0" in s4 and "  sai: 2 / 0 / 0" in s4 and "  không đủ căn cứ: 0 / 1 / 0" in s4, s4
        assert "dong khong co can_cu: 3 (mid khong theo dang: 0)" in s4
        assert "dai so thu tu mid cua dong khong can_cu: min=2 max=27" in s4
        assert "  khoang BQ-[0..24]: 2 dong" in s4 and "  khoang BQ-[25..49]: 1 dong" in s4, s4
        s6 = section(out, "== muc 6")
        assert any("menh_de: 7 chuoi; ket thuc dau cham=4; co dau hoi=3" in ln for ln in s6), s6
        assert any("ngay ngay_hoi: thieu=0; null=4; hop le=3; khong hop le=0; nam min/max=2026/2026" in ln for ln in s6), s6
        s7 = section(out, "== muc 7")
        assert any("mid chi o dau_vao: 0; mid chi o dap_an: 0; mid chung: 7" in ln for ln in s7), s7


def test_question_answering_survey_gold_never_prints_free_text_or_concrete_mid_or_code():
    with tempfile.TemporaryDirectory() as t:
        inp, ans = inputs(), answers()
        inp[0]["tinh_huong"] = SECRET
        inp[1]["menh_de"] = SECRET
        inp[2]["la"] = SECRET  # trường chữ tự do lạ
        ans[0]["can_cu_dung"] = [SECRET, "BLLD_45-2019.D99.K88.z"]  # phần tử không theo dạng + một mã thật
        ans[1]["ghi_chu"] = "có dấu cách " + SECRET  # ít giá trị nhưng có dấu cách
        for r in ans:
            r["ghi_chu"] = "có dấu cách " + SECRET if r["mid"] == "BQ-0002a" else "a b"
            r["nhan_la"] = "nhãn có cách " + SECRET  # trường tên chứa 'nhan', giá trị có dấu cách
        ans[2]["khoá có dấu cách " + SECRET] = 1  # tên khoá lạ
        ans[3]["ma_don"] = "BLLD_45-2019.D99.K88"  # trường phân loại giống mã căn cứ
        code, out, err = run(Path(t), inp, ans)
        assert code == 0, out + err
        text = out + err
        assert SECRET not in text and "có dấu cách" not in text and "tình huống bịa" not in text and "nhãn có cách" not in text, text
        assert "D99" not in text and "K88" not in text, text
        for m in MIDS:
            assert m not in text, m
        assert "BQ-0002" not in text and "BQ-2" not in text
        assert "khoa_la_" in text and "gia_tri_la_" in text  # ẩn danh được dùng thay cho chữ
        assert "<gia_tri_hiem>" in text  # nhãn dạng ngắn mà chỉ xuất hiện 1 dòng bị gộp, không in


def test_question_answering_survey_gold_refuses_paths_inside_repo():
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        write(d / "dap_an.jsonl", answers())
        inside = _harness.ROOT / "data" / "khong_ton_tai_gold_gia.jsonl"
        for a, b in ((inside, d / "dap_an.jsonl"), (d / "dap_an.jsonl", inside)):
            p = subprocess.run([sys.executable, "-X", "utf8", "-I", str(SCRIPT), "--dau-vao", str(a), "--dap-an", str(b)], capture_output=True, text=True, encoding="utf-8")
            assert p.returncode == 2 and "repo" in p.stdout, (p.returncode, p.stdout)
        assert not inside.exists()


def test_question_answering_survey_gold_does_not_crash_on_files_without_expected_fields_or_bad_lines():
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        code, out, err = run(d, [{"x": 1}, {"y": [1, 2], "z": {"a": 1}}, "{hong", "[1]", ""], [{}, {"can_cu_dung": "chuoi"}, {"can_cu_dung": 5, "mid": 7}])
        assert code == 0 and "Traceback" not in err, out + err
        assert "dong JSON hong (khong phai doi tuong)=2" in out
        assert "khoa mong doi khong co trong file: mid, tinh_huong, menh_de, ngay_hoi" in out
        code, out, err = run(d, [], [])
        assert code == 0 and "Traceback" not in err, out + err


def test_question_answering_survey_gold_red_flags_counted():
    with tempfile.TemporaryDirectory() as t:
        inp, ans = inputs(), answers()
        ans[1]["mid"] = ans[0]["mid"]  # lặp mid
        ans[2]["pham_vi"] = "  chi_BLLD"  # khoảng trắng thừa
        ans[3]["pham_vi"] = "   "  # toàn khoảng trắng
        ans[4]["pham_vi"] = "chi\x01BLLD"  # ký tự điều khiển
        inp.append({"mid": "BQ-0099", "tinh_huong": "t", "menh_de": "m.", "ngay_hoi": None})
        code, out, err = run(Path(t), inp, ans)
        assert code == 0, out + err
        s7 = section(out, "== muc 7")
        assert any("[dap_an] mid trung: 1 mid bi lap, 1 dong thua" in ln for ln in s7), s7
        assert "chuoi rong/toan khoang trang: tong=1; pham_vi=1" in s7, s7
        assert "chuoi co khoang trang thua dau/cuoi: tong=1; pham_vi=1" in s7, s7
        assert "ky tu dieu khien: tong=1; pham_vi=1" in s7, s7
        assert any("mid chi o dau_vao: 2" in ln for ln in s7), s7


_harness.run(globals())
