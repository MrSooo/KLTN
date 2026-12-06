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
        self.assertGreaterEqual(len(il), 70)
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
    def test_minority_label_counts(self):
        """chua_du_can_cu >= 8, khong_tra_loi >= 6 after expansion."""
        da_lines = DAP_AN_PATH.read_text("utf-8").strip().split("\n")
        from collections import Counter
        nd = Counter(json.loads(l)["nhan_dung"] for l in da_lines if l)
        self.assertGreaterEqual(nd.get("chua_du_can_cu", 0), 8)
        self.assertGreaterEqual(nd.get("khong_tra_loi", 0), 6)
    def test_temporal_coverage(self):
        """At least 5 pre-2021 and 5 post-2021 items with explicit dates."""
        ei_lines = EVAL_INPUT_PATH.read_text("utf-8").strip().split("\n")
        pre = post = 0
        for l in ei_lines:
            nh = json.loads(l).get("ngay_hoi")
            if nh and str(nh) < "2021-01-01": pre += 1
            elif nh and str(nh) >= "2021-01-01": post += 1
        self.assertGreaterEqual(pre, 5)
        self.assertGreaterEqual(post, 5)
    def test_temporal_fields_populated(self):
        """Pre-2021 items have luat_hieu_luc_ngay_hoi=False."""
        ei_lines = EVAL_INPUT_PATH.read_text("utf-8").strip().split("\n")
        da_lines = DAP_AN_PATH.read_text("utf-8").strip().split("\n")
        for ei_l, da_l in zip(ei_lines, da_lines):
            ei = json.loads(ei_l)
            da = json.loads(da_l)
            nh = ei.get("ngay_hoi")
            if nh and str(nh) < "2021-01-01":
                self.assertFalse(da["luat_hieu_luc_ngay_hoi"])
                self.assertIsInstance(da["can_cu_BLLD2019_tuong_ung"], list)
                self.assertIn(da["pham_vi_neu_ap_BLLD2019"], VALID_PHAM_VI)
    def test_chua_du_can_cu_schema_parity(self):
        """chua_du_can_cu items have same schema as other labels."""
        da_lines = DAP_AN_PATH.read_text("utf-8").strip().split("\n")
        for l in da_lines:
            r = json.loads(l)
            if r["nhan_dung"] == "chua_du_can_cu":
                self.assertIn(r["pham_vi"], VALID_PHAM_VI)
                self.assertIn(r["loai"], VALID_LOAI)
                self.assertIsInstance(r["luat_hieu_luc_ngay_hoi"], bool)
    def test_khong_tra_loi_schema_parity(self):
        """khong_tra_loi items have ngoai_pham_vi scope and out_of_scope type."""
        da_lines = DAP_AN_PATH.read_text("utf-8").strip().split("\n")
        for l in da_lines:
            r = json.loads(l)
            if r["nhan_dung"] == "khong_tra_loi":
                self.assertEqual(r["pham_vi"], "ngoai_pham_vi")
                self.assertEqual(r["loai"], "out_of_scope")
                self.assertFalse(r["khop_luat_su"])


class TestMergeAndDedup(unittest.TestCase):
    """Tests for merge_and_dedup.py: near-duplicate detection, cross-corpus, reindex."""
    def _imp(self):
        from scripts.eval_expansion.merge_and_dedup import (
            _normalize, _tokenize, _jaccard, _seq_ratio, _canonical_sig,
            find_internal_duplicates, find_cross_corpus_overlaps,
            deduplicate, reindex,
        )
        return dict(normalize=_normalize, tokenize=_tokenize, jaccard=_jaccard,
                    seq_ratio=_seq_ratio, canonical_sig=_canonical_sig,
                    find_dupes=find_internal_duplicates,
                    find_cross=find_cross_corpus_overlaps,
                    dedup=deduplicate, reindex=reindex)

    def test_jaccard_identical(self):
        m = self._imp()
        t = {"a", "b", "c"}
        self.assertAlmostEqual(m["jaccard"](t, t), 1.0)

    def test_jaccard_disjoint(self):
        m = self._imp()
        self.assertAlmostEqual(m["jaccard"]({"a"}, {"b"}), 0.0)

    def test_jaccard_partial(self):
        m = self._imp()
        self.assertAlmostEqual(m["jaccard"]({"a", "b"}, {"b", "c"}), 1/3)

    def test_seq_ratio_identical(self):
        m = self._imp()
        self.assertAlmostEqual(m["seq_ratio"]("hello world", "hello world"), 1.0)

    def test_seq_ratio_different(self):
        m = self._imp()
        self.assertLess(m["seq_ratio"]("abc", "xyz"), 0.3)

    def test_canonical_sig_case_insensitive(self):
        m = self._imp()
        s1 = m["canonical_sig"](["BLLD_45-2019.D35"], "ket_luan_duoc", "Hello")
        s2 = m["canonical_sig"](["BLLD_45-2019.D35"], "ket_luan_duoc", "hello")
        self.assertEqual(s1, s2)

    def test_find_internal_duplicates_detects(self):
        m = self._imp()
        ei = [
            {"mid": "X-001", "tinh_huong": "Công ty A sa thải NLĐ vì trộm cắp",
             "menh_de": "NSDLĐ được sa thải", "ngay_hoi": None},
            {"mid": "X-002", "tinh_huong": "Công ty A sa thải NLĐ vì trộm cắp tại nhà máy",
             "menh_de": "NSDLĐ được sa thải NLĐ", "ngay_hoi": None},
            {"mid": "X-003", "tinh_huong": "Hoàn toàn khác biệt",
             "menh_de": "Không liên quan", "ngay_hoi": None},
        ]
        da = [
            {"mid": "X-001", "nhan_dung": "ket_luan_duoc",
             "can_cu_dung": ["BLLD_45-2019.D125"], "pham_vi": "blld",
             "loai": "in_scope", "ma_cau_hoi": "A",
             "nguon_url": "https://thuvienphapluat.vn"},
            {"mid": "X-002", "nhan_dung": "ket_luan_duoc",
             "can_cu_dung": ["BLLD_45-2019.D125"], "pham_vi": "blld",
             "loai": "in_scope", "ma_cau_hoi": "B",
             "nguon_url": "https://luatminhkhue.vn"},
            {"mid": "X-003", "nhan_dung": "bi_bac",
             "can_cu_dung": [], "pham_vi": "blld",
             "loai": "in_scope", "ma_cau_hoi": "C",
             "nguon_url": "https://molisa.gov.vn"},
        ]
        dupes = m["find_dupes"](ei, da)
        self.assertGreater(len(dupes), 0)
        pairs = [(d[0], d[1]) for d in dupes]
        self.assertIn((0, 1), pairs)

    def test_find_internal_no_false_positive(self):
        m = self._imp()
        ei = [
            {"mid": "X-001", "tinh_huong": "Nghỉ hưu tuổi 60",
             "menh_de": "Đủ điều kiện", "ngay_hoi": None},
            {"mid": "X-002", "tinh_huong": "Sa thải vì trộm",
             "menh_de": "Hợp pháp", "ngay_hoi": None},
        ]
        da = [
            {"mid": "X-001", "nhan_dung": "ket_luan_duoc",
             "can_cu_dung": ["BLLD_45-2019.D169"], "pham_vi": "blld",
             "loai": "in_scope", "ma_cau_hoi": "A", "nguon_url": "https://a.vn"},
            {"mid": "X-002", "nhan_dung": "ket_luan_duoc",
             "can_cu_dung": ["BLLD_45-2019.D125"], "pham_vi": "blld",
             "loai": "in_scope", "ma_cau_hoi": "B", "nguon_url": "https://b.vn"},
        ]
        dupes = m["find_dupes"](ei, da)
        self.assertEqual(len(dupes), 0)

    def test_cross_corpus_overlap(self):
        m = self._imp()
        ei = [{"mid": "X-001",
               "tinh_huong": "Công ty A sa thải NLĐ vì trộm cắp",
               "menh_de": "NSDLĐ được sa thải", "ngay_hoi": None}]
        cross = ["Công ty A sa thải NLĐ vì trộm cắp tại nhà máy"]
        overlaps = m["find_cross"](ei, cross)
        self.assertGreater(len(overlaps), 0)

    def test_deduplicate_keeps_first(self):
        m = self._imp()
        ei = [{"mid": f"X-{i+1:03d}", "tinh_huong": f"T{i}"} for i in range(4)]
        da = [{"mid": f"X-{i+1:03d}", "nhan_dung": "ket_luan_duoc"} for i in range(4)]
        dupes = [(0, 2, "jaccard", 0.6), (1, 3, "seqmatch", 0.85)]
        f_ei, f_da, dropped = m["dedup"](ei, da, dupes)
        self.assertEqual(len(f_ei), 2)
        self.assertEqual(dropped, [2, 3])

    def test_reindex_sequential(self):
        m = self._imp()
        recs = [{"mid": "old-1", "x": 1}, {"mid": "old-2", "x": 2}]
        result = m["reindex"](recs, "X")
        self.assertEqual(result[0]["mid"], "X-001")
        self.assertEqual(result[1]["mid"], "X-002")
        self.assertEqual(result[0]["x"], 1)

    def test_reindex_no_mutation(self):
        m = self._imp()
        recs = [{"mid": "old-1", "x": 1}]
        result = m["reindex"](recs, "Y")
        self.assertEqual(recs[0]["mid"], "old-1")
        self.assertEqual(result[0]["mid"], "Y-001")


if __name__ == "__main__":
    unittest.main(verbosity=2)
