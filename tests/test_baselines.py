"""Tests for utils/baselines/ — direct-LLM baseline parser and heldout freeze tooling.

Uses synthetic temp fixtures only; never touches real heldout data."""
import hashlib
import json
import os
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
    _NS_STATUS_TO_ABSTAIN,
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
        """Receipt must NEVER contain question text or gold answers."""
        recs = [{"id": "H01", "cau_hoi": "SECRET QUESTION",
                 "ngay": "2025-01-01", "dap_an": "ket_luan_duoc"}]
        path = self._write_jsonl(recs)
        try:
            receipt = freeze(path, skip_scope=True)
            receipt_str = json.dumps(receipt)
            self.assertNotIn("SECRET QUESTION", receipt_str)
            self.assertNotIn("ket_luan_duoc", receipt_str)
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
        # NS gets Q01 and Q04 right (abstention matches gold); BL gets all 4.
        self.assertEqual(r["ns_correct"], 2)
        self.assertEqual(r["bl_correct"], 4)
        self.assertAlmostEqual(r["delta"], -0.5, places=3)




if __name__ == "__main__":
    unittest.main()