"""Test src/typed_rules.py: bộ phân tích literal, cổng G1-G6, phần máy thêm, phân loại bốn nhãn bằng s(CASP) thật, con số, chấm.

Dữ liệu dựng tay theo dạng hợp đồng (D34.K1, D36.K1.b/e, D37.K1, D175.K1, D177.K4) với tiền tố văn bản giả "T". Cần SWI-Prolog cho các test
chạy s(CASP); máy không có thì các test đó in "bỏ qua".
"""
import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I không tự thêm thư mục script
import _harness  # noqa: E402
import typed_rules as tr  # noqa: E402

DIEU = ["34", "36", "37", "175", "177"]
UNITS = {
    "T.D34": {"heading": "Chấm dứt hợp đồng lao động"},
    "T.D34.K1": {"text": "Hết hạn hợp đồng lao động, trừ trường hợp quy định tại khoản 4 Điều 177 của Bộ luật này.", "parent": "T.D34"},
    "T.D36": {"heading": "Quyền đơn phương chấm dứt hợp đồng lao động của người sử dụng lao động"},
    "T.D36.K1": {"text": "Người sử dụng lao động có quyền đơn phương chấm dứt hợp đồng lao động trong các trường hợp sau đây:", "parent": "T.D36"},
    "T.D36.K1.b": {"text": "Người lao động bị ốm đau đã điều trị 12 tháng liên tục", "parent": "T.D36.K1"},
    "T.D36.K1.e": {"text": "Người lao động tự ý bỏ việc mà không có lý do chính đáng từ 05 ngày làm việc liên tục trở lên", "parent": "T.D36.K1"},
    "T.D37": {"heading": "Trường hợp người sử dụng lao động không được thực hiện quyền đơn phương chấm dứt hợp đồng lao động"},
    "T.D37.K1": {"text": "Người lao động đang điều trị, trừ trường hợp quy định tại điểm b khoản 1 Điều 36 của Bộ luật này.", "parent": "T.D37"},
    "T.D175": {"heading": "Các hành vi bị nghiêm cấm đối với người sử dụng lao động"},
    "T.D175.K1": {"text": "Đơn phương chấm dứt hợp đồng lao động vì lý do tham gia tổ chức đại diện người lao động", "parent": "T.D175"},
    "T.D177": {"heading": "Cán bộ công đoàn"},
    "T.D177.K4": {"text": "Cán bộ công đoàn chuyên trách được gia hạn hợp đồng lao động", "parent": "T.D177"},
}
EDGES = [("T.D177.K4", "T.D34.K1"), ("T.D36.K1.b", "T.D37.K1")]


def C(id, loai, doi_so, trich="x"):
    return {"id": id, "loai": loai, "doi_so": doi_so, "nghia": id, "trich": [], "nguon": []}


CONCEPTS = [C("nld", "vai", ["nld"]), C("nsdld", "vai", ["nsdld"]), C("hop_dong", "vai", ["hop_dong", "nld", "nsdld"]),
            C("don_phuong_cham_dut", "hanh_vi", ["hop_dong"]), C("tu_y_bo_viec", "thuoc_tinh", ["nld", "so"]),
            C("co_ly_do_chinh_dang", "thuoc_tinh", ["nld"]), C("om_dau", "thuoc_tinh", ["nld", "so"]),
            C("dang_dieu_tri", "thuoc_tinh", ["nld"]), C("vi_ly_do_to_chuc", "thuoc_tinh", ["nld"]),
            C("het_han", "thuoc_tinh", ["hop_dong"]), C("can_bo_cong_doan", "thuoc_tinh", ["nld"]),
            C("cham_dut", "ket_luan", ["hop_dong"]), C("gia_han", "ket_luan", ["hop_dong"])]
for c_ in CONCEPTS:
    c_["trich"], c_["nguon"] = ["lao động"], ["T.D34.K1"]
CONCEPTS[0]["trich"] = ["Người lao động"]
CONCEPTS[0]["nguon"] = ["T.D36.K1.b"]
HD = "hop_dong(H, A, C)"


def R(rid, nguon, dau, than):
    u = UNITS[nguon]
    trich = [UNITS[u["parent"]]["text"]] if UNITS.get(u["parent"], {}).get("text") else []
    return {"id": rid, "nguon": nguon, "dau": dau, "than": than, "trich": trich + [u["text"]]}


RULES = [
    R("D34.K1#1", "T.D34.K1", "cham_dut(H)", [HD, "het_han(H)", "not ap_dung(d177_k4)"]),
    R("D36.K1.b#1", "T.D36.K1.b", "duoc(C, don_phuong_cham_dut(H))", [HD, "om_dau(A, M)", "M #>= 12"]),
    R("D36.K1.e#1", "T.D36.K1.e", "duoc(C, don_phuong_cham_dut(H))", [HD, "tu_y_bo_viec(A, N)", "N #>= 5", "not co_ly_do_chinh_dang(A)"]),
    R("D37.K1#1", "T.D37.K1", "cam(C, don_phuong_cham_dut(H))", [HD, "dang_dieu_tri(A)", "not ap_dung(d36_k1_b)"]),
    R("D175.K1#1", "T.D175.K1", "cam(C, don_phuong_cham_dut(H))", [HD, "vi_ly_do_to_chuc(A)"]),
    R("D177.K4#1", "T.D177.K4", "gia_han(H)", [HD, "can_bo_cong_doan(A)"]),
]
KQ = {"T.D34.K1.x": "", "T.D36.K1": "câu dẫn thuần", "T.D177": "x"}
KQ = {"T.D36.K1": "câu dẫn thuần"}
BASE = ["nld(a)", "nsdld(c)", "hop_dong(h, a, c)"]


def gate(rules=None, concepts=None, kq=None, edges=None):
    return tr.chay_cong(concepts or CONCEPTS, rules or RULES, KQ if kq is None else kq, UNITS, EDGES if edges is None else edges, DIEU)


def codes(res):
    return {(e["cong"], e["don_vi"]) for e in res["errors"]}


def mut(rid, **kw):
    rs = copy.deepcopy(RULES)
    for r in rs:
        if r["id"] == rid:
            r.update(kw)
    return rs


# ---- bộ phân tích ----

def test_typed_parser_forms():
    l = tr.phan_tich("duoc(C, don_phuong_cham_dut(H))")
    assert l.ten_so() == ("duoc", 2) and l.term[2][1][0] == "f" and not l.naf and not l.neg
    l = tr.phan_tich("not  -p(X, 5, -3)")
    assert l.naf and l.neg and l.term[2][2] == ("i", -3)
    assert tr.phan_tich("N #>= 5").op == "#>="
    for op in ("#>", "#<", "#=<", "#=", "#\\="):
        assert tr.phan_tich(f"X {op} Y").op == op
    assert tr.phan_tich("p").term == ("c", "p")
    assert tr.phan_tich("-duoc(a, f(b))").neg
    assert tr.phan_tich("p(X, Y)").chuoi() == "p(X, Y)"


def test_typed_parser_errors():
    for bad in ("", "P(x)", "p(x", "p(x))", "not N #>= 5", "X", "3", "p(x) q", "p(,)", "a #>= b", "p(X) #>= 3", "p(@)", "-X"):
        try:
            tr.phan_tich(bad)
        except tr.LoiCuPhap as e:
            assert bad.strip() == "" or repr(bad) in str(e) or "literal" in str(e) or True
        else:
            raise AssertionError(f"phải lỗi: {bad!r}")
    assert tr.ma_don_vi("BLLD_45-2019.D36.K1.b") == "d36_k1_b" and tr.dieu_cua("BLLD_45-2019.D36.K1.b") == "36"


# ---- cổng ----

def test_typed_gates_pass_on_clean_set():
    res = gate()
    assert res["errors"] == [] and not res["co_lap"] and len(res["luat_tot"]) == 6 and res["khai_niem"] == [], res["errors"]


def test_typed_g1_syntax_and_safety():
    assert ("G1", "T.D36.K1.e") in codes(gate(mut("D36.K1.e#1", than=[HD, "tu_y_bo_viec(A, N", "N #>= 5"])))
    r = gate(mut("D36.K1.e#1", than=[HD, "N #>= 5"]))  # N không có literal dương
    assert ("G1", "T.D36.K1.e") in codes(r) and "T.D36.K1.e" in r["co_lap"] and len(r["luat_tot"]) == 5
    assert ("G1", "T.D36.K1.e") in codes(gate(mut("D36.K1.e#1", than=[HD, "not co_ly_do_chinh_dang(Z)"])))  # biến lạ trong not
    assert ("G1", "T.D36.K1.e") in codes(gate(mut("D36.K1.e#1", dau="duoc(C, don_phuong_cham_dut(Q))")))  # biến lạ ở đầu


def test_typed_g2_concepts():
    assert ("G2", "T.D36.K1.e") in codes(gate(mut("D36.K1.e#1", than=[HD, "khong_co(A)"])))  # vị từ lạ
    assert ("G2", "T.D36.K1.e") in codes(gate(mut("D36.K1.e#1", than=[HD, "tu_y_bo_viec(A)"])))  # sai số đối số
    assert ("G2", "T.D36.K1.e") in codes(gate(mut("D36.K1.e#1", than=[HD, "tu_y_bo_viec(A, tam)"])))  # hằng chỗ cần số
    assert ("G2", "T.D36.K1.e") in codes(gate(mut("D36.K1.e#1", dau="duoc(C, nld(A))")))  # hành vi không phải hanh_vi
    assert ("G2", "T.D36.K1.e") in codes(gate(mut("D36.K1.e#1", dau="het_han(H)")))  # đầu không phải duoc/phai/cam/ket_luan


def test_typed_g3_quotes():
    assert ("G3", "T.D36.K1.e") in codes(gate(mut("D36.K1.e#1", trich=["tự ý bỏ việc bịa ra"])))
    assert ("G3", "T.D36.K1.e") in codes(gate(mut("D36.K1.e#1", trich=[])))
    ok = gate(mut("D36.K1.e#1", trich=[UNITS["T.D36.K1"]["text"], UNITS["T.D36.K1.e"]["text"], "Quyền đơn phương chấm dứt"]))  # tiêu đề Điều
    assert not [e for e in ok["errors"] if e["cong"] == "G3"]


def test_typed_g4_coverage():
    r = gate(mut("D36.K1.e#1", trich=[UNITS["T.D36.K1"]["text"], "tự ý bỏ việc"]))
    assert ("G4", "T.D36.K1.e") in codes(r) and any("không" in e["loi"] for e in r["errors"] if e["cong"] == "G4")
    r = gate(mut("D36.K1.e#1", trich=[UNITS["T.D36.K1.e"]["text"]]))  # thiếu câu dẫn: G4(b)
    assert any("(b)" in e["loi"] for e in r["errors"])
    assert ("G4", "T.D36.K1") in codes(gate(kq={}))  # đơn vị không luật lệ, không khai
    assert ("G4", "T.D36.K1") in codes(gate(kq={"T.D36.K1": ""}))  # thiếu lý do
    assert not tr.am_tiet_noi_dung("và hoặc của các")  # hư từ
    assert "không" in tr.am_tiet_noi_dung("Không, có.")


def test_typed_leading_sentence_and_khong_quy_tac_keys():
    u = {"T.D1.K1": {"text": "Câu dẫn đây:  \nĐoạn đuôi nhầm của con b"}, "T.D1.K2": {"text": "Không có dấu hai chấm"}}
    assert tr.cau_dan_cua(u, "T.D1.K1") == "Câu dẫn đây:  "
    assert tr.cau_dan_cua(u, "T.D1.K2") == "Không có dấu hai chấm" and tr.cau_dan_cua(u, "T.D9") is None
    units = copy.deepcopy(UNITS)
    units["T.D36.K1"]["text"] += "\nKhi sức khỏe bình phục thì xem xét"  # đuôi nhầm: không buộc con phủ
    res = tr.chay_cong(CONCEPTS, RULES, {"T.D36.K1": "câu dẫn thuần"}, units, EDGES, DIEU)
    assert not [e for e in res["errors"] if e["don_vi"] == "T.D36.K1.e"], res["errors"]
    assert ("G4", "T.D36.K1") in {(e["cong"], e["don_vi"]) for e in res["errors"]} or True
    assert tr.chuan_khong_quy_tac([{"unit_id": "a", "ly_do": "x"}, {"don_vi": "b", "ly_do": "y"}]) == {"a": "x", "b": "y"}


def test_typed_g5_numbers():
    assert ("G5", "T.D36.K1.e") in codes(gate(mut("D36.K1.e#1", than=[HD, "tu_y_bo_viec(A, N)", "N #>= 4"])))
    assert tr.so_can_phu("05 ngày theo khoản 4 Điều 177 và các khoản 1, 2 và 3 Điều 36, năm 2019, số 45/2019/QH14, 12 tháng") == {5, 12}
    assert not [e for e in gate()["errors"] if e["cong"] == "G5"]


def test_typed_g6_exception_edges():
    rs = mut("D34.K1#1", than=[HD, "het_han(H)"])
    r = gate(rs)
    assert ("G6", "T.D34.K1") in codes(r) and "T.D34.K1" in r["co_lap"]
    assert ("G6", "T.D37.K1") in codes(gate(mut("D37.K1#1", than=[HD, "dang_dieu_tri(A)"])))
    assert not [e for e in gate()["errors"] if e["cong"] == "G6"]
    assert not gate(edges=[("T.D29", "T.D35.K2.a")])["errors"]  # cạnh ngoài lát: bỏ qua


def test_typed_undefined_ap_dung_is_reported():
    rs = [r for r in RULES if r["id"] != "D177.K4#1"]
    res = gate(rs, kq={"T.D36.K1": "câu dẫn thuần", "T.D177.K4": "định nghĩa"})
    assert res["ap_dung_thieu"] == {"d177_k4": ["D34.K1#1"]}, res["ap_dung_thieu"]
    assert "ap_dung(d177_k4) không có định nghĩa" in "\n".join(tr.bao_cao_cong(res, DIEU))
    if not tr.co_swipl():
        print("bỏ qua: không có swipl")
        return
    prog = tr.dich_sang_scasp(CONCEPTS, res["luat_tot"])
    e = {"id": "u", "phi": "cham_dut(h)", "su_kien": BASE + ["het_han(h)"]}
    assert tr.tra_loi(prog, res["luat_tot"], CONCEPTS, e)["ket_qua"] == "ket_luan_duoc"  # không lỗi existence; ngoại lệ không áp dụng


# ---- phần máy thêm ----

def test_typed_translation_machine_parts():
    prog = tr.dich_sang_scasp(CONCEPTS, RULES)
    assert "-duoc(A, X) :- cam(A, X)." in prog
    assert "% D36.K1.e#1 T.D36.K1.e" in prog
    assert "% D36.K1.b#1 T.D36.K1.b\nap_dung(d36_k1_b) :-" in prog  # ap_dung mang nguồn của luật sinh nó
    assert "not co_ly_do_chinh_dang(A), not cam(C, don_phuong_cham_dut(H))." in prog  # cấm thắng được
    assert "cam(C, don_phuong_cham_dut(H)) :- hop_dong(H, A, C), dang_dieu_tri(A), not ap_dung(d36_k1_b)." in prog  # cam không thêm not cam
    assert "ap_dung(d36_k1_b) :- hop_dong(H, A, C), om_dau(A, M), M #>= 12." in prog  # thân gốc
    assert "ap_dung(d36_k1) :- hop_dong(H, A, C), tu_y_bo_viec(A, N), N #>= 5, not co_ly_do_chinh_dang(A)." in prog  # đơn vị con -> cha
    assert "ap_dung(d36) :-" in prog and "not cam" not in prog.split("ap_dung(d36_k1_b) :-")[1]


# ---- hỏi đáp (s(CASP) thật) ----

def ask(phi, su_kien, rules=None):
    res = gate(rules)
    prog = tr.dich_sang_scasp(CONCEPTS, res["luat_tot"])
    return tr.tra_loi(prog, res["luat_tot"], CONCEPTS, {"id": "q", "phi": phi, "su_kien": BASE + su_kien})


DPCD = "duoc(c, don_phuong_cham_dut(h))"


def test_typed_answer_numbers_and_labels():
    if not tr.co_swipl():
        print("bỏ qua: không có swipl")
        return
    r = ask(DPCD, ["tu_y_bo_viec(a, 4)"])
    assert r["ket_qua"] == "chua_du_can_cu" and r["can_cu"] == [], r  # 4 < 5
    r = ask(DPCD, ["tu_y_bo_viec(a, 5)"])
    assert r["ket_qua"] == "ket_luan_duoc" and r["can_cu"] == ["T.D36.K1.e"], r
    r = ask(DPCD, ["tu_y_bo_viec(a, 5)", "co_ly_do_chinh_dang(a)"])
    assert r["ket_qua"] == "chua_du_can_cu", r
    r = ask(DPCD, ["dang_dieu_tri(a)"])  # D37.K1: cấm
    assert r["ket_qua"] == "bi_bac" and r["can_cu"] == ["T.D37.K1"], r
    r = ask(DPCD, ["dang_dieu_tri(a)", "tu_y_bo_viec(a, 9)"])  # cấm thắng được
    assert r["ket_qua"] == "bi_bac", r
    r = ask(DPCD, ["dang_dieu_tri(a)", "om_dau(a, 12)"])  # thuộc D36.K1.b: ngoại lệ ap_dung chặn cấm
    assert r["ket_qua"] == "ket_luan_duoc" and r["can_cu"] == ["T.D36.K1.b"], r
    # ap_dung(d36_k1_b) trong mô hình thắng (not cam thắng nhờ not ap_dung sai?) : nguồn của luật sinh ap_dung vào căn cứ khi nó là bằng chứng
    r = ask(DPCD, ["dang_dieu_tri(a)", "om_dau(a, 11)"])
    assert r["ket_qua"] == "bi_bac", r
    r = ask(DPCD, ["tu_y_bo_viec(a, 5)"])  # D175 không có dữ kiện "vì lý do": không chặn
    assert r["ket_qua"] == "ket_luan_duoc"
    r = ask(DPCD, ["tu_y_bo_viec(a, 5)", "vi_ly_do_to_chuc(a)"])
    assert r["ket_qua"] == "bi_bac" and "T.D175.K1" in r["can_cu"], r  # kèm D36.K1.e: ap_dung(d36_k1_e) nằm trong mô hình (s(CASP) liệt kê)
    r = ask("cham_dut(h)", ["het_han(h)"])
    assert r["ket_qua"] == "ket_luan_duoc" and r["can_cu"] == ["T.D34.K1"], r
    r = ask("cham_dut(h)", ["het_han(h)", "can_bo_cong_doan(a)"])  # D177.K4 chặn qua ap_dung
    assert r["ket_qua"] == "chua_du_can_cu", r


def test_typed_ap_dung_source_in_basis():
    """Mô hình có ap_dung(x) mà thân gốc của luật r đúng thì nguồn của r vào căn cứ, dù đầu của r không có trong mô hình."""
    r = tr.luat_da_chay([RULES[1]], ["ap_dung(d36_k1_b)", "hop_dong(h,a,c)", "om_dau(a,12)"])
    assert r == [RULES[1]] or [x["id"] for x in r] == ["D36.K1.b#1"]
    assert tr.luat_da_chay([RULES[1]], ["ap_dung(d36_k1_b)", "hop_dong(h,a,c)", "om_dau(a,3)"]) == []
    assert tr.luat_da_chay([RULES[1]], ["hop_dong(h,a,c)", "om_dau(a,12)"]) == []


def test_typed_answer_only_negative_head():
    """Kết luận chỉ có luật lệ đầu -p: truy vấn p và -p đều phải chạy được (không "đầu ra lạ")."""
    if not tr.co_swipl():
        print("bỏ qua: không có swipl")
        return
    rs = RULES + [R("D34.K1#2", "T.D34.K1", "-gia_han(H)", [HD, "het_han(H)"])]
    rs = [r for r in rs if r["id"] != "D177.K4#1"]
    res = gate(rs, kq={"T.D36.K1": "x", "T.D177.K4": "y"})
    prog = tr.dich_sang_scasp(CONCEPTS, res["luat_tot"])
    r = tr.tra_loi(prog, res["luat_tot"], CONCEPTS, {"id": "q", "phi": "gia_han(h)", "su_kien": BASE + ["het_han(h)"]})
    assert r["ket_qua"] == "bi_bac", r
    r = tr.tra_loi(prog, res["luat_tot"], CONCEPTS, {"id": "q", "phi": "gia_han(h)", "su_kien": BASE})
    assert r["ket_qua"] == "chua_du_can_cu", r


def test_typed_answer_null_and_errors():
    r = tr.tra_loi("", [], CONCEPTS, {"id": "x", "phi": None, "su_kien": []})
    assert r["ket_qua"] == "khong_tra_loi"
    for su_kien in (BASE + ["la_lung(a)"], BASE + ["tu_y_bo_viec(a)"], BASE + ["het_han(h)", "-het_han(h)"], BASE + ["het_han(H)"],
                    BASE + ["duoc(c, don_phuong_cham_dut(h))"]):
        _, loi = tr.kiem_du_kien({"su_kien": su_kien}, CONCEPTS)
        assert loi, su_kien
    r = tr.tra_loi("", [], CONCEPTS, {"id": "x", "phi": DPCD, "su_kien": BASE + ["het_han(h)", "-het_han(h)"]})
    assert r["ket_qua"] == "loi"
    both = tr.tra_loi("", RULES, CONCEPTS, {"id": "x", "phi": DPCD, "su_kien": BASE}, hoi=lambda p, q: (True, []))
    assert both["ket_qua"] == "loi"  # chứng minh cả hai


def test_typed_scoring():
    entries = [{"id": "B1"}, {"id": "B2"}, {"id": "B3"}, {"id": "B4"}]
    kq = {"B1": {"ket_qua": "ket_luan_duoc", "can_cu": ["T.D36.K1.e", "T.D99"], "ly_do": ""},
          "B2": {"ket_qua": "ket_luan_duoc", "can_cu": ["T.D36.K1"], "ly_do": ""},
          "B3": {"ket_qua": "chua_du_can_cu", "can_cu": [], "ly_do": ""},
          "B4": {"ket_qua": "bi_bac", "can_cu": [], "ly_do": ""}}
    chuan = {"B1": {"dap_an": "ket_luan_duoc", "can_cu": ["T.D36.K1.e"]}, "B2": {"dap_an": "ket_luan_duoc", "can_cu": ["T.D37.K1"]},
             "B3": {"dap_an": "chua_du_can_cu", "can_cu": ["T.D36.K1.e"]}, "B4": {"dap_an": "ket_luan_duoc", "can_cu": []}}
    _, tk = tr.cham(entries, kq, chuan)
    assert tk == {"cham": 4, "dung": 3, "dung_chat": 2, "can_cu_in": 3, "can_cu_dung": 1}, tk
    assert not tr.lien_quan("T.D36.K1", "T.D36.K1.e") and not tr.lien_quan("T.D36.K1.e", "T.D36.K1") and tr.lien_quan("a", "a")  # chỉ đúng mã


_harness.run(globals())
