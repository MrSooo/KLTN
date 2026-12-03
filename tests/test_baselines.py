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


if __name__ == "__main__":
    unittest.main()