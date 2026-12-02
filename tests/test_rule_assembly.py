"""Test bước 1.8 (src/rule_assembly.py): lắp luật lệ từ dòng 1.6 và links 1.7 TỔNG HỢP. Không LLM, không mạng, không đọc data/processed."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I không tự thêm thư mục script
import _harness  # noqa: E402

import rule_assembly as ra  # noqa: E402


def row(ma, items, trang_thai="ok"):
    """items: [(mau, {ô: [chữ, ...]}, {ô: [[dau, cuoi], ...]} hoặc None, extra)]; khoảng tự đánh số nếu không cho."""
    muc, chu_o, pos = [], [], 1
    for mau, texts, spans, extra in items:
        o, co = {}, {}
        for slot, ts in texts.items():
            co[slot] = list(ts)
            if spans and slot in spans:
                o[slot] = spans[slot]
            else:
                o[slot] = []
                for _ in ts:
                    o[slot].append([pos, pos + 1])
                    pos += 2
        muc.append({"mau": mau, "o": o})
        c = {"mau": mau, "o": co}
        c.update(extra or {})
        chu_o.append(c)
    return {"ma_don_vi": ma, "trang_thai": trang_thai, "muc": muc, "chu_o": chu_o}


def links_for(rows, override=None):
    """Mã khái niệm = chữ thường của khoảng, cach = moi; override {vi_tri: mã}."""
    out = {}
    for r in rows:
        if r["trang_thai"] != "ok":
            continue
        for i, c in enumerate(r["chu_o"]):
            for slot, ts in c["o"].items():
                import concept_selection as cs
                if cs.slot_loai(c["mau"], slot) is None:
                    continue
                for k, t in enumerate(ts):
                    vt = ra.vi_tri(r["ma_don_vi"], i, slot, k)
                    out[vt] = (t.lower(), "moi")
    for vt, cd in (override or {}).items():
        out[vt] = (cd, "llm")
    return out


def lap(rows, override=None, text=None, parent=None, drop_links=()):
    links = links_for(rows, override)
    for vt in drop_links:
        links.pop(vt, None)
    return ra.lap(rows, links, text or {}, parent or {})


def reasons(res):
    return {(d["don_vi"], d["muc"]): d["ly_do"] for d in res["isolated"]}


def test_q1_and_q2_become_duoc_and_phai_with_roles_and_addresses():
    r = row("D.D1.K1", [("Q1", {"A": ["người lao động"], "X": ["nghỉ phép"], "Z": ["khi ốm"]}, None, None),
                        ("Q2", {"A": ["người lao động"], "Y": ["báo trước"], "X": ["nghỉ phép"]}, None, None)])
    res = lap([r])
    a, b = res["rules"]
    assert (a["ma_luat"], a["loai"], a["mau"]) == ("D.D1.K1#0", "duoc", "Q1") and a["o"] == {"A": ["người lao động"], "X": ["nghỉ phép"], "Z": ["khi ốm"]}
    assert b["loai"] == "phai" and b["o"]["Y"] == ["báo trước"] and b["o"]["X"] == ["nghỉ phép"] and b["vi_tri"]["Y"] == ["D.D1.K1#1.Y.0"]
    assert res["stats"]["muc_tong"] == 2 and res["stats"]["muc_ra_luat"] == 2 and not res["isolated"]


def test_multi_span_in_a_x_y_d_slot_gives_one_rule_per_span():
    r = row("D.D2", [("Q1", {"A": ["người lao động"], "X": ["một", "hai", "ba"]}, None, None)])
    res = lap([r])
    assert [x["ma_luat"] for x in res["rules"]] == ["D.D2#0.0", "D.D2#0.1", "D.D2#0.2"]
    assert [x["o"]["X"] for x in res["rules"]] == [["một"], ["hai"], ["ba"]] and all(x["o"]["A"] == ["người lao động"] for x in res["rules"])
    assert res["stats"]["muc_ra_luat"] == 1  # một MỤC ra ba luật


def test_multi_span_in_z_or_two_multi_slots_are_isolated_not_guessed():
    z = row("D.D3", [("Q1", {"A": ["a"], "X": ["x"], "Z": ["z1", "z2"]}, None, None)])
    ab = row("D.D4", [("Q4", {"A": ["a1", "a2"], "Y": ["y1", "y2"], "Z": ["z"]}, None, None)])
    res = lap([z, ab])
    assert not res["rules"] and reasons(res) == {("D.D3", 0): "z_e_nhieu_khoang", ("D.D4", 0): "nhieu_o_nhieu_khoang"}


def test_polarity_only_q5_x_q4_y_q2_y_and_only_at_span_start():
    rs = [row("D.P1", [("Q5", {"X": ["Không được xử lý kỷ luật"]}, None, None)]),
          row("D.P2", [("Q4", {"A": ["a"], "Y": ["không phải bồi thường"], "Z": ["z"]}, None, None)]),
          row("D.P3", [("Q2", {"A": ["a"], "Y": ["chưa được từ chối"]}, None, None)]),
          row("D.P4", [("Q2", {"A": ["a"], "Y": ["y"], "X": ["không thực hiện hợp đồng"]}, None, None)]),  # Q2 X hợp lệ
          row("D.P5", [("Q1", {"A": ["a"], "X": ["không làm"], "Z": ["z"]}, None, None)]),  # Q1 X ngoài phạm vi thẻ
          row("D.P6", [("Q5", {"X": ["được phép không làm"]}, None, None)])]  # phủ định giữa khoảng: không bắt
    res = lap(rs)
    assert reasons(res) == {("D.P1", 0): "cuc_tinh", ("D.P2", 0): "cuc_tinh", ("D.P3", 0): "cuc_tinh"}
    assert {x["don_vi"] for x in res["rules"]} == {"D.P4", "D.P5", "D.P6"}


def test_isolation_reason_order_missing_concept_before_polarity():
    r = row("D.O1", [("Q5", {"X": ["Không được x"]}, None, None)])
    res = lap([r], drop_links=("D.O1#0.X.0",))
    assert reasons(res) == {("D.O1", 0): "thieu_khai_niem"}
    assert res["stats"]["cham_ly_do:thieu_khai_niem"] == 1 and res["stats"]["cham_ly_do:cuc_tinh"] == 1  # cả hai chạm, ghi nhận lý do đầu


def test_q11_q12_carry_numbers_from_1_6_and_missing_number_is_isolated():
    q11 = row("D.N1", [("Q11", {"X": ["Thời giờ"], "cum_so_sanh": ["không quá"], "N": ["08"], "don_vi": ["giờ"], "T": ["trong 01 ngày"]}, None, {"op": "<=", "N": "08"})])
    q12 = row("D.N2", [("Q12", {"X": ["Tuổi"], "cum_so_sanh": ["từ", "đến"], "N": ["15"], "M": ["18"], "don_vi": ["tuổi"]}, None, {"kieu": "[]", "N": "15", "M": "18"})])
    bad = row("D.N3", [("Q11", {"X": ["x"], "cum_so_sanh": ["tối đa"], "N": ["1"], "don_vi": ["ngày"]}, None, {})])
    res = lap([q11, q12, bad])
    a, b = res["rules"]
    assert a["loai"] == "muc" and a["so"] == {"op": "<=", "N": "08", "don_vi": "giờ", "T": "trong 01 ngày"} and a["o"] == {"X": ["thời giờ"]}
    assert b["loai"] == "khoang" and b["so"] == {"kieu": "[]", "N": "15", "M": "18", "don_vi": "tuổi"}  # cum_so_sanh nhiều khoảng theo thiết kế, không cô lập
    assert reasons(res) == {("D.N3", 0): "so_khong_doc_duoc"}


def test_q8_keeps_term_concept_and_definition_text_only():
    r = row("D.D8", [("Q8", {"thuat_ngu": ["Thưởng"], "dinh_nghia": ["số tiền thưởng"]}, None, None)])
    (x,) = lap([r])["rules"]
    assert x["loai"] == "dinh_nghia" and x["o"] == {"thuat_ngu": ["thưởng"]} and x["dinh_nghia_text"] == "số tiền thưởng" and "so" not in x


def _lead(mau_z="trong trường hợp sau đây", extra_child=None):
    """Câu dẫn L (chữ kết thúc ':') có Q1 với A, X, Z; con L.a chép A và X (cùng [dau, cuoi]) và có Z riêng."""
    lead = row("D.L", [("Q1", {"A": ["người sử dụng lao động"], "X": ["quyền chấm dứt"], "Z": [mau_z]}, {"A": [[1, 3]], "X": [[4, 5]], "Z": [[6, 8]]}, None)])
    kid = row("D.L.a", [("Q1", {"A": ["người sử dụng lao động"], "X": ["quyền chấm dứt"], "Z": ["bị ốm"]}, {"A": [[1, 3]], "X": [[4, 5]], "Z": [[9, 10]]}, None)])
    return lead, kid


def test_leadin_item_dropped_when_child_has_same_pattern_and_pointer_z_is_not_inherited():
    lead, kid = _lead()
    res = lap([lead, kid], text={"D.L": "Người sử dụng lao động có quyền chấm dứt trong trường hợp sau đây:"}, parent={"D.L.a": "D.L"})
    assert [x["ma_luat"] for x in res["rules"]] == ["D.L.a#0"] and "Z_cau_dan" not in res["rules"][0]
    assert res["stats"]["muc_bo_cau_dan"] == 1 and res["stats"]["cau_dan_nhom_z_chi_tro"] == 1 and res["stats"]["cau_dan_nhom_co_con_cung_mau"] == 1


def test_leadin_real_z_becomes_z_cau_dan_and_siblings_get_the_same_head_codes():
    lead, kid = _lead(mau_z="hòa giải không thành")
    kid2 = row("D.L.b", [("Q1", {"A": ["người sử dụng lao động"], "X": ["quyền chấm dứt"], "Z": ["bị tai nạn"]}, {"A": [[1, 3]], "X": [[4, 5]], "Z": [[11, 12]]}, None)])
    res = lap([lead, kid, kid2], override={"D.L.a#0.X.0": "chấm dứt (mã riêng của con a)"}, text={"D.L": "câu dẫn:"}, parent={"D.L.a": "D.L", "D.L.b": "D.L"})
    a, b = res["rules"]
    assert a["o"]["X"] == b["o"]["X"] == ["quyền chấm dứt"]  # [THÊM 3]: mã của câu dẫn thắng mã riêng của con, hai con anh em cùng đầu
    assert a["Z_cau_dan"] == b["Z_cau_dan"] == ["hòa giải không thành"] and a["o"]["Z"] == ["bị ốm"]
    st = res["stats"]
    assert st["nhom_dau_lech_ma_truoc"] == 1 and st["nhom_dau_lech_ma_sau"] == 0 and st["khoang_dung_ma_cau_dan"] == 1


def test_z_cau_dan_not_added_when_child_already_copied_the_same_z():
    lead = row("D.L", [("Q1", {"A": ["a"], "X": ["x"], "Z": ["khi hòa giải không thành"]}, {"A": [[1, 1]], "X": [[2, 2]], "Z": [[3, 5]]}, None)])
    kid = row("D.L.a", [("Q1", {"A": ["a"], "X": ["x"], "Z": ["khi hòa giải không thành"]}, {"A": [[1, 1]], "X": [[2, 2]], "Z": [[3, 5]]}, None)])
    res = lap([lead, kid], text={"D.L": "câu dẫn:"}, parent={"D.L.a": "D.L"})
    assert "Z_cau_dan" not in res["rules"][0] and res["stats"]["z_cau_dan_trung_z_cua_con"] == 1


def test_leadin_with_two_z_spans_is_itself_isolated_and_children_are_counted_as_over_broad_risk():
    lead = row("D.L", [("Q1", {"A": ["a"], "X": ["x"], "Z": ["z một", "z hai"]}, {"A": [[1, 1]], "X": [[2, 2]], "Z": [[3, 3], [4, 4]]}, None)])
    kid = row("D.L.a", [("Q1", {"A": ["a"], "X": ["x"], "Z": ["z con"]}, {"A": [[1, 1]], "X": [[2, 2]], "Z": [[5, 5]]}, None)])
    res = lap([lead, kid], text={"D.L": "câu dẫn:"}, parent={"D.L.a": "D.L"})
    # ô Z nhiều khoảng làm mục câu dẫn tự bị cô lập trước khi tới bước "bỏ câu dẫn": không có Z_cau_dan nhiều khoảng để và/hoặc
    assert reasons(res) == {("D.L", 0): "z_e_nhieu_khoang"} and "Z_cau_dan" not in res["rules"][0]
    assert res["stats"]["cau_dan_co_lap_con_van_co_luat"] == 1 and res["stats"]["cau_dan_co_lap_con_van_co_luat_z_that"] == 1


def test_mixed_slot_keeps_only_the_childs_own_span():
    lead = row("D.L", [("Q1", {"A": ["các bên"], "X": ["quyền lựa chọn"], "Z": ["khi cần"]}, {"A": [[1, 2]], "X": [[3, 5]], "Z": [[6, 7]]}, None)])
    kid = row("D.L.a", [("Q1", {"A": ["các bên"], "X": ["quyền lựa chọn", "yêu cầu tòa án"], "Z": ["khi cần"]}, {"A": [[1, 2]], "X": [[3, 5], [9, 11]], "Z": [[6, 7]]}, None)])
    res = lap([lead, kid], text={"D.L": "câu dẫn:"}, parent={"D.L.a": "D.L"})
    (x,) = res["rules"]
    assert x["ma_luat"] == "D.L.a#0" and x["o"]["X"] == ["yêu cầu tòa án"] and res["stats"]["o_tron_khoang_chep_va_rieng"] == 1


def test_dropped_leadin_whose_children_are_all_isolated_is_recorded_as_isolated():
    lead = row("D.L", [("Q5", {"A": ["a"], "X": ["x"], "Z": ["z"]}, None, None)])
    kid = row("D.L.a", [("Q5", {"X": ["Không được làm"], "Z": ["z"]}, None, None)])
    res = lap([lead, kid], text={"D.L": "câu dẫn:"}, parent={"D.L.a": "D.L"})
    assert not res["rules"] and reasons(res) == {("D.L", 0): "con_cung_mau_bi_co_lap", ("D.L.a", 0): "cuc_tinh"}
    assert res["stats"]["muc_bo_cau_dan"] == 0  # không còn là "bỏ vì có con thay"


def test_leadin_isolated_while_child_has_rule_is_counted_as_over_broad_risk():
    lead = row("D.L", [("Q5", {"A": ["a"], "X": ["Không được làm"], "Z": ["hòa giải không thành"]}, {"A": [[1, 1]], "X": [[2, 4]], "Z": [[5, 7]]}, None)])
    kid = row("D.L.a", [("Q5", {"X": ["làm khác"], "Z": ["z"]}, None, None)])
    res = lap([lead, kid], text={"D.L": "câu dẫn:"}, parent={"D.L.a": "D.L"})
    assert reasons(res) == {("D.L", 0): "cuc_tinh"} and [x["ma_luat"] for x in res["rules"]] == ["D.L.a#0"]
    assert res["stats"]["cau_dan_co_lap_con_van_co_luat"] == 1 and res["stats"]["cau_dan_co_lap_con_van_co_luat_z_that"] == 1


def test_duplicate_rules_merge_only_inside_one_unit():
    same = [("Q1", {"A": ["a"], "X": ["x"]}, {"A": [[1, 1]], "X": [[2, 2]]}, None)] * 2
    r1, r2 = row("D.U1", same), row("D.U2", same[:1])
    res = lap([r1, r2])
    assert [x["ma_luat"] for x in res["rules"]] == ["D.U1#0", "D.U2#0"]  # U1 có hai mục trùng: giữ một; U2 trùng xuyên đơn vị: giữ cả
    assert res["stats"]["luat_trung_cung_don_vi_bi_gop"] == 1 and res["stats"]["muc_ra_luat"] == 3


def test_units_not_ok_in_1_6_are_isolated_without_item_and_items_are_conserved():
    r_ok = row("D.K1", [("Q1", {"A": ["a"], "X": ["x"]}, None, None), ("khac", {}, None, None), ("khong_quy_tac", {}, None, None)])
    bad = {"ma_don_vi": "D.K2", "trang_thai": "tu_choi", "muc": [], "chu_o": []}
    iso = {"ma_don_vi": "D.K3", "trang_thai": "co_lap", "muc": [], "chu_o": []}
    res = lap([r_ok, bad, iso])
    assert [(d["don_vi"], d["muc"], d["ly_do"]) for d in res["isolated"]] == [("D.K2", None, "1.6_tu_choi"), ("D.K3", None, "1.6_co_lap")]
    st = res["stats"]
    assert st["muc_tong"] == 3 and st["muc_ra_luat"] == 1 and st["muc_khong_lap"] == 2 and st["muc_lap_duoc"] == 1 and st["tong_co_lap_muc"] == 0


def test_assembly_is_deterministic():
    lead, kid = _lead(mau_z="hòa giải")
    a = lap([lead, kid], text={"D.L": "câu dẫn:"}, parent={"D.L.a": "D.L"})
    b = lap([lead, kid], text={"D.L": "câu dẫn:"}, parent={"D.L.a": "D.L"})
    assert a["rules"] == b["rules"] and a["isolated"] == b["isolated"] and dict(a["stats"]) == dict(b["stats"])


def test_pointer_and_negation_helpers():
    assert ra.chi_tro("trong trường hợp sau đây:") and ra.chi_tro("Như sau") and ra.chi_tro("bao gồm")
    assert not ra.chi_tro("theo quy định tại Điều 107") and not ra.chi_tro("sau đây là điều kiện")
    assert ra.bat_dau_phu_dinh("Không được") and ra.bat_dau_phu_dinh("chưa đủ") and ra.bat_dau_phu_dinh("chẳng ai") and not ra.bat_dau_phu_dinh("được không")


def test_back_translation_uses_original_words_and_marks_inherited_z():
    lead, kid = _lead(mau_z="hòa giải không thành")
    res = lap([lead, kid], text={"D.L": "câu dẫn:"}, parent={"D.L.a": "D.L"})
    (x,) = res["rules"]
    s = ra.viet_lai(x, res["rule_text"][x["ma_luat"]])
    assert s == "[người sử dụng lao động] có quyền [quyền chấm dứt] khi [hòa giải không thành và bị ốm]"


def test_don_vi_does_not_carry_the_number_n_itself():
    """L-026 (2), A99 vòng 1 mục 7: ô don_vi "30%" cùng N = "30" -> "%"; "ngày" giữ; trùng hoàn toàn với N giữ nguyên; số khác chữ đầu không bị cắt nhầm."""
    def so(n, dv, mau="Q11"):
        c = {"op": "<=", "N": n} if mau == "Q11" else {"kieu": "[]", "N": n, "M": "9"}
        return lap([row("D.U", [(mau, {"X": ["x"], "cum_so_sanh": ["tối đa"], "N": [n], "don_vi": [dv]}, None, c)])])["rules"][0]["so"]["don_vi"]
    assert so("30", "30%") == "%" and so("85", "85 %") == "%" and so("150", "150%") == "%"
    assert so("30", "ngày") == "ngày" and so("30", "30") == "30"  # không đổi
    assert so("3", "30%") == "30%"  # 3 là tiền tố của 30: chữ số liền sau N thì không cắt
    assert so("15", "15%", "Q12") == "%"  # Q12 dùng cùng hàm


if __name__ == "__main__":
    _harness.run(globals())
