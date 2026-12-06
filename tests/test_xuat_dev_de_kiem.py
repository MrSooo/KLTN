"""Test công cụ xuất dev để kiểm (utils/xuat_dev_de_kiem.py) trên file BỊA trong thư mục tạm và KB giả. Kiểm: chỉ câu dev, cột đúng/sai và lý do từ máy,
nhãn loại tri thức, cột --them, từ chối đường dẫn trong repo, JSON nhúng không phá thẻ script. KHÔNG đọc gold thật, không báo độ chính xác."""
import json
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I không tự thêm thư mục script
import _harness  # noqa: E402

sys.path.insert(0, str(_harness.ROOT / "utils"))
import xuat_dev_de_kiem as xd  # noqa: E402

ATOMS = {"nguoi_lao_dong": "NLĐ", "lam_viec": "làm việc"}
ROWS = [("BLLD_45-2019.D10.K1", "duoc(S,nguoi_lao_dong,lam_viec)", ["tinh_huong(S)"])]


def world():
    d = Path(tempfile.mkdtemp())
    mids = ["a1", "a2", "a3", "t1"]
    gold = [{"mid": m, "nhan_neu_ap_BLLD2019": n, "can_cu_BLLD2019_tuong_ung": cc, "pham_vi_neu_ap_BLLD2019": "A", "loai": "x", "ghi_chu": "gc " + m, "loai_tri_thuc": lt}
            for m, n, cc, lt in (("a1", "đúng", ["BLLD_45-2019.D10"], "quy_tac"), ("a2", "sai", ["BLLD_45-2019.D10"], "dinh_nghia"), ("a3", "đúng", [], "luat_khong_noi"), ("t1", "đúng", ["BLLD_45-2019.D10"], "khac"))]
    inp = [{"mid": m, "tinh_huong": f"</script> tình huống {m}", "menh_de": f"mệnh đề {m}", "ngay_hoi": "2022-01-01"} for m in mids]
    pred = [{"mid": "a1", "nhan": "ket_luan_duoc", "can_cu": ["BLLD_45-2019.D10.K1"], "ly_do": ""}, {"mid": "a2", "nhan": "ket_luan_duoc", "can_cu": [], "ly_do": ""},
            {"mid": "a3", "nhan": "khong_tra_loi", "can_cu": [], "ly_do": "xung_dot"}, {"mid": "t1", "nhan": "ket_luan_duoc", "can_cu": [], "ly_do": ""}]
    them = [{"mid": "a2", "nhom": "K2", "ghi": "x" * 5000}]
    for name, rows in (("dap_an_v2.jsonl", gold), ("eval_input.jsonl", inp), ("eval_pred.jsonl", pred), ("them.jsonl", them)):
        (d / name).write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    (d / "chia_dev_test.json").write_text(json.dumps({"dev": mids[:3], "test": ["t1"]}), encoding="utf-8")
    kb = d / "kb"
    kb.mkdir()
    (kb / "scasp_BLLD_45-2019.pl").write_text("% KB giả\n", encoding="utf-8")
    (kb / "scasp_atoms_BLLD_45-2019.jsonl").write_text("\n".join(json.dumps({"atom": a, "khai_niem": t}) for a, t in ATOMS.items()) + "\n", encoding="utf-8")
    (kb / "scasp_clauses_BLLD_45-2019.jsonl").write_text("\n".join(json.dumps({"ma_luat": [m], "don_vi": m, "dau": h, "than": b}) for m, h, b in ROWS) + "\n", encoding="utf-8")
    return d


def data_of(html):
    m = re.search(r"var DATA=(.*?),VS=", html, re.S)
    return json.loads(m.group(1).replace("<\\/", "</"))


def run(d, *extra):
    return xd.main(["--thu-muc", str(d), "--dap-an", str(d / "dap_an_v2.jsonl"), "--pred", str(d / "eval_pred.jsonl"), "--kb-dir", str(d / "kb"), *extra])


def test_only_dev_rows_with_machine_reasons_and_labels():
    d = world()
    assert run(d, "--them", str(d / "them.jsonl")) == 0
    html = (d / "dev_de_kiem.html").read_text(encoding="utf-8")
    rows = {r["mid"]: r for r in data_of(html)}
    assert set(rows) == {"a1", "a2", "a3"} and "t1" not in html
    l1, l2, l3 = (rows[m]["lan"][0] for m in ("a1", "a2", "a3"))
    assert l1["vi_sao"] == "dung_cc" and l1["dung_co_can_cu"] is True and "Điều 10 khoản 1" in l1["can_cu_he"][0]
    assert l2["dung_nhan"] is False and l2["vi_sao"] in {"sai_ung_vien", "sai_hieu_lech", "sai_kb", "sai_khac"} and l2["cau_vi_sao"].startswith("Sai")
    assert l3["dung_nhan"] is None and l3["vi_sao"] == "khong_hieu" and "xung_dot" in l3["cau_vi_sao"]
    assert rows["a1"]["loai_tri_thuc"] == "quy_tac" and rows["a3"]["nhieu_dieu"] == "khong_can_cu" and rows["a1"]["nhieu_dieu"] == "1_dieu"
    assert rows["a2"]["them"]["them.nhom"] == "K2" and len(rows["a2"]["them"]["them.ghi"]) == xd.THEM_MAX_CHAR
    kb1 = rows["a1"]["kb"]
    assert kb1["so_co"] == 1 and kb1["co"][0]["don_vi"] == "Điều 10 khoản 1" and "ĐƯỢC: NLĐ / làm việc" in kb1["co"][0]["quy_tac"]  # quy tắc KB hiển thị bằng chữ khái niệm
    assert rows["a3"]["can_cu_gold"] == [] and rows["a3"]["kb"]["co"] == []


def test_nice_unit_and_vi_sao_categories():
    assert xd.nice_unit("BLLD_45-2019.D10.K1.a") == "Điều 10 khoản 1 điểm a" and xd.nice_unit("ND_145-2020.D3.K2") == "[ND_145-2020] Điều 3 khoản 2"
    g = {"_nhan": "đúng"}
    assert xd.vi_sao(g, {"nhan_he": "đúng", "co_can_cu": True})[0] == "dung_cc"
    assert xd.vi_sao(g, {"nhan_he": "đúng", "co_can_cu": False, "giai_doan": "S0_can_cu_rong"})[0] == "dung_khac_cc"
    assert xd.vi_sao(g, {"nhan_he": None, "ly_do": "khong_co_dau"})[0] == "khong_luat"
    assert xd.vi_sao(g, {"nhan_he": None, "ly_do": "thieu_X"})[0] == "khong_hieu"
    assert [xd.vi_sao(g, {"nhan_he": "sai", "tang": t})[0] for t in ("tim_ung_vien", "dich_cau_hoi", "KB", "ngoai_BLLD2019_khong_can_cu", "khac")] == \
        ["sai_ung_vien", "sai_hieu_lech", "sai_kb", "sai_ngoai_kho", "sai_khac"]
    assert {c for c, _, _ in xd.VI_SAO} >= {"dung_cc", "khong_luat", "sai_kb"}


def test_embedded_json_cannot_break_script_tag():
    d = world()
    assert run(d) == 0
    html = (d / "dev_de_kiem.html").read_text(encoding="utf-8")
    assert html.count("</script>") == 1 and "tình huống a1" in json.dumps(data_of(html), ensure_ascii=False)


def test_refuse_output_or_inputs_inside_repo():
    d = world()
    assert run(d, "--ra", str(_harness.ROOT / "dev_de_kiem.html")) == 2
    assert not (_harness.ROOT / "dev_de_kiem.html").exists()
    assert xd.main(["--dap-an", str(_harness.ROOT / "README.md"), "--dau-vao", str(_harness.ROOT / "README.md"), "--chia", str(_harness.ROOT / "README.md"),
                    "--pred", str(d / "eval_pred.jsonl")]) == 2


_harness.run(globals())
