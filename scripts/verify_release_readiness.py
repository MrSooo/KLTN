"""Release-readiness gate for the BLDS2015 Inheritance atomic pipeline.

Enforces the anti-leakage contract, the cleaned documentation figures, the
paraphrase test-file cardinality, and re-runs the leak-free pipeline on both the
original 15 and the 15 unseen paraphrases. Exits non-zero on any violation.
"""
from __future__ import annotations

import inspect
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import parse
import query_grounder as qg            # noqa: E402
import eval_inheritance_atomic as ev    # noqa: E402

RULES_JSONL = ROOT / "data" / "processed" / "atomic_rules_blds2015_p4.jsonl"
ORIGINAL = ROOT / "data" / "civil_eval_nested_exceptions.jsonl"
PARAPHRASE = ROOT / "data" / "civil_eval_paraphrase.jsonl"
DOC = ROOT / "docs" / "INHERITANCE_PIPELINE_FIX.md"


def _signature_violations():
    out = []
    for name, fn in (("predict_verdict", ev.predict_verdict),
                     ("ground_question", qg.ground_question)):
        params = list(inspect.signature(fn).parameters)
        for banned in ("anchor", "gold_verdict", "expected_label", "gold"):
            if banned in params:
                out.append(f"{name} exposes banned parameter {banned!r}")
    return out


def _doc_violations():
    out = []
    text = DOC.read_text(encoding="utf-8")
    for stale in ("15/15", "7/110", "12/110"):
        if stale in text:
            out.append(f"{DOC.name} still cites leaked figure {stale!r}")
    return out


def main():
    violations = []

    violations += _signature_violations()
    violations += _doc_violations()

    if len(parse.read_jsonl(PARAPHRASE)) != 15:
        violations.append(f"{PARAPHRASE.name} must contain 15 paraphrase rows")

    preds = qg.load_canonical_predicates(RULES_JSONL)
    program = ev._load_atomic_program()

    results = {}
    for name, dev in (("original", ORIGINAL), ("paraphrase", PARAPHRASE)):
        rows = ev.evaluate(dev, RULES_JSONL, program, preds)
        correct = sum(1 for r in rows if r["correct"])
        results[name] = (correct, len(rows))

    print("Leak-free s(CASP) accuracy:")
    for name, (c, t) in results.items():
        print(f"  {name:<10} {c}/{t} = {c/t*100:.1f}%")

    if results["original"] != (13, 15):
        violations.append(f"original accuracy drifted: {results['original']} != (13, 15)")
    if results["paraphrase"] != (14, 15):
        violations.append(f"paraphrase accuracy drifted: {results['paraphrase']} != (14, 15)")

    if violations:
        print("\nRELEASE NOT READY:")
        for v in violations:
            print(f"  - {v}")
        raise SystemExit(1)

    print("\nRELEASE READY: no gold-anchor leakage; honest accuracy reproduced; docs cleaned.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
