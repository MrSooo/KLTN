"""Test utils/question_answering_check_gold.py trên file BỊA (AGENT_RULES 8.5): chỉ kiểm định dạng, mã lỗi, tính tất định, không rò chữ; không đo độ chính xác gì.
Thư mục tạm nằm ngoài repo (tempfile), nên không vướng luật từ chối đường dẫn trong repo.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I không tự thêm thư mục script
import _harness  # noqa: E402

SCRIPT = _harness.ROOT / "utils" / "question_answering_check_gold.py"
SECRET = "XANHTIM_KHONG_DUOC_IN"
PV = ["chỉ luật A", "cần văn bản B", "ngoài kho C"]
LOAI = ["một bước", "nhiều bước", "ngoại lệ", "con số"]
NHAN = ["đúng", "sai", "không đủ căn cứ"]
CC = ["BLLD_45-2019.D5.K2", "BLLD_45-2019.D10.K1.a"]


def mid_of(i):
    """Nhóm 3 dòng: X-000a,b,c; X-001a,b,c; ... (n=12 -> 4 nhóm)."""
    return f"X-{i // 3:03d}{'abc'[i % 3]}"


def good_input(n=12):
    return [{"mid": mid_of(i), "tinh_huong": f"tình huống bịa {SECRET}", "menh_de": f"mệnh đề bịa {SECRET}", "ngay_hoi": "2026-01-15"} for i in range(n)]


def good_answers(n=12):
    rows = []
    for i in range(n):
        g = i // 3
        rows.append({"mid": mid_of(i), "nhan_dung": NHAN[i % 3], "can_cu_dung": [] if i % 3 == 2 else CC, "pham_vi": PV[g % 3], "loai": LOAI[i % 4],
                     "ngay_tra_loi": "2026-02-01", "luat_hieu_luc_ngay_hoi": "BLLĐ 2019",
                     "nhan_neu_ap_BLLD2019": NHAN[(i + 1) % 3], "pham_vi_neu_ap_BLLD2019": PV[(g + 1) % 3], "can_cu_BLLD2019_tuong_ung": [] if i % 2 else CC,
                     "khop_luat_su": i % 4 != 0, "ma_cau_hoi": SECRET, "nguon_url": SECRET, "ghi_chu": SECRET})
    return rows


def write(path, rows):
    path.write_text("".join((r if isinstance(r, str) else json.dumps(r, ensure_ascii=False)) + "\n" for r in rows), encoding="utf-8")


def run(d, inp, ans, *extra):
    write(d / "eval_input.jsonl", inp)
    write(d / "dap_an.jsonl", ans)
    p = subprocess.run([sys.executable, "-X", "utf8", "-I", str(SCRIPT), "--dau-vao", str(d / "eval_input.jsonl"), "--dap-an", str(d / "dap_an.jsonl"), *extra],
                       capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout, p.stderr


def err_lines(out):
    return {ln for ln in out.splitlines() if ln.count(":") == 2 and not ln.startswith(("loi ", "phan bo", "dong ", "mid "))}


def group_of(m):
    return m[:5]


def read_split(d):
    return json.loads((d / "chia_dev_test.json").read_text(encoding="utf-8"))


def test_question_answering_check_gold_valid_files_exit_0_split_by_group_deterministic():
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        code, out, err = run(d, good_input(), good_answers())
        assert code == 0, out
        assert SECRET not in out + err
        first = (d / "chia_dev_test.json").read_text(encoding="utf-8")
        s = json.loads(first)
        assert s["hat_giong"] == 20261202 and s["theo_nhom"] is True and s["bo_nhan"] == "bld2019"
        assert sorted(s["dev"] + s["test"]) == [mid_of(i) for i in range(12)]
        assert not {group_of(m) for m in s["dev"]} & {group_of(m) for m in s["test"]}  # không nhóm nào ở cả hai bên
        assert len({group_of(m) for m in s["dev"]}) * 3 == len(s["dev"])  # nhóm nguyên vẹn
        assert "chỉ luật A" in json.dumps(s["so_nhom_theo_tang"], ensure_ascii=False)  # nhãn ngắn có dấu cách được in
        (d / "chia_dev_test.json").unlink()
        run(d, good_input(), good_answers())
        assert (d / "chia_dev_test.json").read_text(encoding="utf-8") == first
        # hạt giống khác thì (với nhiều nhóm) chia khác
        many_in = [dict(r, mid=f"X-{i:03d}") for i, r in enumerate(good_input(40))]
        many_an = [dict(r, mid=f"X-{i:03d}", pham_vi_neu_ap_BLLD2019="chỉ luật A") for i, r in enumerate(good_answers(40))]
        run(d, many_in, many_an, "--hat-giong", "1")
        a1 = read_split(d)
        run(d, many_in, many_an, "--hat-giong", "2")
        a2 = read_split(d)
        assert a1["hat_giong"] == 1 and a2["hat_giong"] == 2 and a1["dev"] != a2["dev"]
        assert len(a1["dev"]) == 20 and len(a1["test"]) == 20


def test_question_answering_check_gold_bo_nhan_changes_the_stratum_and_the_stats():
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        ans = good_answers()
        for r in ans:  # theo_ngay: cả 4 nhóm cùng tầng; bld2019: tầng theo pham_vi_neu_ap_BLLD2019
            r["pham_vi"] = "chỉ luật A"
        code, out, _ = run(d, good_input(), ans, "--bo-nhan", "theo_ngay")
        assert code == 0, out
        s = read_split(d)
        assert s["bo_nhan"] == "theo_ngay" and list(s["so_nhom_theo_tang"]) == ["chỉ luật A"] and s["so_nhom_theo_tang"]["chỉ luật A"] == {"dev": 2, "test": 2}
        assert "so dong can_cu rong (can_cu_dung): 4" in out, out
        code, out, _ = run(d, good_input(), ans)  # mặc định bld2019
        assert code == 0 and read_split(d)["bo_nhan"] == "bld2019" and len(read_split(d)["so_nhom_theo_tang"]) == 3
        assert "so dong can_cu rong (can_cu_BLLD2019_tuong_ung): 6" in out, out
        assert "so dong khop_luat_su khac true: 3" in out, out


def test_question_answering_check_gold_group_takes_stratum_of_first_row():
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        ans = good_answers(6)  # nhóm X-000 (a,b,c) và X-001
        ans[1]["pham_vi_neu_ap_BLLD2019"] = "lạc tầng"  # dòng sau của nhóm, không quyết định tầng
        code, out, _ = run(d, good_input(6), ans)
        assert code == 0, out
        assert "lạc tầng" not in json.dumps(read_split(d), ensure_ascii=False)


def test_question_answering_check_gold_empty_can_cu_is_not_an_error_but_missing_or_wrong_type_is():
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        ans = good_answers()
        for r in ans:
            r["can_cu_BLLD2019_tuong_ung"], r["can_cu_dung"] = [], []
        code, out, _ = run(d, good_input(), ans)
        assert code == 0, out
        assert "so dong can_cu rong (can_cu_BLLD2019_tuong_ung): 12" in out
        del ans[0]["can_cu_BLLD2019_tuong_ung"]
        ans[1]["can_cu_dung"] = "BLLD_45-2019.D5"
        code, out, _ = run(d, good_input(), ans)
        assert code == 1 and {"X-000a:can_cu_BLLD2019_tuong_ung:thieu", "X-000b:can_cu_dung:sai_kieu"} <= err_lines(out), out


def test_question_answering_check_gold_each_error_kind_reports_its_code_and_no_split_is_written():
    cases = []
    bad_in = good_input()
    bad_in[0]["menh_de"] = ""
    bad_in[1]["tinh_huong"] = 5
    bad_in[2]["ngay_hoi"] = "2026-13-40"
    del bad_in[3]["ngay_hoi"]
    bad_in[4]["ngay_hoi"] = None
    cases.append((bad_in, good_answers(), {"X-000a:menh_de:thieu", "X-000b:tinh_huong:sai_kieu", "X-000c:ngay_hoi:sai_dang", "X-001a:ngay_hoi:thieu", "X-001b:ngay_hoi:thieu"}))
    bad_an = good_answers()
    bad_an[0]["nhan_neu_ap_BLLD2019"] = "có"
    bad_an[1]["pham_vi_neu_ap_BLLD2019"] = 3
    del bad_an[2]["loai"]
    bad_an[3]["can_cu_BLLD2019_tuong_ung"] = ["BLLD_45-2019.D5.K2.xx"]
    bad_an[4]["pham_vi_neu_ap_BLLD2019"] = "  "
    bad_an[5]["ngay_tra_loi"] = "01/02/2026"
    bad_an[6]["nhan_dung"] = "có"  # bộ không được chọn nhưng có mặt: vẫn kiểm
    bad_an[7]["pham_vi"] = ""
    cases.append((good_input(), bad_an, {"X-000a:nhan_neu_ap_BLLD2019:ngoai_tap", "X-000b:pham_vi_neu_ap_BLLD2019:sai_kieu", "X-000c:loai:thieu",
                                         "X-001a:can_cu_BLLD2019_tuong_ung:sai_dang", "X-001b:pham_vi_neu_ap_BLLD2019:thieu", "X-001c:ngay_tra_loi:sai_dang",
                                         "X-002a:nhan_dung:ngoai_tap", "X-002b:pham_vi:thieu"}))
    miss = good_answers()
    del miss[0]["nhan_neu_ap_BLLD2019"]
    cases.append((good_input(), miss, {"X-000a:nhan_neu_ap_BLLD2019:thieu"}))
    dup = good_input()
    dup[1]["mid"] = "X-000a"
    cases.append((dup, good_answers(), {"X-000a:mid:trung_mid", "X-000b:mid:mid_khong_khop"}))
    extra = good_answers() + [dict(good_answers()[0], mid="X-999")]
    cases.append((good_input(), extra, {"X-999:mid:mid_khong_khop"}))
    for inp, ans, expected in cases:
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            code, out, err = run(d, inp, ans)
            assert code == 1, out
            assert expected <= err_lines(out), (expected - err_lines(out), out)
            assert not (d / "chia_dev_test.json").exists()
            assert SECRET not in out + err


def test_question_answering_check_gold_bad_json_lines_and_unsafe_mid_report_line_index_only():
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        rows = [json.dumps(r, ensure_ascii=False) for r in good_input()]
        rows.insert(2, "{không phải json")
        rows.insert(4, "[1, 2]")
        ans = good_answers()
        ans[0]["mid"] = "mid\nrất\ndài " + SECRET
        ans[1]["mid"] = "x" * 41
        code, out, err = run(d, rows, ans)
        assert code == 1
        lines = err_lines(out)
        assert {"dong3:json:sai_json", "dong5:json:sai_json"} <= lines, out
        assert {"dong1:mid:mid_khong_khop", "dong2:mid:mid_khong_khop"} <= lines, out
        assert SECRET not in out + err and "x" * 41 not in out


def test_question_answering_check_gold_output_never_contains_file_text():
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        inp, ans = good_input(), good_answers()
        inp[0]["ngay_hoi"] = SECRET
        ans[0]["nhan_neu_ap_BLLD2019"] = SECRET
        ans[1]["pham_vi_neu_ap_BLLD2019"] = SECRET
        ans[2]["loai"] = SECRET
        ans[3]["can_cu_BLLD2019_tuong_ung"] = [SECRET]
        ans[4]["ngay_tra_loi"] = SECRET
        ans[5]["extra"] = SECRET
        code, out, err = run(d, inp, ans, "--liet-ke-truong", "ghi_chu,nguon_url,ma_cau_hoi,tinh_huong,menh_de,mid,can_cu_dung")
        assert code == 1
        assert SECRET not in out + err and "tình huống bịa" not in out + err and "mệnh đề bịa" not in out + err
        ok_code, ok_out, ok_err = run(d, good_input(), good_answers())
        assert ok_code == 0 and "bịa" not in ok_out + ok_err and SECRET not in ok_out + ok_err


def test_question_answering_check_gold_refuses_paths_inside_repo_before_reading():
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        write(d / "dap_an.jsonl", good_answers())
        inside = _harness.ROOT / "data" / "khong_ton_tai_gold_gia.jsonl"
        for a, b in ((inside, d / "dap_an.jsonl"), (d / "dap_an.jsonl", inside)):
            p = subprocess.run([sys.executable, "-X", "utf8", "-I", str(SCRIPT), "--dau-vao", str(a), "--dap-an", str(b)], capture_output=True, text=True, encoding="utf-8")
            assert p.returncode == 2 and "repo" in p.stdout
        assert not inside.exists() and not (_harness.ROOT / "data" / "chia_dev_test.json").exists()


def test_question_answering_check_gold_lists_short_labels_with_spaces_but_refuses_free_text_fields():
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        inp, ans = good_input(), good_answers()
        code, out, err = run(d, inp, ans, "--liet-ke-truong", "pham_vi,loai,ghi_chu,nguon_url,ma_cau_hoi,tinh_huong,menh_de,ngay_tra_loi,can_cu_dung")
        assert code == 0, out
        assert "cần văn bản B=" in out and "chỉ luật A=" in out, out
        assert "gia tri loai: con số=" in out, out
        for f in ("ghi_chu", "nguon_url", "ma_cau_hoi", "tinh_huong", "menh_de"):
            assert f"gia tri {f}: tu choi" in out, out
        assert "gia tri ngay_tra_loi:" in out and "2026-02-01" not in out  # ngày không in
        assert "gia tri can_cu_dung:" in out and "BLLD_45-2019" not in out
        assert SECRET not in out + err
        for a in ans:  # nhãn dài quá 30 ký tự hoặc quá 8 giá trị: không in
            a["loai"] = "nhãn rất dài " + "x" * 30
        ans[0]["pham_vi"] = "dòng một\ndòng hai"
        code, out, err = run(d, inp, ans, "--liet-ke-truong", "loai,pham_vi")
        assert out.count("khong in") == 2 and "nhãn rất dài" not in out and "dòng hai" not in out, out
        for k, a in enumerate(ans):
            a["loai"] = f"nhan {k}"
        code, out, err = run(d, inp, ans, "--liet-ke-truong", "loai")
        assert "khong in" in out and "nhan 0" not in out  # 12 giá trị > 8


_harness.run(globals())
