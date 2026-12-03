#!/usr/bin/env python3
"""Canonical integrity, citation, ceiling, and s(CASP) verification for
``data/labor/eval_final.jsonl``.

Purpose
-------
Single entry-point that enforces the benchmark *contract* before any metric is
trusted: schema/provenance invariants, statutory-citation resolution against the
raw Labor Code, the deterministic ``predict_verdict`` ceiling, and a live s(CASP)
engine smoke so a mis-wired solver is never mistaken for a logic change.

Enforced invariants (exit non-zero on any violation)
----------------------------------------------------
1. Record count == 47 with split distribution
   ``{dev_migrated: 34, held_out_new: 10, held_out_gold: 3}``.
2. Uniform schema: every record carries the 8 required fields
   (``id, anchor, exception_depth, question, facts, gold_verdict, kind, split``).
3. Cross-split data-leakage boundary (see ``validate_schema``):
   no duplicate ``id`` / ``question`` text across splits, and
   ``split -> source_file`` provenance is exact — ``held_out_gold`` originates
   from ``data/eval_dev/blld_questions.json``, never from the migrated file.
4. ``gold_verdict`` in {Concluded, Refuted, Insufficient Basis,
   Quarantined/Out-of-Scope}; ``kind`` in {in_scope, out_of_scope, quarantined}.
5. Anchor resolution: a null anchor is only legal for out-of-scope items; every
   non-null anchor is a ``statute_anchors`` id in ``concept_book.json`` or a
   sub-unit thereof — the only handles the .pl can actually prove.
6. Statutory-citation verification: the anchor article and every ``Điều N`` /
   ``ĐN`` citation in question/note resolve to an article heading present in
   ``data/raw/labor/base/BLLD_45-2019.txt``.
7. s(CASP) engine wiring: the smoke probes must return their documented value.

CLI
---
    python scripts/verify_eval_final.py

Exit codes
----------
    0  -- all invariants hold; ceiling + smoke report on stdout.
    1  -- one or more contract violations (details on stderr).
    2  -- unexpected runtime error (traceback on stderr).
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT: Path = Path(__file__).resolve().parents[1]
SRC_DIR: Path = ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

# Reuse the canonical ceiling + engine probe from the benchmark module rather
# than re-implementing them, so this checker scores *exactly* what
# src/eval_benchmark.py scores.  importlib (not ``import``) keeps the script
# runnable from any CWD without a package __init__ in src/.
_spec = importlib.util.spec_from_file_location("eval_benchmark", SRC_DIR / "eval_benchmark.py")
assert _spec is not None and _spec.loader is not None, "src/eval_benchmark.py not found"
_eval_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_eval_mod)
predict_verdict = _eval_mod.predict_verdict
scasp_query = _eval_mod.scasp_query

# --------------------------------------------------------------------------- #
# Immutable contract constants
# --------------------------------------------------------------------------- #
VALID_VERDICTS: frozenset[str] = frozenset({
    "Concluded", "Refuted", "Insufficient Basis", "Quarantined/Out-of-Scope",
})
VALID_KINDS: frozenset[str] = frozenset({"in_scope", "out_of_scope", "quarantined"})
REQUIRED_FIELDS: tuple[str, ...] = (
    "id", "anchor", "exception_depth", "question", "facts",
    "gold_verdict", "kind", "split",
)
EXPECTED_TOTAL: int = 47
EXPECTED_SPLITS: dict[str, int] = {
    "dev_migrated": 34, "held_out_new": 10, "held_out_gold": 3,
}
# Provenance firewall: which source_file each split MUST originate from.
# held_out_gold being pinned to blld_questions.json is the leakage boundary —
# those held-out items must never have been surfaced through the migrated file.
SPLIT_SOURCE_FILES: dict[str, str] = {
    "dev_migrated": "data/labor/eval_labor_expanded_39.jsonl",
    "held_out_new": "curated_v4_grounded",
    "held_out_gold": "data/eval_dev/blld_questions.json",
}

PROG_PATH: Path = ROOT / "data" / "processed" / "a9_lld2019_labor.pl"
EVAL_PATH: Path = ROOT / "data" / "labor" / "eval_final.jsonl"
CONCEPT_BOOK_PATH: Path = ROOT / "data" / "labor" / "concept_book.json"
STATUTE_PATH: Path = ROOT / "data" / "raw" / "labor" / "base" / "BLLD_45-2019.txt"

# Live s(CASP) smoke probes.  ``expected`` is the DOCUMENTED satisfiable value,
# i.e. an architectural invariant of the generated program, not a guess:
#   * D35.K1.a and D36.K1.e are in_force and never the *target* of an exception
#     edge -> holds = SAT.
#   * D37.K1 is targeted by has_exception (nested exception D36.K1.b) and D46.K1
#     by the pension exception + E1/E2 -> holds = UNSAT (blocked).
#   * blocked(D37.K1) is consequently SAT.
# If the engine or a regenerated .pl ever reverses one of these, the result is
# suspect and the checker exits non-zero.
_SMOKE_GOALS: tuple[tuple[str, str, bool], ...] = (
    ("holds('LLD2019.D35.K1.a')", "D35.K1.a: 45-day notice, no exception", True),
    ("holds('LLD2019.D36.K1.e')", "D36.K1.e: 5-day absence ground (exception source)", True),
    ("holds('LLD2019.D37.K1')", "D37.K1: sick-leave prohibition (blocked by D36.K1.b)", False),
    ("holds('LLD2019.D46.K1')", "D46.K1: severance allowance default (blocked)", False),
)
_SMOKE_BLOCKED: tuple[str, str, bool] = ("blocked('LLD2019.D37.K1')", "D37.K1 is blocked", True)

_ANCHOR_ARTICLE_RE = re.compile(r"LLD2019\.D(\d+)")
_DIEU_CITE_RE = re.compile(r"Điều\s+(\d+)")
_ABBREV_CITE_RE = re.compile(r"Đ(\d+)")


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _statute_anchor_ids() -> set[str]:
    """Anchor ids the .pl is guaranteed to resolve (concept_book statute_anchors)."""
    book = json.loads(CONCEPT_BOOK_PATH.read_text(encoding="utf-8"))
    return {e["id"] for e in book.get("statute_anchors", [])}


def _concept_book_predicates() -> set[str]:
    """Predicate surface the concept book claims to ground (input + legal concepts)."""
    book = json.loads(CONCEPT_BOOK_PATH.read_text(encoding="utf-8"))
    inputs = {p["predicate"] for p in book.get("base_input_predicates", [])}
    concepts = {p["predicate"] for p in book.get("legal_concept_predicates", [])}
    return inputs | concepts


def _statute_article_numbers() -> set[int]:
    """Article numbers that exist as headings in the raw Labor Code.

    Only ``^Điều N.`` lines count (real headings), so an inline mention of a
    non-existent article cannot mask a citation error.
    """
    text = STATUTE_PATH.read_text(encoding="utf-8")
    nums = {int(m) for m in re.findall(r"^Điều\s+(\d+)\.", text, flags=re.MULTILINE)}
    if not nums:
        raise RuntimeError(f"{STATUTE_PATH}: no 'Điều N.' headings found")
    return nums


def _root_anchor(anchor: str) -> str:
    """Strip a sub-unit anchor (LLD2019.D35.K2.e) to its article root (LLD2019.D35)."""
    m = _ANCHOR_ARTICLE_RE.match(anchor)
    return m.group(0) if m else anchor


def _cited_article_numbers(item: dict[str, Any]) -> list[int]:
    """Article numbers a record cites, from its anchor plus question/note text.

    Covers spelled-out ``Điều 35`` and the compact ``Đ36``/``Đ137.K3`` form used
    in short-hand provenance notes; both must resolve in the statute.
    """
    cited: list[int] = []
    m = _ANCHOR_ARTICLE_RE.search(item.get("anchor") or "")
    if m:
        cited.append(int(m.group(1)))
    for field in ("question", "note"):
        text = item.get(field) or ""
        cited += [int(x) for x in _DIEU_CITE_RE.findall(text)]
        cited += [int(x) for x in _ABBREV_CITE_RE.findall(text)]
    return cited

def validate_schema(items: list[dict[str, Any]], statute_nums: set[int]) -> list[str]:
    """Return human-readable violations (empty == contract holds).

    Ordered coarse-to-fine so the first failure is usually the most informative.
    ``statute_nums`` is the set of articles that exist in the raw Labor Code.
    """
    violations: list[str] = []

    # -- 1. cardinality & split distribution --------------------------------
    if len(items) != EXPECTED_TOTAL:
        violations.append(f"Record count: expected {EXPECTED_TOTAL}, got {len(items)}")
    split_counts = Counter(item.get("split") for item in items)
    for split_name, expected_n in EXPECTED_SPLITS.items():
        actual_n = split_counts.get(split_name, 0)
        if actual_n != expected_n:
            violations.append(f"Split '{split_name}': expected {expected_n}, got {actual_n}")

    # -- 2. uniform schema -----------------------------------------------------
    for idx, item in enumerate(items):
        missing = [f for f in REQUIRED_FIELDS if f not in item]
        if missing:
            violations.append(f"Record {idx} (id={item.get('id', '?')}): missing fields {missing}")

    # -- 3a. cross-split identity leakage (no dup id / dup question text) ------
    id_counts = Counter(item["id"] for item in items if "id" in item)
    dup_ids = [iid for iid, cnt in id_counts.items() if cnt > 1]
    if dup_ids:
        violations.append(f"Duplicate IDs: {dup_ids}")
    q_counts = Counter(item["question"] for item in items if "question" in item)
    dup_qs = [q for q, cnt in q_counts.items() if cnt > 1]
    if dup_qs:
        violations.append(f"Duplicate questions: {dup_qs}")

    # -- 3b. split -> source_file provenance firewall --------------------------
    for item in items:
        split, src = item.get("split"), item.get("source_file")
        if split in SPLIT_SOURCE_FILES and src != SPLIT_SOURCE_FILES[split]:
            violations.append(
                f"{item.get('id')}: split {split!r} expects source_file "
                f"{SPLIT_SOURCE_FILES[split]!r}, got {src!r}")

    # -- 4. closed vocabularies -----------------------------------------------
    valid_anchors = _statute_anchor_ids()
    for item in items:
        v = item.get("gold_verdict")
        if v not in VALID_VERDICTS:
            violations.append(f"{item.get('id')}: invalid gold_verdict {v!r}")
        k = item.get("kind")
        if k not in VALID_KINDS:
            violations.append(f"{item.get('id')}: invalid kind {k!r}")

    # -- 5. anchor resolution --------------------------------------------------
    # null anchor is legal only for non-in-scope items; otherwise the anchor's
    # article root must be a concept_book statute anchor (the .pl's provable set).
    for item in items:
        anchor = item.get("anchor")
        if anchor is None:
            if item.get("kind") not in ("out_of_scope", "quarantined"):
                violations.append(f"{item.get('id')}: null anchor but kind={item.get('kind')!r}")
        elif _root_anchor(anchor) not in valid_anchors:
            violations.append(
                f"{item.get('id')}: anchor {anchor!r} not resolvable in concept_book.json")

    # -- 6. statutory-citation verification ------------------------------------
    for item in items:
        for n in sorted(set(_cited_article_numbers(item))):
            if n not in statute_nums:
                violations.append(
                    f"{item.get('id')}: cites Điều {n}, absent from {STATUTE_PATH.name}")

    return violations


def info_notes(items: list[dict[str, Any]], known_predicates: set[str]) -> list[str]:
    """Non-fatal documentation of cross-split schema/vocabulary nuances.

    These are *reported*, not enforced: the gold-ported items deliberately use
    the broader BLLĐ knowledge-base vocabulary (and carry an ``error_trap_type``
    key) that the six-anchor labour concept book does not enumerate.  Enforcing
    equality here would treat an intentional stress-test as a defect.
    """
    notes: list[str] = []
    by_split: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in items:
        by_split[item["split"]].append(item)

    for split, group in sorted(by_split.items()):
        keys = sorted({k for it in group for k in it.keys()})
        extra = [k for k in keys if k not in REQUIRED_FIELDS]
        notes.append(f"{split}: {len(group)} items; non-required keys: {extra or 'none'}")

    outside: dict[str, list[str]] = {}
    for item in items:
        unknown = sorted({f for f in (item.get("facts") or []) if f not in known_predicates})
        if unknown:
            outside[item["id"]] = unknown
    if outside:
        notes.append(
            "facts outside concept_book predicate surface (broader KB vocab, "
            f"held_out_gold only): " + "; ".join(f"{k}: {v}" for k, v in outside.items()))
    return notes

def run_ceiling(items: list[dict[str, Any]]) -> dict[str, Any]:
    """Score every item through the deterministic ceiling; return structured metrics.

    The ceiling is LLM-free: it encodes the concept_book.json graph as a hand
    written decision tree.  Accuracy here is the symbolic upper bound the live
    program is measured against.
    """
    by_split: dict[str, dict[str, int]] = defaultdict(lambda: {"total": 0, "correct": 0})
    by_depth: dict[Any, dict[str, int]] = defaultdict(lambda: {"total": 0, "correct": 0})
    by_verdict: dict[str, dict[str, int]] = {v: {"total": 0, "correct": 0} for v in VALID_VERDICTS}
    mismatches: list[dict[str, Any]] = []

    for item in items:
        pred = predict_verdict(item)
        gold = item["gold_verdict"]
        is_ok = pred == gold
        split = item.get("split", "unknown")
        depth = item.get("exception_depth")

        # "ALL" is accumulated inside the per-split loop to keep a single source
        # of truth for the correct count rather than re-summing later.
        for bucket in (by_split[split], by_split["ALL"]):
            bucket["total"] += 1
            if is_ok:
                bucket["correct"] += 1

        depth_key: Any = depth if depth in (1, 2, 3) else "null"
        by_depth[depth_key]["total"] += 1
        if is_ok:
            by_depth[depth_key]["correct"] += 1

        by_verdict[gold]["total"] += 1
        if is_ok:
            by_verdict[gold]["correct"] += 1

        if not is_ok:
            mismatches.append({
                "id": item["id"], "split": split, "anchor": item.get("anchor"),
                "exception_depth": depth, "gold_verdict": gold, "predicted": pred,
            })

    ho_new = by_split.get("held_out_new", {"total": 0, "correct": 0})
    ho_gold = by_split.get("held_out_gold", {"total": 0, "correct": 0})
    by_split["held_out_combined"] = {
        "total": ho_new["total"] + ho_gold["total"],
        "correct": ho_new["correct"] + ho_gold["correct"],
    }

    return {
        "by_split": dict(by_split), "by_depth": dict(by_depth),
        "by_verdict": by_verdict, "mismatches": mismatches,
    }


def run_scasp_smokes() -> tuple[list[dict[str, Any]], list[str]]:
    """Fire the live s(CASP) smoke probes; return (results, violations).

    ``violations`` is empty iff every probe's live satisfiable value matches its
    documented expectation.  A timeout/engine error is a violation too: it means
    the environment cannot reproduce the invariant, not that the invariant is
    false, so we fail loudly rather than silently trusting downstream numbers.
    """
    goals: list[tuple[str, str, bool]] = list(_SMOKE_GOALS) + [_SMOKE_BLOCKED]
    results: list[dict[str, Any]] = []
    violations: list[str] = []

    for goal, desc, expected in goals:
        entry: dict[str, Any] = {"goal": goal, "desc": desc, "expected": expected}
        try:
            res = scasp_query(str(PROG_PATH), goal, timeout=30)
        except Exception as exc:  # engine unavailable — fail, do not guess
            entry.update(status="ERROR", ok=False)
            results.append(entry)
            violations.append(f"smoke {goal}: engine error: {exc}")
            continue
        if res.get("timed_out"):
            entry.update(status="TIMEOUT", ok=False)
        else:
            live = res.get("satisfiable")
            entry["live"] = live
            entry["status"] = "SAT" if live is True else ("UNSAT" if live is False else "ERR")
            entry["ok"] = live is expected
        results.append(entry)
        if entry.get("ok") is False:
            violations.append(f"smoke {goal}: expected {expected}, got {entry['status']}")

    return results, violations

def _fmt_acc(correct: int, total: int) -> str:
    return f"{correct}/{total} = {round(correct / total * 100, 1)}%" if total else "0/0 = N/A"


def print_report(
    violations: list[str],
    ceiling: dict[str, Any],
    smokes: list[dict[str, Any]],
    smoke_violations: list[str],
    notes: list[str],
) -> None:
    print("=" * 70)
    print("  eval_final.jsonl — Integrity + Citation + Ceiling + s(CASP)")
    print("=" * 70)

    print(f"\n[1/4] Schema + citation validation: "
          f"{'PASS' if not violations and not smoke_violations else 'FAIL'}")
    for v in violations:
        print(f"  ✗ {v}")

    print("\n[2/4] predict_verdict ceiling accuracy:")
    print("  By split:")
    for name in ("dev_migrated", "held_out_new", "held_out_gold", "held_out_combined", "ALL"):
        b = ceiling["by_split"].get(name, {"total": 0, "correct": 0})
        print(f"    {name:24s}  {_fmt_acc(b['correct'], b['total'])}")
    print("  By exception_depth:")
    for dk in (1, 2, 3, "null"):
        b = ceiling["by_depth"].get(dk, {"total": 0, "correct": 0})
        label = f"d={dk}" if isinstance(dk, int) else "d=null"
        print(f"    {label:24s}  {_fmt_acc(b['correct'], b['total'])}")
    print("  By gold_verdict:")
    for v in sorted(ceiling["by_verdict"]):
        b = ceiling["by_verdict"][v]
        print(f"    {v:30s}  {_fmt_acc(b['correct'], b['total'])}")
    print(f"\n  Mismatches: {len(ceiling['mismatches'])}")
    for m in ceiling["mismatches"]:
        print(f"    {m['id']:22s} gold={m['gold_verdict']:26s} pred={m['predicted']:26s} {m['split']}")

    print("\n[3/4] s(CASP) smoke probes:")
    for s in smokes:
        mark = "✓" if s.get("ok") else "✗"
        print(f"    {mark} {s['desc']:52s} {s['status']} (expect={'SAT' if s['expected'] else 'UNSAT'})")
    for v in smoke_violations:
        print(f"    ✗ {v}")

    print("\n[4/4] Schema/vocabulary notes (informational, not enforced):")
    for n in notes:
        print(f"    · {n}")


def main() -> int:
    items = _load_jsonl(EVAL_PATH)

    try:
        statute_nums = _statute_article_numbers()
        statute_err: str | None = None
    except Exception as exc:  # missing/malformed statute = cannot verify citations
        statute_nums = set()
        statute_err = f"citation verification disabled: {exc}"

    violations = validate_schema(items, statute_nums)
    if statute_err:
        violations.append(statute_err)

    ceiling = run_ceiling(items)
    smokes, smoke_violations = run_scasp_smokes()
    notes = info_notes(items, _concept_book_predicates())

    print_report(violations, ceiling, smokes, smoke_violations, notes)

    total_problems = len(violations) + len(smoke_violations)
    if total_problems:
        print(f"\n✗ CONTRACT VIOLATED: {total_problems} issue(s).", file=sys.stderr)
        return 1

    print("\n✓ All invariants hold.")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        raise SystemExit(main())
    except Exception:
        import traceback
        traceback.print_exc()
        raise SystemExit(2)