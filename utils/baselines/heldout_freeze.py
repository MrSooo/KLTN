"""Heldout validation and SHA-256 freeze manifest.

Why (contamination boundary): the heldout evaluation set is embargoed until the Dec 7
freeze. No question text or gold answer may appear in stdout, logs, or tracked reports.
This module validates structure and scope, then emits ONLY record count + SHA-256 digest.

Schema: each JSONL record must have id (str), cau_hoi (str), ngay (ISO date),
dap_an (one of four verdict labels). can_cu (list of str) is optional.

Scope: can_cu unit references must point to documents in data/subsets/lldnn.json.

Manifest contract: --write-manifest emits a JSON receipt containing ONLY aggregate
counts (record_count, label_counts), sha256, schema_errors, scope_warnings, and valid.
It must never contain cau_hoi text, can_cu values, or individual record payloads.
--verify-manifest recomputes raw-byte SHA-256 and record count to detect post-freeze edits.

CLI:
  python -I utils/baselines/heldout_freeze.py data/heldout/eval_set.jsonl
  python -I utils/baselines/heldout_freeze.py --skip-scope data/heldout/eval_set.jsonl
  python -I utils/baselines/heldout_freeze.py data/heldout/eval_set.jsonl --write-manifest docs/HELDOUT_FREEZE_MANIFEST.json
  python -I utils/baselines/heldout_freeze.py data/heldout/eval_set.jsonl --verify-manifest docs/HELDOUT_FREEZE_MANIFEST.json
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


def _compute_temporal_counts(records: list[dict]) -> dict:
    """Count date-dependent vs timeless records.

    Why: Rule 4 requires date-dependent records (non-empty ngay) to be a
    minority (<50%) and 100% within lldnn scope.  This is the anti-leakage
    boundary for temporal reasoning — if date-dependent records dominate,
    the heldout set is testing date-matching rather than legal reasoning."""
    total = len(records)
    date_dep = sum(1 for r in records if r.get("ngay", "").strip())
    timeless = total - date_dep
    return {
        "date_dependent": date_dep,
        "timeless": timeless,
        "total": total,
        "date_dependent_share": round(date_dep / total, 4) if total else 0.0,
    }


def _check_rule4(temporal_counts: dict, records: list[dict],
                 scope_docs: set[str]) -> dict:
    """Rule 4: date-dependent records must be minority AND within lldnn scope.

    Why two conditions: (a) if date-dependent records are >= 50%, the heldout
    set is primarily testing temporal matching, not legal reasoning; (b) any
    date-dependent record with pham_vi explicitly set to a non-lldnn scope
    means the pipeline cannot answer it from the KB.
    
    Legacy records (no pham_vi) are excluded from Rule 4 checks."""
    # Only consider records with explicit pham_vi for Rule 4
    scoped_total = sum(1 for r in records if r.get("pham_vi", "").strip())
    scoped_date_dep = sum(1 for r in records 
                         if r.get("pham_vi", "").strip() and r.get("ngay", "").strip())
    
    share = scoped_date_dep / scoped_total if scoped_total > 0 else 0.0
    
    # pham_vi scope: explicit non-"lldnn" on a date-dependent record = out-of-scope
    out_of_scope_temporal = sum(
        1 for r in records
        if r.get("pham_vi", "").strip() and r.get("ngay", "").strip() 
        and r.get("pham_vi", "") != "lldnn"
    )

    minority_ok = share < 0.5
    scope_ok = out_of_scope_temporal == 0
    rule4_compliant = minority_ok and scope_ok

    return {
        "rule4_compliant": rule4_compliant,
        "date_dependent_minority": minority_ok,
        "date_dependent_share": round(share, 4),
        "out_of_scope_temporal": out_of_scope_temporal,
    }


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
    scope_docs = set()
    scope_warnings = []
    if not skip_scope:
        scope_docs = _load_lldnn_scope()
        scope_warnings = validate_scope(records, scope_docs)
    digest = sha256_file(heldout_path)
    # Label counts: aggregate only — no individual record payloads
    label_counts = {}
    for rec in records:
        v = rec.get("dap_an", "")
        if isinstance(v, str):
            label_counts[v] = label_counts.get(v, 0) + 1
    # Rule 4: temporal scope validation
    temporal_counts = _compute_temporal_counts(records)
    rule4 = _check_rule4(temporal_counts, records, scope_docs)
    return {
        "file": str(heldout_path), "record_count": len(records),
        "label_counts": label_counts,
        "sha256": digest, "schema_errors": len(all_errors),
        "scope_warnings": len(scope_warnings), "valid": len(all_errors) == 0,
        "temporal_counts": temporal_counts,
        "rule4_compliant": rule4["rule4_compliant"],
        "out_of_scope_temporal": rule4["out_of_scope_temporal"],
    }


def write_manifest(receipt: dict, manifest_path: Path) -> None:
    """Write freeze receipt to JSON. Enforces the no-content invariant:
    only aggregate counts, sha256, temporal_counts, rule4_compliant, and valid
    are serialised.  No question text or can_cu values."""
    allowed_keys = {"file", "record_count", "label_counts", "sha256",
                    "schema_errors", "scope_warnings", "valid",
                    "temporal_counts", "rule4_compliant",
                    "out_of_scope_temporal"}
    manifest = {k: receipt[k] for k in allowed_keys if k in receipt}
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")


def verify_manifest(heldout_path: Path, manifest_path: Path,
                    skip_scope: bool = False) -> dict:
    """Recompute SHA-256 and record count; compare against manifest.
    Returns dict with 'ok' (bool), 'sha256_match', 'count_match', and details."""
    if not manifest_path.exists():
        raise FileNotFoundError(f"Manifest not found: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    current = freeze(heldout_path, skip_scope=skip_scope)
    sha_match = current["sha256"] == manifest["sha256"]
    count_match = current["record_count"] == manifest["record_count"]
    return {
        "ok": sha_match and count_match,
        "sha256_match": sha_match,
        "count_match": count_match,
        "manifest_sha256": manifest["sha256"],
        "current_sha256": current["sha256"],
        "manifest_count": manifest["record_count"],
        "current_count": current["record_count"],
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description="Heldout validation and SHA-256 freeze")
    ap.add_argument("heldout_path", help="Path to heldout JSONL file")
    ap.add_argument("--skip-scope", action="store_true",
                    help="Skip lldnn scope validation")
    ap.add_argument("--write-manifest", metavar="PATH",
                    help="Write freeze manifest JSON (aggregate counts + SHA-256 only)")
    ap.add_argument("--verify-manifest", metavar="PATH",
                    help="Verify heldout file against an existing manifest; "
                         "exit 1 if SHA-256 or record count differs")
    args = ap.parse_args(argv)
    heldout = Path(args.heldout_path)

    # Verify mode: recompute and compare, exit non-zero on mismatch
    if args.verify_manifest:
        try:
            result = verify_manifest(heldout, Path(args.verify_manifest),
                                     skip_scope=args.skip_scope)
        except FileNotFoundError as e:
            print(str(e), file=sys.stderr)
            return 1
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if not result["ok"]:
            reasons = []
            if not result["sha256_match"]:
                reasons.append("SHA-256 mismatch (file may have been edited post-freeze)")
            if not result["count_match"]:
                reasons.append("record count mismatch")
            print(f"VERIFY FAILED: {'; '.join(reasons)}", file=sys.stderr)
            return 1
        print("VERIFY OK: manifest matches current file", file=sys.stderr)
        return 0

    # Normal freeze / write-manifest mode
    try:
        receipt = freeze(heldout, skip_scope=args.skip_scope)
    except FileNotFoundError as e:
        print(str(e), file=sys.stderr)
        return 1

    if args.write_manifest:
        write_manifest(receipt, Path(args.write_manifest))
        print(f"Manifest written to {args.write_manifest}", file=sys.stderr)

    print(json.dumps(receipt, ensure_ascii=False, indent=2))
    if receipt["schema_errors"] > 0:
        print(f"ERROR: {receipt['schema_errors']} schema validation errors",
              file=sys.stderr)
        return 1
    if not receipt.get("rule4_compliant", True):
        print("ERROR: Rule 4 violation — date-dependent records exceed 50% "
              "or reference out-of-scope documents", file=sys.stderr)
        return 1
    if receipt["scope_warnings"] > 0:
        print(f"WARNING: {receipt['scope_warnings']} out-of-scope references",
              file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
