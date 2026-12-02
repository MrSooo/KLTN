"""Test bước 1.9 (src/scasp_compile.py): biên dịch luật TỔNG HỢP sang s(CASP). Không LLM, không đọc data/processed; G1/G5 tự bỏ qua khi không có swipl."""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I không tự thêm thư mục script
import _harness  # noqa: E402

import scasp_compile as sc  # noqa: E402

DOC = "D"


def rule(ma, loai, o, **extra):
    r = {"ma_luat": f"{DOC}.{ma}", "don_vi": f"{DOC}.{ma.split('#')[0]}", "mau": "Q?", "loai": loai, "o": o}
    r.update(extra)
    return r


def compile_one(r):
    return sc.compile_rule(r, sc.Atoms())


def test_slug_dd_and_diacritics():
    assert sc.slug("Đường đi của người lao động") == "duong_di_cua_nguoi_lao_dong"
    assert sc.slug("  30% ") == "30"


def test_atoms_edge_cases_and_stability():
    a = sc.Atoms()
    x = a.get("10 người lao động")
    assert x.startswith("k_") and not x[0].isdigit()
    assert a.get("not") == "k_not" and a.get("") == "k" and a.get("duoc") == "k_duoc"
    assert a.get("trong 01 ngày") == "trong_01_ngay"  # chữ số ở giữa thì giữ
    assert a.get("30") == "k_30x"  # s(CASP) hỏng với atom kết thúc _<số> (đo 02/12): thêm hậu tố
    long = "một hai ba bốn năm sáu bảy tám chín mười mười một mười hai"
    y = a.get(long)
    assert len(y) <= sc.MAX_ATOM + 1 + 8 and a.get(long) == y and a.by_atom[y] == long
    # va chạm: hai chuỗi khác nhau cùng slug thì có băm
    b = sc.Atoms()
    p, q = b.get("cá"), b.get("ca")
    assert p != q and b.collisions == 1


def test_unit_atom_and_prefixes():
    assert sc.unit_atom("BLLD_45-2019.D36.K1.b") == "d36_k1_b"
    assert sc.unit_prefixes("BLLD_45-2019.D36.K1.b") == ["BLLD_45-2019.D36", "BLLD_45-2019.D36.K1", "BLLD_45-2019.D36.K1.b"]
    assert sc.is_ancestor_or_self("X.D1", "X.D1.K2") and not sc.is_ancestor_or_self("X.D1", "X.D10")


def test_q1_q2_q4_q5_clauses():
    c, _ = compile_one(rule("D1.K1#0", "duoc", {"A": ["người lao động"], "X": ["nghỉ việc"], "Z": ["có lý do"]}))
    assert sc.render(c) == ("duoc(S,nguoi_lao_dong,nghi_viec) :- tinh_huong(S), dk(S,co_ly_do), "
                            "not cam(S,nguoi_lao_dong,nghi_viec), not cam(S,moi_chu_the,nghi_viec).")
    c, _ = compile_one(rule("D1.K2#0", "phai", {"A": ["người sử dụng lao động"], "Y": ["báo trước"], "X": ["chấm dứt"]}))
    assert sc.render(c) == "phai(S,nguoi_su_dung_lao_dong,bao_truoc) :- tinh_huong(S), thuc_hien(S,nguoi_su_dung_lao_dong,cham_dut)."
    c, _ = compile_one(rule("D1.K3#0", "khong_phai", {"A": ["người lao động"], "Y": ["báo trước"], "Z": ["bị quấy rối"]}))
    assert sc.render(c) == "-phai(S,nguoi_lao_dong,bao_truoc) :- tinh_huong(S), dk(S,bi_quay_roi)."
    c, _ = compile_one(rule("D1.K4#0", "cam", {"X": ["làm thêm"], "chi_khi": ["được đồng ý"]}))
    assert sc.render(c) == "cam(S,moi_chu_the,lam_them) :- tinh_huong(S), not dk(S,duoc_dong_y)."
    c, _ = compile_one(rule("D1.K5#0", "duoc", {"A": ["a"], "X": ["x"]}, Z_cau_dan=["theo điều 107"]))
    assert "dk(S,theo_dieu_107x)" in sc.render(c)  # kết thúc _<số> nên có hậu tố x


def test_q10_q11_q12_and_q8():
    c, _ = compile_one(rule("D2#0", "trang_thai", {"D": ["nội quy"], "S": ["có hiệu lực"], "E": ["sau 15 ngày"]}))
    assert sc.render(c) == "trang_thai(S,noi_quy,co_hieu_luc) :- tinh_huong(S), dk(S,sau_15_ngay)."
    c, _ = compile_one(rule("D2#1", "muc", {"X": ["giờ làm"]}, so={"op": "<=", "N": "08", "don_vi": "giờ", "T": "trong 01 ngày"}))
    assert sc.render(c) == "muc(S,gio_lam,'<=',8,gio,trong_01_ngay) :- tinh_huong(S)."
    c, _ = compile_one(rule("D2#2", "khoang", {"X": ["tuổi"]}, so={"kieu": "[)", "N": "13", "M": "15", "don_vi": "tuổi"}))
    assert sc.render(c) == "khoang(S,tuoi,13,15,tuoi,nua_mo) :- tinh_huong(S)."
    assert compile_one(rule("D2#3", "muc", {"X": ["x"]}, so={"op": "<=", "N": "1,5", "don_vi": "giờ"})) == (None, "so_khong_doc_duoc")
    assert compile_one(rule("D2#4", "dinh_nghia", {"thuat_ngu": ["x"]})) == (None, "q8")
    assert compile_one(rule("D2#5", "duoc", {"A": ["a"]})) == (None, "thieu_vai")


def test_q6_exception_and_no_self_block():
    rules = [rule("D3.K1#0", "duoc", {"A": ["a"], "X": ["x"], "Z": ["z1"]}), rule("D3.K2#0", "phai", {"A": ["a"], "Y": ["y"], "Z": ["z2"]}),
             rule("D3.K1.a#0", "duoc", {"A": ["a"], "X": ["x2"], "Z": ["z3"]})]
    res = sc.compile_all(rules, {(f"{DOC}.D3.K2", f"{DOC}.D3.K1"), (f"{DOC}.D3.K1.a", f"{DOC}.D3.K1")})
    text = {c["ma_luat"][0]: sc.render(c) for c in res["clauses"] if c["pred"] != "ap_dung"}
    k1 = text[f"{DOC}.D3.K1#0"]
    assert "not ap_dung(S,d3_k2)" in k1 and "not ap_dung(S,d3_k1_a)" in k1  # luật của chính D3.K1: cả hai đích là đơn vị khác
    k1a = text[f"{DOC}.D3.K1.a#0"]
    assert "not ap_dung(S,d3_k2)" in k1a and "not ap_dung(S,d3_k1_a)" not in k1a  # w = chính đơn vị luật: không tự chặn
    assert res["stats"]["luat_bo_cap_tu_chan"] == 1 and res["stats"]["cap_loai_vi_tu_chan"] == 1


def test_ap_dung_prefixes_and_gia_dinh():
    rules = [rule("D4.K1.b#0", "duoc", {"A": ["a"], "X": ["x"], "Z": ["z"]}), rule("D4.K2#0", "duoc", {"A": ["a"], "X": ["y"]})]
    res = sc.compile_all(rules, {(f"{DOC}.D9.K1", f"{DOC}.D4.K1.b")})
    ap = {sc.render(c) for c in res["clauses"] if c["pred"] == "ap_dung"}
    assert "ap_dung(S,d4) :- tinh_huong(S), dk(S,z)." in ap and "ap_dung(S,d4_k1) :- tinh_huong(S), dk(S,z)." in ap and "ap_dung(S,d4_k1_b) :- tinh_huong(S), dk(S,z)." in ap
    assert "ap_dung(S,d4_k2) :- tinh_huong(S), ap_gia_dinh(S,d4_k2)." in ap  # thân gốc trống
    assert "ap_dung(S,d9_k1) :- tinh_huong(S), ap_gia_dinh(S,d9_k1)." in ap  # đích ngoại lệ không có luật
    assert res["stats"]["dich_chi_ap_gia_dinh"] == 1


def test_nhom_ngoai_le_and_condition_exception_not_dk():
    """A99 (c): cạnh ngoại lệ không nối nhóm điều kiện thực chất/danh từ -> not dk ở mọi mệnh đề của đơn vị đích và con cháu; nhóm thỏa thuận thì không."""
    assert sc.nhom_ngoai_le("general_except_noun", "lĩnh vực nghệ thuật") == "danh_tu"
    assert sc.nhom_ngoai_le("x", "các bên có thỏa thuận khác") == "thoa_thuan_hoac_luat_khac"
    assert sc.nhom_ngoai_le("x", "được người lao động đồng ý") == "dieu_kien_thuc_chat"
    assert sc.nhom_ngoai_le("x", "quy định tại mục 1 chương xi") == "tham_chieu_chuong_muc"
    rules = [rule("D6.K1#0", "cam", {"X": ["sử dụng lao động nữ"], "A": ["người sử dụng lao động"]}), rule("D6.K1.a#0", "duoc", {"A": ["a"], "X": ["x"]}),
             rule("D7.K1#0", "duoc", {"A": ["a"], "X": ["y"]})]
    res = sc.compile_all(rules, set(), None, {f"{DOC}.D6.K1": ["được người lao động đồng ý"]})
    text = {c["ma_luat"][0]: sc.render(c) for c in res["clauses"] if c["pred"] != "ap_dung"}
    assert "not dk(S,duoc_nguoi_lao_dong_dong_y)" in text[f"{DOC}.D6.K1#0"] and "not dk(S,duoc_nguoi_lao_dong_dong_y)" in text[f"{DOC}.D6.K1.a#0"]
    assert "duoc_nguoi_lao_dong_dong_y" not in text[f"{DOC}.D7.K1#0"]  # đơn vị khác không bị đụng
    assert res["stats"]["ngoai_le_dieu_kien_menh_de"] == 2 and res["stats"]["ngoai_le_dieu_kien_don_vi_co_luat"] == 1
    base = sc.compile_all(rules, set())  # không cond_exc: chương trình y hệt cũ
    assert "dong_y" not in sc.program_text(base["clauses"])
    assert not sc.gate_g3(res["clauses"]) and not sc.gate_g2(res["clauses"])


def test_gates_g2_g3():
    rules = [rule("D5#0", "duoc", {"A": ["a"], "X": ["x"], "Z": ["z"]}), rule("D5#1", "cam", {"A": ["a"], "X": ["x"]})]
    res = sc.compile_all(rules, set())
    assert sc.gate_g2(res["clauses"]) == [] and sc.gate_g3(res["clauses"]) == []
    bad = {"pred": "duoc", "head": "duoc(S,a,X)", "pos": ["tinh_huong(S)"], "neg": [], "goc": [], "don_vi": "D.D5", "ma_luat": ["x"]}
    assert sc.gate_g2([bad]) == ["duoc(S,a,X)"]
    loop = [{"pred": "p", "head": "p(S)", "pos": ["tinh_huong(S)"], "neg": ["not q(S)"]}, {"pred": "q", "head": "q(S)", "pos": ["tinh_huong(S)", "p(S)"], "neg": []}]
    assert sc.gate_g3(loop) == [("p", "q")]


def test_program_grouped_and_traceable():
    rules = [rule("D6#0", "duoc", {"A": ["a"], "X": ["x"]}), rule("D6#1", "phai", {"A": ["a"], "Y": ["y"]}), rule("D6#2", "duoc", {"A": ["a"], "X": ["x2"]})]
    text = sc.program_text(sc.compile_all(rules, set())["clauses"])
    heads = [l.split("(")[0] for l in text.splitlines() if l and not l.startswith(("%", ":-", "-duoc"))]
    seen = []
    for h in heads:
        if not seen or seen[-1] != h:
            assert h not in seen, f"mệnh đề {h} xen kẽ"
            seen.append(h)
    assert "% D.D6#0" in text and "% D.D6#1" in text and "% D.D6#2" in text
    assert sc.AXIOM in text and ":- dynamic" in text


def test_compile_is_deterministic():
    rules = [rule("D7#0", "duoc", {"A": ["a"], "X": ["x"], "Z": ["z"]}), rule("D7.K1#0", "cam", {"X": ["y"]})]
    a = sc.program_text(sc.compile_all(rules, set())["clauses"])
    b = sc.program_text(sc.compile_all(list(reversed(rules)), set())["clauses"])
    assert a == b


def test_swipl_loads_and_answers():
    if not sc.co_swipl():
        print("(bỏ qua: không có swipl)")
        return
    rules = [rule("D8#0", "duoc", {"A": ["a"], "X": ["x"], "Z": ["z"]}), rule("D8#1", "cam", {"A": ["a"], "X": ["x"], "Z": ["c"]})]
    res = sc.compile_all(rules, set())
    prog = sc.program_text(res["clauses"])
    with tempfile.TemporaryDirectory() as d:
        bad, _ = sc.gate_g1(prog, d)
        assert bad == [], bad
        out, errs = sc.gate_g5(prog, res["clauses"], d)
        assert errs == []
        by = {x["nhan"].split(":")[0]: x["ket_qua"] for x in out}
        assert by["co_duoc"] is True and by["co_cam"] is True
        assert by["cam_chan_duoc"] is False and by["cam_suy_ra_khong_duoc"] is True


if __name__ == "__main__":
    _harness.run(globals())
