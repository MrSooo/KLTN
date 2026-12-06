"""Test B1 đến B3 (src/question_answering.py) trên KB TỔNG HỢP và đầu ra LLM giả. Kiểm đường ống (định dạng, tất định, quy tắc nhãn của thẻ),
KHÔNG báo độ chính xác (AGENT_RULES 8.5). Không gọi LLM, không mạng; chỉ ca đối chiếu s(CASP) cần swipl và data/processed (bỏ qua nếu thiếu)."""
import json
import os
import re
import sys
import tempfile
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I không tự thêm thư mục script
import _harness  # noqa: E402

import question_answering as qa  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ATOMS = {
    "nguoi_lao_dong": "người lao động", "nguoi_su_dung": "người sử dụng lao động", "lam_viec": "làm việc cho bất kỳ người sử dụng lao động nào",
    "nghi": "nghỉ việc riêng", "tra_luong": "trả lương", "su_dung_lao_dong": "sử dụng lao động", "phap_luat_khong_cam": "pháp luật không cấm",
    "chi_cam": "việc bị cấm hoàn toàn", "vi_pham": "vi phạm kỷ luật", "vi_pham_ca_nhan": "vi phạm của cá nhân", "vang_mat": "vắng mặt có lý do", "tinh_huong_dac_biet": "tình huống đặc biệt",
    "muc_khau_tru": "mức khấu trừ tiền lương hằng tháng", "k_30x": "30%", "tien_luong": "tiền lương thực trả hằng tháng",
    "gio_lam": "thời giờ làm việc bình thường", "gio": "giờ", "trong_01_ngay": "trong 01 ngày", "trong_01_tuan": "trong 01 tuần",
    "thu_viec": "thời gian thử việc", "ngay": "ngày", "cong_viec_bac_cao": "công việc có trình độ cao", "tuoi": "tuổi",
}
ROWS = [
    ("T.D10.K1", "duoc(S,nguoi_lao_dong,lam_viec)", ["tinh_huong(S)", "dk(S,phap_luat_khong_cam)", "not cam(S,nguoi_lao_dong,lam_viec)", "not cam(S,moi_chu_the,lam_viec)"]),
    ("T.D11", "cam(S,moi_chu_the,lam_viec)", ["tinh_huong(S)", "dk(S,vi_pham)"]),
    ("T.D12", "cam(S,nguoi_lao_dong,lam_viec)", ["tinh_huong(S)", "dk(S,vi_pham_ca_nhan)"]),
    ("T.D13", "cam(S,moi_chu_the,chi_cam)", ["tinh_huong(S)", "dk(S,vi_pham)"]),
    ("T.D20", "phai(S,nguoi_su_dung,tra_luong)", ["tinh_huong(S)", "thuc_hien(S,nguoi_su_dung,su_dung_lao_dong)"]),
    ("T.D21", "-phai(S,nguoi_su_dung,tra_luong)", ["tinh_huong(S)", "dk(S,vang_mat)"]),
    ("T.D30", "duoc(S,nguoi_lao_dong,nghi)", ["tinh_huong(S)", "not cam(S,nguoi_lao_dong,nghi)", "not cam(S,moi_chu_the,nghi)", "not ap_dung(S,t_d31)"]),
    ("T.D31", "ap_dung(S,t_d31)", ["tinh_huong(S)", "dk(S,tinh_huong_dac_biet)"]),
    ("T.D102.K3", "muc(S,muc_khau_tru,'<=',30,k_30x,tien_luong)", ["tinh_huong(S)"]),
    ("T.D105.K1", "muc(S,gio_lam,'<=',8,gio,trong_01_ngay)", ["tinh_huong(S)"]),
    ("T.D105.K2", "muc(S,gio_lam,'<=',48,gio,trong_01_tuan)", ["tinh_huong(S)"]),
    ("T.D40", "muc(S,thu_viec,'<=',60,ngay,khong)", ["tinh_huong(S)", "dk(S,cong_viec_bac_cao)"]),
    ("T.D143", "khoang(S,nguoi_lao_dong,13,15,tuoi,nua_mo)", ["tinh_huong(S)"]),
]


def make_kb(tmp):
    d = Path(tmp)
    (d / f"scasp_{qa.DOC}.pl").write_text("% KB giả\n", encoding="utf-8")
    (d / f"scasp_atoms_{qa.DOC}.jsonl").write_text("\n".join(json.dumps({"atom": a, "khai_niem": t}, ensure_ascii=False) for a, t in ATOMS.items()) + "\n", encoding="utf-8")
    (d / f"scasp_clauses_{qa.DOC}.jsonl").write_text("\n".join(json.dumps({"ma_luat": [ma], "don_vi": ma, "dau": h, "than": b}, ensure_ascii=False) for ma, h, b in ROWS) + "\n", encoding="utf-8")
    return qa.KB(d, check_hash=False)


def stub_prove(kb):
    def prove(facts, goal):
        _, pred, args = qa.parse_lit(goal)
        return kb.holds(pred, args, facts)
    return prove


def ask(kb, op, a, x, text, dk=(), ngay=None, today=None, hoan_tat=False):
    """Một câu qua B2 và B3 với B1 giả: dữ kiện là các khoá (loại, atom...) do test chọn."""
    cond_map = {f"c{i}": k for i, k in enumerate(dk)}
    row = {"mid": "m1", "tinh_huong": "tình huống bịa", "menh_de": text, "ngay_hoi": ngay}
    return qa.answer(kb, row, {"op": op, "A": "A1" if a else None, "X": "X1" if x else None}, {"A1": a}, {"X1": x}, cond_map, list(cond_map),
                     stub_prove(kb), today=today, hoan_tat=hoan_tat)


def test_relaxed_head_match_is_opt_in():
    """Thử nghiệm nới khớp đầu (06/12): mặc định tắt; bo_A bỏ A khi khớp chặt rỗng; bo_X8 bỏ X chỉ khi không quá MAX_GOALS mệnh đề; không đụng muc/khoang."""
    kb = make_kb(tempfile.mkdtemp())
    assert kb.noi_khop == "" and kb.matching("phai", "nguoi_lao_dong", "tra_luong") == []
    kb.noi_khop = "bo_A"
    assert {c["don_vi"] for c in kb.matching("phai", "nguoi_lao_dong", "tra_luong")} == {"T.D20", "T.D21"}  # bỏ A: cùng X, khác chủ thể
    assert [c["don_vi"] for c in kb.matching("phai", "nguoi_su_dung", "tra_luong")][:1] == ["T.D20"]  # khớp chặt còn khớp thì không nới
    kb.noi_khop = "bo_X8"
    assert {c["don_vi"] for c in kb.matching("phai", "nguoi_su_dung", "nghi")} == {"T.D20", "T.D21"}  # bỏ X, giữ A (<= 8 mệnh đề)
    kb.noi_khop = "bo_A"
    assert kb.matching("muc", None, "khong_co_atom") == []  # muc/khoang không nới
    kb.noi_khop = ""
    assert kb.matching("phai", "nguoi_lao_dong", "tra_luong") == []


def test_parse_lit_and_holds_with_cam_axiom():
    kb = make_kb(tempfile.mkdtemp())
    assert qa.parse_lit("not cam(S,a,b)") == (True, "cam", ["a", "b"])
    f = {("dk", "vi_pham_ca_nhan")}
    assert kb.holds("cam", ["nguoi_lao_dong", "lam_viec"], f)
    assert kb.holds("-duoc", ["nguoi_lao_dong", "lam_viec"], f)  # tiên đề: cấm thì không được
    assert not kb.holds("duoc", ["nguoi_lao_dong", "lam_viec"], f | {("dk", "phap_luat_khong_cam")})  # not cam chặn
    g = {("dk", "vi_pham")}  # cam viết bằng moi_chu_the: chặn duoc nhưng KHÔNG suy ra -duoc cho A cụ thể (cái giá (3) của thẻ 1.9)
    assert kb.holds("cam", ["moi_chu_the", "lam_viec"], g) and not kb.holds("-duoc", ["nguoi_lao_dong", "lam_viec"], g)


def test_labels_and_can_cu():
    kb = make_kb(tempfile.mkdtemp())
    ok = ask(kb, "duoc", "nguoi_lao_dong", "lam_viec", "Được làm việc cho nhiều nơi", dk=[("dk", "phap_luat_khong_cam")])
    assert ok["nhan"] == "ket_luan_duoc" and ok["can_cu"] == ["T.D10.K1"], ok
    blocked = ask(kb, "duoc", "nguoi_lao_dong", "lam_viec", "Được làm việc", dk=[("dk", "phap_luat_khong_cam"), ("dk", "vi_pham_ca_nhan")])
    assert blocked["nhan"] == "bi_bac" and blocked["can_cu"] == ["T.D12"], blocked
    wide = ask(kb, "duoc", "nguoi_lao_dong", "lam_viec", "Được làm việc", dk=[("dk", "phap_luat_khong_cam"), ("dk", "vi_pham")])
    assert wide["nhan"] == "bi_bac" and wide["can_cu"] == ["T.D11"], wide  # cam bằng moi_chu_the bác "được X" qua cặp (moi_chu_the, X) của phần bù
    only_cam = ask(kb, "duoc", "nguoi_lao_dong", "chi_cam", "Được làm việc bị cấm", dk=[("dk", "vi_pham")])
    assert only_cam["nhan"] == "bi_bac" and only_cam["can_cu"] == ["T.D13"], only_cam  # X chỉ có mệnh đề cam: vẫn có đầu khớp
    assert ask(kb, "duoc", "nguoi_lao_dong", "chi_cam", "Được làm việc bị cấm")["nhan"] == "chua_du_can_cu"
    none = ask(kb, "duoc", "nguoi_lao_dong", "lam_viec", "Được làm việc")
    assert none["nhan"] == "chua_du_can_cu" and none["ly_do"] == "than_chua_du", none
    neg = ask(kb, "-duoc", "nguoi_lao_dong", "lam_viec", "Không được làm việc", dk=[("dk", "vi_pham_ca_nhan")])
    assert neg["nhan"] == "ket_luan_duoc" and neg["can_cu"] == ["T.D12"], neg
    sub = ask(kb, "-duoc", None, "lam_viec", "Cấm làm việc", dk=[("dk", "vi_pham")])  # "cấm X" không chủ thể: -duoc qua cặp moi_chu_the của cam
    assert sub["nhan"] == "ket_luan_duoc" and sub["can_cu"] == ["T.D11"], sub
    refute = ask(kb, "-duoc", "nguoi_lao_dong", "lam_viec", "Không được làm việc", dk=[("dk", "phap_luat_khong_cam")])
    assert refute["nhan"] == "bi_bac" and refute["can_cu"] == ["T.D10.K1"], refute  # luật duoc bác "không được X": cam KHÔNG làm được việc này
    assert ask(kb, "-duoc", "nguoi_lao_dong", "lam_viec", "Không được làm việc")["nhan"] == "chua_du_can_cu"
    assert "cam" not in qa.OPS


def test_exception_unit_fires_only_with_its_facts():
    kb = make_kb(tempfile.mkdtemp())
    free = ask(kb, "duoc", "nguoi_lao_dong", "nghi", "Được nghỉ")
    assert free["nhan"] == "ket_luan_duoc", free
    blocked = ask(kb, "duoc", "nguoi_lao_dong", "nghi", "Được nghỉ", dk=[("dk", "tinh_huong_dac_biet")])
    assert blocked["nhan"] == "chua_du_can_cu", blocked  # ngoại lệ bắn: luật bị chặn, không có phía bù để bi_bac


def test_hoan_tat_phu_dinh_p4():
    """P4 (A99): quy tắc có điều kiện hiểu là "khi và chỉ khi"; chỉ khi có mệnh đề DƯƠNG (duoc/phai) khớp đầu mà cả hai phía đều không chứng minh được."""
    kb = make_kb(tempfile.mkdtemp())
    off = ask(kb, "duoc", "nguoi_lao_dong", "lam_viec", "Được làm việc")
    assert off["nhan"] == "chua_du_can_cu" and off["ly_do"] == "than_chua_du"  # không bật: hành vi cũ
    on = ask(kb, "duoc", "nguoi_lao_dong", "lam_viec", "Được làm việc", hoan_tat=True)
    assert on["nhan"] == "bi_bac" and on["ly_do"] == "hoan_tat" and on["can_cu"] == ["T.D10.K1"], on  # thiếu dữ kiện của điều kiện: không được
    neg = ask(kb, "-duoc", "nguoi_lao_dong", "lam_viec", "Không được làm việc", hoan_tat=True)
    assert neg["nhan"] == "ket_luan_duoc" and neg["ly_do"] == "hoan_tat" and neg["can_cu"] == ["T.D10.K1"], neg  # đối xứng cho câu phủ định
    sat = ask(kb, "duoc", "nguoi_lao_dong", "lam_viec", "Được làm việc", dk=[("dk", "phap_luat_khong_cam")], hoan_tat=True)
    assert sat["nhan"] == "ket_luan_duoc" and sat["ly_do"] == ""  # chứng minh được thì không dùng hoàn tất
    only_cam = ask(kb, "duoc", "nguoi_lao_dong", "chi_cam", "Được làm việc bị cấm", hoan_tat=True)
    assert only_cam["nhan"] == "chua_du_can_cu", only_cam  # chỉ có mệnh đề cam, không có mệnh đề duoc: không hoàn tất
    ob = ask(kb, "phai", "nguoi_su_dung", "tra_luong", "Phải trả lương", hoan_tat=True)
    assert ob["nhan"] == "bi_bac" and ob["can_cu"] == ["T.D20"], ob
    nob = ask(kb, "-phai", "nguoi_su_dung", "tra_luong", "Không phải trả lương", hoan_tat=True)
    assert nob["nhan"] == "ket_luan_duoc" and nob["can_cu"] == ["T.D20"], nob  # -phai: phai không chứng minh được và -phai (vang_mat) cũng không
    assert ask(kb, "trang_thai", "nguoi_lao_dong", "lam_viec", "x", hoan_tat=True)["nhan"] in ("chua_du_can_cu", "khong_tra_loi")  # op khác không bị hoàn tất


def test_conflict_is_loi_xung_dot():
    kb = make_kb(tempfile.mkdtemp())
    r = ask(kb, "phai", "nguoi_su_dung", "tra_luong", "Phải trả lương", dk=[("thuc_hien", "nguoi_su_dung", "su_dung_lao_dong"), ("dk", "vang_mat")])
    assert r["nhan"] == "loi" and r["ly_do"] == "xung_dot", r
    only_phi = ask(kb, "phai", "nguoi_su_dung", "tra_luong", "Phải trả lương", dk=[("thuc_hien", "nguoi_su_dung", "su_dung_lao_dong")])
    assert only_phi["nhan"] == "ket_luan_duoc"
    only_comp = ask(kb, "phai", "nguoi_su_dung", "tra_luong", "Phải trả lương", dk=[("dk", "vang_mat")])
    assert only_comp["nhan"] == "bi_bac"


def test_khong_tra_loi_cases():
    kb = make_kb(tempfile.mkdtemp())
    assert ask(kb, "khong_co", None, None, "bất kỳ")["ly_do"] == "b1_khong_co"
    assert ask(kb, "duoc", "nguoi_lao_dong", "tra_luong", "Được trả lương")["ly_do"] == "khong_co_dau"
    r = ask(kb, "duoc", "nguoi_lao_dong", "lam_viec", "Được làm việc", ngay="2020-12-31")
    assert r["nhan"] == "khong_tra_loi" and r["ly_do"] == "truoc_hieu_luc"
    import datetime
    r2 = ask(kb, "duoc", "nguoi_lao_dong", "lam_viec", "Được làm việc", dk=[("dk", "phap_luat_khong_cam")], today=datetime.date(2026, 12, 2))
    assert r2["ngay_dung"] == "2026-12-02"  # null = ngày hiện tại (A86)


def test_numeric_single_case_and_ceiling_claim():
    kb = make_kb(tempfile.mkdtemp())
    a = lambda t, **k: ask(kb, "muc", None, "muc_khau_tru", t, **k)  # noqa: E731
    assert a("Công ty khấu trừ 40% lương của tôi")["nhan"] == "bi_bac"  # một trường hợp, 40 > 30; đơn vị "30%" thành "%"
    over = a("Mức khấu trừ là 20%")
    assert over["nhan"] == "ket_luan_duoc" and over["ly_do"] == "so_nhap_nhang", over  # ô nhập nhằng duy nhất
    assert a("Mức khấu trừ tối đa là 30%")["nhan"] == "ket_luan_duoc"  # câu về mức trần, trùng dấu và số
    tran = a("Mức khấu trừ tối đa là 45%")
    assert tran["nhan"] == "bi_bac" and tran["ly_do"] == "muc_tran", tran
    assert a("Mức khấu trừ tối thiểu là 30%")["nhan"] == "bi_bac"  # sai dấu so với cận <=
    assert a("Mức khấu trừ là bao nhiêu")["nhan"] == "chua_du_can_cu"  # không có số


def test_numeric_time_frame_and_body():
    kb = make_kb(tempfile.mkdtemp())
    gio = lambda t: ask(kb, "muc", None, "gio_lam", t)  # noqa: E731
    r = gio("Làm việc 9 giờ")
    assert r["nhan"] == "bi_bac" and r["ly_do"] == "khung_khong_ro", r  # thiếu khung: so với cả hai cận
    assert gio("Làm việc 6 giờ một ngày")["nhan"] == "ket_luan_duoc"  # chỉ so với cận "trong 01 ngày"
    assert gio("Làm việc 50 giờ một tuần")["nhan"] == "bi_bac"
    t = lambda **k: ask(kb, "muc", None, "thu_viec", "Thử việc 45 ngày", **k)  # noqa: E731
    assert t()["nhan"] == "chua_du_can_cu" and t()["ly_do"] == "than_chua_du"  # thân cần dữ kiện của B1b
    assert t(dk=[("dk", "cong_viec_bac_cao")])["nhan"] == "ket_luan_duoc"


def test_khoang_one_case_only():
    kb = make_kb(tempfile.mkdtemp())
    k = lambda t: ask(kb, "khoang", "nguoi_lao_dong", None, t)  # noqa: E731
    assert k("Người lao động 14 tuổi")["nhan"] == "ket_luan_duoc"
    assert k("Người lao động 15 tuổi")["nhan"] == "bi_bac"  # nửa mở: loại 15
    assert k("Người lao động 18 tuổi")["nhan"] == "bi_bac"


def test_parse_numbers_comparator_frame_and_noise():
    p = qa.parse_numbers("Khấu trừ tối đa 30% mỗi tháng")[0]
    assert p["v"] == 30 and p["unit"] == "%" and p["cmp"] == "<=" and p["khung"] == ["tháng"], p
    p2 = qa.parse_numbers("làm việc ít nhất 8,5 giờ")[0]
    assert p2["v"] == 8.5 and p2["cmp"] == ">=" and p2["unit"] == "giờ", p2
    assert qa.parse_numbers("không có số") == []
    ref = qa.parse_numbers("Theo Điều 105, thời giờ làm việc không quá 8 giờ")  # số dẫn chiếu bị bỏ
    assert [x["v"] for x in ref] == [8.0], ref
    assert qa.parse_numbers("trả 5.000.000 đồng")[0]["v"] == 5000000.0  # dấu chấm hàng nghìn
    assert qa.parse_numbers("tối đa 20 phần trăm")[0]["unit"] == "%"
    assert [x["v"] for x in qa.parse_numbers("theo hợp đồng năm 2021 mức 30%")] == [30.0]  # năm dương lịch bị bỏ


def test_numeric_picks_number_by_unit_and_flags_ambiguity():
    kb = make_kb(tempfile.mkdtemp())
    r = ask(kb, "khoang", "nguoi_lao_dong", None, "Hợp đồng 2 năm với người lao động 14 tuổi")
    assert r["nhan"] == "ket_luan_duoc", r  # "2 năm" không khớp đơn vị tuổi: chọn 14
    two = ask(kb, "muc", None, "muc_khau_tru", "Khấu trừ 20% rồi thêm 30%")
    assert two["nhan"] == "chua_du_can_cu" and two["ly_do"] == "nhieu_so", two
    wrong = ask(kb, "muc", None, "muc_khau_tru", "Khấu trừ 20 ngày")
    assert wrong["ly_do"] == "don_vi_khong_khop", wrong


def test_null_x_and_can_cu_rong():
    kb = make_kb(tempfile.mkdtemp())
    r = ask(kb, "duoc", "nguoi_lao_dong", None, "Được làm việc")
    assert r["nhan"] == "khong_tra_loi" and r["ly_do"] == "thieu_X", r  # không hỏi cả 154 mệnh đề duoc
    assert ask(kb, "khoang", None, None, "14 tuổi")["ly_do"] == "thieu_A"
    row = {"mid": "m1", "tinh_huong": "t", "menh_de": "Được làm việc", "ngay_hoi": None}
    lie = qa.answer(kb, row, {"op": "duoc", "A": "A1", "X": "X1"}, {"A1": "nguoi_lao_dong"}, {"X1": "lam_viec"}, {}, [],
                    lambda f, g: not g.startswith("-"))  # s(CASP) giả nói đúng mà bản Python không thấy căn cứ
    assert lie["nhan"] == "loi" and lie["ly_do"] == "can_cu_rong", lie


def test_gates_b1a_b1b():
    maps = {"A": {"A1": "x"}, "X": {"X1": "y"}}
    g = lambda o, t="có 3 ngày": qa.gate_b1a(o, maps, t)  # noqa: E731
    assert g({"op": "duoc", "A": "A1", "X": "X1"}) is None
    assert g({"op": "duoc", "A": "A2", "X": "X1"}) == "ma_A_ngoai_tap"
    assert g({"op": "xyz", "A": None, "X": None}) == "op_ngoai_tap"
    assert g({"op": "khong_co", "A": "A1", "X": None}) == "khong_co_kem_ma"
    assert g({"op": "muc", "A": None, "X": "X1"}, "không có số") == "thieu_so"
    assert g({"op": "duoc"}) == "khuon"
    assert qa.gate_b1b({"dung": ["D1"]}, {"D1": 1}) is None
    assert qa.gate_b1b({"dung": ["D2"]}, {"D1": 1}) == "ma_ngoai_tap"
    assert qa.gate_b1b({"dung": ["D1", "D1"]}, {"D1": 1}) == "trung"
    assert qa.gate_b1b({"dung": []}, {"D1": 1}) is None


def test_retrieve_deterministic_and_relevant():
    kb = make_kb(tempfile.mkdtemp())
    pool = sorted(ATOMS)
    r1 = qa.retrieve(kb, pool, "người lao động nghỉ việc riêng", 3)
    assert r1 == qa.retrieve(kb, pool, "người lao động nghỉ việc riêng", 3)
    assert "nghi" in r1, r1
    fake = types.SimpleNamespace(unit=lambda t: [1.0, 0.0] if "nghỉ" in t else [0.0, 1.0])  # embedding giả: hợp với TF-IDF xen kẽ
    r2 = qa.retrieve(kb, pool, "nghỉ", 4, emb=fake)
    assert len(r2) == len(set(r2)) <= 4 and "nghi" in r2


def test_common_subjects_always_offered_as_a_candidates():
    kb = make_kb(tempfile.mkdtemp())
    poolA, poolX = kb.pools()
    user, maps = qa.build_b1a_user({"tinh_huong": "Anh B nghỉ việc", "menh_de": "Anh B được nghỉ"}, kb, poolA, poolX)
    assert "nguoi_lao_dong" in maps["A"].values() and "nguoi_su_dung" in maps["A"].values(), maps["A"]
    assert len(maps["A"]) <= qa.K_A


def test_numeric_question_always_offers_muc_quantities():
    """A99 (mục 10): câu có con số thêm tới K_XM đại lượng của mệnh đề muc vào ung_vien_X; câu không số thì y hệt cũ."""
    kb = make_kb(tempfile.mkdtemp())
    poolA, poolX = kb.pools()
    row = {"tinh_huong": "Công ty trả tôi lương", "menh_de": "Công ty khấu trừ 40% lương"}
    base, mb = qa.build_b1a_user(row, kb, poolA, poolX, poolM=kb.pool_muc())
    assert sorted(kb.pool_muc()) == ["gio_lam", "muc_khau_tru", "thu_viec"]
    assert "muc_khau_tru" in set(mb["X"].values()), mb["X"]  # đại lượng khớp chữ ("lương") có mặt; retrieve chỉ trả ứng viên có điểm
    nonum = {"tinh_huong": "Công ty trả tôi lương", "menh_de": "Công ty khấu trừ lương của tôi"}
    old, mo = qa.build_b1a_user(nonum, kb, poolA, poolX)
    new_, mn = qa.build_b1a_user(nonum, kb, poolA, poolX, poolM=kb.pool_muc())
    assert old == new_ and mo == mn  # không có số: không thêm
    assert len(mb["X"]) <= qa.K_X + qa.K_XM


def test_conditions_cover_both_sides_and_exception():
    kb = make_kb(tempfile.mkdtemp())
    keys = [k for k, _ in kb.conditions("duoc", "nguoi_lao_dong", "nghi")]
    assert ("dk", "tinh_huong_dac_biet") in keys, keys  # thân ap_dung của ngoại lệ
    keys2 = [k for k, _ in kb.conditions("duoc", "nguoi_lao_dong", "lam_viec")]
    assert ("dk", "phap_luat_khong_cam") in keys2 and ("dk", "vi_pham") in keys2 and ("dk", "vi_pham_ca_nhan") in keys2, keys2  # cùng đầu và phía bù (cam)
    assert kb.conditions("duoc", "nguoi_lao_dong", "tra_luong") == []


def test_refuses_unapproved_prompt_and_repo_workdir():
    kb = make_kb(tempfile.mkdtemp())
    inp = Path(tempfile.mkdtemp()) / "in.jsonl"
    inp.write_text(json.dumps({"mid": "m1", "tinh_huong": "t", "menh_de": "m", "ngay_hoi": None}) + "\n", encoding="utf-8")
    ns = types.SimpleNamespace(thu_muc=str(ROOT / "docs/_qa_khong_duoc_tao"), giau=False, dau_vao=str(inp), khong_embedding=True, lan=None)
    for bad in (ns,):
        try:
            qa.cmd_xuat_a(bad, kb=kb, emb=None)
            raise AssertionError("phải từ chối thư mục làm việc trong repo")
        except SystemExit as e:
            assert "ngoài repo" in str(e)
    assert not (ROOT / "docs/_qa_khong_duoc_tao").exists()
    ns2 = types.SimpleNamespace(thu_muc=tempfile.mkdtemp(), giau=False, dau_vao=str(inp), khong_embedding=True, lan=None)
    saved = {k: dict(v) for k, v in qa.PROMPTS.items()}
    try:
        qa.PROMPTS["a"]["sha256"] = ""  # chưa duyệt
        try:
            qa.cmd_xuat_a(ns2, kb=kb, emb=None)
            raise AssertionError("phải từ chối prompt chưa duyệt")
        except SystemExit as e:
            assert "chưa được chủ đề tài duyệt" in str(e), str(e)
        fake = Path(tempfile.mkdtemp()) / "p.txt"
        fake.write_text("chữ đã bị sửa\n", encoding="utf-8")
        qa.PROMPTS["a"]["path"] = fake  # băm đã điền nhưng chữ khác: từ chối
        qa.PROMPTS["a"]["sha256"] = saved["a"]["sha256"]
        try:
            qa.cmd_xuat_a(types.SimpleNamespace(thu_muc=tempfile.mkdtemp(), giau=False, dau_vao=str(inp), khong_embedding=True, lan=None), kb=kb, emb=None)
            raise AssertionError("phải từ chối prompt lệch băm")
        except SystemExit as e:
            assert "lệch" in str(e), str(e)
    finally:
        for k, v in saved.items():
            qa.PROMPTS[k].update(v)
    assert all(v["sha256"] for v in qa.PROMPTS.values()), "hai prompt đã duyệt phải có băm"
    import hashlib
    for v in qa.PROMPTS.values():
        assert hashlib.sha256(v["path"].read_bytes()).hexdigest() == v["sha256"], "chữ prompt đã duyệt bị sửa"


def test_pipeline_end_to_end_with_stub_llm():
    saved = {k: dict(v) for k, v in qa.PROMPTS.items()}
    try:
        pipeline_body()
    finally:
        for k, v in saved.items():
            qa.PROMPTS[k].update(v)


def pipeline_body():
    kb = make_kb(tempfile.mkdtemp())
    tmp = Path(tempfile.mkdtemp())
    for which in ("a", "b"):  # prompt giả trong thư mục tạm, chỉ để thử đường ống (allow_unapproved)
        f = tmp / f"p_{which}.txt"
        f.write_text("prompt giả\n", encoding="utf-8")
        qa.PROMPTS[which]["path"] = f
    inp = tmp / "in.jsonl"
    rows = [{"mid": "m1", "tinh_huong": "Người lao động nghỉ việc riêng", "menh_de": "Người lao động được nghỉ việc riêng", "ngay_hoi": "2019-06-01"},
            {"mid": "m2", "tinh_huong": "Công ty khấu trừ lương", "menh_de": "Mức khấu trừ tối đa là 30% lương", "ngay_hoi": None}]
    inp.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    W = Path(tempfile.mkdtemp())
    args = types.SimpleNamespace(thu_muc=str(W), giau=False, dau_vao=str(inp), khong_embedding=True, lan=2, bo_ngay_hoi=True)
    qa.cmd_xuat_a(args, kb=kb, emb=None, allow_unapproved=True)
    assert json.loads((W / "a/cau_hinh.json").read_text(encoding="utf-8"))["lan"] == 2
    ban = json.loads((W / "a/ban_do.json").read_text(encoding="utf-8"))
    assert sorted(ban) == ["001", "002"] and (W / "a/lo/001.json").exists()
    user = json.loads((W / "a/lo/001.json").read_text(encoding="utf-8"))
    assert "T.D" not in json.dumps(user) and "nguoi_lao_dong" not in json.dumps(user)  # LLM không thấy mã đơn vị hay tên atom
    code = lambda m, atom: next(c for c, a in ban[m]["A"].items() if a == atom)  # noqa: E731
    codex = lambda m, atom: next(c for c, a in ban[m]["X"].items() if a == atom)  # noqa: E731
    (W / "a/out").mkdir()
    (W / "a/out/001.json").write_text(json.dumps({"op": "duoc", "A": code("001", "nguoi_lao_dong"), "X": codex("001", "lam_viec")}), encoding="utf-8")
    (W / "a/out/002.json").write_text(json.dumps({"op": "muc", "A": None, "X": codex("002", "muc_khau_tru")}), encoding="utf-8")
    qa.cmd_xuat_b(args, kb=kb, allow_unapproved=True)
    assert (W / "b/ban_do.json").exists() and json.loads((W / "b/cau_hinh.json").read_text(encoding="utf-8"))["lan"] == 2
    bmap = json.loads((W / "b/ban_do.json").read_text(encoding="utf-8"))
    assert [v["mid"] for v in bmap.values()] == ["m1"]  # m2 (muc) không có điều kiện: không gọi B1b
    (W / "b/out").mkdir()
    (W / "b/out/001.json").write_text(json.dumps({"dung": []}), encoding="utf-8")
    run_args = types.SimpleNamespace(thu_muc=str(W), giau=False, ra="eval_pred.jsonl", song_song=1)
    qa.cmd_chay(run_args, kb=kb, prove=stub_prove(kb))
    preds = {json.loads(l)["mid"]: json.loads(l) for l in (W / "eval_pred.jsonl").open(encoding="utf-8")}
    assert preds["m1"]["nhan"] == "bi_bac" and preds["m1"]["ly_do"] == "hoan_tat" and preds["m1"]["lan"] == 2, preds["m1"]  # P4 bật mặc định (A99)
    assert preds["m1"]["bo_ngay_hoi"] is True
    assert preds["m2"]["nhan"] == "ket_luan_duoc" and preds["m2"]["ly_do"] == "muc_tran", preds["m2"]
    tr = json.loads((W / "traces/m1.json").read_text(encoding="utf-8"))
    assert "dich_nguoc" in tr and tr["op"] == "duoc"
    qa.cmd_chay(types.SimpleNamespace(thu_muc=str(W), giau=False, ra="eval_pred_0.jsonl", song_song=1, khong_hoan_tat=True), kb=kb, prove=stub_prove(kb))
    off = {json.loads(l)["mid"]: json.loads(l) for l in (W / "eval_pred_0.jsonl").open(encoding="utf-8")}
    assert off["m1"]["nhan"] == "chua_du_can_cu" and off["m2"]["nhan"] == preds["m2"]["nhan"]  # tắt P4 để đo riêng: chỉ câu bị hoàn tất đổi
    again = W / "eval_pred_2.jsonl"
    qa.cmd_chay(types.SimpleNamespace(thu_muc=str(W), giau=False, ra="eval_pred_2.jsonl", song_song=3), kb=kb, prove=stub_prove(kb))
    assert again.read_text(encoding="utf-8") == (W / "eval_pred.jsonl").read_text(encoding="utf-8")  # tất định


def test_prove_swipl_uses_unique_files_per_call():
    work = Path(tempfile.mkdtemp())
    pl = work / "p.pl"
    pl.write_text("% giả\n", encoding="utf-8")
    seen = []
    real = qa.sc.swipl_run
    qa.sc.swipl_run = lambda f, g, timeout=0: (seen.append(str(f)) or ("KQ:1\n", ""))
    try:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=8) as ex:
            res = list(ex.map(lambda _: qa.prove_swipl(pl, set(), "duoc(s1,a,b)", work), range(16)))
    finally:
        qa.sc.swipl_run = real
    assert res == [True] * 16 and len(set(seen)) == 16, "cùng đích, cùng dữ kiện: mỗi lần gọi một tệp riêng"
    assert not list(work.glob("q_*.pl")), "tệp truy vấn phải được xoá sau khi chạy"


def test_heldout_workdir_must_be_inside_heldout_dir():
    held, other = Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp())
    old = os.environ.get("KLTN_HELDOUT_DIR")
    try:
        os.environ["KLTN_HELDOUT_DIR"] = str(held)
        assert qa.need_outside_repo(held / "lan1", True) == (held / "lan1").resolve()
        try:
            qa.need_outside_repo(other / "lan1", True)
            raise AssertionError("W ngoài thư mục bộ giấu phải bị từ chối")
        except SystemExit as e:
            assert "phải nằm trong" in str(e)
        del os.environ["KLTN_HELDOUT_DIR"]
        try:
            qa.need_outside_repo(held / "x", True)
            raise AssertionError("thiếu biến phải bị từ chối")
        except SystemExit:
            pass
    finally:
        if old is None:
            os.environ.pop("KLTN_HELDOUT_DIR", None)
        else:
            os.environ["KLTN_HELDOUT_DIR"] = old


def test_query_embeddings_never_written_to_repo_cache():
    import hashlib
    repo_file = qa.cs.EMBED_PATH
    before = hashlib.sha256(repo_file.read_bytes()).hexdigest() if repo_file.exists() else None
    W = Path(tempfile.mkdtemp())
    emb = qa.load_emb(W, fetch=lambda texts: [[1.0, 0.0] for _ in texts])
    assert emb.ensure(["câu hỏi bịa chưa từng có trong cache"]) == 1
    assert (W / "embeddings" / repo_file.name).exists()
    after = hashlib.sha256(repo_file.read_bytes()).hexdigest() if repo_file.exists() else None
    assert before == after, "file embedding của repo (được git theo dõi) không được đổi"


def test_python_holds_matches_scasp_on_all_g5_cases():
    """Đối chiếu bản mô phỏng Python (holds) và s(CASP) thật với MỌI ca thử khói G5 của 1.9 đã đóng băng; bỏ qua nếu thiếu dữ liệu hay swipl."""
    import scasp_compile
    from concurrent.futures import ThreadPoolExecutor
    pl = ROOT / "data/processed/scasp_compile" / f"scasp_{qa.DOC}.pl"
    if not pl.exists() or not scasp_compile.co_swipl():
        print("      (bỏ qua: thiếu data/processed/scasp_compile hay swipl)")
        return
    kb = qa.KB()
    rules = scasp_compile.load_rules(qa.DOC)
    pairs, _, cond_exc = scasp_compile.load_exception_pairs(qa.DOC)
    cases = scasp_compile.g5_cases(scasp_compile.compile_all(rules, pairs, scasp_compile.load_intervals(qa.DOC), cond_exc)["clauses"])
    work = Path(tempfile.mkdtemp())

    def facts_of(case):
        out = set()
        for x in case["facts"]:
            if x.startswith("tinh_huong("):
                continue
            m = re.match(r"(-?\w+)\(s\d,(.*)\)$", x)
            if m.group(1) in ("dk", "thuc_hien", "ap_gia_dinh"):
                out.add((m.group(1),) + tuple(a.strip() for a in m.group(2).split(",")))
            elif m.group(1) != "tinh_huong":
                return None  # dữ kiện là literal kết luận (ca xung đột): bản Python không biểu diễn
        return out

    usable = [(c, facts_of(c)) for c in cases]
    usable = [(c, f) for c, f in usable if f is not None and c["ky_vong"] is not None]
    assert len(usable) >= 15, len(usable)

    def one(item):
        c, f = item
        _, pred, args = qa.parse_lit(c["truy_van"])
        py = kb.holds(pred, args, f)
        sw = qa.prove_swipl(pl, f, c["truy_van"], work)
        return c["nhan"], py, sw, c["ky_vong"]

    with ThreadPoolExecutor(max_workers=6) as ex:
        for nhan, py, sw, kv in ex.map(one, usable):
            assert sw == py == kv, (nhan, py, sw, kv)  # s(CASP), Python và kỳ vọng của thẻ cùng một kết quả


_harness.run(globals())
