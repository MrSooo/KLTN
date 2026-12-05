#!/usr/bin/env python3
"""Tests for the multi-source eval expansion pipeline.

Covers: citation canonicalization (dd for d-with-stroke), 2-file schema
validation, luatvietnam.vn domain rejection, temporal field population,
deduplication, and output file integrity.
"""
from __future__ import annotations
import json, re, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.eval_expansion.generate_eval_expanded import (
    BLOCKED_DOMAINS, VALID_DAP_AN, VALID_NHAN_DUNG, VALID_LOAI, VALID_PHAM_VI,
    _check_blocked_source, _normalize_text, _validate_item, _canonicalize,
    build_dap_an, build_eval_input, generate_mid, CITATION_RE,
)
from scripts.eval_expansion.curated_items import CURATED_ITEMS

OUTPUT_DIR = ROOT / "data" / "eval_expanded"
EVAL_INPUT_PATH = OUTPUT_DIR / "eval_input.jsonl"
DAP_AN_PATH = OUTPUT_DIR / "dap_an.jsonl"


class TestCanonicalize(unittest.TestCase):
    """Citation canonicalization: d-with-stroke -> dd."""
    def test_plain_citation_unchanged(self):
        self.assertEqual(_canonicalize("BLLD_45-2019.D35.K1.a"), "BLLD_45-2019.D35.K1.a")
    def test_dd_point(self):
        self.assertEqual(_canonicalize("BLLD_45-2019.D35.K1.\u0111"), "BLLD_45-2019.D35.K1.dd")
    def test_article_only(self):
        self.assertEqual(_canonicalize("BLLD_45-2019.D169"), "BLLD_45-2019.D169")
    def test_no_false_positive(self):
        self.assertEqual(_canonicalize("BLLD_45-2019.D35.K1.dd"), "BLLD_45-2019.D35.K1.dd")
    def test_citation_regex_valid(self):
        self.assertTrue(CITATION_RE.match("BLLD_45-2019.D35.K1.a"))
        self.assertTrue(CITATION_RE.match("BLLD_45-2019.D35.K1.dd"))
        self.assertTrue(CITATION_RE.match("BLLD_45-2019.D169.K2"))
    def test_citation_regex_invalid(self):
        self.assertFalse(CITATION_RE.match("LLD2019.D35"))
        self.assertFalse(CITATION_RE.match("BLLD_45-2019.D35.K1.\u0111"))


class TestBlockedSources(unittest.TestCase):
    """luatvietnam.vn domain rejection."""
    def test_luatvietnam_blocked(self):
        self.assertTrue(_check_blocked_source("luatvietnam.vn"))
        self.assertTrue(_check_blocked_source("www.luatvietnam.vn"))
        self.assertTrue(_check_blocked_source("https://luatvietnam.vn/abc"))
    def test_allowed_sources(self):
        for s in ["thuvienphapluat.vn", "luatminhkhue.vn", "molisa.gov.vn",
                   "baohiemxahoi.gov.vn", "dichvucong.gov.vn", "luatduonggia.vn"]:
            self.assertFalse(_check_blocked_source(s))


class TestNormalizeText(unittest.TestCase):
    def test_lowercase(self):
        self.assertEqual(_normalize_text("HELLO"), "hello")
    def test_strip(self):
        self.assertEqual(_normalize_text("  hello  "), "hello")


class TestValidateItem(unittest.TestCase):
    """Item validation with new schema."""
    def _make_item(self, **overrides):
        base = {"tinh_huong": "T", "menh_de": "T", "nhan_dung": "ket_luan_duoc",
                "can_cu": ["BLLD_45-2019.D35.K1"], "pham_vi": "blld", "loai": "in_scope",
                "khop_luat_su": True, "ma_cau_hoi": "X-001",
                "nguon_url": "https://thuvienphapluat.vn", "ghi_chu": "ok"}
        base.update(overrides)
        return base
    def test_valid_item(self):
        self.assertEqual(_validate_item(self._make_item()), [])
    def test_missing_field(self):
        errs = _validate_item({"tinh_huong": "T"})
        self.assertTrue(any("Missing" in e for e in errs))
    def test_invalid_nhan_dung(self):
        errs = _validate_item(self._make_item(nhan_dung="invalid"))
        self.assertTrue(any("Invalid" in e for e in errs))
    def test_blocked_source(self):
        errs = _validate_item(self._make_item(nguon_url="https://luatvietnam.vn/x"))
        self.assertTrue(any("Blocked" in e for e in errs))


class TestCuratedItems(unittest.TestCase):
    """Curated items integrity checks."""
    def test_all_valid(self):
        for i, item in enumerate(CURATED_ITEMS):
            self.assertEqual(_validate_item(item), [], f"Item {i} invalid: {_validate_item(item)}")
    def test_no_blocked(self):
        for item in CURATED_ITEMS:
            self.assertFalse(_check_blocked_source(item.get("nguon_url", "")))
    def test_min_count(self):
        self.assertGreaterEqual(len(CURATED_ITEMS), 50)
    def test_diverse_sources(self):
        self.assertGreaterEqual(len(set(it["nguon_url"] for it in CURATED_ITEMS)), 4)
    def test_diverse_nhan_dung(self):
        nd = set(it["nhan_dung"] for it in CURATED_ITEMS)
        self.assertTrue({"ket_luan_duoc", "bi_bac", "khong_tra_loi"} <= nd)
    def test_temporal_diversity(self):
        dates = [it.get("ngay_hoi") for it in CURATED_ITEMS]
        has_null = any(d is None for d in dates)
        has_pre = any(d is not None and str(d) < "2021-01-01" for d in dates)
        has_post = any(d is not None and str(d) >= "2021-01-01" for d in dates)
        self.assertTrue(has_null and has_pre and has_post)


class TestBuildRecords(unittest.TestCase):
    """Build eval_input and dap_an records."""
    def test_mid_format(self):
        self.assertEqual(generate_mid("X", 1), "X-001")
        self.assertEqual(generate_mid("X", 42), "X-042")
    def test_eval_input_schema(self):
        r = build_eval_input([{"tinh_huong": "S", "menh_de": "P", "ngay_hoi": None}])
        self.assertEqual(r[0]["mid"], "X-001")
        self.assertEqual(set(r[0].keys()), {"mid", "tinh_huong", "menh_de", "ngay_hoi"})
    def test_dap_an_schema(self):
        r = build_dap_an([{"nhan_dung": "ket_luan_duoc", "can_cu": [],
                           "pham_vi": "blld", "loai": "in_scope",
                           "khop_luat_su": True, "ma_cau_hoi": "T-1",
                           "nguon_url": "https://thuvienphapluat.vn", "ghi_chu": ""}])
        self.assertEqual(r[0]["nhan_dung"], "ket_luan_duoc")
        self.assertIn("can_cu_dung", r[0])
        self.assertIn("ngay_tra_loi", r[0])
        self.assertIn("khop_luat_su", r[0])
    def test_temporal_pre_2021(self):
        r = build_dap_an([{"nhan_dung": "ket_luan_duoc", "can_cu": ["BLLD_45-2019.D35"],
                           "pham_vi": "blld", "loai": "in_scope",
                           "ngay_hoi": "2019-06-01", "khop_luat_su": True,
                           "ma_cau_hoi": "T-2", "nguon_url": "https://thuvienphapluat.vn",
                           "ghi_chu": ""}])
        self.assertFalse(r[0]["luat_hieu_luc_ngay_hoi"])
    def test_temporal_post_2021(self):
        r = build_dap_an([{"nhan_dung": "ket_luan_duoc", "can_cu": ["BLLD_45-2019.D35"],
                           "pham_vi": "blld", "loai": "in_scope",
                           "ngay_hoi": "2024-06-01", "khop_luat_su": True,
                           "ma_cau_hoi": "T-3", "nguon_url": "https://thuvienphapluat.vn",
                           "ghi_chu": ""}])
        self.assertTrue(r[0]["luat_hieu_luc_ngay_hoi"])


class TestOutputFiles(unittest.TestCase):
    """Output file integrity: 2-file schema, alignment, no duplicates."""
    @classmethod
    def setUpClass(cls):
        if not EVAL_INPUT_PATH.exists() or not DAP_AN_PATH.exists():
            raise unittest.SkipTest("Output files not generated yet")
    def test_exist(self):
        self.assertTrue(EVAL_INPUT_PATH.exists() and DAP_AN_PATH.exists())
    def test_line_count(self):
        il = [l for l in EVAL_INPUT_PATH.read_text("utf-8").strip().split("\n") if l]
        al = [l for l in DAP_AN_PATH.read_text("utf-8").strip().split("\n") if l]
        self.assertEqual(len(il), len(al))
        self.assertGreaterEqual(len(il), 40)
    def test_mid_align(self):
        il = EVAL_INPUT_PATH.read_text("utf-8").strip().split("\n")
        al = DAP_AN_PATH.read_text("utf-8").strip().split("\n")
        for a, b in zip(il, al):
            self.assertEqual(json.loads(a)["mid"], json.loads(b)["mid"])
    def test_schema_input(self):
        for l in EVAL_INPUT_PATH.read_text("utf-8").strip().split("\n"):
            r = json.loads(l)
            for k in ["mid", "tinh_huong", "menh_de", "ngay_hoi"]:
                self.assertIn(k, r)
    def test_schema_answer(self):
        for l in DAP_AN_PATH.read_text("utf-8").strip().split("\n"):
            r = json.loads(l)
            self.assertIn(r["nhan_dung"], VALID_NHAN_DUNG)
            self.assertIn(r["pham_vi"], VALID_PHAM_VI)
            self.assertIn(r["loai"], VALID_LOAI)
            self.assertIsInstance(r["can_cu_dung"], list)
            self.assertIsInstance(r["luat_hieu_luc_ngay_hoi"], bool)
            self.assertIsInstance(r["khop_luat_su"], bool)
            self.assertIsInstance(r["can_cu_BLLD2019_tuong_ung"], list)
            self.assertTrue(re.match(r"^\d{4}-\d{2}-\d{2}$", r["ngay_tra_loi"]))
    def test_citations_canonical(self):
        for l in DAP_AN_PATH.read_text("utf-8").strip().split("\n"):
            r = json.loads(l)
            for c in r["can_cu_dung"]:
                self.assertTrue(CITATION_RE.match(c), f"Bad citation: {c}")
    def test_no_luatvietnam(self):
        for p in [EVAL_INPUT_PATH, DAP_AN_PATH]:
            t = p.read_text("utf-8").lower()
            for d in BLOCKED_DOMAINS:
                self.assertNotIn(d, t)
    def test_compact_json(self):
        for l in EVAL_INPUT_PATH.read_text("utf-8").strip().split("\n"):
            r = json.loads(l)
            self.assertEqual(l, json.dumps(r, ensure_ascii=False, separators=(",", ":")))
    def test_no_duplicate_mids(self):
        mids = [json.loads(l)["mid"] for l in EVAL_INPUT_PATH.read_text("utf-8").strip().split("\n")]
        self.assertEqual(len(mids), len(set(mids)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
