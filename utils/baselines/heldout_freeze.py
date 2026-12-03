"""Heldout validation and SHA-256 freeze manifest.

Why (contamination boundary): the heldout evaluation set is embargoed until the Dec 7
freeze. No question text or gold answer may appear in stdout, logs, or tracked reports.
This module validates structure and scope, then emits ONLY record count + SHA-256 digest.

Schema: each JSONL record must have id (str), cau_hoi (str), ngay (ISO date),
dap_an (one of four verdict labels). can_cu (list of str) is optional.

Scope: can_cu unit references must point to documents in data/subsets/lldnn.json.

CLI:
  python -I utils/baselines/heldout_freeze.py data/heldout/eval_set.jsonl
  python -I utils/baselines/heldout_freeze.py --skip-scope data/heldout/eval_set.jsonl
"""
import argparse
import datetime
import hashlib
import json
import re
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent.parent
VALID_VERDICTS = {"ket_luan_duoc", "bi_bac", "chua_du_can_cu", "khong_tra_loi"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _load_lldnn_scope() -> set[str]:
    """Document IDs covered by the lldnn subset spec."""
    spec_path = _ROOT / "data" / "subsets" / "lldnn.json"
    if not spec_path.exists():
        return set()
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    return set(spec.get("van_ban", {}).keys())


def _extract_doc_id(unit_id: str) -> str:
    """'BLLD_45-2019.D151.K1.d' -> 'BLLD_45-2019'."""
    return unit_id.split(".")[0] if "." in unit_id else unit_id


def validate_record(rec: dict, idx: int) -> list[str]:
    """Validate one heldout record. Errors never include question text or answers."""
    errs = []
    if not isinstance(rec, dict):
        return [f"record {idx}: not a JSON object"]
    for field in ("id", "cau_hoi", "ngay", "dap_an"):
        if field not in rec:
            errs.append(f"record {idx}: missing required field '{field}'")
    if "id" in rec and not isinstance(rec["id"], str):
        errs.append(f"record {idx}: 'id' must be string")
    if "cau_hoi" in rec and not isinstance(rec["cau_hoi"], str):
        errs.append(f"record {idx}: 'cau_hoi' must be string")
    if "ngay" in rec:
        if not isinstance(rec["ngay"], str) or not DATE_RE.match(rec["ngay"]):
            errs.append(f"record {idx}: 'ngay' must be ISO date (YYYY-MM-DD)")
        else:
            try:
                datetime.date.fromisoformat(rec["ngay"])
            except ValueError:
                errs.append(f"record {idx}: 'ngay' is not a valid date")
    if "dap_an" in rec and rec["dap_an"] not in VALID_VERDICTS:
        errs.append(f"record {idx}: 'dap_an' not in valid verdict set")
    if "can_cu" in rec:
        if not isinstance(rec["can_cu"], list):
            errs.append(f"record {idx}: 'can_cu' must be a list")
        elif not all(isinstance(u, str) for u in rec["can_cu"]):
            errs.append(f"record {idx}: 'can_cu' items must be strings")
    return errs


def validate_scope(records: list[dict], scope_docs: set[str]) -> list[str]:
    """Check can_cu references only docs in lldnn scope. Warnings only, not blocking."""
    warnings = []
    for rec in records:
        for unit_id in rec.get("can_cu", []):
            doc = _extract_doc_id(unit_id)
            if scope_docs and doc not in scope_docs:
                warnings.append(f"record {rec.get('id', '?')}: can_cu references "
                                f"out-of-scope doc '{doc}'")
    return warnings


def sha256_file(path: Path) -> str:
    """SHA-256 of raw bytes. Used for freeze receipts."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def freeze(heldout_path: Path, skip_scope: bool = False) -> dict:
    """Validate and freeze. Returns receipt with ONLY count + digest — no content."""
    if not heldout_path.exists():
        raise FileNotFoundError(f"Heldout file not found: {heldout_path}")
    lines = heldout_path.read_text(encoding="utf-8").splitlines()
    records, all_errors = [], []
    for i, line in enumerate(lines):
        line = line.strip()
        if not line:
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError as e:
            all_errors.append(f"line {i + 1}: invalid JSON: {e}")
    for i, rec in enumerate(records):
        all_errors.extend(validate_record(rec, i))
    scope_warnings = []
    if not skip_scope:
        scope_docs = _load_lldnn_scope()
        scope_warnings = validate_scope(records, scope_docs)
    digest = sha256_file(heldout_path)
    return {
        "file": str(heldout_path), "record_count": len(records),
        "sha256": digest, "schema_errors": len(all_errors),
        "scope_warnings": len(scope_warnings), "valid": len(all_errors) == 0,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description="Heldout validation and SHA-256 freeze")
    ap.add_argument("heldout_path", help="Path to heldout JSONL file")
    ap.add_argument("--skip-scope", action="store_true",
                    help="Skip lldnn scope validation")
    args = ap.parse_args(argv)
    try:
        receipt = freeze(Path(args.heldout_path), skip_scope=args.skip_scope)
    except FileNotFoundError as e:
        print(str(e), file=sys.stderr)
        return 1
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
    if receipt["schema_errors"] > 0:
        print(f"ERROR: {receipt['schema_errors']} schema validation errors",
              file=sys.stderr)
        return 1
    if receipt["scope_warnings"] > 0:
        print(f"WARNING: {receipt['scope_warnings']} out-of-scope references",
              file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
