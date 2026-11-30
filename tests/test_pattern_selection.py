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
    ("khac", "Tiền thưởng", [], "Tiền thưởng bình quân là trung bình tiền thưởng của 06 tháng liền kề trước thời điểm nghỉ việc.",
     '{"muc":[{"mau":"khac","khoang":[[3,6],[8,16],[18,21]]}]}',
     [{"mau": "khac", "khoang": ["Tiền thưởng bình quân", "trung bình tiền thưởng của 06 tháng liền kề", "thời điểm nghỉ việc"]}]),
]


def _prompt_examples():
    """{tên mở đầu: (các dòng [..] dựng sẵn, dòng "Trả lời:")} đọc từ file prompt."""
    text = ps.PROMPT_PATH.read_text(encoding="utf-8")
    out = {}
    for m in re.finditer(r"Ví dụ \d+ \((Q1\+Q2|Q4|Q5|Q11|khac)\b[^\n]*\):\n((?:\[[^\n]*\n)+)Trả lời: ([^\n]*)", text):
        out[m[1]] = (m[2].rstrip("\n"), m[3])
    return out


def _built(td, dan, chu):
    return ps.Built("X", [("tieu_de", td)] + [("cau_dan", d) for d in dan] + [("chu", chu)])


def test_pattern_selection_prompt_sha256():
    assert ps.prompt_sha256() == "043e635ddc613261aaf95217d9d4045f59d8def972c8252df72262d3192c33a1" == ps.PROMPT_SHA256
    assert ps.PROMPT_VERSION == "chon-mau-1" and ps.TOKENIZER_VERSION
    ps.check_prompt()


def test_pattern_selection_tokenizer():
    assert ps.tokenize("Người  lao\tđộng 06 85% động. sau:") == ["Người", "lao", "động", "06", "85%", "động.", "sau:"]
    nfd = unicodedata.normalize("NFD", "Người lao động")
    assert ps.tokenize(nfd) == ["Người", "lao", "động"] and ps.tokenize(nfd)[0] == unicodedata.normalize("NFC", nfd).split()[0]
    assert ps.tokenize("") == [] and ps.strip_end("sau:.;,") == "sau"


def test_pattern_selection_key_examples_user_text_and_gates():
    pe = _prompt_examples()
    assert set(pe) == {"Q1+Q2", "Q4", "Q5", "Q11", "khac"}, sorted(pe)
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
    # cổng 3 chạy trên khoảng THÔ: LLM không phủ "29" thì bị loại dù cụm Q6 có phủ
    bad = ps.run_gates(b, _q1([[9, 14]]), Q6_PHRASE)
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
    for cmp_text, op in (("tối đa", "<="), ("ít nhất", ">="), ("Tối thiểu", ">="), ("không thấp hơn", ">="), ("đúng", "=")):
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
    for q in ("Q9", "khong_quy_tac"):
        r = ps.run_gates(b, {"muc": [q1, {"mau": q}]})
        assert r["cong_truot"] == 1 and "không đi cùng" in r["ly_do"], q
    bads = [{"muc": []}, {"muc": [{"mau": "Q3"}]}, {"muc": [{"mau": "Q1", "o": {"A": [[3, 5]]}}]},  # thiếu X
            {"muc": [{"mau": "Q1", "o": {"A": [[3, 5]], "X": [[6, 6]], "W": [[3, 3]]}}]},  # ô lạ
            {"muc": [{"mau": "Q9", "o": {}}]}, {"muc": [{"mau": "khac", "o": {"A": [[3, 3]]}}]}, {"x": 1}, [], {"muc": [{"mau": "Q1", "o": {"A": [3, 5], "X": [[6, 6]]}}]}]
    for obj in bads:
        assert ps.run_gates(b, obj)["cong_truot"] == 1, obj
    assert ps.run_gates(b, "không phải json")["cong_truot"] == 1
    assert ps.run_gates(b, {"muc": [{"mau": "Q5", "o": {"X": [[6, 6]]}}]})["trang_thai"] == "ok"  # Q5 chỉ cần X


def test_pattern_selection_slotless_exempt_flag():
    b = _built("Chính sách", [], "Nhà nước thực hiện theo Điều 16 và khoản 1 Điều này.")
    for q in ("Q9", "khong_quy_tac"):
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
        assert (d / "system.txt").read_bytes() == ps.PROMPT_PATH.read_bytes()
        assert not (d / "schema.json").exists() and not (d / "out").exists()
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


if __name__ == "__main__":
    _harness.run(globals())
