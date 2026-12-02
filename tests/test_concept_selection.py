"""Test bước 1.7, phần mã tất định (src/concept_selection.py): chuẩn hoá, khoảng chữ, đợt, ứng viên, cổng, một đợt chạy với LLM và embedding GIẢ.
Không gọi LLM, không gọi mạng, không đọc data/processed (dùng dữ liệu tổng hợp); chỉ ghi vào thư mục tạm."""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I không tự thêm thư mục script
import _harness  # noqa: E402

import concept_selection as cs  # noqa: E402
import llm_client  # noqa: E402


class FakeEmb:
    """Embedding giả theo bảng chữ -> vector 2 chiều; chữ lạ không có vector (cosine bỏ qua)."""

    def __init__(self, table):
        self.table, self.fetched = table, []

    def ensure(self, texts):
        self.fetched.append(sorted(texts))

    def unit(self, text):
        v = self.table.get(text)
        if v is None:
            return None
        n = (v[0] ** 2 + v[1] ** 2) ** 0.5
        return [v[0] / n, v[1] / n]


class FakeClient:
    """Có `mode`, `sleep`, `ask` như llm_client.Client; trả lần lượt các đầu ra đã xếp sẵn, ghi lại chữ user đã nhận."""

    def __init__(self, outputs, mode="replay"):
        self.mode, self.outputs, self.sent = mode, list(outputs), []
        self.sleep = lambda s: None

    def ask(self, task, version, system, user, schema, role=None, validate=None, label=None, temperature=None):
        self.sent.append((task, version, user, temperature))
        out = self.outputs.pop(0)
        if isinstance(out, Exception):
            raise out
        try:
            validate(out)
        except ValueError as e:  # như Client.ask: đầu ra mới không qua cổng là InvalidOutput
            raise llm_client.InvalidOutput(str(e))
        return {"output": out, "usage": {"input_tokens": 100}}


def test_normalize_strips_template_words_at_both_ends():
    assert cs.normalize("người sử dụng lao động là chủ chính phải", "chu_the") == "người sử dụng lao động là chủ chính"
    assert cs.normalize("Nơi nào sử dụng người cai thầu hoặc người có vai trò trung gian tương tự thì", "dieu_kien") == \
        "nơi nào sử dụng người cai thầu hoặc người có vai trò trung gian tương tự"
    assert cs.normalize("phải bảo đảm việc họ tuân thủ,", "hanh_vi") == "bảo đảm việc họ tuân thủ"
    assert cs.normalize("được thỏa thuận trong hợp đồng", "cum_khac") == "thỏa thuận trong hợp đồng"
    assert cs.normalize("khi người lao động bị ốm", "dieu_kien") == "người lao động bị ốm"
    assert cs.normalize("khi nào", "hanh_vi") == "khi nào"  # "khi" chỉ bỏ ở ô điều kiện
    assert cs.normalize("trong thời hạn 06 tháng", "hanh_vi") == "trong thời hạn 06 tháng"  # "trong" giữ (nội dung)
    assert cs.normalize("phải thì", "hanh_vi") == ""  # rỗng thì bị bỏ ở spans_of
    assert cs.normalize("Hợp  đồnǵ", "chu_the") == cs.normalize("hợp đồnǵ", "chu_the")  # NFC và khoảng trắng


def row(ma, muc, chu_o):
    return {"ma_don_vi": ma, "muc": muc, "chu_o": chu_o}


def test_spans_of_picks_slots_by_name_and_numbers_addresses():
    r = row("D.D1.K1", [{"mau": "Q1"}, {"mau": "Q2"}, {"mau": "Q11"}, {"mau": "khac"}, {"mau": "khong_quy_tac"}],
            [{"o": {"A": ["người lao động"], "X": ["nghỉ việc"]}},
             {"o": {"A": ["người lao động"], "Y": ["phải báo trước"], "Z": ["khi ốm"]}},
             {"o": {"X": ["thời gian thử việc"], "cum_so_sanh": ["không quá"], "N": ["60"], "don_vi": ["ngày"]}},
             {"khoang": ["tiền thưởng", "06 tháng", "thì"]}, {}])
    spans, rong = cs.spans_of(r)
    got = {s.vi_tri: (s.loai, s.norm) for s in spans}
    assert got["D.D1.K1#0.A.0"] == ("chu_the", "người lao động") and got["D.D1.K1#0.X.0"] == ("hanh_vi", "nghỉ việc")
    assert got["D.D1.K1#1.Y.0"] == ("hanh_vi", "báo trước") and got["D.D1.K1#1.Z.0"] == ("dieu_kien", "ốm")
    assert got["D.D1.K1#2.X.0"][0] == "dai_luong"  # X của Q11 là đại lượng
    assert not any(".cum_so_sanh." in k or ".N." in k or ".don_vi." in k for k in got)  # số và toán tử không gắn khái niệm
    assert got["D.D1.K1#3.khoang.0"] == ("cum_khac", "tiền thưởng") and got["D.D1.K1#3.khoang.1"] == ("cum_khac", "06 tháng")
    assert "D.D1.K1#3.khoang.2" not in got and rong == 1  # "thì" chuẩn hoá ra rỗng


def test_lexical_ranks_by_shared_rare_words_and_never_sees_the_future():
    ids = ["người sử dụng lao động", "người lao động", "đơn phương chấm dứt hợp đồng lao động", "thỏa ước lao động tập thể"]
    lex = cs.Lexical(ids)
    top = lex.top("khi đơn phương chấm dứt hợp đồng lao động quy định tại", 8, 0.4)
    assert top and top[0][1] == "đơn phương chấm dứt hợp đồng lao động" and top[0][0] > 0.6
    assert all(s >= 0.4 for s, _ in top)
    # chữ "người lao động" ~ "người sử dụng lao động": TF-IDF phải giống thấp hơn độ trùng đơn 0,6 (không gộp vai ngược nhau một cách dễ dàng)
    s = dict((i, sc) for sc, i in lex.top("người lao động", 8, 0.0))
    assert s["người sử dụng lao động"] < 0.6
    assert cs.Lexical([]).top("bất kỳ", 8, 0.0) == []  # bộ rỗng (đợt đầu): không ứng viên


def test_candidates_union_of_lexical_and_embedding_capped_and_ordered():
    reg = {"người sử dụng lao động": {"chu_the"}, "người lao động": {"chu_the"}, "sa thải": {"trang_thai"},
           "bị xử lý kỷ luật sa thải": {"hanh_vi"}, "thỏa ước lao động tập thể": {"cum_khac"}}
    emb = FakeEmb({"sa thải": [1, 0], "bị xử lý kỷ luật sa thải": [0.9, 0.1], "người lao động": [0, 1], "người sử dụng lao động": [0.1, 1],
                   "thỏa ước lao động tập thể": [-1, 0.2], "kỷ luật sa thải": [1, 0.05]})
    snap = cs.Snapshot(reg, emb)
    c = snap.candidates("kỷ luật sa thải", "hanh_vi")
    assert "bị xử lý kỷ luật sa thải" in c and "sa thải" in c  # cả ứng viên chữ lẫn ứng viên nghĩa
    assert c[:1] == ["bị xử lý kỷ luật sa thải"] or c[:1] == ["sa thải"]
    assert len(c) <= cs.MAX_CANDIDATES and len(set(c)) == len(c)
    assert "thỏa ước lao động tập thể" not in c  # cosine embedding âm và không chung chữ
    big = {f"khái niệm {i}": {"hanh_vi"} for i in range(40)}
    emb2 = FakeEmb({**{k: [1, 0] for k in big}, "khái niệm": [1, 0]})
    assert len(cs.Snapshot(big, emb2).candidates("khái niệm", "hanh_vi")) <= cs.MAX_CANDIDATES


def test_gate_accepts_only_chon_list_of_ints_in_range():
    g = cs.make_gate([2, 0, 3])
    g({"chon": [0, 0, 3]})
    for bad in ({"chon": [1, 0]}, {"chon": [3, 0, 1]}, {"chon": [1, 1, 1]}, {"chon": [True, 0, 0]}, {"chon": [1.0, 0, 0]},
                {"chon": "1,0,0"}, {"chon": [1, 0, 0], "x": 1}, [1, 0, 0], {"kq": [1, 0, 0]}):
        try:
            g(bad)
        except ValueError:
            continue
        raise AssertionError(f"cổng phải bác {bad!r}")


def test_build_user_matches_card_format():
    u = cs.build_user("Người lao động có quyền.", [("chu_the", "người lao động", ["a", "b"]), ("hanh_vi", "nghỉ việc", ["c"])])
    assert u == "[don_vi] Người lao động có quyền.\n[cum 1, chu_the] người lao động\n  1. a\n  2. b\n[cum 2, hanh_vi] nghỉ việc\n  1. c\n"


def test_prompt_file_hash_matches_constant():
    cs.check_prompt()
    assert "{\"chon\"" in cs.prompt_text() and not cs.prompt_text().endswith("\n\n")


def make_parse():
    p = cs.Parse.__new__(cs.Parse)
    p.par = {"D.D1": "D.CI", "D.D1.K1": "D.D1", "D.D2": "D.CII.M1", "D.CII.M1": "D.CII", "D.D2.K1": "D.D2", "D.D3": "D.CII.M2", "D.CII.M2": "D.CII",
             "D.D3.K1": "D.D3", "D.D4": "D.CII", "D.D4.K1": "D.D4"}
    p.typ = {"D.CI": "chuong", "D.CII": "chuong", "D.CII.M1": "muc", "D.CII.M2": "muc"}
    p.num = {"D.CI": "I", "D.CII": "II", "D.CII.M1": "1", "D.CII.M2": "2"}
    p.text = {}
    p.line = {"D.D1.K1": 10, "D.D2.K1": 20, "D.D3.K1": 30, "D.D4.K1": 40, "D.D4": 39}
    return p


def test_waves_split_big_chuong_by_muc_and_keep_small_ones_whole():
    p = make_parse()

    def unit(ma, n):
        return ({"ma_don_vi": ma}, "", [cs.Span(f"{ma}#0.A.{k}", "chu_the", "x", "x") for k in range(n)])
    units = [unit("D.D1.K1", 5), unit("D.D2.K1", 150), unit("D.D3.K1", 100), unit("D.D4.K1", 10)]
    waves = cs.build_waves(units, p, threshold=200)  # Chương II có 260 khoảng và có Mục -> chia
    assert [w["ten"] for w in waves] == ["Chương I", "Chương II Mục 1", "Chương II Mục 2", "Chương II (ngoài Mục)"]
    assert [len(w["units"]) for w in waves] == [1, 1, 1, 1]
    small = cs.build_waves(units, p, threshold=1000)  # dưới ngưỡng: mỗi Chương một đợt
    assert [w["ten"] for w in small] == ["Chương I", "Chương II"] and len(small[1]["units"]) == 3


def span(vi, loai, raw, norm=None):
    return cs.Span(vi, loai, raw, norm if norm is not None else cs.normalize(raw, loai))


def test_run_one_wave_exact_new_llm_choice_and_rejected_chunk():
    reg = {"người lao động": {"chu_the"}, "đơn phương chấm dứt hợp đồng lao động": {"hanh_vi"}}
    emb = FakeEmb({"người lao động": [1, 0], "đơn phương chấm dứt hợp đồng lao động": [0, 1], "đơn phương chấm dứt hợp đồng": [0.1, 1],
                   "tiền thưởng bình quân": [-1, -1]})
    snap = cs.Snapshot(reg, emb)
    spans = [span("D.D5.K1#0.A.0", "chu_the", "Người lao động"),  # khớp nguyên chữ sau chuẩn hoá
             span("D.D5.K1#0.X.0", "hanh_vi", "đơn phương chấm dứt hợp đồng"),  # có ứng viên: LLM chọn 1
             span("D.D5.K1#0.Z.0", "dieu_kien", "tiền thưởng bình quân")]  # không ứng viên: tự mới
    units = [({"ma_don_vi": "D.D5.K1"}, "Chữ đơn vị.", spans)]
    links, tasks = cs.plan_wave(units, snap)
    assert links["D.D5.K1#0.A.0"] == ("người lao động", "exact", "chu_the") and links["D.D5.K1#0.Z.0"][1] == "moi"
    assert len(tasks) == 1 and [it.spans[0].vi_tri for it in tasks[0][2]] == ["D.D5.K1#0.X.0"]
    assert tasks[0][2][0].cands[0] == "đơn phương chấm dứt hợp đồng lao động"
    client = FakeClient([{"chon": [1]}])
    merges = []
    rejected, dung, tokens = cs.apply_results(links, tasks, cs.execute(client, "SYS", tasks, 1), merges)
    assert not rejected and dung is None and tokens == [100]
    assert [m[:4] for m in merges] == [("đơn phương chấm dứt hợp đồng", "hanh_vi", "đơn phương chấm dứt hợp đồng lao động", 1)] and merges[0][6] in ("L", "E", "LE")
    assert links["D.D5.K1#0.X.0"] == ("đơn phương chấm dứt hợp đồng lao động", "llm", "hanh_vi")
    assert client.sent[0][1] == cs.PROMPT_VERSION and client.sent[0][3] == 0  # temperature = 0
    # chọn 0 -> khái niệm mới mang mã là mặt chữ chuẩn hoá
    links2, tasks2 = cs.plan_wave(units, snap)
    cs.apply_results(links2, tasks2, cs.execute(FakeClient([{"chon": [0]}]), "SYS", tasks2, 1))
    assert links2["D.D5.K1#0.X.0"] == ("đơn phương chấm dứt hợp đồng", "moi", "hanh_vi")
    # trượt cổng: lời gọi bị từ chối, khoảng KHÔNG có link, không hỏi lại
    links3, tasks3 = cs.plan_wave(units, snap)
    bad = FakeClient([{"chon": [9]}])
    rejected3, dung3, _ = cs.apply_results(links3, tasks3, cs.execute(bad, "SYS", tasks3, 1))
    assert len(rejected3) == 1 and "trượt cổng" in rejected3[0][1] and "D.D5.K1#0.X.0" not in links3 and len(bad.sent) == 1


def test_duplicate_spans_in_one_unit_asked_once_and_answer_copied():
    reg = {"người lao động": {"chu_the"}, "đơn phương chấm dứt hợp đồng lao động": {"hanh_vi"}}
    emb = FakeEmb({"người lao động": [1, 0], "đơn phương chấm dứt hợp đồng lao động": [0, 1], "đơn phương chấm dứt hợp đồng": [0.1, 1]})
    spans = [span("D.D7#0.X.0", "hanh_vi", "đơn phương chấm dứt hợp đồng"), span("D.D7#1.Y.0", "hanh_vi", "Phải đơn phương chấm dứt hợp đồng"),
             span("D.D7#1.A.0", "chu_the", "người lao động")]
    units = [({"ma_don_vi": "D.D7"}, "t", spans)]
    links, tasks = cs.plan_wave(units, cs.Snapshot(reg, emb))
    assert len(tasks[0][2]) == 1 and len(tasks[0][2][0].spans) == 2  # ba khoảng, hai trùng nhau: một cụm hỏi
    c = FakeClient([{"chon": [1]}])
    cs.apply_results(links, tasks, cs.execute(c, "S", tasks, 1))
    assert c.sent[0][2].count("[cum ") == 1
    assert links["D.D7#0.X.0"] == links["D.D7#1.Y.0"] == ("đơn phương chấm dứt hợp đồng lao động", "llm", "hanh_vi") and len(links) == 3


def test_trailing_la_only_stripped_for_thuat_ngu():
    assert cs.normalize("Người lao động là", "thuat_ngu") == "người lao động"
    assert cs.normalize("người lao động là", "chu_the") == "người lao động là"


def test_non_json_is_asked_again_then_route_error_stops_the_wave():
    reg = {"a b": {"hanh_vi"}}
    emb = FakeEmb({"a b": [1, 0], "a b c": [1, 0.1]})
    units = [({"ma_don_vi": "D.D6.K1"}, "t", [span("D.D6.K1#0.X.0", "hanh_vi", "a b c")])]
    links, tasks = cs.plan_wave(units, cs.Snapshot(reg, emb))
    rej = llm_client.OutputRejected("không phải JSON", {"stop_reason": "end_turn"})
    c = FakeClient([rej, {"chon": [1]}])
    assert cs.apply_results(links, tasks, cs.execute(c, "S", tasks, 1))[1] is None and len(c.sent) == 2  # hỏi lại một lần, lần hai qua
    links, tasks = cs.plan_wave(units, cs.Snapshot(reg, emb))
    cut = llm_client.OutputRejected("cụt", {"stop_reason": "max_tokens"})
    c2 = FakeClient([cut, {"chon": [1]}])
    rejected, dung, _ = cs.apply_results(links, tasks, cs.execute(c2, "S", tasks, 1))
    assert len(rejected) == 1 and len(c2.sent) == 1  # cụt thì không hỏi lại
    links, tasks = cs.plan_wave(units, cs.Snapshot(reg, emb))
    rejected, dung, _ = cs.apply_results(links, tasks, cs.execute(FakeClient([llm_client.LLMError("API lỗi 500")]), "S", tasks, 1))
    assert dung and "500" in dung and "D.D6.K1#0.X.0" not in links  # lỗi tuyến: đợt dừng, chưa ghi


def test_embeddings_cache_roundtrip_fetches_only_missing():
    with tempfile.TemporaryDirectory() as t:
        calls = []

        def fetch(texts):
            calls.append(list(texts))
            return [[float(len(x)), 1.0] for x in texts]
        e = cs.Embeddings(Path(t) / "e.json.gz", fetch)
        assert e.ensure({"ab", "abc"}) == 2 and calls == [["ab", "abc"]]
        e2 = cs.Embeddings(Path(t) / "e.json.gz", fetch)  # đọc lại từ cache
        assert e2.ensure({"ab", "abc"}) == 0 and e2.ensure({"abc", "abcd"}) == 1 and calls[-1] == ["abcd"]
        u = e2.unit("ab")
        assert abs(sum(x * x for x in u) - 1.0) < 1e-9 and e2.unit("chưa có") is None


def test_nhom_hinh_chu_on_cases_from_labeled_rows():
    f = cs.nhom_hinh_chu
    assert f("bị quấy rối tình dục tại nơi làm việc", "quấy rối tình dục tại nơi làm việc") == "A_func"  # #07 chữ thừa "bị"
    assert f("quyền đơn phương chấm dứt hợp đồng lao động", "đơn phương chấm dứt hợp đồng lao động") == "A_func"  # #05 "quyền" do mẫu Q1 mang
    assert f("đối với hợp đồng lao động không xác định thời hạn", "hợp đồng lao động không xác định thời hạn") == "A_func"  # cụm hai từ "đối với"
    assert f("tổ chức đình công", "đình công") == "A_nd"  # #02 "tổ chức" là chữ có nội dung
    assert f("người lao động việt nam", "người lao động") == "A_nd"  # #16 hẹp hơn
    assert f("báo trước", "cần báo trước") == "B" and f("người", "người lao động") == "B"
    assert f("các bên", "hai bên") == "C" and f("trả đủ tiền lương", "người sử dụng lao động trả lương") == "C"
    # hai phần chữ thừa mỗi phần tự ghép: "đối" ở một bên và "với" ở bên kia không thành "đối với"
    assert f("đối a với", "a") == "A_nd" and f("đối với a theo", "a") == "A_func"
    # theo RANH GIỚI TỪ, không phải chuỗi con: "lao độn" là chuỗi con của "lao động" nhưng không nằm trọn theo từ; hai chữ bằng nhau không là A hay B
    assert f("lao độn", "lao động") == "C" and f("a b", "a b") == "C" and f("động", "người lao động") == "B"


def test_quyet_dinh_loc_keeps_a_func_and_b_drops_a_nd_and_c_and_never_touches_cum_khac():
    q = cs.quyet_dinh_loc
    assert q("khi đình công", "hanh_vi", "đình công") == (True, "A_func")
    assert q("tổ chức đình công", "hanh_vi", "đình công") == (False, "A_nd")
    assert q("báo trước", "hanh_vi", "cần báo trước") == (True, "B")
    assert q("các bên", "chu_the", "hai bên") == (False, "C")
    assert q("tổ chức đình công", "cum_khac", "đình công") == (True, None)  # [THÊM 2]


def test_loc_gop_only_rewrites_rejected_llm_rows_and_is_idempotent():
    sp = {"D.1#0.A.0": cs.Span("D.1#0.A.0", "chu_the", "x", "người lao động"),
          "D.1#0.X.0": cs.Span("D.1#0.X.0", "hanh_vi", "x", "tổ chức đình công"),
          "D.1#0.X.1": cs.Span("D.1#0.X.1", "hanh_vi", "x", "khi đình công"),
          "D.1#0.Z.0": cs.Span("D.1#0.Z.0", "dieu_kien", "x", "trong trường hợp"),
          "D.1#1.khoang.0": cs.Span("D.1#1.khoang.0", "cum_khac", "x", "tổ chức đình công"),
          "D.1#0.Y.0": cs.Span("D.1#0.Y.0", "hanh_vi", "x", "các bên")}
    out = [{"vi_tri": "D.1#0.A.0", "khai_niem": "người lao động", "cach": "exact"},
           {"vi_tri": "D.1#0.X.0", "khai_niem": "đình công", "cach": "llm"},  # A_nd: bác
           {"vi_tri": "D.1#0.X.1", "khai_niem": "đình công", "cach": "llm"},  # A_func: giữ
           {"vi_tri": "D.1#0.Z.0", "khai_niem": "trong trường hợp", "cach": "moi"},
           {"vi_tri": "D.1#1.khoang.0", "khai_niem": "đình công", "cach": "llm"},  # cum_khac: không động tới
           {"vi_tri": "D.1#0.Y.0", "khai_niem": "hai bên", "cach": "llm"}]  # C: bác
    new, dem = cs.loc_gop(out, sp)
    assert [r["vi_tri"] for r in new] == [r["vi_tri"] for r in out]
    assert new[1] == {"vi_tri": "D.1#0.X.0", "khai_niem": "tổ chức đình công", "cach": "loc"}
    assert new[5] == {"vi_tri": "D.1#0.Y.0", "khai_niem": "các bên", "cach": "loc"}
    assert new[0] == out[0] and new[2] == out[2] and new[3] == out[3] and new[4] == out[4]  # exact, llm giữ, moi, cum_khac không đổi
    assert dem == {("A_nd", "bac"): 1, ("A_func", "giu"): 1, (None, "giu"): 1, ("C", "bac"): 1}
    assert not any(r["cach"] == "loc" and sp[r["vi_tri"]].loai == "cum_khac" for r in new)
    new2, dem2 = cs.loc_gop(new, sp)  # chạy lần hai: dòng loc không còn là llm nên không đổi thêm
    assert new2 == new and sum(dem2.values()) == 2  # chỉ còn hai dòng llm (một giữ, một cum_khac)


def test_quyet_dinh_loc_rejects_merge_that_changes_number_sequence():
    q = cs.quyet_dinh_loc
    assert q("theo quy định tại điều 193", "dieu_kien", "theo quy định tại điều 189") == (False, "so_lech")  # D192.K2.a#0 X.1 (A99 vòng 1 mục 6)
    assert q("theo quy định tại điều 193", "dieu_kien", "quy định tại điều 193") == (True, "A_func")  # cùng dãy chữ số: vẫn theo hình chữ
    assert q("điều 5", "cum_khac", "điều 6") == (True, None)  # cum_khac vẫn không lọc
    assert q("khi đình công", "hanh_vi", "đình công") == (True, "A_func")  # không có số ở cả hai: hành vi cũ giữ nguyên


if __name__ == "__main__":
    _harness.run(globals())
