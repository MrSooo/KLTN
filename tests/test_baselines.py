"""Tests for utils/baselines/ — direct-LLM baseline parser and heldout freeze tooling.

Uses synthetic temp fixtures only; never touches real heldout data."""
import hashlib
import json
import os
import statistics
import sys
import tempfile
import unittest
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT / "src"))
sys.path.insert(0, str(_ROOT))

import llm_client  # noqa: E402
import llm  # noqa: E402
from utils.baselines.llm_direct import (
    VERDICT_LABELS, normalise_verdict, build_user_prompt,
    load_questions, _env_llm_cache_key, _env_llm_cache_path,
    run_single_env_llm, resolve_provider, ENV_LLM_CACHE_DIR,
)
from utils.baselines.heldout_freeze import (
    validate_record, validate_scope, sha256_file, freeze,
)
from utils.baselines.score_baseline import (
    score, format_report, score_file,
)
from utils.baselines.compare_systems import (
    compare, format_markdown, format_latex,
    _load_ns_predictions, _load_baseline_predictions,
    _build_gold_map, _check_anti_leakage, LABELS,
    _NS_STATUS_TO_ABSTAIN, mcnemar_p,
)
from utils.baselines.run_eval_pipeline import (
    run_pipeline, _format_md, _format_tex, _check_no_leakage,
)
from utils.baselines.export_paper_tables import (
    render_single_system, render_paired,
    _scan_for_leakage, _assert_clean_tex, _split_label, _tex_label,
)
from utils.baselines.aggregate_ns_runs import (
    aggregate as ns_aggregate, _mean_std, _majority_vote,
    format_markdown as agg_format_md, format_latex as agg_format_tex,
)
from utils.baselines.heldout_freeze import (
    _compute_temporal_counts, _check_rule4,
)
from scripts.verify_bib_sync import (
    parse_cite_keys, parse_bib_keys, parse_bibitem_keys, verify,
)


class TestNormaliseVerdict(unittest.TestCase):
    def test_exact_labels_pass_through(self):
        for label in VERDICT_LABELS:
            self.assertEqual(normalise_verdict(label), label)

    def test_casefold(self):
        self.assertEqual(normalise_verdict("Ket_Luan_Duoc"), "ket_luan_duoc")
        self.assertEqual(normalise_verdict("BI_BAC"), "bi_bac")

    def test_english_aliases(self):
        self.assertEqual(normalise_verdict("concluded"), "ket_luan_duoc")
        self.assertEqual(normalise_verdict("refuted"), "bi_bac")
        self.assertEqual(normalise_verdict("insufficient"), "chua_du_can_cu")
        self.assertEqual(normalise_verdict("quarantined"), "khong_tra_loi")

    def test_unknown_falls_to_safe_default(self):
        self.assertEqual(normalise_verdict("something_else"), "khong_tra_loi")
        self.assertEqual(normalise_verdict(""), "khong_tra_loi")
        self.assertEqual(normalise_verdict(None), "khong_tra_loi")

    def test_whitespace_stripped(self):
        self.assertEqual(normalise_verdict("  ket_luan_duoc  "), "ket_luan_duoc")


class TestBuildUserPrompt(unittest.TestCase):
    def test_contains_question_only(self):
        q = {"id": "Q01", "cau_hoi": "Câu hỏi test", "ngay": "2025-01-01"}
        prompt = build_user_prompt(q)
        data = json.loads(prompt)
        self.assertIn("cau_hoi", data)
        self.assertNotIn("dap_an", data)
        self.assertNotIn("can_cu", data)

    def test_no_gold_label_leak(self):
        q = {"id": "Q01", "cau_hoi": "Test?", "dap_an": "ket_luan_duoc",
             "can_cu": ["BLLD_45-2019.D151.K1"]}
        prompt = build_user_prompt(q)
        self.assertNotIn("ket_luan_duoc", prompt)
        self.assertNotIn("D151", prompt)


class TestValidateRecord(unittest.TestCase):
    def test_valid_record(self):
        rec = {"id": "H01", "cau_hoi": "Câu hỏi?", "ngay": "2025-06-01",
               "dap_an": "ket_luan_duoc", "can_cu": ["BLLD_45-2019.D151.K1"]}
        self.assertEqual(validate_record(rec, 0), [])

    def test_missing_fields(self):
        errs = validate_record({"id": "H01"}, 0)
        self.assertTrue(any("cau_hoi" in e for e in errs))
        self.assertTrue(any("dap_an" in e for e in errs))

    def test_bad_verdict(self):
        rec = {"id": "H01", "cau_hoi": "Q?", "ngay": "2025-01-01", "dap_an": "wrong"}
        errs = validate_record(rec, 0)
        self.assertTrue(any("dap_an" in e for e in errs))

    def test_bad_date(self):
        rec = {"id": "H01", "cau_hoi": "Q?", "ngay": "not-a-date", "dap_an": "ket_luan_duoc"}
        errs = validate_record(rec, 0)
        self.assertTrue(any("ngay" in e for e in errs))

    def test_invalid_date_value(self):
        rec = {"id": "H01", "cau_hoi": "Q?", "ngay": "2025-13-01", "dap_an": "ket_luan_duoc"}
        errs = validate_record(rec, 0)
        self.assertTrue(any("ngay" in e for e in errs))

    def test_not_a_dict(self):
        errs = validate_record("not a dict", 0)
        self.assertTrue(any("not a JSON object" in e for e in errs))

    def test_can_cu_must_be_list(self):
        rec = {"id": "H01", "cau_hoi": "Q?", "ngay": "2025-01-01",
               "dap_an": "ket_luan_duoc", "can_cu": "not_a_list"}
        errs = validate_record(rec, 0)
        self.assertTrue(any("can_cu" in e for e in errs))


class TestValidateScope(unittest.TestCase):
    def test_in_scope(self):
        recs = [{"id": "H01", "can_cu": ["BLLD_45-2019.D151.K1"]}]
        self.assertEqual(validate_scope(recs, {"BLLD_45-2019"}), [])

    def test_out_of_scope(self):
        recs = [{"id": "H01", "can_cu": ["OTHER_DOC.D1.K1"]}]
        w = validate_scope(recs, {"BLLD_45-2019"})
        self.assertEqual(len(w), 1)
        self.assertIn("OTHER_DOC", w[0])

    def test_empty_scope_skips(self):
        recs = [{"id": "H01", "can_cu": ["ANY.D1"]}]
        self.assertEqual(validate_scope(recs, set()), [])


class TestSha256File(unittest.TestCase):
    def test_known_content(self):
        # Write in binary mode to avoid platform line-ending translation
        with tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False) as f:
            f.write(b"test content\n")
            path = Path(f.name)
        try:
            expected = hashlib.sha256(b"test content\n").hexdigest()
            self.assertEqual(sha256_file(path), expected)
        finally:
            path.unlink()

    def test_deterministic(self):
        with tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False) as f:
            f.write(b"line1\nline2\n")
            path = Path(f.name)
        try:
            self.assertEqual(sha256_file(path), sha256_file(path))
        finally:
            path.unlink()


class TestFreeze(unittest.TestCase):
    def _write_jsonl(self, records):
        f = tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl",
                                        delete=False, encoding="utf-8", newline="\n")
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        f.close()
        return Path(f.name)

    def test_valid_freeze(self):
        recs = [
            {"id": "H01", "cau_hoi": "Q1?", "ngay": "2025-06-01",
             "dap_an": "ket_luan_duoc", "can_cu": ["BLLD_45-2019.D151.K1"]},
            {"id": "H02", "cau_hoi": "Q2?", "ngay": "2025-07-01", "dap_an": "bi_bac"},
        ]
        path = self._write_jsonl(recs)
        try:
            receipt = freeze(path, skip_scope=True)
            self.assertEqual(receipt["record_count"], 2)
            self.assertTrue(receipt["valid"])
            self.assertEqual(receipt["schema_errors"], 0)
            self.assertEqual(len(receipt["sha256"]), 64)
        finally:
            path.unlink()

    def test_invalid_record_caught(self):
        recs = [{"id": "H01", "cau_hoi": "Q?", "ngay": "2025-01-01", "dap_an": "wrong"}]
        path = self._write_jsonl(recs)
        try:
            receipt = freeze(path, skip_scope=True)
            self.assertFalse(receipt["valid"])
            self.assertGreater(receipt["schema_errors"], 0)
        finally:
            path.unlink()

    def test_no_content_in_receipt(self):
        """Receipt must NEVER contain question text or can_cu values."""
        recs = [{"id": "H01", "cau_hoi": "SECRET QUESTION",
                 "ngay": "2025-01-01", "dap_an": "ket_luan_duoc",
                 "can_cu": ["SECRET_CAN_CU_VALUE"]}]
        path = self._write_jsonl(recs)
        try:
            receipt = freeze(path, skip_scope=True)
            receipt_str = json.dumps(receipt)
            self.assertNotIn("SECRET QUESTION", receipt_str)
            self.assertNotIn("SECRET_CAN_CU_VALUE", receipt_str)
        finally:
            path.unlink()

    def test_file_not_found(self):
        with self.assertRaises(FileNotFoundError):
            freeze(Path("/nonexistent/path.jsonl"))


class TestLoadQuestionsJsonl(unittest.TestCase):
    """Verify .jsonl parsing parity with .json — same list[dict] output."""

    def _write_jsonl(self, records, suffix=".jsonl"):
        f = tempfile.NamedTemporaryFile(mode="w", suffix=suffix,
                                        delete=False, encoding="utf-8", newline="\n")
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        f.close()
        return Path(f.name)

    def _write_json(self, data, suffix=".json"):
        f = tempfile.NamedTemporaryFile(mode="w", suffix=suffix,
                                        delete=False, encoding="utf-8", newline="\n")
        f.write(json.dumps(data, ensure_ascii=False))
        f.close()
        return Path(f.name)

    def test_jsonl_basic(self):
        recs = [
            {"id": "Q01", "cau_hoi": "Câu hỏi 1?", "dap_an": "ket_luan_duoc"},
            {"id": "Q02", "cau_hoi": "Câu hỏi 2?", "dap_an": "bi_bac"},
        ]
        path = self._write_jsonl(recs)
        try:
            result = load_questions(path)
            self.assertEqual(len(result), 2)
            self.assertEqual(result[0]["id"], "Q01")
            self.assertEqual(result[1]["cau_hoi"], "Câu hỏi 2?")
        finally:
            path.unlink()

    def test_jsonl_skips_blank_lines(self):
        f = tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl",
                                        delete=False, encoding="utf-8", newline="\n")
        f.write('{"id":"Q01","cau_hoi":"Q1?"}\n\n\n{"id":"Q02","cau_hoi":"Q2?"}\n')
        f.close()
        path = Path(f.name)
        try:
            result = load_questions(path)
            self.assertEqual(len(result), 2)
        finally:
            path.unlink()

    def test_jsonl_rejects_non_dict(self):
        f = tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl",
                                        delete=False, encoding="utf-8", newline="\n")
        f.write('"just a string"\n')
        f.close()
        path = Path(f.name)
        try:
            with self.assertRaises(ValueError) as ctx:
                load_questions(path)
            self.assertIn("cau_hoi", str(ctx.exception))
        finally:
            path.unlink()

    def test_jsonl_rejects_missing_cau_hoi(self):
        f = tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl",
                                        delete=False, encoding="utf-8", newline="\n")
        f.write('{"id":"Q01","no_question": "oops"}\n')
        f.close()
        path = Path(f.name)
        try:
            with self.assertRaises(ValueError) as ctx:
                load_questions(path)
            self.assertIn("cau_hoi", str(ctx.exception))
        finally:
            path.unlink()

    def test_json_wrapper_format(self):
        data = {"cau_hoi": [{"id": "Q01", "cau_hoi": "Hỏi?"}]}
        path = self._write_json(data)
        try:
            result = load_questions(path)
            self.assertEqual(len(result), 1)
            self.assertEqual(result[0]["id"], "Q01")
        finally:
            path.unlink()

    def test_json_bare_list_format(self):
        data = [{"id": "Q01", "cau_hoi": "Hỏi?"}, {"id": "Q02", "cau_hoi": "Hỏi 2?"}]
        path = self._write_json(data)
        try:
            result = load_questions(path)
            self.assertEqual(len(result), 2)
        finally:
            path.unlink()

    def test_json_rejects_bad_structure(self):
        data = {"not_cau_hoi": []}
        path = self._write_json(data)
        try:
            with self.assertRaises(ValueError):
                load_questions(path)
        finally:
            path.unlink()

    def test_jsonl_json_parity(self):
        """Same questions from .json and .jsonl must produce identical lists."""
        recs = [
            {"id": "Q01", "cau_hoi": "Câu A?", "dap_an": "ket_luan_duoc"},
            {"id": "Q02", "cau_hoi": "Câu B?", "dap_an": "bi_bac"},
        ]
        json_path = self._write_json({"cau_hoi": recs})
        jsonl_path = self._write_jsonl(recs)
        try:
            self.assertEqual(load_questions(json_path), load_questions(jsonl_path))
        finally:
            json_path.unlink()
            jsonl_path.unlink()


class TestEnvLlmCache(unittest.TestCase):
    """Verify src/llm.py cache hit/miss replay for the env_llm provider."""

    def setUp(self):
        self._tmpdir = tempfile.mkdtemp(prefix="kltn_test_cache_")
        import utils.baselines.llm_direct as mod
        self._mod = mod
        self._orig = mod.ENV_LLM_CACHE_DIR
        mod.ENV_LLM_CACHE_DIR = Path(self._tmpdir)

    def tearDown(self):
        self._mod.ENV_LLM_CACHE_DIR = self._orig
        import shutil
        shutil.rmtree(self._tmpdir, ignore_errors=True)

    def _cache_path(self, system, user):
        key = _env_llm_cache_key(system, user)
        return Path(self._tmpdir) / f"{key}.json"

    def test_cache_key_deterministic(self):
        self.assertEqual(_env_llm_cache_key("sys", "u"), _env_llm_cache_key("sys", "u"))
        self.assertEqual(len(_env_llm_cache_key("s", "u")), 64)

    def test_cache_key_differs_by_prompt(self):
        self.assertNotEqual(_env_llm_cache_key("s", "u1"), _env_llm_cache_key("s", "u2"))

    def test_cache_hit_replay(self):
        from utils.baselines.llm_direct import SYSTEM_PROMPT
        q = {"id": "T01", "cau_hoi": "Test?", "dap_an": "ket_luan_duoc", "ngay": "2025-01-01"}
        user = build_user_prompt(q)
        record = {"model": "test-model", "output": {"verdict": "ket_luan_duoc",
                  "explanation": "ok", "citations": []},
                  "created": "2025-01-01T00:00:00+00:00"}
        path = self._cache_path(SYSTEM_PROMPT, user)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
        result = run_single_env_llm(q, mode="replay")
        self.assertEqual(result["verdict"], "ket_luan_duoc")
        self.assertTrue(result["cache_hit"])

    def test_cache_miss_replay_raises(self):
        q = {"id": "T02", "cau_hoi": "Unseen?", "dap_an": "bi_bac", "ngay": "2025-01-01"}
        with self.assertRaises(llm_client.CacheMiss):
            run_single_env_llm(q, mode="replay")

    def test_cache_miss_live_writes_cache(self):
        """cache_or_live with no cache: mock llm.complete(), verify cache file written."""
        from utils.baselines.llm_direct import SYSTEM_PROMPT
        q = {"id": "T03", "cau_hoi": "Live?", "dap_an": "chua_du_can_cu", "ngay": "2025-01-01"}
        user = build_user_prompt(q)
        fake_output = {"verdict": "chua_du_can_cu", "explanation": "Not enough", "citations": []}
        orig_enabled, orig_complete = llm.enabled, llm.complete
        llm.enabled = lambda: True
        llm.complete = lambda *a, **kw: json.dumps(fake_output, ensure_ascii=False)
        try:
            result = run_single_env_llm(q, mode="cache_or_live")
            self.assertEqual(result["verdict"], "chua_du_can_cu")
            self.assertFalse(result["cache_hit"])
            path = self._cache_path(SYSTEM_PROMPT, user)
            self.assertTrue(path.exists())
        finally:
            llm.enabled, llm.complete = orig_enabled, orig_complete

    def test_cache_or_live_then_replay(self):
        """Full cycle: cache_or_live populates cache, replay reads it without API call."""
        q = {"id": "T04", "cau_hoi": "Cycle?", "dap_an": "ket_luan_duoc", "ngay": "2025-01-01"}
        fake_output = {"verdict": "ket_luan_duoc", "explanation": "Yes", "citations": []}
        orig_enabled, orig_complete = llm.enabled, llm.complete
        llm.enabled = lambda: True
        calls = [0]
        def counting(*a, **kw):
            calls[0] += 1
            return json.dumps(fake_output, ensure_ascii=False)
        llm.complete = counting
        try:
            r1 = run_single_env_llm(q, mode="cache_or_live")
            self.assertFalse(r1["cache_hit"])
            self.assertEqual(calls[0], 1)
            r2 = run_single_env_llm(q, mode="replay")
            self.assertTrue(r2["cache_hit"])
            self.assertEqual(calls[0], 1)
            self.assertEqual(r1["verdict"], r2["verdict"])
        finally:
            llm.enabled, llm.complete = orig_enabled, orig_complete


class TestScoreBaseline(unittest.TestCase):
    """Grading parity, ID invariants, anti-leakage for score_baseline."""

    def _qs(self, labels):
        return [{"id": f"Q{i:02d}", "cau_hoi": f"Q{i}?", "dap_an": l,
                 "ngay": "2025-01-01"} for i, l in enumerate(labels, 1)]

    def _preds(self, verdicts, cache_hit=True):
        return [{"id": f"Q{i:02d}", "verdict": v, "cache_hit": cache_hit}
                for i, v in enumerate(verdicts, 1)]

    def test_perfect_score(self):
        m = score(self._preds(["ket_luan_duoc", "bi_bac", "chua_du_can_cu"]),
                  self._qs(["ket_luan_duoc", "bi_bac", "chua_du_can_cu"]))
        self.assertEqual(m["accuracy"], 1.0)
        self.assertEqual(m["mismatched_ids"], [])

    def test_all_wrong(self):
        m = score(self._preds(["bi_bac", "ket_luan_duoc"]),
                  self._qs(["ket_luan_duoc", "bi_bac"]))
        self.assertEqual(m["accuracy"], 0.0)
        self.assertEqual(len(m["mismatched_ids"]), 2)

    def test_normalisation_parity(self):
        """Alias 'concluded' normalises to ket_luan_duoc — must match gold."""
        m = score(self._preds(["concluded"]), self._qs(["ket_luan_duoc"]))
        self.assertEqual(m["correct"], 1)

    def test_id_mismatch_missing(self):
        with self.assertRaises(ValueError) as ctx:
            score([{"id": "Q01", "verdict": "ket_luan_duoc"}],
                  self._qs(["ket_luan_duoc", "bi_bac"]))
        self.assertIn("missing", str(ctx.exception).lower())

    def test_id_mismatch_extra(self):
        with self.assertRaises(ValueError) as ctx:
            score(self._preds(["ket_luan_duoc", "bi_bac"]),
                  self._qs(["ket_luan_duoc"]))
        self.assertIn("extra", str(ctx.exception).lower())

    def test_duplicate_gold_id(self):
        qs = [{"id": "Q01", "cau_hoi": "A?", "dap_an": "ket_luan_duoc"},
              {"id": "Q01", "cau_hoi": "B?", "dap_an": "bi_bac"}]
        with self.assertRaises(ValueError) as ctx:
            score([{"id": "Q01", "verdict": "ket_luan_duoc"}], qs)
        self.assertIn("duplicate", str(ctx.exception).lower())

    def test_duplicate_pred_id(self):
        preds = [{"id": "Q01", "verdict": "ket_luan_duoc"},
                 {"id": "Q01", "verdict": "bi_bac"}]
        with self.assertRaises(ValueError) as ctx:
            score(preds, self._qs(["ket_luan_duoc", "bi_bac"]))
        self.assertIn("duplicate", str(ctx.exception).lower())

    def test_confusion_matrix_counts(self):
        m = score(
            self._preds(["ket_luan_duoc", "bi_bac", "bi_bac", "khong_tra_loi"]),
            self._qs(["ket_luan_duoc", "ket_luan_duoc", "bi_bac", "chua_du_can_cu"]))
        cm = m["confusion"]
        self.assertEqual(cm["ket_luan_duoc"]["ket_luan_duoc"], 1)
        self.assertEqual(cm["ket_luan_duoc"]["bi_bac"], 1)
        self.assertEqual(cm["bi_bac"]["bi_bac"], 1)
        self.assertEqual(cm["chua_du_can_cu"]["khong_tra_loi"], 1)
        self.assertEqual(sum(cm[g][p] for g in cm for p in cm[g]), 4)

    def test_per_label_prf1(self):
        m = score(
            self._preds(["ket_luan_duoc", "ket_luan_duoc", "bi_bac", "bi_bac"]),
            self._qs(["ket_luan_duoc", "ket_luan_duoc", "ket_luan_duoc", "bi_bac"]))
        pl = m["per_label"]
        self.assertEqual(pl["ket_luan_duoc"]["tp"], 2)
        self.assertEqual(pl["ket_luan_duoc"]["fn"], 1)
        self.assertEqual(pl["ket_luan_duoc"]["precision"], 1.0)
        self.assertAlmostEqual(pl["ket_luan_duoc"]["recall"], 2/3, places=3)
        self.assertAlmostEqual(pl["bi_bac"]["precision"], 0.5, places=3)
        self.assertEqual(pl["bi_bac"]["recall"], 1.0)

    def test_cache_stats(self):
        preds = [{"id": "Q01", "verdict": "ket_luan_duoc", "cache_hit": True},
                 {"id": "Q02", "verdict": "bi_bac", "cache_hit": False}]
        m = score(preds, self._qs(["ket_luan_duoc", "bi_bac"]))
        self.assertEqual(m["cache_hits"], 1)
        self.assertEqual(m["api_calls"], 1)

    def test_anti_leakage_question_text(self):
        qs = self._qs(["ket_luan_duoc", "bi_bac"])
        qs[0]["cau_hoi"] = "SECRET_QUESTION_XYZ"
        qs[0]["can_cu"] = ["SECRET_RATIONALE_ABC"]
        m = score(self._preds(["ket_luan_duoc", "ket_luan_duoc"]), qs)
        report = format_report(m)
        self.assertNotIn("SECRET_QUESTION_XYZ", report)
        self.assertNotIn("SECRET_RATIONALE_ABC", report)

    def test_anti_leakage_explanation(self):
        preds = [{"id": "Q01", "verdict": "bi_bac",
                  "explanation": "LEAKED_EXPLANATION_TEXT"}]
        m = score(preds, self._qs(["ket_luan_duoc"]))
        self.assertNotIn("LEAKED_EXPLANATION_TEXT", format_report(m))

    def test_score_file_roundtrip(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            qs = self._qs(["ket_luan_duoc", "bi_bac"])
            preds = self._preds(["ket_luan_duoc", "bi_bac"])
            qp = td / "q.json"
            pp = td / "p.json"
            qp.write_text(json.dumps({"cau_hoi": qs}, ensure_ascii=False),
                          encoding="utf-8")
            pp.write_text(json.dumps({"summary": {}, "results": preds},
                                     ensure_ascii=False), encoding="utf-8")
            m = score_file(pp, qp)
            self.assertEqual(m["accuracy"], 1.0)
            self.assertEqual(m["total"], 2)


class TestResolveProvider(unittest.TestCase):
    def test_explicit_llm_client(self):
        self.assertEqual(resolve_provider("llm_client"), "llm_client")

    def test_explicit_env_llm(self):
        self.assertEqual(resolve_provider("env_llm"), "env_llm")

    def test_auto_ckey_env(self):
        old = os.environ.get("KLTN_LLM_RUN")
        os.environ["KLTN_LLM_RUN"] = "ckey"
        try:
            self.assertEqual(resolve_provider("auto"), "llm_client")
        finally:
            if old is None:
                os.environ.pop("KLTN_LLM_RUN", None)
            else:
                os.environ["KLTN_LLM_RUN"] = old


class TestCompareContingency(unittest.TestCase):
    """Paired contingency counts and ID invariants."""
    def test_all_correct(self):
        g = {"Q01": "ket_luan_duoc", "Q02": "bi_bac", "Q03": "chua_du_can_cu"}
        r = compare(dict(g), dict(g), g, "dev")
        ct = r["contingency"]
        self.assertEqual(len(ct["both_correct"]), 3)
        self.assertEqual(len(ct["ns_only_correct"]), 0)
        self.assertEqual(len(ct["baseline_only_correct"]), 0)
        self.assertEqual(len(ct["both_wrong"]), 0)
        self.assertEqual(r["delta"], 0.0)

    def test_mixed(self):
        g = {"Q01": "ket_luan_duoc", "Q02": "bi_bac",
             "Q03": "chua_du_can_cu", "Q04": "khong_tra_loi"}
        ns = {"Q01": "ket_luan_duoc", "Q02": "ket_luan_duoc",
              "Q03": "chua_du_can_cu", "Q04": "bi_bac"}
        bl = {"Q01": "bi_bac", "Q02": "bi_bac",
              "Q03": "ket_luan_duoc", "Q04": "bi_bac"}
        r = compare(ns, bl, g, "dev")
        ct = r["contingency"]
        self.assertEqual(ct["both_correct"], [])
        self.assertEqual(sorted(ct["ns_only_correct"]), ["Q01", "Q03"])
        self.assertEqual(ct["baseline_only_correct"], ["Q02"])
        self.assertEqual(ct["both_wrong"], ["Q04"])
        self.assertAlmostEqual(r["delta"], 0.25, places=3)

    def test_id_mismatch_missing(self):
        g = {"Q01": "ket_luan_duoc", "Q02": "bi_bac"}
        with self.assertRaises(ValueError) as ctx:
            compare({"Q01": "ket_luan_duoc"}, dict(g), g, "dev")
        self.assertIn("missing", str(ctx.exception).lower())

    def test_id_mismatch_extra(self):
        g = {"Q01": "ket_luan_duoc"}
        bl = {"Q01": "ket_luan_duoc", "Q02": "bi_bac"}
        with self.assertRaises(ValueError) as ctx:
            compare(dict(g), bl, g, "heldout")
        self.assertIn("extra", str(ctx.exception).lower())

    def test_dup_ns_id(self):
        f = tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl",
            delete=False, encoding="utf-8", newline="\n")
        f.write('{"id":"Q01","ket_qua":"ket_luan_duoc"}\n')
        f.write('{"id":"Q01","ket_qua":"bi_bac"}\n')
        f.close(); p = Path(f.name)
        try:
            with self.assertRaises(ValueError):
                _load_ns_predictions(p)
        finally: p.unlink()

    def test_prf1(self):
        g = {"Q01": "ket_luan_duoc", "Q02": "ket_luan_duoc",
             "Q03": "bi_bac", "Q04": "bi_bac"}
        ns = {"Q01": "ket_luan_duoc", "Q02": "ket_luan_duoc",
              "Q03": "ket_luan_duoc", "Q04": "bi_bac"}
        bl = {"Q01": "ket_luan_duoc", "Q02": "bi_bac",
              "Q03": "bi_bac", "Q04": "bi_bac"}
        r = compare(ns, bl, g, "dev")
        self.assertAlmostEqual(r["per_label_ns"]["ket_luan_duoc"]["precision"], 2/3, places=3)
        self.assertEqual(r["per_label_ns"]["ket_luan_duoc"]["recall"], 1.0)
        self.assertEqual(r["per_label_bl"]["ket_luan_duoc"]["recall"], 0.5)


class TestCompareSplitLabel(unittest.TestCase):
    """Split tag embedded in Markdown and LaTeX outputs."""
    def _r(self, s):
        g = {"Q01": "ket_luan_duoc"}
        return compare(g, g, g, s)

    def test_dev_md(self):
        md = format_markdown(self._r("dev"))
        self.assertIn("dev", md); self.assertIn("Dev-only", md)

    def test_heldout_md(self):
        md = format_markdown(self._r("heldout"))
        self.assertIn("heldout", md); self.assertIn("Heldout split", md)

    def test_dev_tex(self):
        tex = format_latex(self._r("dev"))
        self.assertIn("dev", tex); self.assertIn("tab:paired-dev", tex)

    def test_heldout_tex(self):
        tex = format_latex(self._r("heldout"))
        self.assertIn("heldout", tex); self.assertIn("tab:paired-heldout", tex)

class TestCompareAntiLeakage(unittest.TestCase):
    """No cau_hoi, can_cu, raw completions, or Prolog traces in output."""
    def test_md_clean(self):
        g = {"Q01": "ket_luan_duoc"}
        md = format_markdown(compare(g, g, g, "dev"))
        for t in ('"cau_hoi"', '"can_cu"', '"explanation"', '"verdict_raw"'):
            self.assertNotIn(t, md)

    def test_tex_clean(self):
        g = {"Q01": "ket_luan_duoc"}
        tex = format_latex(compare(g, g, g, "dev"))
        for t in ('"cau_hoi"', '"can_cu"', '"explanation"', '"verdict_raw"'):
            self.assertNotIn(t, tex)

    def test_check_raises(self):
        with self.assertRaises(ValueError):
            _check_anti_leakage('has "cau_hoi" in it')
        with self.assertRaises(ValueError):
            _check_anti_leakage('has "can_cu" in it')
        _check_anti_leakage("safe Q01 only")


class TestCompareLoaders(unittest.TestCase):
    """NS JSONL and baseline JSON file loaders."""
    def test_ns_jsonl(self):
        f = tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl",
            delete=False, encoding="utf-8", newline="\n")
        f.write('{"id":"Q01","ket_qua":"ket_luan_duoc"}\n')
        f.write('{"id":"Q02","ket_qua":"bi_bac"}\n')
        f.close(); p = Path(f.name)
        try:
            self.assertEqual(_load_ns_predictions(p),
                {"Q01": "ket_luan_duoc", "Q02": "bi_bac"})
        finally: p.unlink()

    def test_bl_json(self):
        data = {"summary": {}, "results": [
            {"id": "Q01", "verdict": "concluded"},
            {"id": "Q02", "verdict": "refuted"}]}
        f = tempfile.NamedTemporaryFile(mode="w", suffix=".json",
            delete=False, encoding="utf-8", newline="\n")
        f.write(json.dumps(data)); f.close(); p = Path(f.name)
        try:
            preds = _load_baseline_predictions(p)
            self.assertEqual(preds["Q01"], "ket_luan_duoc")
            self.assertEqual(preds["Q02"], "bi_bac")
        finally: p.unlink()


class TestNSStatusNormalisation(unittest.TestCase):
    """answering.py emits 'chua_hoi'/'loi' when no verdict is available.

    These must map to abstention (khong_tra_loi) so the paired comparator
    counts them as misses rather than crashing or matching by accident.
    """

    def _write_jsonl(self, rows):
        f = tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl",
            delete=False, encoding="utf-8", newline="\n")
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
        f.close()
        return Path(f.name)

    def test_chua_hoi_maps_to_abstention(self):
        p = self._write_jsonl([{"id": "Q01", "ket_qua": "chua_hoi"}])
        try:
            self.assertEqual(_load_ns_predictions(p)["Q01"], "khong_tra_loi")
        finally:
            p.unlink()

    def test_loi_maps_to_abstention(self):
        p = self._write_jsonl([{"id": "Q01", "ket_qua": "loi"}])
        try:
            self.assertEqual(_load_ns_predictions(p)["Q01"], "khong_tra_loi")
        finally:
            p.unlink()

    def test_real_verdicts_pass_through(self):
        rows = [{"id": f"Q{i:02d}", "ket_qua": v} for i, v in enumerate(
            ["ket_luan_duoc", "bi_bac", "chua_du_can_cu", "khong_tra_loi"], 1)]
        p = self._write_jsonl(rows)
        try:
            preds = _load_ns_predictions(p)
            self.assertEqual(preds["Q01"], "ket_luan_duoc")
            self.assertEqual(preds["Q02"], "bi_bac")
            self.assertEqual(preds["Q03"], "chua_du_can_cu")
            self.assertEqual(preds["Q04"], "khong_tra_loi")
        finally:
            p.unlink()

    def test_mixed_status_and_verdicts(self):
        """Realistic mix: some answered, some chua_hoi, some loi."""
        rows = [
            {"id": "Q01", "ket_qua": "ket_luan_duoc"},
            {"id": "Q02", "ket_qua": "chua_hoi"},
            {"id": "Q03", "ket_qua": "loi"},
            {"id": "Q04", "ket_qua": "bi_bac"},
        ]
        p = self._write_jsonl(rows)
        try:
            preds = _load_ns_predictions(p)
            self.assertEqual(preds["Q01"], "ket_luan_duoc")
            self.assertEqual(preds["Q02"], "khong_tra_loi")
            self.assertEqual(preds["Q03"], "khong_tra_loi")
            self.assertEqual(preds["Q04"], "bi_bac")
        finally:
            p.unlink()

    def test_status_tokens_in_set(self):
        """Document the exact set of NS status tokens we normalise."""
        self.assertEqual(_NS_STATUS_TO_ABSTAIN, {"chua_hoi", "loi"})

    def test_paired_compare_with_status_tokens(self):
        """End-to-end: NS has chua_hoi/loi, baseline has verdicts, gold exists."""
        g = {"Q01": "ket_luan_duoc", "Q02": "bi_bac",
             "Q03": "chua_du_can_cu", "Q04": "khong_tra_loi"}
        ns = {"Q01": "ket_luan_duoc", "Q02": "khong_tra_loi",
              "Q03": "khong_tra_loi", "Q04": "khong_tra_loi"}
        bl = {"Q01": "ket_luan_duoc", "Q02": "bi_bac",
              "Q03": "chua_du_can_cu", "Q04": "khong_tra_loi"}
        r = compare(ns, bl, g, "dev")
        self.assertEqual(r["ns_correct"], 2)
        self.assertEqual(r["bl_correct"], 4)
        self.assertAlmostEqual(r["delta"], -0.5, places=3)


# ---- run_eval_pipeline tests -----------------------------------------------

class TestEvalPipelineDevReplay(unittest.TestCase):
    """Dev split: full pipeline with synthetic fixtures, replay mode."""

    def setUp(self):
        self._tmpdir = tempfile.mkdtemp(prefix="kltn_eval_dev_")
        self._td = Path(self._tmpdir)
        self._questions = [
            {"id": "Q01", "cau_hoi": "Hoi 1?", "dap_an": "ket_luan_duoc",
             "ngay": "2025-01-01"},
            {"id": "Q02", "cau_hoi": "Hoi 2?", "dap_an": "bi_bac",
             "ngay": "2025-02-01"},
            {"id": "Q03", "cau_hoi": "Hoi 3?", "dap_an": "chua_du_can_cu",
             "ngay": "2025-03-01"},
        ]
        self._q_path = self._td / "questions.json"
        self._q_path.write_text(
            json.dumps({"cau_hoi": self._questions}, ensure_ascii=False),
            encoding="utf-8")
        preds = {
            "summary": {"total": 3, "correct": 2, "accuracy": 0.6667},
            "results": [
                {"id": "Q01", "verdict": "ket_luan_duoc", "correct": True,
                 "cache_hit": True},
                {"id": "Q02", "verdict": "bi_bac", "correct": True,
                 "cache_hit": True},
                {"id": "Q03", "verdict": "ket_luan_duoc", "correct": False,
                 "cache_hit": True},
            ],
        }
        self._bl_out = self._td / "baseline.json"
        self._bl_out.write_text(
            json.dumps(preds, ensure_ascii=False), encoding="utf-8")
        self._report_out = self._td / "report.md"

    def tearDown(self):
        import shutil
        shutil.rmtree(self._tmpdir, ignore_errors=True)

    def test_dev_replay_end_to_end(self):
        from unittest.mock import patch

        def fake_run_batch(*a, **kw):
            return {"total": 3, "correct": 2, "accuracy": 0.6667}

        with patch("utils.baselines.run_eval_pipeline.run_batch",
                    side_effect=fake_run_batch):
            result = run_pipeline(
                split="dev", questions_path=str(self._q_path),
                baseline_out=str(self._bl_out), mode="replay",
                report_out=str(self._report_out))

        self.assertTrue(self._report_out.exists())
        report = self._report_out.read_text(encoding="utf-8")
        self.assertIn("dev", report)
        self.assertIn("0.6667", report)
        self.assertNotIn("SHA-256", report)
        for token in ('"cau_hoi"', '"can_cu"', '"explanation"',
                      '"verdict_raw"'):
            self.assertNotIn(token, report)
        self.assertNotIn("Hoi 1?", report)
        self.assertIsNone(result["freeze"])
        self.assertIsNone(result["comparison"])

    def test_dev_replay_tex_report(self):
        from unittest.mock import patch
        tex_out = self._td / "report.tex"

        def fake_run_batch(*a, **kw):
            return {"total": 3, "correct": 2, "accuracy": 0.6667}

        with patch("utils.baselines.run_eval_pipeline.run_batch",
                    side_effect=fake_run_batch):
            run_pipeline(
                split="dev", questions_path=str(self._q_path),
                baseline_out=str(self._bl_out), mode="replay",
                report_out=str(tex_out))

        self.assertTrue(tex_out.exists())
        tex = tex_out.read_text(encoding="utf-8")
        self.assertIn(r"\begin{table}", tex)
        self.assertIn("tab:eval-dev", tex)

    def test_dev_with_ns_comparison(self):
        from unittest.mock import patch
        ns_path = self._td / "ns.jsonl"
        ns_rows = [
            {"id": "Q01", "ket_qua": "ket_luan_duoc"},
            {"id": "Q02", "ket_qua": "bi_bac"},
            {"id": "Q03", "ket_qua": "chua_du_can_cu"},
        ]
        with open(ns_path, "w", encoding="utf-8", newline="\n") as f:
            for row in ns_rows:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")

        def fake_run_batch(*a, **kw):
            return {"total": 3, "correct": 2, "accuracy": 0.6667}

        with patch("utils.baselines.run_eval_pipeline.run_batch",
                    side_effect=fake_run_batch):
            result = run_pipeline(
                split="dev", questions_path=str(self._q_path),
                baseline_out=str(self._bl_out), mode="replay",
                report_out=str(self._report_out),
                ns_predictions_path=str(ns_path))

        self.assertIsNotNone(result["comparison"])
        report = self._report_out.read_text(encoding="utf-8")
        self.assertIn("Paired Comparison", report)
        self.assertIn("NS accuracy", report)


class TestEvalPipelineHeldoutAntiLeakage(unittest.TestCase):
    """Heldout split: SHA-256 in header, no raw data in report."""

    def setUp(self):
        self._tmpdir = tempfile.mkdtemp(prefix="kltn_eval_heldout_")
        self._td = Path(self._tmpdir)
        self._secret_q = "SECRET_HELDOUT_QUESTION_XYZ"
        self._secret_cc = "SECRET_RATIONALE_ABC"
        heldout = [
            {"id": "H01", "cau_hoi": self._secret_q, "ngay": "2025-06-01",
             "dap_an": "ket_luan_duoc", "can_cu": [self._secret_cc]},
            {"id": "H02", "cau_hoi": "Another heldout Q", "ngay": "2025-07-01",
             "dap_an": "bi_bac"},
        ]
        self._heldout_path = self._td / "heldout.jsonl"
        with open(self._heldout_path, "w", encoding="utf-8", newline="\n") as f:
            for rec in heldout:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        preds = {
            "summary": {"total": 2, "correct": 1, "accuracy": 0.5},
            "results": [
                {"id": "H01", "verdict": "ket_luan_duoc", "correct": True,
                 "cache_hit": True},
                {"id": "H02", "verdict": "ket_luan_duoc", "correct": False,
                 "cache_hit": True},
            ],
        }
        self._bl_out = self._td / "baseline.json"
        self._bl_out.write_text(
            json.dumps(preds, ensure_ascii=False), encoding="utf-8")
        self._report_out = self._td / "report.md"

    def tearDown(self):
        import shutil
        shutil.rmtree(self._tmpdir, ignore_errors=True)

    def test_heldout_sha256_in_report(self):
        from unittest.mock import patch

        def fake_run_batch(*a, **kw):
            return {"total": 2, "correct": 1, "accuracy": 0.5}

        with patch("utils.baselines.run_eval_pipeline.run_batch",
                    side_effect=fake_run_batch):
            result = run_pipeline(
                split="heldout", questions_path=str(self._heldout_path),
                baseline_out=str(self._bl_out), mode="replay",
                report_out=str(self._report_out), skip_scope=True)

        self.assertTrue(self._report_out.exists())
        report = self._report_out.read_text(encoding="utf-8")
        self.assertIn("SHA-256", report)
        self.assertIn(result["freeze"]["sha256"], report)
        self.assertEqual(result["freeze"]["record_count"], 2)

    def test_heldout_no_leakage(self):
        from unittest.mock import patch

        def fake_run_batch(*a, **kw):
            return {"total": 2, "correct": 1, "accuracy": 0.5}

        with patch("utils.baselines.run_eval_pipeline.run_batch",
                    side_effect=fake_run_batch):
            run_pipeline(
                split="heldout", questions_path=str(self._heldout_path),
                baseline_out=str(self._bl_out), mode="replay",
                report_out=str(self._report_out), skip_scope=True)

        report = self._report_out.read_text(encoding="utf-8")
        self.assertNotIn(self._secret_q, report)
        self.assertNotIn(self._secret_cc, report)
        for token in ('"cau_hoi"', '"can_cu"', '"explanation"',
                      '"verdict_raw"'):
            self.assertNotIn(token, report)

    def test_heldout_invalid_schema_raises(self):
        bad = self._td / "bad.jsonl"
        bad.write_text(
            '{"id":"H01","cau_hoi":"Q","ngay":"2025-01-01",'
            '"dap_an":"wrong"}\n', encoding="utf-8")
        with self.assertRaises(ValueError) as ctx:
            run_pipeline(
                split="heldout", questions_path=str(bad),
                baseline_out=str(self._bl_out), mode="replay",
                report_out=str(self._report_out), skip_scope=True)
        self.assertIn("validation failed", str(ctx.exception).lower())




class TestMcNemarExact(unittest.TestCase):
    """Exact binomial McNemar p-value — stable at small N=30/34."""

    def test_no_discordant_pairs(self):
        """b+c=0 → p=1.0 (cannot reject H0 with no discordance)."""
        self.assertEqual(mcnemar_p(0, 0), 1.0)

    def test_symmetric_discordance(self):
        """b=c → p=1.0 (perfectly balanced discordance, no evidence for H1)."""
        self.assertEqual(mcnemar_p(5, 5), 1.0)
        self.assertEqual(mcnemar_p(1, 1), 1.0)
        self.assertEqual(mcnemar_p(10, 10), 1.0)

    def test_asymmetric_discordance(self):
        """b>>c → small p (strong evidence NS is better)."""
        p = mcnemar_p(8, 0)
        self.assertLess(p, 0.01)
        # Exact: P(X<=0 | n=8, p=0.5) = 1/256; two-sided = 2/256
        self.assertAlmostEqual(p, 2 / 256, places=6)

    def test_moderate_asymmetry(self):
        """b=7, c=1 → moderate evidence."""
        p = mcnemar_p(7, 1)
        # P(X<=1 | n=8, p=0.5) = (C(8,0)+C(8,1))/256 = 9/256
        # two-sided = 18/256
        self.assertAlmostEqual(p, 18 / 256, places=6)

    def test_single_discordant_pair(self):
        """b=1, c=0 → p=1.0 (single pair, cannot be significant)."""
        p = mcnemar_p(1, 0)
        # P(X<=0 | n=1, p=0.5) = 0.5; two-sided = min(1.0, 1.0) = 1.0
        self.assertAlmostEqual(p, 1.0, places=6)

    def test_symmetry_property(self):
        """mcnemar_p(b,c) == mcnemar_p(c,b) — test is symmetric."""
        for b, c in [(3, 7), (0, 5), (10, 2), (1, 4)]:
            self.assertAlmostEqual(mcnemar_p(b, c), mcnemar_p(c, b), places=10)

    def test_p_bounded_zero_one(self):
        """p-value always in [0, 1]."""
        for b in range(15):
            for c in range(15):
                p = mcnemar_p(b, c)
                self.assertGreaterEqual(p, 0.0)
                self.assertLessEqual(p, 1.0)


class TestCompareMcNemarIntegration(unittest.TestCase):
    """compare() returns mcnemar_b, mcnemar_c, mcnemar_p fields."""

    def test_compare_includes_mcnemar(self):
        g = {"Q01": "ket_luan_duoc", "Q02": "bi_bac",
             "Q03": "chua_du_can_cu", "Q04": "khong_tra_loi"}
        ns = {"Q01": "ket_luan_duoc", "Q02": "ket_luan_duoc",
              "Q03": "chua_du_can_cu", "Q04": "khong_tra_loi"}
        bl = {"Q01": "bi_bac", "Q02": "bi_bac",
              "Q03": "ket_luan_duoc", "Q04": "khong_tra_loi"}
        r = compare(ns, bl, g, "dev")
        self.assertIn("mcnemar_b", r)
        self.assertIn("mcnemar_c", r)
        self.assertIn("mcnemar_p", r)
        # Q01: NS correct, BL wrong → b; Q02: NS wrong, BL correct → c
        # Q03: NS correct, BL wrong → b; Q04: both correct
        self.assertEqual(r["mcnemar_b"], 2)
        self.assertEqual(r["mcnemar_c"], 1)
        self.assertAlmostEqual(r["mcnemar_p"], mcnemar_p(2, 1), places=6)

    def test_compare_all_agree_mcnemar(self):
        """Both systems identical → b=c=0, p=1.0."""
        g = {"Q01": "ket_luan_duoc", "Q02": "bi_bac"}
        r = compare(dict(g), dict(g), g, "dev")
        self.assertEqual(r["mcnemar_b"], 0)
        self.assertEqual(r["mcnemar_c"], 0)
        self.assertEqual(r["mcnemar_p"], 1.0)

    def test_markdown_contains_mcnemar(self):
        g = {"Q01": "ket_luan_duoc"}
        md = format_markdown(compare(g, g, g, "dev"))
        self.assertIn("McNemar", md)
        self.assertIn("Discordant", md)

    def test_latex_contains_mcnemar_comment(self):
        g = {"Q01": "ket_luan_duoc"}
        tex = format_latex(compare(g, g, g, "dev"))
        self.assertIn("McNemar", tex)


class TestExportPairedMcNemar(unittest.TestCase):
    """export_paper_tables.render_paired surfaces McNemar in table footer."""

    def _result(self, b=3, c=1):
        return {
            "split": "dev", "total": b + c + 10,
            "ns_accuracy": 0.8, "ns_correct": b + 8,
            "bl_accuracy": 0.7, "bl_correct": c + 8, "delta": 0.1,
            "per_label_ns": {}, "per_label_bl": {},
            "contingency": {
                "both_correct": [f"Q{i:02d}" for i in range(8)],
                "ns_only_correct": [f"Q{i:02d}" for i in range(8, 8 + b)],
                "baseline_only_correct": [f"Q{i:02d}" for i in range(8 + b, 8 + b + c)],
                "both_wrong": [f"Q{i:02d}" for i in range(8 + b + c, 8 + b + c + 2)],
            },
            "mcnemar_b": b, "mcnemar_c": c,
            "mcnemar_p": round(mcnemar_p(b, c), 6),
        }

    def test_mcnemar_in_paired_tex(self):
        tex = render_paired(self._result(3, 1))
        self.assertIn("Discordant", tex)
        self.assertIn("McNemar", tex)
        self.assertIn("b=3", tex)
        self.assertIn("c=1", tex)

    def test_mcnemar_no_leakage(self):
        tex = render_paired(self._result(5, 2))
        for token in ("cau_hoi", "can_cu", "verdict_raw"):
            self.assertNotIn(token, tex)

    def test_mcnemar_fallback_computes_on_the_fly(self):
        """If mcnemar_p not in result, render_paired computes it."""
        r = self._result(4, 0)
        del r["mcnemar_p"]
        tex = render_paired(r)
        self.assertIn("McNemar", tex)
        self.assertIn("p=", tex)


# ---- run_milestone_eval tests -----------------------------------------------

class TestMilestoneEvalDevReplay(unittest.TestCase):
    """End-to-end dev replay via run_milestone_eval with synthetic fixtures."""

    def setUp(self):
        self._tmpdir = tempfile.mkdtemp(prefix="kltn_milestone_")
        self._td = Path(self._tmpdir)
        self._questions = [
            {"id": "Q01", "cau_hoi": "Hoi 1?", "dap_an": "ket_luan_duoc",
             "ngay": "2025-01-01"},
            {"id": "Q02", "cau_hoi": "Hoi 2?", "dap_an": "bi_bac",
             "ngay": "2025-02-01"},
            {"id": "Q03", "cau_hoi": "Hoi 3?", "dap_an": "chua_du_can_cu",
             "ngay": "2025-03-01"},
        ]
        self._q_path = self._td / "questions.json"
        self._q_path.write_text(
            json.dumps({"cau_hoi": self._questions}, ensure_ascii=False),
            encoding="utf-8")
        preds = {"summary": {"total": 3, "correct": 2, "accuracy": 0.6667},
                  "results": [
                      {"id": "Q01", "verdict": "ket_luan_duoc", "correct": True,
                        "cache_hit": True},
                      {"id": "Q02", "verdict": "bi_bac", "correct": True,
                        "cache_hit": True},
                      {"id": "Q03", "verdict": "ket_luan_duoc", "correct": False,
                        "cache_hit": True},
                  ]}
        self._bl_out = self._td / "baseline.json"
        self._bl_out.write_text(
            json.dumps(preds, ensure_ascii=False), encoding="utf-8")
        ns_path = self._td / "ns.jsonl"
        ns_rows = [
            {"id": "Q01", "ket_qua": "ket_luan_duoc"},
            {"id": "Q02", "ket_qua": "bi_bac"},
            {"id": "Q03", "ket_qua": "chua_du_can_cu"},
        ]
        with open(ns_path, "w", encoding="utf-8", newline="\n") as f:
            for row in ns_rows:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        self._ns_path = ns_path
        self._out_dir = self._td / "out"

    def tearDown(self):
        import shutil
        shutil.rmtree(self._tmpdir, ignore_errors=True)

    def test_dev_replay_produces_output_files(self):
        """Verify .md, .json, .tex outputs are created and clean."""
        from unittest.mock import patch
        import scripts.run_milestone_eval as mod

        out_dir = self._out_dir

        def fake_run_cmd(label, cmd, cwd=None):
            # Simulate file creation that the real subprocesses would do
            out_dir.mkdir(parents=True, exist_ok=True)
            md = out_dir / "dev_paired_comparison.md"
            tex = out_dir / "dev_paired_table.tex"
            if "run_eval_pipeline" in " ".join(str(c) for c in cmd):
                md.write_text(
                    "# Paired Comparison -- split: **dev**\n"
                    "**Total:** 3\n**NS accuracy:** 3/3 = 1.0\n",
                    encoding="utf-8")
            if "export_paper_tables" in " ".join(str(c) for c in cmd):
                tex.write_text(
                    r"% Paired comparison table -- dev" + "\n"
                    r"\begin{table}[ht]" + "\n"
                    r"\label{tab:paired-dev}" + "\n"
                    r"\end{table}" + "\n",
                    encoding="utf-8")
            return 0

        def fake_run_capture(cmd, cwd=None):
            fake_json = json.dumps({
                "split": "dev", "total": 3,
                "ns_accuracy": 1.0, "ns_correct": 3,
                "bl_accuracy": 0.6667, "bl_correct": 2, "delta": 0.3333,
                "per_label_ns": {}, "per_label_bl": {},
                "contingency": {
                    "both_correct": ["Q01", "Q02"],
                    "ns_only_correct": ["Q03"],
                    "baseline_only_correct": [],
                    "both_wrong": [],
                },
                "mcnemar_b": 1, "mcnemar_c": 0, "mcnemar_p": 1.0,
                "contingency_counts": {
                    "both_correct": 2, "ns_only_correct": 1,
                    "baseline_only_correct": 0, "both_wrong": 0,
                },
            }, ensure_ascii=False, indent=2)
            return 0, fake_json, ""

        with patch.object(mod, "_run_cmd", side_effect=fake_run_cmd), \
             patch.object(mod, "_run_capture", side_effect=fake_run_capture):
            rc = mod.main([
                "--split", "dev",
                "--ns-predictions", str(self._ns_path),
                "--questions", str(self._q_path),
                "--baseline-out", str(self._bl_out),
                "--out-dir", str(self._out_dir),
            ])

        self.assertEqual(rc, 0)
        md = self._out_dir / "dev_paired_comparison.md"
        jf = self._out_dir / "dev_paired_metrics.json"
        tf = self._out_dir / "dev_paired_table.tex"
        self.assertTrue(md.exists(), "Markdown output missing")
        self.assertTrue(jf.exists(), "JSON output missing")
        self.assertTrue(tf.exists(), "LaTeX output missing")
        # Anti-leakage: no raw question text in outputs
        md_text = md.read_text(encoding="utf-8")
        self.assertNotIn("Hoi 1?", md_text)
        tex_text = tf.read_text(encoding="utf-8")
        for token in ("cau_hoi", "can_cu", "verdict_raw"):
            self.assertNotIn(token, tex_text)


# ---- extract_kb_stats tests -------------------------------------------------

class TestExtractKbStats(unittest.TestCase):
    """Verify KB stats parser on synthetic report fixtures."""

    def setUp(self):
        self._tmpdir = tempfile.mkdtemp(prefix="kltn_kbstats_")
        self._td = Path(self._tmpdir)

    def tearDown(self):
        import shutil
        shutil.rmtree(self._tmpdir, ignore_errors=True)

    def _make_report_dir(self, base):
        for sub in ("parse", "concepts", "predicates", "rules", "graph",
                     "exceptions_explicit", "implicit_exceptions",
                     "checks", "refs"):
            (base / sub).mkdir(parents=True)

    def test_parse_report_extraction(self):
        import scripts.extract_kb_stats as mod
        rd = self._td / "run_reports"
        self._make_report_dir(rd)
        (rd / "parse" / "parse_report_BLLD_45-2019.txt").write_text(
            "số đơn vị theo loại: {'chuong': 17, 'dieu': 220, 'khoan': 638}\n"
            "số Điều: 220 (manifest 220)\n", encoding="utf-8")
        result = mod.parse_parse_report(rd, "BLLD_45-2019")
        self.assertEqual(result["articles"], 220)
        self.assertEqual(result["total_units"], 17 + 220 + 638)

    def test_rules_report_extraction(self):
        import scripts.extract_kb_stats as mod
        rd = self._td / "run_reports"
        self._make_report_dir(rd)
        (rd / "rules" / "rules_report_BLLD_45-2019.txt").write_text(
            "quy tắc: 1142 (cô lập 53); cạnh ngoại lệ dùng: 51; "
            "quan hệ chặn: 187\n", encoding="utf-8")
        result = mod.parse_rules_report(rd, "BLLD_45-2019")
        self.assertEqual(result["rules"], 1142)
        self.assertEqual(result["isolated_rules"], 53)
        self.assertEqual(result["blocking_relations"], 187)

    def test_graph_report_extraction(self):
        import scripts.extract_kb_stats as mod
        rd = self._td / "run_reports"
        self._make_report_dir(rd)
        (rd / "graph" / "graph_report.txt").write_text(
            "cạnh ngữ nghĩa: 2806 {'refers_to': 2103, 'exception_of': 385}\n",
            encoding="utf-8")
        result = mod.parse_graph_report(rd)
        self.assertEqual(result["total_edges"], 2806)
        self.assertEqual(result["refers_to"], 2103)
        self.assertEqual(result["exception_of"], 385)

    def test_checks_report_extraction(self):
        import scripts.extract_kb_stats as mod
        rd = self._td / "run_reports"
        self._make_report_dir(rd)
        (rd / "checks" / "checks_report.txt").write_text(
            "tổng kiểm lỗi: 0\n", encoding="utf-8")
        result = mod.parse_checks(rd)
        self.assertEqual(result["check_errors"], 0)

    def test_render_markdown_output(self):
        import scripts.extract_kb_stats as mod
        stats = [
            {"label": "A", "articles": 220, "rules": 1142},
            {"label": "B", "articles": 220, "rules": 1298},
        ]
        out = self._td / "summary.md"
        text = mod.render_markdown(stats, out)
        self.assertTrue(out.exists())
        self.assertIn("220", text)
        self.assertIn("1142", text)
        self.assertIn("1298", text)

    def test_missing_report_returns_empty(self):
        import scripts.extract_kb_stats as mod
        rd = self._td / "nonexistent"
        result = mod.parse_parse_report(rd)
        self.assertEqual(result, {})


# ---- verify_git_antileak tests -----------------------------------------------

class TestGitAntileak(unittest.TestCase):
    """Git anti-leakage guard: verify zero heldout files tracked."""

    def test_check_passes_with_clean_index(self):
        from scripts.verify_git_antileak import check_git_antileak
        passed, violations = check_git_antileak()
        self.assertTrue(passed)
        self.assertEqual(len(violations), 0)


if __name__ == "__main__":
    unittest.main()


# ---- Manifest tests --------------------------------------------------------

class TestWriteManifest(unittest.TestCase):
    """--write-manifest: JSON receipt with ONLY aggregate counts + SHA-256."""

    def _write_jsonl(self, records):
        f = tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl",
                                        delete=False, encoding="utf-8", newline="\n")
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        f.close()
        return Path(f.name)

    def test_manifest_contains_only_allowed_keys(self):
        from utils.baselines.heldout_freeze import freeze, write_manifest
        recs = [
            {"id": "H01", "cau_hoi": "Q1?", "ngay": "2025-06-01",
             "dap_an": "ket_luan_duoc"},
            {"id": "H02", "cau_hoi": "Q2?", "ngay": "2025-07-01",
             "dap_an": "bi_bac"},
        ]
        path = self._write_jsonl(recs)
        manifest_path = path.parent / "manifest.json"
        try:
            receipt = freeze(path, skip_scope=True)
            write_manifest(receipt, manifest_path)
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            allowed = {"file", "record_count", "label_counts", "sha256",
                       "schema_errors", "scope_warnings", "valid",
                       "temporal_counts", "rule4_compliant",
                       "out_of_scope_temporal"}
            self.assertEqual(set(manifest.keys()), allowed)
        finally:
            path.unlink()
            manifest_path.unlink()

    def test_manifest_no_question_text(self):
        from utils.baselines.heldout_freeze import freeze, write_manifest
        recs = [{"id": "H01", "cau_hoi": "SECRET_QUESTION_XYZ",
                 "ngay": "2025-01-01", "dap_an": "ket_luan_duoc",
                 "can_cu": ["SECRET_CAN_CU_ABC"]}]
        path = self._write_jsonl(recs)
        manifest_path = path.parent / "manifest.json"
        try:
            receipt = freeze(path, skip_scope=True)
            write_manifest(receipt, manifest_path)
            manifest_text = manifest_path.read_text(encoding="utf-8")
            self.assertNotIn("SECRET_QUESTION_XYZ", manifest_text)
            self.assertNotIn("SECRET_CAN_CU_ABC", manifest_text)
        finally:
            path.unlink()
            manifest_path.unlink()

    def test_manifest_label_counts(self):
        from utils.baselines.heldout_freeze import freeze, write_manifest
        recs = [
            {"id": "H01", "cau_hoi": "Q1?", "ngay": "2025-01-01",
             "dap_an": "ket_luan_duoc"},
            {"id": "H02", "cau_hoi": "Q2?", "ngay": "2025-02-01",
             "dap_an": "ket_luan_duoc"},
            {"id": "H03", "cau_hoi": "Q3?", "ngay": "2025-03-01",
             "dap_an": "bi_bac"},
        ]
        path = self._write_jsonl(recs)
        manifest_path = path.parent / "manifest.json"
        try:
            receipt = freeze(path, skip_scope=True)
            write_manifest(receipt, manifest_path)
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(manifest["label_counts"]["ket_luan_duoc"], 2)
            self.assertEqual(manifest["label_counts"]["bi_bac"], 1)
        finally:
            path.unlink()
            manifest_path.unlink()


class TestVerifyManifest(unittest.TestCase):
    """--verify-manifest: SHA-256 and record count match/tamper detection."""

    def _write_jsonl(self, records):
        f = tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl",
                                        delete=False, encoding="utf-8", newline="\n")
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        f.close()
        return Path(f.name)

    def test_verify_match(self):
        from utils.baselines.heldout_freeze import (
            freeze, write_manifest, verify_manifest)
        recs = [{"id": "H01", "cau_hoi": "Q?", "ngay": "2025-01-01",
                 "dap_an": "ket_luan_duoc"}]
        path = self._write_jsonl(recs)
        manifest_path = path.parent / "manifest.json"
        try:
            receipt = freeze(path, skip_scope=True)
            write_manifest(receipt, manifest_path)
            result = verify_manifest(path, manifest_path, skip_scope=True)
            self.assertTrue(result["ok"])
            self.assertTrue(result["sha256_match"])
            self.assertTrue(result["count_match"])
        finally:
            path.unlink()
            manifest_path.unlink()

    def test_verify_tamper_detection(self):
        from utils.baselines.heldout_freeze import (
            freeze, write_manifest, verify_manifest)
        recs = [{"id": "H01", "cau_hoi": "Q?", "ngay": "2025-01-01",
                 "dap_an": "ket_luan_duoc"}]
        path = self._write_jsonl(recs)
        manifest_path = path.parent / "manifest.json"
        try:
            receipt = freeze(path, skip_scope=True)
            write_manifest(receipt, manifest_path)
            with open(path, "a", encoding="utf-8") as f:
                f.write(json.dumps({"id": "H02", "cau_hoi": "Q2?",
                                    "ngay": "2025-02-01",
                                    "dap_an": "bi_bac"}) + "\n")
            result = verify_manifest(path, manifest_path, skip_scope=True)
            self.assertFalse(result["ok"])
            self.assertFalse(result["sha256_match"])
            self.assertFalse(result["count_match"])
        finally:
            path.unlink()
            manifest_path.unlink()


class TestAuditAntiLeakage(unittest.TestCase):
    """Anti-leakage detection on synthetic fixtures."""

    def test_leak_detected(self):
        from scripts.audit_paper_numbers import check_heldout_leakage
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            heldout = td / "heldout.jsonl"
            heldout.write_text(
                '{"id":"H01","cau_hoi":"SECRET_Q_XYZ",'
                '"ngay":"2025-01-01","dap_an":"ket_luan_duoc"}\n',
                encoding="utf-8")
            doc_dir = td / "docs"
            doc_dir.mkdir()
            (doc_dir / "test.md").write_text(
                "Contains SECRET_Q_XYZ leaked\n", encoding="utf-8")
            result = check_heldout_leakage(heldout, [doc_dir])
            self.assertTrue(result["leaked"])
            self.assertEqual(result["leak_count"], 1)

    def test_no_leak(self):
        from scripts.audit_paper_numbers import check_heldout_leakage
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            heldout = td / "heldout.jsonl"
            heldout.write_text(
                '{"id":"H01","cau_hoi":"SECRET_Q_XYZ",'
                '"ngay":"2025-01-01","dap_an":"ket_luan_duoc"}\n',
                encoding="utf-8")
            doc_dir = td / "docs"
            doc_dir.mkdir()
            (doc_dir / "clean.md").write_text(
                "No secrets here\n", encoding="utf-8")
            result = check_heldout_leakage(heldout, [doc_dir])
            self.assertFalse(result["leaked"])
            self.assertEqual(result["leak_count"], 0)


# ---- export_paper_tables tests ---------------------------------------------

class TestExportSplitIsolation(unittest.TestCase):
    """Dev vs heldout caption/label separation — core anti-mislabelling guard."""

    def _single_metrics(self, n=34):
        return {
            "total": n, "correct": n - 2, "accuracy": round((n - 2) / n, 4),
            "per_label": {
                "ket_luan_duoc": {"precision": 0.9091, "recall": 0.8333, "f1": 0.8696},
                "bi_bac": {"precision": 1.0, "recall": 0.8333, "f1": 0.9091},
                "chua_du_can_cu": {"precision": 0.75, "recall": 1.0, "f1": 0.8571},
                "khong_tra_loi": {"precision": 1.0, "recall": 0.4, "f1": 0.5714},
            },
            "confusion": {}, "mismatched_ids": [],
            "cache_hits": 0, "api_calls": 0,
        }

    def test_dev_caption_contains_dev_not_heldout(self):
        tex = render_single_system(self._single_metrics(34), "dev")
        self.assertIn("Development Set (Dev-34)", tex)
        self.assertNotIn("Heldout", tex)

    def test_heldout_caption_contains_heldout_not_dev(self):
        tex = render_single_system(self._single_metrics(30), "heldout")
        self.assertIn("Heldout Test Set (Heldout-30)", tex)
        self.assertNotIn("Development Set", tex)

    def test_dev_label_contains_dev_not_heldout(self):
        tex = render_single_system(self._single_metrics(), "dev")
        self.assertIn(r"\label{tab:single-dev}", tex)
        self.assertNotIn("tab:single-heldout", tex)

    def test_heldout_label_contains_heldout_not_dev(self):
        tex = render_single_system(self._single_metrics(), "heldout")
        self.assertIn(r"\label{tab:single-heldout}", tex)
        self.assertNotIn("tab:single-dev", tex)

    def test_invalid_split_rejected(self):
        with self.assertRaises(ValueError):
            render_single_system(self._single_metrics(), "test")


class TestExportSingleSystemTable(unittest.TestCase):
    """Single-system table structure and LNCS conventions."""

    def _metrics(self):
        return {
            "total": 4, "correct": 3, "accuracy": 0.75,
            "per_label": {
                "ket_luan_duoc": {"precision": 1.0, "recall": 0.75, "f1": 0.8571},
                "bi_bac": {"precision": 0.5, "recall": 1.0, "f1": 0.6667},
                "chua_du_can_cu": {"precision": 0.0, "recall": 0.0, "f1": 0.0},
                "khong_tra_loi": {"precision": 1.0, "recall": 1.0, "f1": 1.0},
            },
        }

    def test_has_booktabs_rules(self):
        tex = render_single_system(self._metrics(), "dev")
        self.assertIn(r"\toprule", tex)
        self.assertIn(r"\midrule", tex)
        self.assertIn(r"\bottomrule", tex)

    def test_has_table_environment(self):
        tex = render_single_system(self._metrics(), "dev")
        self.assertIn(r"\begin{table}", tex)
        self.assertIn(r"\end{table}", tex)

    def test_display_labels_not_internal(self):
        tex = render_single_system(self._metrics(), "dev")
        self.assertIn("Concluded", tex)
        self.assertIn("Refuted", tex)
        self.assertNotIn("ket_luan_duoc", tex)
        self.assertNotIn("bi_bac", tex)

    def test_accuracy_in_caption(self):
        tex = render_single_system(self._metrics(), "dev")
        self.assertIn("0.7500", tex)



class TestExportPairedTable(unittest.TestCase):
    """Paired NS vs BL table with contingency counts."""

    def _result(self, split="dev"):
        return {
            "split": split, "total": 4,
            "ns_accuracy": 0.75, "ns_correct": 3,
            "bl_accuracy": 0.5, "bl_correct": 2, "delta": 0.25,
            "per_label_ns": {
                "ket_luan_duoc": {"precision": 1.0, "recall": 0.75, "f1": 0.8571},
                "bi_bac": {"precision": 0.5, "recall": 1.0, "f1": 0.6667},
                "chua_du_can_cu": {"precision": 0.0, "recall": 0.0, "f1": 0.0},
                "khong_tra_loi": {"precision": 1.0, "recall": 1.0, "f1": 1.0},
            },
            "per_label_bl": {
                "ket_luan_duoc": {"precision": 0.5, "recall": 0.5, "f1": 0.5},
                "bi_bac": {"precision": 0.5, "recall": 0.5, "f1": 0.5},
                "chua_du_can_cu": {"precision": 0.0, "recall": 0.0, "f1": 0.0},
                "khong_tra_loi": {"precision": 1.0, "recall": 1.0, "f1": 1.0},
            },
            "contingency": {
                "both_correct": ["Q01", "Q02"],
                "ns_only_correct": ["Q03"],
                "baseline_only_correct": [],
                "both_wrong": ["Q04"],
            },
        }

    def test_paired_split_isolation_dev(self):
        tex = render_paired(self._result("dev"))
        self.assertIn("Development Set (Dev-4)", tex)
        self.assertIn(r"\label{tab:paired-dev}", tex)
        self.assertNotIn("Heldout", tex)

    def test_paired_split_isolation_heldout(self):
        tex = render_paired(self._result("heldout"))
        self.assertIn("Heldout Test Set (Heldout-4)", tex)
        self.assertIn(r"\label{tab:paired-heldout}", tex)
        self.assertNotIn("Development Set", tex)

    def test_contingency_counts_present(self):
        tex = render_paired(self._result("dev"))
        self.assertIn("Both Correct", tex)
        self.assertIn("NS Only", tex)
        self.assertIn("Baseline Only", tex)
        self.assertIn("Both Wrong", tex)

    def test_delta_in_caption(self):
        tex = render_paired(self._result("dev"))
        self.assertIn("0.2500", tex)

    def test_both_systems_columns(self):
        tex = render_paired(self._result("dev"))
        self.assertIn("Neuro-symbolic", tex)
        self.assertIn("Baseline", tex)



class TestExportAntiLeakage(unittest.TestCase):
    """Anti-leakage: reject input with forbidden keys, assert clean output."""

    def test_input_with_cau_hoi_rejected(self):
        m = {"total": 1, "accuracy": 1.0, "per_label": {},
             "cau_hoi": "secret"}
        with self.assertRaises(ValueError) as ctx:
            render_single_system(m, "dev")
        self.assertIn("cau_hoi", str(ctx.exception))

    def test_input_with_can_cu_rejected(self):
        m = {"total": 1, "accuracy": 1.0, "per_label": {},
             "can_cu": ["secret"]}
        with self.assertRaises(ValueError) as ctx:
            render_single_system(m, "dev")
        self.assertIn("can_cu", str(ctx.exception))

    def test_input_with_explanation_rejected(self):
        m = {"total": 1, "accuracy": 1.0, "per_label": {},
             "explanation": "secret"}
        with self.assertRaises(ValueError) as ctx:
            render_single_system(m, "dev")
        self.assertIn("explanation", str(ctx.exception))

    def test_input_with_verdict_raw_rejected(self):
        m = {"total": 1, "accuracy": 1.0, "per_label": {},
             "verdict_raw": "secret"}
        with self.assertRaises(ValueError) as ctx:
            render_single_system(m, "dev")
        self.assertIn("verdict_raw", str(ctx.exception))

    def test_nested_forbidden_key_rejected(self):
        m = {"total": 1, "accuracy": 1.0, "per_label": {},
             "details": {"cau_hoi": "nested"}}
        with self.assertRaises(ValueError) as ctx:
            render_single_system(m, "dev")
        self.assertIn("cau_hoi", str(ctx.exception))

    def test_clean_output_has_no_forbidden(self):
        m = {"total": 1, "correct": 1, "accuracy": 1.0,
             "per_label": {
                 "ket_luan_duoc": {"precision": 1.0, "recall": 1.0, "f1": 1.0},
                 "bi_bac": {"precision": 0.0, "recall": 0.0, "f1": 0.0},
                 "chua_du_can_cu": {"precision": 0.0, "recall": 0.0, "f1": 0.0},
                 "khong_tra_loi": {"precision": 0.0, "recall": 0.0, "f1": 0.0},
             }}
        tex = render_single_system(m, "dev")
        for f in ("cau_hoi", "can_cu", "verdict_raw"):
            self.assertNotIn(f, tex)

    def test_paired_input_with_leakage_rejected(self):
        r = {"split": "dev", "total": 1, "ns_accuracy": 1.0,
             "bl_accuracy": 1.0, "delta": 0.0,
             "per_label_ns": {}, "per_label_bl": {},
             "contingency": {}, "cau_hoi": "leak"}
        with self.assertRaises(ValueError):
            render_paired(r)



# ---- verify_bib_sync tests -------------------------------------------------

class TestBibSyncParseCiteKeys(unittest.TestCase):
    def test_single_key(self):
        self.assertEqual(parse_cite_keys(r"\cite{foo2024}"), {"foo2024"})

    def test_multiple_keys_comma(self):
        self.assertEqual(parse_cite_keys(r"\cite{a,b,c}"), {"a", "b", "c"})

    def test_multiple_cite_commands(self):
        self.assertEqual(
            parse_cite_keys(r"See \cite{a} and \cite{b,c}"),
            {"a", "b", "c"})

    def test_no_cites(self):
        self.assertEqual(parse_cite_keys("no citations here"), set())


class TestBibSyncParseBibKeys(unittest.TestCase):
    def test_article(self):
        self.assertEqual(
            parse_bib_keys("@article{foo2024,\n  author={F},\n}"),
            {"foo2024"})

    def test_inproceedings(self):
        self.assertEqual(
            parse_bib_keys("@inproceedings{bar2023,\n}"), {"bar2023"})

    def test_multiple_entries(self):
        self.assertEqual(
            parse_bib_keys("@article{a,\n}\n@misc{b,\n}\n@book{c,\n}"),
            {"a", "b", "c"})


class TestBibSyncParseBibitemKeys(unittest.TestCase):
    def test_single_bibitem(self):
        self.assertEqual(
            parse_bibitem_keys(r"\bibitem{guha2024} Guha et al."),
            {"guha2024"})

    def test_multiple_bibitems(self):
        self.assertEqual(
            parse_bibitem_keys(r"\bibitem{a} A. \bibitem{b} B."),
            {"a", "b"})



class TestBibSyncVerify(unittest.TestCase):
    """End-to-end verify() with synthetic fixtures."""

    def setUp(self):
        self._td = Path(tempfile.mkdtemp(prefix="kltn_bibsync_"))

    def tearDown(self):
        import shutil
        shutil.rmtree(self._td, ignore_errors=True)

    def _write(self, name, content):
        p = self._td / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        return p

    def test_clean_pass(self):
        tex = self._write("paper.tex", r"\cite{foo2024} \cite{bar2023}")
        bib = self._write("refs.bib",
                          "@article{foo2024,\n}\n@inproceedings{bar2023,\n}")
        errors, warnings = verify(
            cite_sources=[tex], bib_sources=[bib], bibitem_sources=[])
        self.assertEqual(errors, [])

    def test_missing_key_detected(self):
        tex = self._write("paper.tex", r"\cite{missing_key}")
        bib = self._write("refs.bib", "@article{other2024,\n}")
        errors, _ = verify(
            cite_sources=[tex], bib_sources=[bib], bibitem_sources=[])
        self.assertTrue(any("MISSING" in e and "missing_key" in e
                           for e in errors))

    def test_duplicate_key_across_bibs(self):
        tex = self._write("paper.tex", r"\cite{dup2024}")
        b1 = self._write("a.bib", "@article{dup2024,\n}")
        b2 = self._write("b.bib", "@article{dup2024,\n}")
        errors, _ = verify(
            cite_sources=[tex], bib_sources=[b1, b2], bibitem_sources=[])
        self.assertTrue(any("DUPLICATE" in e and "dup2024" in e
                           for e in errors))

    def test_bibitem_satisfies_cite(self):
        tex = self._write("paper.tex",
                          r"\cite{inline2024} text \bibitem{inline2024} R.")
        errors, _ = verify(
            cite_sources=[tex], bib_sources=[], bibitem_sources=[tex])
        self.assertEqual(errors, [])

    def test_no_cite_sources_no_errors(self):
        bib = self._write("refs.bib", "@article{foo,\n}")
        errors, _ = verify(
            cite_sources=[], bib_sources=[bib], bibitem_sources=[])
        self.assertEqual(errors, [])


# ---- aggregate_ns_runs tests -----------------------------------------------

class TestMeanStd(unittest.TestCase):
    """Sample mean and std (ddof=1) for multi-run variance."""

    def test_single_run(self):
        mean, std = _mean_std([0.8])
        self.assertAlmostEqual(mean, 0.8)
        self.assertAlmostEqual(std, 0.0)

    def test_identical_runs(self):
        mean, std = _mean_std([0.7, 0.7, 0.7])
        self.assertAlmostEqual(mean, 0.7)
        self.assertAlmostEqual(std, 0.0)

    def test_three_runs_with_variance(self):
        mean, std = _mean_std([0.6, 0.7, 0.8])
        self.assertAlmostEqual(mean, 0.7, places=4)
        expected_std = statistics.stdev([0.6, 0.7, 0.8])
        self.assertAlmostEqual(std, expected_std, places=6)

    def test_empty(self):
        mean, std = _mean_std([])
        self.assertEqual(mean, 0.0)
        self.assertEqual(std, 0.0)


class TestMajorityVote(unittest.TestCase):
    """Majority vote with tie-breaking for even K."""

    def test_unanimous_3_runs(self):
        runs = [{"Q01": "ket_luan_duoc"}, {"Q01": "ket_luan_duoc"},
                {"Q01": "ket_luan_duoc"}]
        self.assertEqual(_majority_vote(runs, ["Q01"])["Q01"], "ket_luan_duoc")

    def test_2_to_1_majority(self):
        runs = [{"Q01": "ket_luan_duoc"}, {"Q01": "bi_bac"},
                {"Q01": "ket_luan_duoc"}]
        self.assertEqual(_majority_vote(runs, ["Q01"])["Q01"], "ket_luan_duoc")

    def test_even_k_tie_lex_order(self):
        runs = [{"Q01": "bi_bac"}, {"Q01": "ket_luan_duoc"}]
        self.assertEqual(_majority_vote(runs, ["Q01"])["Q01"], "bi_bac")

    def test_single_run(self):
        runs = [{"Q01": "bi_bac"}]
        self.assertEqual(_majority_vote(runs, ["Q01"])["Q01"], "bi_bac")

class TestNSAggregate3Run(unittest.TestCase):
    """3-run aggregation: mean+/-std, consensus, McNemar, agreement."""

    def _setup(self):
        gold = {"Q01": "ket_luan_duoc", "Q02": "bi_bac",
                "Q03": "chua_du_can_cu", "Q04": "khong_tra_loi"}
        r1 = {"Q01": "ket_luan_duoc", "Q02": "bi_bac",
              "Q03": "chua_du_can_cu", "Q04": "ket_luan_duoc"}
        r2 = {"Q01": "ket_luan_duoc", "Q02": "bi_bac",
              "Q03": "chua_du_can_cu", "Q04": "khong_tra_loi"}
        r3 = {"Q01": "ket_luan_duoc", "Q02": "bi_bac",
              "Q03": "ket_luan_duoc", "Q04": "khong_tra_loi"}
        bl = {"Q01": "ket_luan_duoc", "Q02": "ket_luan_duoc",
              "Q03": "chua_du_can_cu", "Q04": "khong_tra_loi"}
        return [r1, r2, r3], bl, gold

    def test_per_run_accuracies(self):
        runs, bl, gold = self._setup()
        result = ns_aggregate(runs, bl, gold, "dev")
        self.assertEqual(result["per_run_accuracies"], [0.75, 1.0, 0.75])

    def test_mean_std_3_runs(self):
        runs, bl, gold = self._setup()
        result = ns_aggregate(runs, bl, gold, "dev")
        self.assertAlmostEqual(result["mean_accuracy"], 0.8333, places=3)
        self.assertGreater(result["std_accuracy"], 0.0)

    def test_majority_vote_consensus(self):
        runs, bl, gold = self._setup()
        result = ns_aggregate(runs, bl, gold, "dev")
        self.assertEqual(result["consensus_accuracy"], 1.0)
        self.assertEqual(result["consensus_correct"], 4)

    def test_agreement_tracking(self):
        runs, bl, gold = self._setup()
        result = ns_aggregate(runs, bl, gold, "dev")
        self.assertEqual(result["agreement"]["unanimous_count"], 2)
        self.assertEqual(result["agreement"]["split_count"], 2)

    def test_mcnemar_vs_baseline(self):
        runs, bl, gold = self._setup()
        result = ns_aggregate(runs, bl, gold, "dev")
        self.assertEqual(result["mcnemar_b"], 1)
        self.assertEqual(result["mcnemar_c"], 0)

    def test_per_label_prf(self):
        runs, bl, gold = self._setup()
        result = ns_aggregate(runs, bl, gold, "dev")
        prf = result["per_label_consensus"]["ket_luan_duoc"]
        self.assertEqual(prf["precision"], 1.0)
        self.assertEqual(prf["recall"], 1.0)

    def test_k_runs_field(self):
        runs, bl, gold = self._setup()
        result = ns_aggregate(runs, bl, gold, "dev")
        self.assertEqual(result["k_runs"], 3)


class TestNSAggregateAntiLeakage(unittest.TestCase):
    """Anti-leakage: no cau_hoi, can_cu, raw completions in output."""

    def test_md_clean(self):
        gold = {"Q01": "ket_luan_duoc"}
        runs = [{"Q01": "ket_luan_duoc"}]
        bl = {"Q01": "ket_luan_duoc"}
        result = ns_aggregate(runs, bl, gold, "dev")
        md = agg_format_md(result)
        for token in ('"cau_hoi"', '"can_cu"', '"explanation"', '"verdict_raw"'):
            self.assertNotIn(token, md)

    def test_tex_clean(self):
        gold = {"Q01": "ket_luan_duoc"}
        runs = [{"Q01": "ket_luan_duoc"}]
        bl = {"Q01": "ket_luan_duoc"}
        result = ns_aggregate(runs, bl, gold, "heldout")
        tex = agg_format_tex(result)
        for token in ("cau_hoi", "can_cu", "verdict_raw"):
            self.assertNotIn(token, tex)

    def test_split_tag_in_md(self):
        gold = {"Q01": "ket_luan_duoc"}

# ---- Rule-4 temporal validation tests --------------------------------------

class TestTemporalCounts(unittest.TestCase):
    """temporal_counts: date-dependent vs timeless record counting."""

    def test_all_date_dependent(self):
        recs = [{"id": "H01", "ngay": "2025-01-01"},
                {"id": "H02", "ngay": "2025-02-01"}]
        tc = _compute_temporal_counts(recs)
        self.assertEqual(tc["date_dependent"], 2)
        self.assertEqual(tc["timeless"], 0)
        self.assertAlmostEqual(tc["date_dependent_share"], 1.0)

    def test_all_timeless(self):
        recs = [{"id": "H01", "ngay": ""}, {"id": "H02", "ngay": ""}]
        tc = _compute_temporal_counts(recs)
        self.assertEqual(tc["date_dependent"], 0)
        self.assertEqual(tc["timeless"], 2)
        self.assertAlmostEqual(tc["date_dependent_share"], 0.0)

    def test_mixed(self):
        recs = [{"id": "H01", "ngay": "2025-01-01"}, {"id": "H02", "ngay": ""},
                {"id": "H03", "ngay": "2025-03-01"}, {"id": "H04", "ngay": ""}]
        tc = _compute_temporal_counts(recs)
        self.assertEqual(tc["date_dependent"], 2)
        self.assertEqual(tc["timeless"], 2)
        self.assertAlmostEqual(tc["date_dependent_share"], 0.5)


class TestRule4Compliance(unittest.TestCase):
    """Rule 4: date-dependent minority + 100% lldnn scope."""

    def test_compliant_minority_in_scope(self):
        recs = [{"id": "H01", "ngay": "2025-01-01",
                 "can_cu": ["BLLD_45-2019.D151.K1"]},
                {"id": "H02", "ngay": "", "can_cu": []},
                {"id": "H03", "ngay": "", "can_cu": []}]
        tc = _compute_temporal_counts(recs)
        r4 = _check_rule4(tc, recs, {"BLLD_45-2019"})
        self.assertTrue(r4["rule4_compliant"])
        self.assertEqual(r4["out_of_scope_temporal"], 0)

    def test_non_compliant_majority_date(self):
        recs = [{"id": "H01", "ngay": "2025-01-01",
                 "can_cu": ["BLLD_45-2019.D151.K1"], "pham_vi": "lldnn"},
                {"id": "H02", "ngay": "2025-02-01",
                 "can_cu": ["BLLD_45-2019.D152.K1"], "pham_vi": "lldnn"}]
        tc = _compute_temporal_counts(recs)
        r4 = _check_rule4(tc, recs, {"BLLD_45-2019"})
        self.assertFalse(r4["rule4_compliant"])
        self.assertFalse(r4["date_dependent_minority"])

    def test_non_compliant_out_of_scope(self):
        recs = [{"id": "H01", "ngay": "2025-01-01",
                 "can_cu": ["OTHER_DOC.D1.K1"], "pham_vi": "other_scope"},
                {"id": "H02", "ngay": "", "can_cu": []},
                {"id": "H03", "ngay": "", "can_cu": []}]
        tc = _compute_temporal_counts(recs)
        r4 = _check_rule4(tc, recs, {"BLLD_45-2019"})
        self.assertFalse(r4["rule4_compliant"])
        self.assertEqual(r4["out_of_scope_temporal"], 1)

    def test_timeless_records_skip_scope_check(self):
        recs = [{"id": "H01", "ngay": "", "can_cu": ["OTHER_DOC.D1.K1"]},
                {"id": "H02", "ngay": "", "can_cu": []}]
        tc = _compute_temporal_counts(recs)
        r4 = _check_rule4(tc, recs, {"BLLD_45-2019"})
        self.assertTrue(r4["rule4_compliant"])
        self.assertEqual(r4["out_of_scope_temporal"], 0)

    def test_empty_scope_skips_check(self):
        recs = [{"id": "H01", "ngay": "2025-01-01",
                 "can_cu": ["ANY_DOC.D1.K1"]},
                {"id": "H02", "ngay": "", "can_cu": []},
                {"id": "H03", "ngay": "", "can_cu": []}]
        tc = _compute_temporal_counts(recs)
        r4 = _check_rule4(tc, recs, set())
        self.assertTrue(r4["rule4_compliant"])


class TestFreezeRule4Integration(unittest.TestCase):
    """freeze() includes temporal_counts and rule4_compliant in receipt."""

    def _write_jsonl(self, records):
        f = tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl",
            delete=False, encoding="utf-8", newline="\n")
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        f.close()
        return Path(f.name)

    def test_freeze_includes_temporal_counts(self):
        recs = [{"id": "H01", "cau_hoi": "Q1?", "ngay": "2025-01-01",
                 "dap_an": "ket_luan_duoc"},
                {"id": "H02", "cau_hoi": "Q2?", "ngay": "",
                 "dap_an": "bi_bac"},
                {"id": "H03", "cau_hoi": "Q3?", "ngay": "",
                 "dap_an": "chua_du_can_cu"}]
        path = self._write_jsonl(recs)
        try:
            receipt = freeze(path, skip_scope=True)
            self.assertIn("temporal_counts", receipt)
            self.assertIn("rule4_compliant", receipt)
            self.assertEqual(receipt["temporal_counts"]["date_dependent"], 1)
            self.assertTrue(receipt["rule4_compliant"])
        finally:
            path.unlink()

    def test_freeze_rule4_failure(self):
        recs = [{"id": "H01", "cau_hoi": "Q1?", "ngay": "2025-01-01",
                 "dap_an": "ket_luan_duoc", "pham_vi": "lldnn"},
                {"id": "H02", "cau_hoi": "Q2?", "ngay": "2025-02-01",
                 "dap_an": "bi_bac", "pham_vi": "lldnn"}]
        path = self._write_jsonl(recs)
        try:
            receipt = freeze(path, skip_scope=True)
            self.assertFalse(receipt["rule4_compliant"])
        finally:
            path.unlink()

    def test_manifest_includes_rule4(self):
        from utils.baselines.heldout_freeze import write_manifest
        recs = [{"id": "H01", "cau_hoi": "Q1?", "ngay": "2025-01-01",
                 "dap_an": "ket_luan_duoc", "pham_vi": "lldnn"},
                {"id": "H02", "cau_hoi": "Q2?", "ngay": "",
                 "dap_an": "bi_bac", "pham_vi": "lldnn"},
                {"id": "H03", "cau_hoi": "Q3?", "ngay": "",
                 "dap_an": "chua_du_can_cu", "pham_vi": "lldnn"}]
        path = self._write_jsonl(recs)
        manifest_path = path.parent / "manifest.json"
        try:
            receipt = freeze(path, skip_scope=True)
            write_manifest(receipt, manifest_path)
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertIn("temporal_counts", manifest)
            self.assertIn("rule4_compliant", manifest)
            self.assertTrue(manifest["rule4_compliant"])
        finally:
            path.unlink()
            manifest_path.unlink()

    def test_split_tag_in_tex(self):
        gold = {"Q01": "ket_luan_duoc"}
        runs = [{"Q01": "ket_luan_duoc"}]
        bl = {"Q01": "ket_luan_duoc"}
        result = ns_aggregate(runs, bl, gold, "dev")
        tex = agg_format_tex(result)
        self.assertIn("tab:ns-aggregate-dev", tex)

