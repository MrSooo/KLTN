"""Test bộ chấm hỏi đáp (utils/question_answering_score.py) trên file BỊA trong thư mục tạm và KB giả. Kiểm số tổng, ánh xạ nhãn, quy tầng,
từ chối đường dẫn trong repo, không rò chuỗi nhạy cảm. KHÔNG báo độ chính xác thật (AGENT_RULES 8.5). Không mạng, không LLM."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I không tự thêm thư mục script
import _harness  # noqa: E402

ROOT = _harness.ROOT
sys.path.insert(0, str(ROOT / "utils"))
import question_answering_score as sc  # noqa: E402

SECRET = "XANHTIM_KHONG_DUOC_IN"
ATOMS = {"nguoi_lao_dong": SECRET, "lam_viec": SECRET, "nghi": SECRET, "nguoi_su_dung": SECRET, "tra_luong": SECRET, "su_dung_lao_dong": SECRET,
         "vi_pham_ca_nhan": SECRET}
ROWS = [
    ("BLLD_45-2019.D10.K1", "duoc(S,nguoi_lao_dong,lam_viec)", ["tinh_huong(S)"]),
    ("BLLD_45-2019.D12", "cam(S,nguoi_lao_dong,lam_viec)", ["tinh_huong(S)", "dk(S,vi_pham_ca_nhan)"]),
    ("BLLD_45-2019.D20", "phai(S,nguoi_su_dung,tra_luong)", ["tinh_huong(S)", "thuc_hien(S,nguoi_su_dung,su_dung_lao_dong)"]),
]
M = [f"{SECRET}_{i}" for i in range(1, 8)]
PV_A, PV_B, PV_C = "chỉ luật A", "cần văn bản hướng dẫn", "ngoài kho"


def grow(mid, nhan, cc, pv, lo, khop=True, **over):
    """Dòng gold bịa với ĐÚNG tên khoá thật. Bộ bld2019 = (nhan, cc, pv); bộ theo_ngay mặc định giống, ghi đè bằng over."""
    r = {"mid": mid, "nhan_dung": nhan, "can_cu_dung": cc, "pham_vi": pv, "loai": lo,
         "luat_hieu_luc_ngay_hoi": SECRET, "nhan_neu_ap_BLLD2019": nhan, "pham_vi_neu_ap_BLLD2019": pv,
         "can_cu_BLLD2019_tuong_ung": cc, "khop_luat_su": khop, "ma_cau_hoi": SECRET, "nguon_url": SECRET, "ghi_chu": SECRET}
    r.update(over)
    return r


D10, D12, D20 = ["BLLD_45-2019.D10"], ["BLLD_45-2019.D12"], ["BLLD_45-2019.D20"]
GOLD = [
    grow(M[0], "đúng", D10, PV_A, "mot_buoc"),
    grow(M[1], "sai", D10, PV_A, "ngoai_le", khop=False),
    grow(M[2], "không đủ căn cứ", D20, PV_B, "con_so"),
    grow(M[3], "đúng", D10, PV_A, "ngay", khop=False),
    grow(M[4], "sai", D10, PV_C, "mot_buoc"),
    grow(M[5], "đúng", D10, PV_A, "mot_buoc"),
    grow(M[6], "đúng", D12, PV_A, "nhieu_buoc", khop=False),
]


def make_kb(d):
    d = Path(d)
    (d / "scasp_BLLD_45-2019.pl").write_text("% KB giả\n", encoding="utf-8")
    (d / "scasp_atoms_BLLD_45-2019.jsonl").write_text("\n".join(json.dumps({"atom": a, "khai_niem": t}) for a, t in ATOMS.items()) + "\n", encoding="utf-8")
    (d / "scasp_clauses_BLLD_45-2019.jsonl").write_text("\n".join(json.dumps({"ma_luat": [m], "don_vi": m, "dau": h, "than": b}) for m, h, b in ROWS) + "\n", encoding="utf-8")
    return d


def trace(a_atoms, dau_khop):
    return {"op": "duoc", "A": "nguoi_lao_dong", "X": "lam_viec", "b1a": "m1", "ung_vien_A": {f"a{i}": {"atom": a, "chu": SECRET, "don_vi": []} for i, a in enumerate(a_atoms)},
            "ung_vien_X": {}, "dau_khop": dau_khop, "can_cu": [], "ly_do": ""}


def write_world(tmp, runs, gold=None):
    """Ghi file đáp án, KB giả, 3 file pred (mỗi lần: {mid: (nhan, ly_do)}), traces dùng chung. Trả (dap_an, kb, [pred])."""
    tmp = Path(tmp)
    (tmp / "traces").mkdir()
    dap = tmp / "dap_an.jsonl"
    dap.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in (gold or GOLD)) + "\n", encoding="utf-8")
    tr = {M[1]: trace(["nguoi_lao_dong"], ["BLLD_45-2019.D10.K1"]),  # có atom gold, đầu khớp gold -> KB
          M[2]: trace(["nghi"], []),  # không atom gold -> tim_ung_vien
          M[6]: trace(["nguoi_lao_dong"], ["BLLD_45-2019.D10.K1"])}  # có atom gold, đầu không giao -> dich_cau_hoi
    for m, t in tr.items():
        (tmp / "traces" / f"{m}.json").write_text(json.dumps(t), encoding="utf-8")
    preds = []
    for i, run in enumerate(runs, 1):
        f = tmp / f"eval_pred_lan{i}.jsonl"
        f.write_text("\n".join(json.dumps({"mid": m, "nhan": n, "can_cu": CAN_CU.get(m, []), "ly_do": ly, "lan": i, "trace": f"traces/{m}.json"}) for m, (n, ly) in run.items()) + "\n", encoding="utf-8")
        preds.append(f)
    return dap, make_kb(tmp / "kb") if (tmp / "kb").mkdir() is None else None, preds


CAN_CU = {M[0]: ["BLLD_45-2019.D10.K1"], M[6]: ["BLLD_45-2019"]}  # M0: dưới căn cứ gold D10; M6: ở TỔ TIÊN của căn cứ gold D10 (khớp hai chiều); còn lại không có can_cu
RUN1 = {M[0]: ("ket_luan_duoc", ""), M[1]: ("chua_du_can_cu", ""), M[2]: ("bi_bac", ""), M[3]: ("khong_tra_loi", "xung_dot"),
        M[4]: ("loi", f"cong_b1b:{SECRET}"), M[6]: ("bi_bac", "")}  # M[5] thiếu hàng
RUN2 = {**RUN1, M[3]: ("ket_luan_duoc", "")}
RUN3 = {**RUN2, M[5]: ("ket_luan_duoc", "")}


def cli(*args):
    r = subprocess.run([sys.executable, "-X", "utf8", "-I", str(ROOT / "utils" / "question_answering_score.py"), *map(str, args)], capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout, r.stderr


def test_label_mapping_and_unit_prefix():
    assert sc.MAP == {"ket_luan_duoc": "đúng", "bi_bac": "sai", "chua_du_can_cu": "không đủ căn cứ"}
    assert sc.unit_match("BLLD_45-2019.D10", "BLLD_45-2019.D10") and sc.unit_match("BLLD_45-2019.D10", "BLLD_45-2019.D10.K2.a")
    assert not sc.unit_match("BLLD_45-2019.D1", "BLLD_45-2019.D10.K1") and not sc.unit_match("BLLD_45-2019.D10.K1", "BLLD_45-2019.D10")


def test_totals_hand_computed_and_no_leak():
    tmp = tempfile.mkdtemp()
    dap, kb, preds = write_world(tmp, [RUN1])
    rc, out, err = cli("--pred", preds[0], "--dap-an", dap, "--kb-dir", kb)
    assert rc == 0, err
    assert SECRET not in out and SECRET not in err, "rò chuỗi nhạy cảm"
    # 7 câu; trả lời M0,M1,M2,M6 = 4; chưa trả lời M3,M4,M5
    assert "số câu: 7; đã trả lời: 4; độ phủ chung: 4/7" in out, out
    assert f"phủ pham_vi={PV_A}: 3/5" in out and f"phủ pham_vi={PV_B}: 1/1" in out and f"phủ pham_vi={PV_C}: 0/1" in out, out
    assert "độ đúng nghiêm chung: 1/7" in out, out  # chỉ M0 đúng
    assert "độ đúng nghiêm loai=mot_buoc: 1/3" in out and f"độ đúng nghiêm pham_vi={PV_A}: 1/5" in out, out
    assert "RIÊNG ô gold sai -> hệ thống chua_du_can_cu: 1" in out, out  # M1
    # hàng "đúng": ket_luan_duoc 1, bi_bac 1 (M6), chua_du 0, chưa trả lời 3? M0,M3,M5,M6 -> đúng gồm 4 câu: 1,1,0,2
    line = [l for l in out.splitlines() if l.startswith("    đúng ")][0].split()
    assert line[1:] == ["1", "1", "0", "2"], line
    line = [l for l in out.splitlines() if l.startswith("    sai ")][0].split()
    assert line[1:] == ["0", "0", "1", "1"], line
    assert "xung_dot=1" in out and "thieu_pred" in out and "cong_b1b: 1" in out, out
    assert "một lần chạy: chưa có khoảng nhiễu" in out


def test_grounded_metric_two_way_and_stages():
    """A96: độ đúng CÓ CĂN CỨ. RUN1: chỉ M0 đúng nhãn và có can_cu dưới căn cứ gold; M6 sai nhãn nhưng can_cu ở tổ tiên (vẫn tính là có căn cứ trên đơn vị gold)."""
    assert sc.rel_match("BLLD_45-2019.D10", "BLLD_45-2019.D10.K1.a") and sc.rel_match("BLLD_45-2019.D10.K1", "BLLD_45-2019.D10")
    assert not sc.rel_match("BLLD_45-2019.D1", "BLLD_45-2019.D10") and not sc.grounded_any(["BLLD_45-2019.D10"], [])
    tmp = tempfile.mkdtemp()
    dap, kb, preds = write_world(tmp, [RUN1])
    rc, out, err = cli("--pred", preds[0], "--dap-an", dap, "--kb-dir", kb)
    assert rc == 0, err
    assert "độ đúng CÓ CĂN CỨ (nhãn trùng gold và can_cu khớp căn cứ gold hai chiều): 1/7" in out, out
    assert "đã trả lời: có căn cứ trên đơn vị gold 2, không có căn cứ trên đơn vị gold 2" in out, out  # M0, M6 có; M1, M2 không
    assert "S0 căn cứ rỗng 0; S1a" in out and SECRET not in out, out
    assert "(7) PHỄU cơ giới cho câu có căn cứ gold nằm trong KB" in out and "F4_toi_don_vi_gold=" in out, out  # A99


def test_one_way_column_added_beside_two_way():
    """A100: S1a một chiều (mệnh đề ở tổ tiên không tính) và F1 tách F1a/F1b là cột THÊM; (6), (7) và S1a hai chiều không đổi.
    M1 có căn cứ gold D10.K1.a mà KB chỉ có mệnh đề ở tổ tiên D10.K1: hai chiều có, một chiều không, và gold_atoms rỗng nên F1a."""
    tmp = tempfile.mkdtemp()
    gold = [GOLD[0], grow(M[1], "sai", ["BLLD_45-2019.D10.K1.a"], PV_A, "mot_buoc")]
    dap, kb, preds = write_world(tmp, [{M[0]: ("ket_luan_duoc", ""), M[1]: ("chua_du_can_cu", "")}], gold=gold)
    rc, out, err = cli("--pred", preds[0], "--dap-an", dap, "--kb-dir", kb)
    assert rc == 0, err
    assert SECRET not in out and SECRET not in err
    assert "(9) CỘT MỘT CHIỀU" in out and "1/2 = 50.0% câu có căn cứ gold, so S1a hai chiều 0" in out, out
    assert "F1a đơn vị gold (hay con) không có mệnh đề nào, nên không phải lỗi lấy ứng viên 1; F1b ứng viên thiếu thật 0" in out, out
    assert "S0 căn cứ rỗng 0; S1a căn cứ có nhưng KB không có mệnh đề ở đơn vị đó (hay tổ tiên/con) 0; còn lại 2" in out, out
    assert "F1_ung_vien_thieu=1" in out and "độ đúng CÓ CĂN CỨ (nhãn trùng gold và can_cu khớp căn cứ gold hai chiều)" in out, out


def test_tier_attribution():
    tmp = tempfile.mkdtemp()
    dap, kb, preds = write_world(tmp, [RUN1])
    rc, out, err = cli("--pred", preds[0], "--dap-an", dap, "--kb-dir", kb)
    assert rc == 0, err
    assert "quy lỗi về tầng cho 3 câu" in out, out
    for t in ("tim_ung_vien: 1", "dich_cau_hoi: 1", "KB: 1", "ngoai_BLLD2019_khong_can_cu: 0", "khac: 0"):
        assert t in out, (t, out)


def test_three_runs_mean_and_spread_and_flips():
    tmp = tempfile.mkdtemp()
    dap, kb, preds = write_world(tmp, [RUN1, RUN2, RUN3])
    rc, out, err = cli(*sum((["--pred", p] for p in preds), []), "--dap-an", dap, "--kb-dir", kb)
    assert rc == 0, err
    assert SECRET not in out and SECRET not in err
    assert "lần 1: độ đúng nghiêm 1/7" in out and "lần 2: độ đúng nghiêm 2/7" in out and "lần 3: độ đúng nghiêm 3/7" in out, out
    assert "trung bình: 28.6%" in out and "(cao nhất trừ thấp nhất): 28.6 điểm" in out, out
    assert "số câu đổi nhãn giữa các lần: 2/7" in out, out  # M3 và M5


def test_chia_filter():
    tmp = tempfile.mkdtemp()
    dap, kb, preds = write_world(tmp, [RUN1])
    chia = Path(tmp) / "chia_dev_test.json"
    chia.write_text(json.dumps({"dev": [M[0], M[1]], "test": M[2:]}), encoding="utf-8")
    rc, out, err = cli("--pred", preds[0], "--dap-an", dap, "--chia", chia, "--tap", "dev", "--kb-dir", kb)
    assert rc == 0 and "số câu: 2; đã trả lời: 2" in out and "độ đúng nghiêm chung: 1/2" in out, (out, err)


def test_refuse_paths_inside_repo():
    tmp = tempfile.mkdtemp()
    dap, kb, preds = write_world(tmp, [RUN1])
    inside = ROOT / "README.md"
    rc, out, err = cli("--pred", preds[0], "--dap-an", inside, "--kb-dir", kb)
    assert rc == 2 and "từ chối" in out, (rc, out, err)
    rc, out, err = cli("--pred", inside, "--dap-an", dap, "--kb-dir", kb)
    assert rc == 2 and "từ chối" in out, (rc, out, err)
    rc, out, err = cli("--pred", preds[0], "--dap-an", ROOT / "docs" / ".." / "README.md", "--kb-dir", kb)  # qua resolve
    assert rc == 2


def test_khop_luat_su_counted_separately():
    tmp = tempfile.mkdtemp()
    dap, kb, preds = write_world(tmp, [RUN1])
    rc, out, err = cli("--pred", preds[0], "--dap-an", dap, "--kb-dir", kb)
    assert rc == 0, err
    # khop false: M1 (trả lời sai), M3 (chưa trả lời), M6 (trả lời sai)
    assert "số câu có khop_luat_su khác true: 3; trong đó hệ thống trả lời sai nhãn: 2" in out, out


def test_bo_nhan_switches_gold_labels_and_scope():
    tmp = tempfile.mkdtemp()
    gold = [dict(g) for g in GOLD]
    gold[0] = grow(M[0], "đúng", D10, PV_A, "mot_buoc", nhan_dung="sai", pham_vi="phạm vi khác", can_cu_dung=D20)
    dap, kb, preds = write_world(tmp, [RUN1], gold)
    rc, out, err = cli("--pred", preds[0], "--dap-an", dap, "--kb-dir", kb)  # mặc định bld2019: M0 đúng khớp ket_luan_duoc
    assert rc == 0 and "độ đúng nghiêm chung: 1/7" in out and "phạm vi khác" not in out, (out, err)
    rc, out, err = cli("--pred", preds[0], "--dap-an", dap, "--kb-dir", kb, "--bo-nhan", "bld2019")
    assert "độ đúng nghiêm chung: 1/7" in out
    rc, out, err = cli("--pred", preds[0], "--dap-an", dap, "--kb-dir", kb, "--bo-nhan", "theo_ngay")
    assert rc == 0 and "độ đúng nghiêm chung: 0/7" in out and "phủ pham_vi=phạm vi khác: 1/1" in out, (out, err)
    assert "quy lỗi về tầng cho 4 câu" in out, out  # thêm M0 (gold sai, hệ thống đúng) -> tầng theo can_cu_dung D20
    assert SECRET not in out and SECRET not in err


def test_missing_key_of_chosen_set_is_refused():
    tmp = tempfile.mkdtemp()
    gold = [dict(g) for g in GOLD]
    del gold[0]["can_cu_BLLD2019_tuong_ung"]
    dap, kb, preds = write_world(tmp, [RUN1], gold)
    rc, out, err = cli("--pred", preds[0], "--dap-an", dap, "--kb-dir", kb)
    assert rc == 2 and "từ chối" in out and SECRET not in out
    rc, out, err = cli("--pred", preds[0], "--dap-an", dap, "--kb-dir", kb, "--bo-nhan", "theo_ngay")
    assert rc == 0, (out, err)


def test_empty_can_cu_is_own_tier():
    tmp = tempfile.mkdtemp()
    gold = [dict(g) for g in GOLD]
    gold[1] = grow(M[1], "sai", [], PV_A, "ngoai_le", khop=False, can_cu_dung=D10)  # bld2019: rỗng; theo_ngay: D10
    dap, kb, preds = write_world(tmp, [RUN1], gold)
    rc, out, err = cli("--pred", preds[0], "--dap-an", dap, "--kb-dir", kb)
    assert rc == 0 and "quy lỗi về tầng cho 3 câu" in out, (out, err)
    for t in ("tim_ung_vien: 1", "dich_cau_hoi: 1", "KB: 0", "ngoai_BLLD2019_khong_can_cu: 1", "khac: 0"):
        assert t in out, (t, out)
    rc, out, err = cli("--pred", preds[0], "--dap-an", dap, "--kb-dir", kb, "--bo-nhan", "theo_ngay")
    assert "KB: 1" in out and "ngoai_BLLD2019_khong_can_cu: 0" in out, out


def test_label_groups_limits():
    gold = {f"m{i}": {"k": f"nhãn {i}"} for i in range(8)}
    assert set(sc.label_groups(gold, "k").values()) == {f"nhãn {i}" for i in range(8)}
    gold["m8"] = {"k": "nhãn 8"}  # 9 giá trị khác nhau -> gộp hết
    assert set(sc.label_groups(gold, "k").values()) == {"khac"}
    bad = {"a": {"k": "x" * 31}, "b": {"k": "hai\ndòng"}, "c": {"k": 5}, "d": {"k": "chỉ luật A"}, "e": {}}
    assert sc.label_groups(bad, "k") == {"a": "khac", "b": "khac", "c": "khac", "d": "chỉ luật A", "e": "khac"}
    tmp = tempfile.mkdtemp()
    gold = [grow(f"{SECRET}_{i}", "đúng", D10, f"nhãn {i}", "mot_buoc") for i in range(9)]
    dap, kb, preds = write_world(tmp, [{}], gold)
    rc, out, err = cli("--pred", preds[0], "--dap-an", dap, "--kb-dir", kb)
    assert rc == 0 and "pham_vi=khac" in out and "nhãn 3" not in out and SECRET not in out, (out, err)


def test_knowledge_type_block_only_when_labelled_and_no_leak():
    """Khối (10): chỉ in khi gold có khoá loai_tri_thuc (nhieu_dieu tính cơ giới từ căn cứ); mỗi giá trị một dòng số tổng hợp; không rò chuỗi nhạy cảm; số cũ không đổi."""
    tmp = tempfile.mkdtemp()
    dap, kb, preds = write_world(tmp, [RUN1])
    rc, base, err = cli("--pred", preds[0], "--dap-an", dap, "--kb-dir", kb)
    assert rc == 0 and "(10)" not in base, err
    tmp2 = tempfile.mkdtemp()
    lt = ["quy_tac", "dinh_nghia", "quy_tac", "so_tinh", "dinh_nghia", "quy_tac", "quy_tac"]
    gold = [{**g, "loai_tri_thuc": lt[i]} for i, g in enumerate(GOLD)]
    dap2, kb2, preds2 = write_world(tmp2, [RUN1], gold=gold)
    rc, out, err = cli("--pred", preds2[0], "--dap-an", dap2, "--kb-dir", kb2)
    assert rc == 0, err
    assert SECRET not in out and SECRET not in err
    assert "loai_tri_thuc=quy_tac: số câu 4" in out and "loai_tri_thuc=dinh_nghia: số câu 2" in out and "loai_tri_thuc=so_tinh: số câu 1" in out, out
    assert "nhieu_dieu=1_dieu: số câu 7" in out and "nhieu_dieu=nhieu_dieu" not in out, out
    assert [l for l in out.splitlines() if not l.startswith("    loai_tri_thuc=") and not l.startswith("    nhieu_dieu=") and "(10)" not in l] == base.splitlines(), "số cũ đổi"


def test_secret_fields_never_leak():
    tmp = tempfile.mkdtemp()
    for bo in ("bld2019", "theo_ngay"):
        dap, kb, preds = write_world(tempfile.mkdtemp(), [RUN1, RUN2])
        rc, out, err = cli("--pred", preds[0], "--pred", preds[1], "--dap-an", dap, "--kb-dir", kb, "--bo-nhan", bo)
        assert rc == 0 and SECRET not in out and SECRET not in err, (bo, err)


_harness.run(globals())
