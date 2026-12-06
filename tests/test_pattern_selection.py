"""Test bước 1.6, phần mã tất định (src/pattern_selection.py): bộ tách, dựng chữ user, cổng A74, cắt Q6/Q7, xuat/nhap.
Không gọi LLM, không phụ thuộc kết quả LLM nào. Đọc (không ghi) data/processed/parse; ghi chỉ vào thư mục tạm."""
import contextlib
import io
import json
import re
import sys
import tempfile
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I không tự thêm thư mục script
import _harness  # noqa: E402

import pattern_selection as ps  # noqa: E402

DOC = "BLLD_45-2019"

# 5 ví dụ tổng hợp của prompt (nguồn: bản dựng ví dụ gốc, không lấy từ BLLĐ): (tên mở đầu, tiêu đề, câu dẫn, chữ, đáp án JSON đúng như trong prompt,
# chữ mong đợi của từng ô)
EXAMPLES = [
    ("Q1+Q2", "Quyền nghỉ việc riêng", [],
     "Người lao động có quyền nghỉ việc riêng nhưng phải thông báo trước cho người sử dụng lao động.",
     '{"muc":[{"mau":"Q1","o":{"A":[[5,7]],"X":[[10,12]]}},{"mau":"Q2","o":{"A":[[5,7]],"Y":[[15,23]],"X":[[10,12]]}}]}',
     [{"mau": "Q1", "o": {"A": ["Người lao động"], "X": ["nghỉ việc riêng"]}},
      {"mau": "Q2", "o": {"A": ["Người lao động"], "Y": ["thông báo trước cho người sử dụng lao động"], "X": ["nghỉ việc riêng"]}}]),
    ("Q4", "Quyền nghỉ ốm", ["Người lao động có quyền nghỉ ốm không cần xin phép trước trong trường hợp sau đây:"],
     "Có giấy chứng nhận của cơ sở khám bệnh, chữa bệnh.",
     '{"muc":[{"mau":"Q4","o":{"A":[[4,6]],"Y":[[13,15]],"Z":[[21,31]]}}]}',
     [{"mau": "Q4", "o": {"A": ["Người lao động"], "Y": ["xin phép trước"], "Z": ["Có giấy chứng nhận của cơ sở khám bệnh, chữa bệnh"]}}]),
    ("Q5", "Các hành vi bị nghiêm cấm", [], "Giữ bản chính giấy tờ tùy thân của người lao động.",
     '{"muc":[{"mau":"Q5","o":{"X":[[7,17]]}}]}',
     [{"mau": "Q5", "o": {"X": ["Giữ bản chính giấy tờ tùy thân của người lao động"]}}]),
    ("Q11", "Thời hạn khiếu nại", [], "Thời hạn khiếu nại không quá 20 ngày kể từ ngày nhận được quyết định.",
     '{"muc":[{"mau":"Q11","o":{"X":[[5,8]],"cum_so_sanh":[[9,10]],"N":[[11,11]],"don_vi":[[12,12]],"T":[[13,19]]}}]}',
     [{"mau": "Q11", "o": {"X": ["Thời hạn khiếu nại"], "cum_so_sanh": ["không quá"], "N": ["20"], "don_vi": ["ngày"],
                           "T": ["kể từ ngày nhận được quyết định"]}, "op": "<=", "N": "20"}]),
    ("Q12", "Vi phạm quy định về giờ làm việc", [],
     "Phạt tiền từ 1.000.000 đồng đến 3.000.000 đồng đối với người sử dụng lao động có một trong các hành vi sau đây:",
     '{"muc":[{"mau":"Q12","o":{"X":[[9,10]],"cum_so_sanh":[[11,11],[14,14]],"N":[[12,12]],"M":[[15,15]],"don_vi":[[13,13]],"Z":[[17,31]]}}]}',
     [{"mau": "Q12", "o": {"X": ["Phạt tiền"], "cum_so_sanh": ["từ", "đến"], "N": ["1.000.000"], "M": ["3.000.000"], "don_vi": ["đồng"],
                           "Z": ["đối với người sử dụng lao động có một trong các hành vi sau đây"]}, "kieu": "[]", "N": "1.000.000", "M": "3.000.000"}]),
    ("khac", "Tiền thưởng", [], "Tiền thưởng bình quân là trung bình tiền thưởng của 06 tháng liền kề trước thời điểm nghỉ việc.",
     '{"muc":[{"mau":"khac","khoang":[[3,6],[8,16],[18,21]],"ghi_chu":"công thức tính trung bình, không mẫu nào"}]}',
     [{"mau": "khac", "khoang": ["Tiền thưởng bình quân", "trung bình tiền thưởng của 06 tháng liền kề", "thời điểm nghỉ việc"],
      "ghi_chu": "công thức tính trung bình, không mẫu nào"}]),
]


def _prompt_examples():
    """{tên mở đầu: (các dòng [..] dựng sẵn, dòng "Trả lời:")} đọc từ file prompt."""
    text = ps.PROMPT_PATH.read_bytes().decode("utf-8")
    out = {}
    for m in re.finditer(r"Ví dụ \d+ \((Q1\+Q2|Q4|Q5|Q11|Q12|khac)\b[^\n]*\):\n((?:\[[^\n]*\n)+)Trả lời: ([^\n]*)", text):
        out[m[1]] = (m[2].rstrip("\n"), m[3])
    return out


def _built(td, dan, chu):
    return ps.Built("X", [("tieu_de", td)] + [("cau_dan", d) for d in dan] + [("chu", chu)])



def test_pattern_selection_q11_x_slot_contract_and_example7():
    """QUY_UOC v3 (04/12): ô X của Q11/Q12 là cụm danh từ, không đè ô khác, không chứa chữ so sánh hay số; ví dụ 7 của prompt (X ở câu dẫn) qua cổng."""
    text = ps.PROMPT_PATH.read_bytes().decode("utf-8")
    m = re.search(r"Ví dụ 7 \([^\n]*\):\n((?:\[[^\n]*\n)+)Trả lời: ([^\n]*)", text)
    assert m
    td = "Báo trước khi nghỉ việc"
    dan = ["Người lao động phải báo trước cho người sử dụng lao động như sau:"]
    chu = "Ít nhất 30 ngày nếu làm việc theo hợp đồng xác định thời hạn."
    b = _built(td, dan, chu)
    assert b.user.encode("utf-8") == m[1].rstrip("\n").encode("utf-8")
    r = ps.run_gates(b, json.loads(m[2]))
    assert r["trang_thai"] == "ok", (r["cong_truot"], r["ly_do"])
    assert r["chu_o"][0]["o"]["X"] == ["báo trước"] and r["chu_o"][0]["op"] == ">=" and r["chu_o"][0]["N"] == "30"
    # X là chính cụm so sánh ("Ít nhất"), đè ô cum_so_sanh: cổng 3 từ chối
    bad = {"muc": [{"mau": "Q11", "o": {"X": [[20, 21]], "cum_so_sanh": [[20, 21]], "N": [[22, 22]], "don_vi": [[23, 23]]}}]}
    r = ps.run_gates(b, bad)
    assert r["trang_thai"] == "tu_choi" and r["cong_truot"] == 3 and "đè lên" in r["ly_do"], (r["trang_thai"], r["ly_do"])
    # "ít nhất bằng" nay trong từ điển: biến thể mặt chữ của ">="
    assert ps.COMPARATORS["ít nhất bằng"] == ">="


def test_pattern_selection_prompt_sha256():
    assert ps.prompt_sha256() == "458ac9008bb401fc71f68ab2297db31c8263c73f791a917e54b3c08a16e50a35" == ps.PROMPT_SHA256
    assert ps.PROMPT_VERSION == "chon-mau-4" and ps.TOKENIZER_VERSION
    ps.check_prompt()


def test_pattern_selection_tokenizer():
    assert ps.tokenize("Người  lao\tđộng 06 85% động. sau:") == ["Người", "lao", "động", "06", "85%", "động.", "sau:"]
    nfd = unicodedata.normalize("NFD", "Người lao động")
    assert ps.tokenize(nfd) == ["Người", "lao", "động"] and ps.tokenize(nfd)[0] == unicodedata.normalize("NFC", nfd).split()[0]
    assert ps.tokenize("") == [] and ps.strip_end("sau:.;,") == "sau"


def test_pattern_selection_key_examples_user_text_and_gates():
    pe = _prompt_examples()
    assert set(pe) == {"Q1+Q2", "Q4", "Q5", "Q11", "Q12", "khac"}, sorted(pe)
    for name, td, dan, chu, answer, want in EXAMPLES:
        b = _built(td, dan, chu)
        lines, trả_lời = pe[name]
        assert b.user.encode("utf-8") == lines.encode("utf-8"), (name, b.user, lines)  # từng byte
        assert trả_lời == answer, name  # đáp án chép vào test đúng như trong prompt
        r = ps.run_gates(b, json.loads(answer))
        assert r["trang_thai"] == "ok" and r["cong_truot"] is None, (name, r["cong_truot"], r["ly_do"])
        assert [c["cong"] for c in r["cong"]] == [1, 2, 3, 4, 5, 6] and all(c["dat"] for c in r["cong"])
        assert r["chu_o"] == want, (name, r["chu_o"])
        assert r["da_cat"] == [], name
        # cảnh báo "không" chỉ khi "không" không nằm trong khoảng nào (thẻ: "không có khoảng phủ"): "không quá" của Q11 nằm trong cum_so_sanh nên không cảnh báo
        assert r["canh_bao"] == [], (name, r["canh_bao"])
        assert ps.run_gates(b, answer)["chu_o"] == want  # chuỗi thô cũng qua
        assert ps.run_gates(b, "```json\n" + answer + "\n```")["chu_o"] == want  # hàng rào ```json


# ---- cổng, ví dụ tổng hợp
Q6_UNIT = ("Hợp đồng", [], "Người lao động được nghỉ việc, trừ trường hợp quy định tại Điều 29 của Bộ luật này.")
# 1 Hợp 2 đồng | 3 Người 4 lao 5 động 6 được 7 nghỉ 8 việc, 9 trừ 10 trường 11 hợp 12 quy 13 định 14 tại 15 Điều 16 29 17 của 18 Bộ 19 luật 20 này.
Q6_PHRASE = [("Q6", "trừ trường hợp quy định tại Điều 29 của Bộ luật này.")]


def _q1(z):
    return {"muc": [{"mau": "Q1", "o": {"A": [[3, 5]], "X": [[7, 8]], "Z": z}}]}


def test_pattern_selection_digit_in_q6_phrase_passes_gate3_then_cut():
    b = _built(*Q6_UNIT)
    r = ps.run_gates(b, _q1([[9, 20]]), Q6_PHRASE)
    assert r["trang_thai"] == "ok" and [c["cong"] for c in r["cong"]] == [1, 2, 3, 4, 5, 6]
    assert r["gion"][0]["dau"] == 9 and r["gion"][0]["cuoi"] == 20 and r["khong_gion"] == []
    assert r["da_cat"] == [{"muc": 0, "o": "Z", "truoc": [9, 20], "sau": []}]
    assert r["chu_o"] == [{"mau": "Q1", "o": {"A": ["Người lao động"], "X": ["nghỉ việc"]}}]  # Z (tuỳ chọn) hết chữ thì bỏ ô
    # không có cụm Q6 thì cùng đầu ra giữ nguyên Z (cắt chỉ do máy gióng)
    assert ps.run_gates(b, _q1([[9, 20]]))["chu_o"][0]["o"]["Z"] == ["trừ trường hợp quy định tại Điều 29 của Bộ luật này"]
    # A78: "29" nằm trong dẫn chiếu "Điều 29" nên không bắt buộc phải có khoảng; cổng 3 vẫn chạy trên khoảng THÔ (số khác vẫn bắt buộc)
    assert ps.run_gates(b, _q1([[9, 14]]), Q6_PHRASE)["trang_thai"] == "ok"
    b2 = _built("Hợp đồng", [], "Người lao động được nghỉ việc 5 ngày, trừ trường hợp quy định tại Điều 29.")
    # 3 Người 4 lao 5 động 6 được 7 nghỉ 8 việc 9 5 10 ngày, 11 trừ ...
    bad = ps.run_gates(b2, {"muc": [{"mau": "Q1", "o": {"A": [[3, 5]], "X": [[7, 8]], "Z": [[11, 18]]}}]}, [("Q6", "trừ trường hợp quy định tại Điều 29.")])
    assert bad["trang_thai"] == "tu_choi" and bad["cong_truot"] == 3


def test_pattern_selection_cut_splits_span():
    b = _built(*Q6_UNIT)
    obj = {"muc": [{"mau": "Q1", "o": {"A": [[3, 5]], "X": [[7, 20]]}}]}
    r = ps.run_gates(b, obj, [("Q6", "quy định tại Điều 29")])
    assert r["trang_thai"] == "ok"
    assert r["muc"][0]["o"]["X"] == [[7, 11], [17, 20]]
    assert r["chu_o"][0]["o"]["X"] == ["nghỉ việc, trừ trường hợp", "của Bộ luật này"]


def test_pattern_selection_required_slot_cut_empty_is_co_lap():
    b = _built(*Q6_UNIT)
    obj = {"muc": [{"mau": "Q4", "o": {"A": [[3, 5]], "Y": [[7, 8]], "Z": [[9, 20]]}}]}
    r = ps.run_gates(b, obj, Q6_PHRASE)
    assert r["trang_thai"] == "co_lap" and r["cong_truot"] == 5 and "Z" in r["ly_do"], r
    assert ps.run_gates(b, obj)["trang_thai"] == "ok"  # không có cụm thì không cô lập
    # khac hết khoảng sau cắt cũng cô lập, không tự thành khac khác
    r2 = ps.run_gates(b, {"muc": [{"mau": "khac", "khoang": [[9, 20]]}]}, Q6_PHRASE)
    assert r2["trang_thai"] == "co_lap"


def test_pattern_selection_phrase_not_aligned_is_reported_not_error():
    b = _built(*Q6_UNIT)
    r = ps.run_gates(b, _q1([[9, 20]]), [("Q7", "Chính phủ quy định"), ("Q6", "TRỪ trường hợp quy định tại ĐIỀU 29 của Bộ luật này")])
    assert [e["cum"] for e in r["khong_gion"]] == ["Chính phủ quy định"]
    assert len(r["gion"]) == 1 and r["trang_thai"] == "ok"  # casefold và bỏ dấu câu cuối khi gióng


def test_pattern_selection_gate_span_crossing_parts_rejected():
    b = _built("Hợp đồng lao động", ["Người lao động có quyền:"], "Nghỉ việc.")
    # 1-4 tieu_de | 5-9 cau_dan (Người lao động có quyền:) | 10-11 chu
    r = ps.run_gates(b, {"muc": [{"mau": "Q5", "o": {"X": [[4, 5]]}}]})
    assert r["trang_thai"] == "tu_choi" and r["cong_truot"] == 2 and "vắt" in r["ly_do"]
    for bad in ([[0, 2]], [[2, 1]], [[10, 12]], [[1.0, 2]], [[True, 2]], [[9, 10]]):
        assert ps.run_gates(b, {"muc": [{"mau": "Q5", "o": {"X": bad}}]})["cong_truot"] == 2, bad
    assert ps.run_gates(b, {"muc": [{"mau": "Q5", "o": {"X": [[10, 11]]}}]})["trang_thai"] == "ok"


def test_pattern_selection_q11_comparator_outside_dictionary_rejected():
    b = _built("Thời hạn", [], "Thời hạn không quá 20 ngày.")
    # 1 Thời 2 hạn | 3 Thời 4 hạn 5 không 6 quá 7 20 8 ngày.
    ok = {"muc": [{"mau": "Q11", "o": {"X": [[3, 4]], "cum_so_sanh": [[5, 6]], "N": [[7, 7]], "don_vi": [[8, 8]]}}]}
    assert ps.run_gates(b, ok)["chu_o"][0]["op"] == "<="
    bad = {"muc": [{"mau": "Q11", "o": {"X": [[3, 4]], "cum_so_sanh": [[4, 5]], "N": [[7, 7]], "don_vi": [[8, 8]]}}]}  # "hạn không"
    r = ps.run_gates(b, bad)
    assert r["trang_thai"] == "tu_choi" and r["cong_truot"] == 3 and "từ điển" in r["ly_do"]
    nonum = {"muc": [{"mau": "Q11", "o": {"X": [[3, 4]], "cum_so_sanh": [[5, 6]], "N": [[8, 8]], "don_vi": [[8, 8]]}}]}
    assert ps.run_gates(b, nonum)["cong_truot"] == 3  # N không có chữ số
    for cmp_text, op in (("tối đa", "<="), ("ít nhất", ">="), ("Tối thiểu", ">="), ("không thấp hơn", ">="), ("đúng", "="),
                         ("không được quá", "<="), ("không vượt quá", "<="), ("trở xuống", "<="), ("không ít hơn", ">="), ("trở lên", ">=")):
        b2 = _built("Mức", [], f"Mức {cmp_text} 5 ngày.")
        k = len(cmp_text.split())  # 1 Mức | 2 Mức, 3..2+k cụm so sánh, 3+k số, 4+k đơn vị
        o = {"muc": [{"mau": "Q11", "o": {"X": [[2, 2]], "cum_so_sanh": [[3, 2 + k]], "N": [[3 + k, 3 + k]], "don_vi": [[4 + k, 4 + k]]}}]}
        assert ps.run_gates(b2, o)["chu_o"][0]["op"] == op, cmp_text


def test_pattern_selection_gate_schema():
    b = _built("Hợp đồng", [], "Người lao động nghỉ việc.")
    five = {"muc": [{"mau": "khac", "khoang": [[3, 4]]}] * 5}
    four = {"muc": [{"mau": "khac", "khoang": [[3, 4]]}] * 4}
    r = ps.run_gates(b, five)
    assert r["trang_thai"] == "tu_choi" and r["cong_truot"] == 1 and "5" in r["ly_do"]
    assert ps.run_gates(b, four)["trang_thai"] == "ok"
    q1 = {"mau": "Q1", "o": {"A": [[3, 5]], "X": [[6, 6]]}}
    r = ps.run_gates(b, {"muc": [q1, {"mau": "khong_quy_tac"}]})
    assert r["cong_truot"] == 1 and "không đi cùng" in r["ly_do"]
    bads = [{"muc": []}, {"muc": [{"mau": "Q3"}]}, {"muc": [{"mau": "Q1", "o": {"A": [[3, 5]]}}]},  # thiếu X
            {"muc": [{"mau": "Q1", "o": {"A": [[3, 5]], "X": [[6, 6]], "W": [[3, 3]]}}]},  # ô lạ
            {"muc": [{"mau": "khong_quy_tac", "o": {}}]}, {"muc": [{"mau": "khac", "o": {"A": [[3, 3]]}}]}, {"x": 1}, [], {"muc": [{"mau": "Q1", "o": {"A": [3, 5], "X": [[6, 6]]}}]}]
    for obj in bads:
        assert ps.run_gates(b, obj)["cong_truot"] == 1, obj
    assert ps.run_gates(b, "không phải json")["cong_truot"] == 1
    assert ps.run_gates(b, {"muc": [{"mau": "Q5", "o": {"X": [[6, 6]]}}]})["trang_thai"] == "ok"  # Q5 chỉ cần X


def test_pattern_selection_slotless_exempt_flag():
    b = _built("Chính sách", [], "Nhà nước hỗ trợ 50% chi phí và thực hiện theo Điều 16.")
    assert ps.SLOTLESS == ("khong_quy_tac",)
    for q in ("khong_quy_tac",):
        assert ps.GATE3_EXEMPT_SLOTLESS is True
        assert ps.run_gates(b, {"muc": [{"mau": q}]})["trang_thai"] == "ok", q
        old = ps.GATE3_EXEMPT_SLOTLESS
        ps.GATE3_EXEMPT_SLOTLESS = False
        try:
            r = ps.run_gates(b, {"muc": [{"mau": q}]})
        finally:
            ps.GATE3_EXEMPT_SLOTLESS = old
        assert r["trang_thai"] == "tu_choi" and r["cong_truot"] == 3, q
    # mẫu có ô vẫn phải phủ số, kể cả khi cờ bật
    assert ps.run_gates(b, {"muc": [{"mau": "Q5", "o": {"X": [[3, 4]]}}]})["cong_truot"] == 3


def test_pattern_selection_negation_warning_not_rejection():
    b = _built("Hợp đồng", [], "Người lao động không được nghỉ việc.")
    r = ps.run_gates(b, {"muc": [{"mau": "Q1", "o": {"A": [[3, 5]], "X": [[8, 9]]}}]})
    assert r["trang_thai"] == "ok" and len(r["canh_bao"]) == 1
    assert ps.run_gates(b, {"muc": [{"mau": "Q5", "o": {"X": [[8, 9]]}}]})["canh_bao"] == []


def test_pattern_selection_deterministic():
    b = _built(*Q6_UNIT)
    for obj in (_q1([[9, 20]]), {"muc": [{"mau": "Q4", "o": {"A": [[3, 5]], "Y": [[7, 8]], "Z": [[9, 20]]}}]}, {"muc": [{"mau": "Q3"}]}):
        assert json.dumps(ps.run_gates(b, obj, Q6_PHRASE), sort_keys=True) == json.dumps(ps.run_gates(b, obj, Q6_PHRASE), sort_keys=True)
    u = "D35.K2.a"
    assert ps.build_unit(DOC, u).user == ps.build_unit(DOC, u).user


# ---- dựng ngữ cảnh trên dữ liệu thật (chỉ đọc parse_triples)
def test_pattern_selection_context_d25k1_has_dieu_text_as_cau_dan():
    nodes = ps.load_nodes(DOC)
    b = ps.build_unit(DOC, "D25.K1")
    assert b.names == ["tieu_de", "cau_dan", "chu"]
    texts = {n: ps.tokenize(t) for n, t in b.parts}
    assert b.parts[0][1] == nodes[f"{DOC}.D25"]["heading"]
    assert b.parts[1][1] == nodes[f"{DOC}.D25"]["text"] and b.parts[2][1] == nodes[f"{DOC}.D25.K1"]["text"]
    assert b.user.splitlines()[1].startswith("[cau_dan] ") and texts


def test_pattern_selection_context_many_ancestors():
    nodes = ps.load_nodes(DOC)
    b = ps.build_unit(DOC, "D99.K3.a")
    anc = [f"{DOC}.D99", f"{DOC}.D99.K3"]
    want = [nodes[a]["text"] for a in anc if "text" in nodes[a]]
    assert len(want) == 2 and [t for n, t in b.parts if n == "cau_dan"] == want  # ngoài vào trong, mỗi tổ tiên một dòng
    assert b.names == ["tieu_de", "cau_dan", "cau_dan", "chu"]
    nums = [int(x.split(":")[0]) for x in re.findall(r"\d+:\S+", b.user)]
    assert nums == list(range(1, len(nums) + 1)) and b.total == len(nums)  # số liên tục qua các phần
    b2 = ps.build_unit(DOC, "D35.K2.a")
    assert [t for n, t in b2.parts if n == "cau_dan"] == [nodes[f"{DOC}.D35.K2"]["text"]]  # D35 không có chữ trực tiếp


def test_pattern_selection_context_article_level_unit():
    nodes = ps.load_nodes(DOC)
    b = ps.build_unit(DOC, "D50")
    assert b.names == ["tieu_de", "chu"] and "[cau_dan]" not in b.user
    assert b.parts[1][1] == nodes[f"{DOC}.D50"]["text"] and b.user.endswith(b.user.splitlines()[-1]) and not b.user.endswith("\n")


def test_pattern_selection_units_are_all_text_nodes_chapter_iii():
    units = ps.list_units(DOC, "CIII")
    assert len(units) == 227  # A70
    assert all(ps.build_unit(DOC, u).total > 0 for u in units[:20])


def test_pattern_selection_q6_q7_phrases_load_and_align_on_real_data():
    ph = ps.load_phrases(DOC)
    d35 = ph[f"{DOC}.D35.K2.a"]
    assert any(k == "Q6" and "Điều 29" in c for k, c in d35)
    b = ps.build_unit(DOC, "D35.K2.a")
    covered, ok, miss = ps.align_phrases(b, d35)
    assert ok and not [m for m in miss if m["loai"] == "Q6"] and covered


# ---- xuat / nhap
def _run(argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = ps.main(argv)
    return code, buf.getvalue()


def test_pattern_selection_xuat_sandbox_dir():
    units = ["D16.K2", "D25.K1", "D35.K1", "D35.K2.a", "D50"]
    with tempfile.TemporaryDirectory() as t:
        d = Path(t) / "hc"
        code, _ = _run(["xuat", str(d), "--don-vi"] + units)
        assert code == 0
        assert (d / "system.txt").read_bytes() == ps.PROMPT_PATH.read_bytes() and b"\r" not in (d / "system.txt").read_bytes()
        assert all(b"\r" not in p.read_bytes() for p in (d / "lo").iterdir()) and b"\r" not in (d / "ban_do.tsv").read_bytes()
        assert not (d / "vuot_tran.tsv").exists()
        assert not (d / "schema.json").exists() and not (d / "out").exists()
        ch = json.loads((d / "cau_hinh.json").read_text(encoding="utf-8"))  # sandbox_api đòi model này (api.model) cho hộp cát lô độc lập
        assert ch["model"] == ps.api_model() and ch["effort"] == "khong_co" and ch["nhiet_do"] == ps.NHIET_DO == 0 and b"\r" not in (d / "cau_hinh.json").read_bytes()
        for n, u in enumerate(units, 1):
            assert (d / "lo" / f"{n:03d}.json").read_bytes() == ps.build_unit(DOC, u).user.encode("utf-8")
            assert (d / "lo" / f"{n:03d}.json").read_text(encoding="utf-8") == ps.build_unit(DOC, u).user  # cách sandbox_api đọc
        assert sorted(p.name for p in (d / "lo").iterdir()) == [f"{n:03d}.json" for n in range(1, 6)]
        rows = [r.split("\t") for r in (d / "ban_do.tsv").read_text(encoding="utf-8").splitlines()]
        assert rows == [[f"{n:03d}", f"{DOC}.{u}", ps.TOKENIZER_VERSION] for n, u in enumerate(units, 1)]
        try:
            _run(["xuat", str(d), "--don-vi", "D50"])
        except SystemExit as e:
            assert "không ghi đè" in str(e)
        else:
            raise AssertionError("xuat phải từ chối thư mục đã có file")


def test_pattern_selection_nhap_writes_result_and_trace():
    units = ["D50", "D16.K2"]
    with tempfile.TemporaryDirectory() as t:
        d, ra = Path(t) / "hc", Path(t) / "ra"
        _run(["xuat", str(d), "--don-vi"] + units)
        (d / "out").mkdir()
        good = {"muc": [{"mau": "Q1", "o": {"A": [[11, 14]], "X": [[16, 24]]}}]}
        (d / "out" / "001.json").write_text(json.dumps(good, ensure_ascii=False), encoding="utf-8")
        (d / "out" / "002.json").write_text("```json\n" + json.dumps({"muc": [{"mau": "Q3"}]}) + "\n```", encoding="utf-8")
        (d / "nhat_ky.tsv").write_text("001\tmodel-thu\thigh\n002\tmodel-thu\thigh\n", encoding="utf-8")
        code, out = _run(["nhap", str(d), "--ra", str(ra)])
        assert code == 0 and "--lam-lai 2" in out, out
        rows = [json.loads(x) for x in (ra / f"pattern_selection_{DOC}.jsonl").read_text(encoding="utf-8").splitlines()]
        by = {r["ma_don_vi"]: r for r in rows}
        assert by[f"{DOC}.D50"]["trang_thai"] == "ok" and by[f"{DOC}.D50"]["chu_o"][0]["o"]["A"] == ["Tòa án nhân dân"]
        assert by[f"{DOC}.D16.K2"]["trang_thai"] == "tu_choi" and by[f"{DOC}.D16.K2"]["cong_truot"] == 1
        tr = json.loads((ra / "traces" / f"{DOC}.D50.json").read_text(encoding="utf-8"))
        assert tr["model"] == "model-thu" and tr["dau_vao"] == ps.build_unit(DOC, "D50").user and tr["dau_ra_tho"] == good
        assert [c["cong"] for c in tr["cong"]] == [1, 2, 3, 4, 5, 6]
        before = (ra / f"pattern_selection_{DOC}.jsonl").read_text(encoding="utf-8")
        _run(["nhap", str(d), "--ra", str(ra)])  # chạy lại: cùng kết quả, không nhân dòng
        assert (ra / f"pattern_selection_{DOC}.jsonl").read_text(encoding="utf-8") == before


# ---- A78
def test_pattern_selection_q9_rejected_as_unknown_code():
    b = _built("Hợp đồng", [], "Người lao động nghỉ việc.")
    assert "Q9" not in ps.PATTERNS
    r = ps.run_gates(b, {"muc": [{"mau": "Q9"}]})
    assert r["trang_thai"] == "tu_choi" and r["cong_truot"] == 1 and "tập đóng" in r["ly_do"]


def test_pattern_selection_q5_chi_khi_slot():
    b = _built("Làm thêm", [], "Chỉ được làm thêm khi có sự đồng ý.")
    # 1 Làm 2 thêm | 3 Chỉ 4 được 5 làm 6 thêm 7 khi 8 có 9 sự 10 đồng 11 ý.
    r = ps.run_gates(b, {"muc": [{"mau": "Q5", "o": {"X": [[5, 6]], "chi_khi": [[8, 11]]}}]})
    assert r["trang_thai"] == "ok" and r["chu_o"] == [{"mau": "Q5", "o": {"X": ["làm thêm"], "chi_khi": ["có sự đồng ý"]}}]
    assert ps.run_gates(b, {"muc": [{"mau": "Q5", "o": {"X": [[5, 6]], "chi_khi": [[8, 11]], "W": [[8, 8]]}}]})["cong_truot"] == 1
    assert ps.run_gates(b, {"muc": [{"mau": "Q1", "o": {"A": [[3, 3]], "X": [[5, 6]], "chi_khi": [[8, 11]]}}]})["cong_truot"] == 1  # chỉ Q5 có chi_khi


def test_pattern_selection_ghi_chu_rules():
    b = _built("Tiền thưởng", [], "Tiền thưởng bình quân là trung bình tiền thưởng.")
    base = {"mau": "khac", "khoang": [[3, 6]]}
    r = ps.run_gates(b, {"muc": [dict(base, ghi_chu="ngắn gọn")]})
    assert r["trang_thai"] == "ok" and r["chu_o"][0]["ghi_chu"] == "ngắn gọn" and r["canh_bao"] == [] and r["muc"][0]["ghi_chu"] == "ngắn gọn"
    long = " ".join(f"từ{i}" for i in range(25))
    r = ps.run_gates(b, {"muc": [dict(base, ghi_chu=long)]})
    assert r["trang_thai"] == "ok" and r["chu_o"][0]["ghi_chu"] == " ".join(f"từ{i}" for i in range(20)) and len(r["canh_bao"]) == 1
    assert r["parse"]["muc"][0]["ghi_chu"] == long  # đầu ra thô giữ nguyên cho trace
    assert ps.run_gates(b, {"muc": [dict(base, ghi_chu=" ".join(["x"] * 20))]})["canh_bao"] == []  # đúng 20 từ thì giữ
    for bad in (5, ["a"], None):
        r = ps.run_gates(b, {"muc": [dict(base, ghi_chu=bad)]})
        assert r["trang_thai"] == "ok" and "ghi_chu" not in r["chu_o"][0] and "ghi_chu" not in r["muc"][0] and len(r["canh_bao"]) == 1, bad
    assert ps.run_gates(b, {"muc": [dict(base, ghi_chu="x", lạ=1)]})["cong_truot"] == 1  # khoá lạ khác vẫn bị loại
    assert ps.run_gates(b, {"muc": [{"mau": "Q5", "o": {"X": [[3, 6]]}, "ghi_chu": "x"}]})["cong_truot"] == 1  # chỉ khac có ghi_chu


def test_pattern_selection_ownership_cau_dan_and_child():
    # câu dẫn: [chu] kết thúc bằng ":"
    b = _built("Quyền nghỉ", ["Người lao động có quyền nghỉ ốm:"], "Người lao động nghỉ không cần xin phép:")
    # 1 Quyền 2 nghỉ | 3 Người 4 lao 5 động 6 có 7 quyền 8 nghỉ 9 ốm: | 10 Người 11 lao 12 động 13 nghỉ 14 không 15 cần 16 xin 17 phép:
    assert ps.is_cau_dan(b)
    # (a) Q4 có ô từ cau_dan: bỏ
    q4 = {"mau": "Q4", "o": {"A": [[3, 5]], "Y": [[16, 17]], "Z": [[13, 13]]}}
    r = ps.run_gates(b, {"muc": [q4, {"mau": "Q5", "o": {"X": [[13, 17]]}}]})
    assert r["trang_thai"] == "ok" and [x["mau"] for x in r["muc_bo"]] == ["Q4"] and r["muc_bo"][0]["ly_do"] == "a"
    assert [m["mau"] for m in r["chu_o"]] == ["Q5"]
    # câu dẫn có mọi ô bắt buộc trong [chu]: giữ (Z tuỳ chọn ở cau_dan vẫn giữ)
    ok = {"mau": "Q2", "o": {"A": [[10, 12]], "Y": [[16, 17]], "X": [[7, 8]]}}
    r = ps.run_gates(b, {"muc": [ok]})
    assert r["trang_thai"] == "ok" and r["muc_bo"] == []
    # khong_quy_tac không bị luật sở hữu
    assert ps.run_gates(b, {"muc": [{"mau": "khong_quy_tac"}]})["trang_thai"] == "ok"
    # (b) con: mọi ô bắt buộc từ cau_dan, không ô nào từ [chu]; ô Z từ [chu] thì GIỮ (30/11: con chỉ mang điều kiện không bị rơi, ca D53.K2)
    c = _built("Quyền nghỉ", ["Người lao động có quyền nghỉ ốm:"], "Có giấy chứng nhận.")
    # 10 Có 11 giấy 12 chứng 13 nhận.
    r = ps.run_gates(c, {"muc": [{"mau": "Q1", "o": {"A": [[3, 5]], "X": [[7, 8]], "Z": [[10, 13]]}}, {"mau": "Q5", "o": {"X": [[10, 13]]}}]})
    assert r["trang_thai"] == "ok" and r["muc_bo"] == [] and [m["mau"] for m in r["chu_o"]] == ["Q1", "Q5"]
    # ... nhưng ô tuỳ chọn khác Z/chi_khi (ở đây T của Q11) từ [chu] KHÔNG đủ để giữ một con sao chép cha
    t = _built("Mức", ["Nghỉ không quá 5 ngày:"], "Kể từ ngày nhận.")
    # 1 Mức | 2 Nghỉ 3 không 4 quá 5 5 6 ngày: | 7 Kể 8 từ 9 ngày 10 nhận.
    r = ps.run_gates(t, {"muc": [{"mau": "Q11", "o": {"X": [[2, 2]], "cum_so_sanh": [[3, 4]], "N": [[5, 5]], "don_vi": [[6, 6]], "T": [[7, 10]]}}]})
    assert r["trang_thai"] == "bo_het" and [x["ly_do"] for x in r["muc_bo"]] == ["b"]
    # (b) con có ít nhất một ô bắt buộc từ [chu]: giữ
    r = ps.run_gates(c, {"muc": [{"mau": "Q1", "o": {"A": [[3, 5]], "X": [[10, 13]]}}]})
    assert r["trang_thai"] == "ok" and r["muc_bo"] == []
    # chỉ số Q11 vẫn đúng sau khi bỏ mục đứng trước
    d = _built("Mức", ["Người lao động có quyền nghỉ ốm:"], "Nghỉ tối đa 5 ngày.")
    # 1 Mức | 2 Người 3 lao 4 động 5 có 6 quyền 7 nghỉ 8 ốm: | 9 Nghỉ 10 tối 11 đa 12 5 13 ngày.
    q11 = {"mau": "Q11", "o": {"X": [[9, 9]], "cum_so_sanh": [[10, 11]], "N": [[12, 12]], "don_vi": [[13, 13]]}}
    r = ps.run_gates(d, {"muc": [{"mau": "Q1", "o": {"A": [[2, 4]], "X": [[7, 7]]}}, q11]})
    assert r["trang_thai"] == "ok" and len(r["muc_bo"]) == 1 and r["chu_o"][0]["op"] == "<=" and r["chu_o"][0]["N"] == "5"


def test_pattern_selection_ownership_all_dropped_is_bo_het():
    c = _built("Quyền nghỉ", ["Người lao động có quyền nghỉ ốm:"], "Có giấy chứng nhận.")
    r = ps.run_gates(c, {"muc": [{"mau": "Q1", "o": {"A": [[3, 5]], "X": [[7, 8]]}}]})
    assert r["trang_thai"] == "bo_het" and r["muc"] == [] and r["chu_o"] == [] and [x["ly_do"] for x in r["muc_bo"]] == ["b"]
    assert r["cong_truot"] is None and r["cong"][-1] == {"cong": 3, "dat": True}


def test_pattern_selection_ownership_khac_needs_span_in_chu():
    c = _built("Quyền nghỉ", ["Người lao động có quyền nghỉ ốm:"], "Có giấy chứng nhận.")
    r = ps.run_gates(c, {"muc": [{"mau": "khac", "khoang": [[3, 5]]}]})
    assert r["trang_thai"] == "bo_het" and r["muc_bo"][0]["mau"] == "khac"
    r = ps.run_gates(c, {"muc": [{"mau": "khac", "khoang": [[3, 5], [10, 13]]}]})  # ít nhất một khoảng trong [chu]
    assert r["trang_thai"] == "ok" and r["muc_bo"] == []
    cd = _built("Quyền nghỉ", ["Người lao động có quyền nghỉ ốm:"], "Nghỉ trong các trường hợp sau:")
    assert ps.run_gates(cd, {"muc": [{"mau": "khac", "khoang": [[3, 5]]}]})["muc_bo"][0]["ly_do"] == "a"  # câu dẫn
    assert ps.run_gates(cd, {"muc": [{"mau": "khac", "khoang": [[10, 12]]}]})["trang_thai"] == "ok"


def test_pattern_selection_exempt_flag_only_for_khong_quy_tac():
    b = _built("Chính sách", [], "Nhà nước thực hiện theo Điều 16 và 50% số giờ.")
    # 3 Nhà 4 nước 5 thực 6 hiện 7 theo 8 Điều 9 16 10 và 11 50% 12 số 13 giờ.  ("16" được che; "50%" vẫn bắt buộc)
    assert ps.run_gates(b, {"muc": [{"mau": "khong_quy_tac"}]})["trang_thai"] == "ok"
    old = ps.GATE3_EXEMPT_SLOTLESS
    ps.GATE3_EXEMPT_SLOTLESS = False
    try:
        r = ps.run_gates(b, {"muc": [{"mau": "khong_quy_tac"}]})
    finally:
        ps.GATE3_EXEMPT_SLOTLESS = old
    assert r["cong_truot"] == 3 and r["ly_do"].endswith("[11]"), r["ly_do"]
    # mẫu có ô không được miễn dù cờ bật: thiếu 50% thì loại
    assert ps.run_gates(b, {"muc": [{"mau": "Q5", "o": {"X": [[3, 7]]}}]})["cong_truot"] == 3


def test_pattern_selection_gate3_masks_references_dates_docnos():
    cases = [("Thực hiện theo Điều 35, 36 và 37 của Bộ luật.", True),
             ("Thực hiện theo khoản 4 Điều 97 của Bộ luật.", True),
             ("Thực hiện theo các khoản 1, 2, 3 Điều 34 của Bộ luật.", True),
             ("Thực hiện từ ngày 18 tháng 6 năm 2012 trở đi.", True),
             ("Thực hiện từ 18/06/2012 trở đi.", True),
             ("Thực hiện theo Luật số 45/2019/QH14 hiện hành.", True),
             ("Thực hiện theo Thông tư 11/2013/TT-BLĐTBXH hiện hành.", True),
             ("Thực hiện theo điểm a khoản 1 Điều 5 của Luật.", True),
             ("Thực hiện tối thiểu 50% số giờ làm việc.", False),
             ("Thực hiện theo Điều 35 và 50% số giờ làm việc.", False)]
    for chu, masked in cases:
        b = _built("Tiêu đề", [], chu)
        covered = ps.masked_tokens(b)
        digits = [t[0] for t in b.chu if any(ch.isdigit() for ch in t[2])]
        assert digits, chu
        assert (set(digits) <= covered) == masked, (chu, digits, covered)
        r = ps.run_gates(b, {"muc": [{"mau": "khac", "khoang": [[3, 4]]}]})  # chỉ phủ hai chữ đầu, không phủ số nào
        assert (r["cong_truot"] == 3) == (not masked), (chu, r["cong_truot"], r["ly_do"])
    b = _built("Tiêu đề", [], "Thực hiện tối thiểu 50% số giờ làm việc.")
    # 3 Thực 4 hiện 5 tối 6 thiểu 7 50% 8 số: số ngoài dẫn chiếu vẫn bắt buộc, phủ thì qua
    assert ps.run_gates(b, {"muc": [{"mau": "khac", "khoang": [[3, 6]]}]})["cong_truot"] == 3
    assert ps.run_gates(b, {"muc": [{"mau": "khac", "khoang": [[3, 8]]}]})["trang_thai"] == "ok"


def test_pattern_selection_list_units_skips_nodes_not_under_dieu():
    doc = "ND_90-2019"
    units, skipped = ps.list_units_ex(doc)
    nodes = ps.load_nodes(doc)
    assert skipped > 0 and ps.list_units(doc) == units
    rest = [s for s, a in nodes.items() if "text" in a and s not in set(units)]
    assert len(rest) == skipped and any(".PL_1.R1" in s for s in rest), rest[:3]
    for u in units[:200]:
        assert ps.build_unit(doc, u).total > 0  # không ném lỗi "không nằm dưới Điều nào"
    assert ps.load_nodes(doc) is ps.load_nodes(doc)  # lru_cache


def test_pattern_selection_xuat_over_ceiling_does_not_stop():
    units = ["D16.K2", "D25.K1", "D35.K1", "D50"]
    sizes = {u: ps.build_unit(DOC, u).total for u in units}
    cap = sorted(sizes.values())[1]  # các đơn vị lớn hơn trần bị loại
    old = ps.MAX_TOKENS_IN
    ps.MAX_TOKENS_IN = cap
    try:
        with tempfile.TemporaryDirectory() as t:
            d = Path(t) / "hc"
            code, out = _run(["xuat", str(d), "--don-vi"] + units)
            over = [(f"{DOC}.{u}", n) for u, n in sizes.items() if n > cap]
            kept = [u for u in units if sizes[u] <= cap]
            assert code == 0 and over and kept
            tsv = (d / "vuot_tran.tsv").read_bytes()
            assert b"\r" not in tsv
            assert [tuple(x.split("\t")) for x in tsv.decode("utf-8").splitlines()] == [(u, str(n)) for u, n in over]
            rows = [r.split("\t")[1] for r in (d / "ban_do.tsv").read_text(encoding="utf-8").splitlines()]
            assert rows == [f"{DOC}.{u}" for u in kept] and len(list((d / "lo").iterdir())) == len(kept)
            assert f"vượt trần {cap} âm tiết, đã loại khỏi hộp cát: {len(over)}" in out
    finally:
        ps.MAX_TOKENS_IN = old


def test_pattern_selection_nhap_summary_and_no_cr():
    units = ["D50", "D16.K2"]
    with tempfile.TemporaryDirectory() as t:
        d, ra = Path(t) / "hc", Path(t) / "ra"
        _run(["xuat", str(d), "--don-vi"] + units)
        (d / "out").mkdir()
        good = {"muc": [{"mau": "Q1", "o": {"A": [[11, 14]], "X": [[16, 24]]}}]}
        (d / "out" / "001.json").write_text(json.dumps(good, ensure_ascii=False), encoding="utf-8")
        (d / "out" / "002.json").write_text(json.dumps({"muc": [{"mau": "Q9"}]}), encoding="utf-8")
        (d / "nhat_ky.tsv").write_text("001\tmodel-thu\thigh\n002\tmodel-thu\thigh\n", encoding="utf-8")
        code, out = _run(["nhap", str(d), "--ra", str(ra)])
        assert code == 0 and "'ok': 1, 'tu_choi': 1, 'co_lap': 0, 'bo_het': 0" in out and "1/2 = 50.0%" in out and "model-thu" in out, out
        assert "tổng 0 (a câu dẫn: 0, b" in out
        for p in [ra / f"pattern_selection_{DOC}.jsonl"] + list((ra / "traces").iterdir()):
            assert b"\r" not in p.read_bytes(), p


# ---- 30/11 (chon-mau-4): Q12, từ điển Q11 mở rộng, che số, ô E của Q10
def test_pattern_selection_q12_range_gates():
    b = _built("Phạt", [], "Phạt tiền từ 1.000.000 đồng đến dưới 3.000.000 đồng đối với hành vi.")
    # 1 Phạt | 2 Phạt 3 tiền 4 từ 5 1.000.000 6 đồng 7 đến 8 dưới 9 3.000.000 10 đồng 11 đối 12 với 13 hành 14 vi.
    q = {"mau": "Q12", "o": {"X": [[2, 3]], "cum_so_sanh": [[4, 4], [7, 8]], "N": [[5, 5]], "M": [[9, 9]], "don_vi": [[6, 6]]}}
    r = ps.run_gates(b, {"muc": [q]})
    assert r["trang_thai"] == "ok" and r["chu_o"][0]["kieu"] == "[)" and r["chu_o"][0]["N"] == "1.000.000" and r["chu_o"][0]["M"] == "3.000.000"
    assert r["chu_o"][0]["o"]["cum_so_sanh"] == ["từ", "đến dưới"]  # hai khoảng, mỗi khoảng một cụm chữ
    # [vòng 1, A99] cụm lệch một chữ ("dưới" thay vì "đến dưới") nay được sửa ranh giới có kiểm chứng thay vì bị từ chối
    r = ps.run_gates(b, {"muc": [{"mau": "Q12", "o": {**q["o"], "cum_so_sanh": [[4, 4], [8, 8]]}}]})
    assert r["trang_thai"] == "ok" and r["da_sua"] == [{"muc": 0, "o": "cum_so_sanh", "truoc": [[4, 4], [8, 8]], "sau": [[4, 4], [7, 8]]}]
    assert r["chu_o"][0]["kieu"] == "[)"
    for bad, why in (({"cum_so_sanh": [[4, 4]]}, "ngoài từ điển khoảng"), ({"M": [[10, 10]]}, "không có chữ số")):
        r = ps.run_gates(b, {"muc": [{"mau": "Q12", "o": {**q["o"], **bad}}]})
        assert r["trang_thai"] == "tu_choi" and r["cong_truot"] == 3 and why in r["ly_do"], (bad, r["ly_do"])
    # thiếu ô M (bắt buộc) là lỗi cổng 1; đóng hai đầu khi không có "dưới"
    o = {k: v for k, v in q["o"].items() if k != "M"}
    assert ps.run_gates(b, {"muc": [{"mau": "Q12", "o": o}]})["cong_truot"] == 1
    c = _built("Phạt", [], "Phạt tiền từ 05 đến 10 đồng.")
    r = ps.run_gates(c, {"muc": [{"mau": "Q12", "o": {"X": [[2, 3]], "cum_so_sanh": [[4, 4], [6, 6]], "N": [[5, 5]], "M": [[7, 7]], "don_vi": [[8, 8]]}}]})
    assert r["trang_thai"] == "ok" and r["chu_o"][0]["kieu"] == "[]"


def test_pattern_selection_q11_new_surface_variants_only():
    for words, op in (("tối đa là", "<="), ("nhiều nhất là", "<="), ("tối đa không quá", "<="), ("không được vượt quá", "<="),
                      ("ít nhất là", ">="), ("không được thấp hơn", ">="), ("từ đủ trở lên", ">=")):
        assert ps.COMPARATORS[words] == op
    for words in ("trong thời hạn", "chậm nhất", "dưới", "trên", "nhiều hơn", "từ", "đến"):  # hạn chót và chặn chặt để lại khac (rà 30/11)
        assert words not in ps.COMPARATORS
    # "từ 18 tuổi trở lên": cụm ghép từ hai khoảng "từ" và "trở lên"
    b = _built("Tuổi", [], "Người từ 18 tuổi trở lên được làm việc.")
    # 1 Tuổi | 2 Người 3 từ 4 18 5 tuổi 6 trở 7 lên 8 được 9 làm 10 việc.
    r = ps.run_gates(b, {"muc": [{"mau": "Q11", "o": {"X": [[2, 2]], "cum_so_sanh": [[3, 3], [6, 7]], "N": [[4, 4]], "don_vi": [[5, 5]]}}]})
    assert r["trang_thai"] == "ok" and r["chu_o"][0]["op"] == ">="


def test_pattern_selection_extra_number_masks():
    def masked(text):
        b = _built("T", [], text)
        return {t[2] for t in b.chu if t[0] in ps.masked_tokens(b)}
    assert "01/PLI" in masked("Theo Mẫu số 01/PLI tại Phụ lục này.")
    assert {"15", "12"} <= masked("trước ngày 15 tháng 12 hằng năm.") and "hằng" not in masked("trước ngày 15 tháng 12 hằng năm.")
    assert "2028" in masked("vào năm 2028 thì tăng.")
    assert "1453/LĐTBXH-QĐ" in masked("Công văn số 1453/LĐTBXH-QĐ ban hành.")
    assert "8" in masked("tại kỳ họp thứ 8 của Quốc hội.")
    # hẹp: "thứ N" đứng riêng và số thường KHÔNG được che ("con thứ 3 trở đi" là ngưỡng thật)
    assert "3" not in masked("Từ con thứ 3 trở đi được nghỉ thêm.") and "20" not in masked("không quá 20 ngày.")
    # ngày đủ năm vẫn che như trước
    assert "2019" in masked("ngày 20 tháng 11 năm 2019 thì")


def test_pattern_selection_q10_pointer_event_rejected():
    b = _built("Hủy", [], "Hợp đồng chấm dứt trong trường hợp sau đây:")
    # 1 Hủy | 2 Hợp 3 đồng 4 chấm 5 dứt 6 trong 7 trường 8 hợp 9 sau 10 đây:
    r = ps.run_gates(b, {"muc": [{"mau": "Q10", "o": {"D": [[2, 3]], "S": [[4, 5]], "E": [[9, 10]]}}]})
    assert r["trang_thai"] == "tu_choi" and r["cong_truot"] == 3 and "con trỏ" in r["ly_do"]
    r = ps.run_gates(b, {"muc": [{"mau": "Q10", "o": {"D": [[2, 3]], "S": [[4, 5]], "E": [[6, 10]]}}]})
    assert r["trang_thai"] == "ok"  # E là cả cụm "trong trường hợp sau đây" thì không phải riêng con trỏ (chỉ bắt đúng "sau đây"/"như sau")


# ---- vòng 1 (A96/A99): sửa ranh giới cụm so sánh và cô lập L-020
OT_UNIT = ("Hợp đồng", [], "Người lao động làm thêm giờ tối đa không quá 300 giờ trong một năm.")
# 1 Hợp 2 đồng | 3 Người 4 lao 5 động 6 làm 7 thêm 8 giờ 9 tối 10 đa 11 không 12 quá 13 300 14 giờ 15 trong 16 một 17 năm.


def _q11(cmp_, x=((3, 8),), n=((13, 13),), dv=((14, 14),)):
    return {"muc": [{"mau": "Q11", "o": {"X": [list(s) for s in x], "cum_so_sanh": [list(s) for s in cmp_], "N": [list(s) for s in n], "don_vi": [list(s) for s in dv]}}]}


def test_pattern_selection_repair_comparator_boundary_unique_shortest():
    b = _built(*OT_UNIT)
    r = ps.run_gates(b, _q11([(10, 12)]))  # "đa không quá" lệch một chữ bên trái
    assert r["trang_thai"] == "ok" and r["da_sua"] == [{"muc": 0, "o": "cum_so_sanh", "truoc": [[10, 12]], "sau": [[9, 12]]}], r["ly_do"]
    assert r["chu_o"][0]["op"] == "<=" and r["chu_o"][0]["o"]["cum_so_sanh"] == ["tối đa không quá"]
    assert r["parse"]["muc"][0]["o"]["cum_so_sanh"] == [[10, 12]]  # đầu ra thô không bị đụng
    ok = ps.run_gates(b, _q11([(9, 12)]))  # cụm đúng sẵn: không sửa gì, không có khoá da_sua có nội dung
    assert ok["trang_thai"] == "ok" and ok["da_sua"] == [] and ok["muc_loi"] == []


def test_pattern_selection_repair_refused_when_no_candidate_or_overlap():
    b = _built(*OT_UNIT)
    r = ps.run_gates(b, _q11([(13, 13)], n=((13, 13),)))  # lấy chính con số làm cụm: không mở rộng nào ra chữ trong từ điển
    assert r["trang_thai"] == "tu_choi" and r["cong_truot"] == 3 and r["da_sua"] == []
    r = ps.run_gates(b, _q11([(10, 12)], x=((3, 9),)))  # mở rộng trái đè lên khoảng của ô X (token 9) -> không sửa
    assert r["trang_thai"] == "tu_choi" and r["cong_truot"] == 3 and r["da_sua"] == []
    r = ps.run_gates(b, _q11([(5, 6)]))  # cụm ở chỗ khác hẳn: mở rộng tối đa 2 token không tới được
    assert r["trang_thai"] == "tu_choi" and r["da_sua"] == []


Q4_UNIT = ("Hợp đồng", [], "Người lao động làm thêm giờ tối đa không quá 300 giờ, trừ trường hợp quy định tại Điều 29 của Bộ luật này.")
# ... 13 300 14 giờ, 15 trừ 16 trường 17 hợp 18 quy 19 định 20 tại 21 Điều 22 29 23 của 24 Bộ 25 luật 26 này.
Q4_PHRASE = [("Q6", "trừ trường hợp quy định tại Điều 29 của Bộ luật này.")]


def _q4(z):
    return {"mau": "Q4", "o": {"A": [[3, 5]], "Y": [[6, 8]], "Z": z}}


def test_pattern_selection_isolate_q4_exhausted_by_cut_keeps_siblings_and_remaps_ops():
    b = _built(*Q4_UNIT)
    q11 = {"mau": "Q11", "o": {"X": [[3, 8]], "cum_so_sanh": [[9, 12]], "N": [[13, 13]], "don_vi": [[14, 14]]}}
    raw = {"muc": [_q4([[15, 26]]), q11]}
    r = ps.run_gates(b, raw, Q4_PHRASE)
    assert r["trang_thai"] == "ok", (r["cong_truot"], r["ly_do"])
    assert r["muc_loi"] == [{"muc": 0, "cong": 5, "ly_do": r["muc_loi"][0]["ly_do"]}] and "Z hết chữ" in r["muc_loi"][0]["ly_do"]
    assert [m["mau"] for m in r["chu_o"]] == ["Q11"] and r["chu_o"][0]["op"] == "<="  # ops ánh xạ lại từ chỉ số 1 sang 0
    assert r["da_cat"] == [] and [c["cong"] for c in r["cong"]] == [1, 2, 3, 4, 5, 6]
    # không có cụm Q6 thì Z còn chữ: không cô lập
    r2 = ps.run_gates(b, raw)
    assert r2["trang_thai"] == "ok" and r2["muc_loi"] == [] and [m["mau"] for m in r2["chu_o"]] == ["Q4", "Q11"]


def test_pattern_selection_isolate_q4_not_when_alone_or_digits_uncovered_or_other_gate_fails():
    b = _built(*Q4_UNIT)
    r = ps.run_gates(b, {"muc": [_q4([[15, 26]])]}, Q4_PHRASE)  # mục giữ lại (không còn) không phủ số 300 -> cổng 3 từ chối từ trước, không tới cô lập
    assert r["trang_thai"] == "tu_choi" and r["cong_truot"] == 3 and r["muc_loi"] == []
    c = _built(*Q6_UNIT)  # chữ không có số ngoài dẫn chiếu: Q4 đơn lẻ hết Z -> bỏ hết mục -> giữ hành vi cũ (co_lap)
    q4 = {"mau": "Q4", "o": {"A": [[3, 5]], "Y": [[7, 8]], "Z": [[9, 20]]}}
    r = ps.run_gates(c, {"muc": [q4]}, Q6_PHRASE)
    assert r["trang_thai"] == "co_lap" and r["cong_truot"] == 5 and r["muc_loi"] == []
    # lỗi cổng khác trong mục anh em (Q1 hết ô bắt buộc X sau khi cắt) vẫn từ chối cả đơn vị
    q1 = {"mau": "Q1", "o": {"A": [[3, 5]], "X": [[9, 20]]}}
    r = ps.run_gates(c, {"muc": [q4, q1]}, Q6_PHRASE)
    assert r["trang_thai"] == "co_lap" and r["cong_truot"] == 5 and "X" in r["ly_do"]


def test_pattern_selection_cong_lai_rewrites_only_changed_units():
    """cong-lai chạy lại cổng trên dau_ra_tho đã lưu: không đổi thì giữ nguyên byte; dòng cũ lệch kết quả (mô phỏng mã cổng cũ) thì được ghi lại."""
    with tempfile.TemporaryDirectory() as t:
        d, ra = Path(t) / "hc", Path(t) / "ra"
        _run(["xuat", str(d), "--don-vi", "D50", "D16.K2"])
        (d / "out").mkdir()
        (d / "out" / "001.json").write_text(json.dumps({"muc": [{"mau": "Q1", "o": {"A": [[11, 14]], "X": [[16, 24]]}}]}, ensure_ascii=False), encoding="utf-8")
        (d / "out" / "002.json").write_text(json.dumps({"muc": [{"mau": "khong_quy_tac"}]}), encoding="utf-8")
        _run(["nhap", str(d), "--ra", str(ra)])
        f = ra / f"pattern_selection_{DOC}.jsonl"
        before = f.read_bytes()
        code, out = _run(["cong-lai", "--ra", str(ra)])
        assert code == 0 and "đổi 0" in out and f.read_bytes() == before, out
        rows = [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines()]
        rows[1]["trang_thai"], rows[1]["cong_truot"] = "tu_choi", 3  # dòng cũ do mã cổng cũ ghi
        f.write_text("".join(json.dumps(r, ensure_ascii=False) + chr(10) for r in rows), encoding="utf-8")
        code, out = _run(["cong-lai", "--ra", str(ra)])
        assert code == 0 and "đổi 1" in out and "('tu_choi', 'ok'): 1" in out, out
        assert f.read_bytes() == before


if __name__ == "__main__":
    _harness.run(globals())
