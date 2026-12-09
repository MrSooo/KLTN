"""Unit tests for the leak-free inheritance atomic pipeline.

Covers the three falsifiability guarantees: (1) predict_verdict exposes no
anchor / gold parameter; (2) the nested exception predicates in
atomic_rules_blds2015_p4.pl actually fire under s(CASP); (3) the flagged
paraphrase routes to D621 (not D615).
"""
from __future__ import annotations

import inspect
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import query_grounder as qg            # noqa: E402
import eval_inheritance_atomic as ev    # noqa: E402

RULES_JSONL = ROOT / "data" / "processed" / "atomic_rules_blds2015_p4.jsonl"

_FLAGGED_PARAPHRASE = (
    "Ông A đánh chết người thừa kế khác để tranh di sản; người chết biết chuyện "
    "nhưng vẫn để lại tài sản cho ông A trong di chúc cuối cùng. Ông A có nhận "
    "được di sản không?"
)


class TestLeakFreeSignature(unittest.TestCase):
    def test_predict_verdict_has_no_anchor_parameter(self):
        params = list(inspect.signature(ev.predict_verdict).parameters)
        for banned in ("anchor", "gold_verdict", "expected_label"):
            self.assertNotIn(banned, params)

    def test_ground_question_has_no_anchor_parameter(self):
        params = list(inspect.signature(qg.ground_question).parameters)
        for banned in ("anchor", "gold_verdict", "expected_label", "gold"):
            self.assertNotIn(banned, params)


class TestNestedExceptionsFire(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.program = ev._load_atomic_program()

    def test_d644_k2_exception_fires(self):
        facts = "nguoi_do_tu_choi_nhan_di_san_theo_quy_dinh_tai_dieu_620(p1)."
        self.assertTrue(
            ev.run_scasp(self.program, facts, "exception_blds2015_d644_k2_e1(p1, p1)"))

    def test_d621_k2_exception_fires(self):
        facts = (
            "nguoi_d_lai_di_san_da_biet_hanh_vi_c_a_nhung_nguoi_do(p1).\n"
            "nguoi_d_lai_di_san_van_cho_nhung_nguoi_do_hu_ng_di_san_theo_di_chuc(p1)."
        )
        self.assertTrue(
            ev.run_scasp(self.program, facts, "exception_blds2015_d621_k2_ex1(p1, p1)"))

    def test_d621_k1c_disqualification_rescued_by_exception(self):
        """K1.c disqualification must be blocked once the K2 exception is grounded."""
        disproved_head = (
            "nguoi_bi_ket_an_ve_hanh_vi_co_y_xam_pham_tinh_mang_nguoi_thua_ke_khac_"
            "nham_hu_ng_mot_phan_hoac_toan_bo_phan_di_san_ma_nguoi_thua_ke_do_co_"
            "quyen_hu_ng_thi_khong_duoc_quyen_hu_ng_di_san"
        )
        facts = (
            "nguoi_do_bi_ket_an_ve_hanh_vi_co_y_xam_pham_tinh_mang_nguoi_thua_ke_khac(p1).\n"
            "hanh_vi_do_nham_hu_ng_mot_phan_hoac_toan_bo_phan_di_san_ma_nguoi_thua_ke_do_co_quyen_hu_ng(p1).\n"
            "nguoi_d_lai_di_san_da_biet_hanh_vi_c_a_nhung_nguoi_do(p1).\n"
            "nguoi_d_lai_di_san_van_cho_nhung_nguoi_do_hu_ng_di_san_theo_di_chuc(p1)."
        )
        self.assertFalse(ev.run_scasp(self.program, facts, f"{disproved_head}(p1, p1)"))


class TestParaphraseRouting(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.preds = qg.load_canonical_predicates(RULES_JSONL)

    def test_flagged_paraphrase_routes_to_d621_not_d615(self):
        g = qg.ground_question(_FLAGGED_PARAPHRASE, self.preds)
        self.assertEqual(g["article"], "D621")
        self.assertEqual(g["concept"], "d621_cam_huong_k1c")
        self.assertEqual(g["exception_atom"], "exception_blds2015_d621_k2_ex1")


if __name__ == "__main__":
    unittest.main()
