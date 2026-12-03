"""Tests for utils/baselines/ — direct-LLM baseline parser and heldout freeze tooling.

Uses synthetic temp fixtures only; never touches real heldout data."""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT / "src"))
sys.path.insert(0, str(_ROOT))

from utils.baselines.llm_direct import (
    VERDICT_LABELS, normalise_verdict, build_user_prompt,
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


if __name__ == "__main__":
    unittest.main()