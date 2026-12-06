"""Test công cụ gắn nhãn loại tri thức (utils/gan_nhan_tri_thuc.py) trên file BỊA trong thư mục tạm. Kiểm: chỉ mở câu dev, lưu bền và xoá nhãn, từ chối nhãn
sai và câu ngoài danh sách, từ chối đường dẫn trong repo, tập lần 2 tất định, gộp nhãn vào bản sao gold, độ trùng hai lần, không có chữ gold trong file nhãn.
KHÔNG đọc gold thật. Không mạng ngoài 127.0.0.1, không LLM."""
import json
import sys
import tempfile
import threading
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I không tự thêm thư mục script
import _harness  # noqa: E402

sys.path.insert(0, str(_harness.ROOT / "utils"))
import gan_nhan_tri_thuc as gn  # noqa: E402

SECRET = "XANHTIM_KHONG_DUOC_GHI"


def world(n_dev=5):
    d = Path(tempfile.mkdtemp())
    mids = [f"c{i}" for i in range(n_dev)] + ["test0"]
    gold = [{"mid": m, "nhan_neu_ap_BLLD2019": "đúng", "can_cu_BLLD2019_tuong_ung": [] if i == 1 else ["BLLD_45-2019.D10"], "pham_vi_neu_ap_BLLD2019": "A",
             "loai": "x", "ghi_chu": SECRET} for i, m in enumerate(mids)]
    inp = [{"mid": m, "tinh_huong": f"{SECRET} tình huống {m}", "menh_de": f"mệnh đề {m}", "ngay_hoi": "2022-01-01"} for m in mids]
    for name, rows in (("dap_an.jsonl", gold), ("eval_input.jsonl", inp)):
        (d / name).write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    (d / "chia.json").write_text(json.dumps({"dev": mids[:-1], "test": ["test0"]}), encoding="utf-8")
    return d


def app_of(d, lan=1):
    items = gn.load_items(d / "eval_input.jsonl", d / "dap_an.jsonl", d / "chia.json")
    return gn.App(items, gn.files(d / "dap_an.jsonl", lan), lan, units=gn.UnitText())


def test_only_dev_items_and_fields():
    d = world()
    items = gn.load_items(d / "eval_input.jsonl", d / "dap_an.jsonl", d / "chia.json")
    assert [i["mid"] for i in items] == [f"c{i}" for i in range(5)]
    assert items[0]["nhan_gold"] == "đúng" and items[0]["can_cu"] == ["BLLD_45-2019.D10"] and items[1]["can_cu"] == []


def test_label_persist_undo_and_reject():
    d = world()
    a = app_of(d)
    assert a.set_label("c0", "quy_tac") == {"ok": True} and a.set_label("c0", "so_tinh") == {"ok": True}
    assert a.set_label("c1", "khong_co_nhan_nay").get("loi") and a.set_label("test0", "quy_tac").get("loi") and a.set_label("zzz", "quy_tac").get("loi")
    assert app_of(d).labels == {"c0": "so_tinh"}  # đọc lại từ đĩa, dòng sau thắng
    assert a.set_label("c0", None) == {"ok": True} and app_of(d).labels == {}
    assert a.set_label("c2", "hieu_luc") == {"ok": True} and a.first_open() == 0 and a.item(0)["da_gan"] == 1


def test_label_file_has_no_gold_text():
    d = world()
    a = app_of(d)
    a.set_label("c0", "quy_tac")
    a.set_label("c1", "luat_khong_noi")
    txt = gn.files(d / "dap_an.jsonl", 1).read_text(encoding="utf-8")
    assert SECRET not in txt and all(set(json.loads(l)) == {"mid", "nhan"} for l in txt.splitlines())


def test_lan2_indices_deterministic_and_even():
    ix = gn.lan2_indices(110)
    assert len(ix) == 30 and ix == gn.lan2_indices(110) and ix == sorted(set(ix)) and ix[0] == 0 and ix[-1] < 110
    assert gn.lan2_indices(7) == list(range(7))


def test_lan2_hides_old_label_and_uses_own_file():
    d = world(60)
    a1 = app_of(d, 1)
    a1.set_label("c0", "quy_tac")
    a2 = app_of(d, 2)
    assert a2.n() == 30 and a2.item(0)["nhan"] is None and gn.files(d / "dap_an.jsonl", 2).name.endswith("lan2.jsonl")


def test_http_roundtrip():
    d = world()
    a = app_of(d)
    srv = ThreadingHTTPServer(("127.0.0.1", 0), gn.make_handler(a))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    try:
        page = urllib.request.urlopen(base + "/").read().decode("utf-8")
        assert "Gắn nhãn loại tri thức" in page and "quy_tac" in page
        it = json.loads(urllib.request.urlopen(base + "/api/item?i=0").read().decode("utf-8"))
        assert it["mid"] == "c0" and it["n"] == 5 and it["nhan_gold"] == "đúng"
        req = urllib.request.Request(base + "/api/nhan", data=json.dumps({"mid": "c0", "nhan": "dinh_nghia"}).encode("utf-8"), headers={"Content-Type": "application/json"})
        assert json.loads(urllib.request.urlopen(req).read().decode("utf-8")) == {"ok": True}
        assert app_of(d).labels == {"c0": "dinh_nghia"}
        assert json.loads(urllib.request.urlopen(base + "/api/item?i=99").read().decode("utf-8")) == {"xong": True}
    finally:
        srv.shutdown()


def test_find_files_by_name_and_errors():
    import os
    root = Path(tempfile.mkdtemp())
    (root / "W").mkdir()
    (root / "W" / "eval_input.jsonl").write_text("{}\n", encoding="utf-8")
    (root / "dap_an.jsonl").write_text("{}\n", encoding="utf-8")
    (root / "chia_dev_test.json").write_text("{}", encoding="utf-8")
    ns = type("A", (), {"thu_muc": str(root), "dau_vao": None, "dap_an": None, "chia": None})
    P = gn.resolve_paths(ns)
    assert P["dau_vao"] == root / "W" / "eval_input.jsonl" and P["dap_an"] == root / "dap_an.jsonl" and P["chia"] == root / "chia_dev_test.json"
    (root / "W2").mkdir()
    (root / "W2" / "eval_input.jsonl").write_text("{}\n", encoding="utf-8")
    try:
        gn.resolve_paths(ns)
        raise AssertionError("phải báo nhiều bản")
    except ValueError as e:
        assert "nhiều bản" in str(e)
    ns2 = type("A", (), {"thu_muc": None, "dau_vao": None, "dap_an": None, "chia": None})
    old = os.environ.pop("KLTN_HELDOUT_DIR", None)  # test không được đụng thư mục giấu thật
    try:
        gn.resolve_paths(ns2)
        raise AssertionError("phải báo thiếu thư mục")
    except ValueError as e:
        assert "KLTN_HELDOUT_DIR" in str(e)
    finally:
        if old is not None:
            os.environ["KLTN_HELDOUT_DIR"] = old


def test_refuse_paths_inside_repo():
    rd = _harness.ROOT / "README.md"
    ns = type("A", (), {"dau_vao": rd, "dap_an": rd, "chia": rd, "thu_muc": None, "bo_nhan": "bld2019", "lan": 1, "cong": 0})
    assert gn.cmd_gan(ns) == 2
    assert gn.cmd_xuat(type("A", (), {"dap_an": rd, "chia": rd, "thu_muc": None, "ghi_de": False})) == 2


def test_xuat_merge_counts_and_agreement():
    d = world(6)
    a = app_of(d)
    for i, k in enumerate(["quy_tac", "quy_tac", "so_tinh", "dinh_nghia", "quy_tac"]):
        a.set_label(f"c{i}", k)
    a2 = app_of(d, 2)
    a2.set_label("c0", "quy_tac")
    a2.set_label("c2", "hieu_luc")
    ns = type("A", (), {"dap_an": d / "dap_an.jsonl", "chia": d / "chia.json", "thu_muc": None, "ghi_de": False})
    assert gn.cmd_xuat(ns) == 0
    out = [json.loads(l) for l in (d / "dap_an_co_nhan.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(out) == 7 and out[0]["loai_tri_thuc"] == "quy_tac" and out[2]["loai_tri_thuc"] == "so_tinh" and "loai_tri_thuc" not in out[5] and "loai_tri_thuc" not in out[6]
    assert gn.cmd_xuat(ns) == 2  # từ chối ghi đè
    ns.ghi_de = True
    assert gn.cmd_xuat(ns) == 0


def test_merged_gold_is_accepted_by_scorer():
    import question_answering_score as sc
    d = world(6)
    a = app_of(d)
    for i in range(6):
        a.set_label(f"c{i}", gn.KEYS[i % 8])
    gn.cmd_xuat(type("A", (), {"dap_an": d / "dap_an.jsonl", "chia": d / "chia.json", "thu_muc": None, "ghi_de": False}))
    gold = sc.prepare_gold(sc.read_jsonl(d / "dap_an_co_nhan.jsonl"), "bld2019")
    assert gold["c0"]["_lt"] == "quy_tac" and gold["c5"]["_lt"] == "hieu_luc"


_harness.run(globals())
