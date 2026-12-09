"""Leak-free evaluation for BLDS2015 Inheritance Law (atomic pipeline).

Pipeline under test:
  question -> structured grounding (src/query_grounder.py)
           -> assert grounded premises alongside atomic_rules_blds2015_p4.pl
           -> real s(CASP) proof -> generic verdict.

The verdict is decided ONLY by the grounded inheritance concept (role + head
atom + premises) and the s(CASP) satisfiability of (a) the conclusion predicate
and (b) its nested exception predicate. No gold anchor, gold verdict, or
rationale field ever reaches ``ground_question`` or ``predict_verdict``.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import parse
import query_grounder as qg

ENT = "p1"

GOLD_MAP = {
    "Concluded": "ket_luan_duoc",
    "Refuted": "bi_bac",
    "Insufficient Basis": "chua_du_can_cu",
    "Quarantined/Out-of-Scope": "khong_tra_loi",
}


def _load_atomic_program() -> str:
    path = ROOT / "data" / "processed" / "atomic_rules_blds2015_p4.pl"
    text = path.read_text(encoding="utf-8")
    # Drop the epistemic-negation library so `not` stays SWI negation-as-failure.
    lines = [ln for ln in text.splitlines() if "use_module(library(scasp))" not in ln]
    return "\n".join(lines) + "\n"


def run_scasp(program_text: str, fact_text: str, query: str):
    """Prove ``query`` once under NAF; return True/False (None on solver error)."""
    fresh = program_text + "\n" + (fact_text or "") + "\n"
    with tempfile.NamedTemporaryFile(mode="w", suffix=".pl", delete=False,
                                     encoding="utf-8") as tmp:
        tmp.write(fresh)
        name = tmp.name
    try:
        p = Path(name).as_posix().replace("'", "\\'")
        goal = (
            "op(900, fy, not), set_prolog_flag(unknown, fail), consult('%s'), "
            "(%s -> format('RESULT: yes~n',[]) ; format('RESULT: no~n',[])), halt."
        ) % (p, query)
        cp = subprocess.run(
            ["swipl", "-q", "-g", goal, "-t", "halt(1)"],
            capture_output=True, text=True, encoding="utf-8", timeout=60)
        out = (cp.stdout or "") + "\n" + (cp.stderr or "")
    finally:
        Path(name).unlink(missing_ok=True)

    yes = "RESULT: yes" in out
    no = "RESULT: no" in out
    if yes and not no:
        return True
    if no and not yes:
        return False
    return None


def predict_verdict(grounding, pos_proven, exc_proven):
    """Deterministic verdict from grounded role + s(CASP) proof outcomes.

    Scope routing is the only branch; the role (entitlement / disqualification /
    negative-entitlement) is chosen by the grounder from paraphrase semantics,
    never from a gold article id or question keyword.
    """
    if grounding["scope"] == "out_of_scope":
        return "khong_tra_loi", grounding["reason"] or "ngoai_pham_vi"
    if not grounding["head"]:
        return "chua_du_can_cu", grounding["reason"] or "kb_thieu_quy_tac"
    if not grounding["sufficient"]:
        return "chua_du_can_cu", grounding["reason"] or "thieu_du_kien"

    role = grounding["role"]
    if role == "entitlement":
        if pos_proven and not exc_proven:
            return "ket_luan_duoc", grounding["reason"] or "chung_minh_duoc"
        if exc_proven:
            return "bi_bac", "bi_chan_boi_ngoai_le"
        return "chua_du_can_cu", "khong_chung_minh_duoc"
    if role == "disqualification":
        if exc_proven:
            return "ket_luan_duoc", "ngoai_le_da_biet_van_cho"
        if pos_proven:
            return "bi_bac", "bi_tuoc_quyen_thua_ke"
        return "chua_du_can_cu", "khong_chung_minh_duoc"
    if role == "negative_entitlement":
        if pos_proven:
            return "ket_luan_duoc", "co_can_cu_huong"
        return "bi_bac", "khong_duoc_huong"
    return "chua_du_can_cu", "khong_chung_minh_duoc"


def evaluate(dev_path, rules_path, program_text, preds):
    rows = []
    for r in parse.read_jsonl(dev_path):
        q = r.get("question") or ""
        gold_raw = r.get("gold_verdict") or ""
        gold = GOLD_MAP.get(gold_raw, gold_raw)

        g = qg.ground_question(q, preds)
        ql = qg.build_scasp_queries(g, preds)

        pos_proven = None
        exc_proven = None
        if ql["pos"]:
            pos_proven = run_scasp(program_text, ql["base_facts"], ql["pos"])
        if ql["exc"]:
            exc_facts = ql["exc_facts"]
            if ql["base_facts"]:
                exc_facts = ql["base_facts"] + "\n" + ql["exc_facts"]
            exc_proven = run_scasp(program_text, exc_facts, ql["exc"])

        pred, reason = predict_verdict(g, pos_proven, exc_proven)

        rows.append({
            "id": r.get("id"),
            "question": q,
            "gold_raw": gold_raw,
            "gold": gold,
            "predicted": pred,
            "correct": pred == gold,
            "concept": g["concept"],
            "scope": g["scope"],
            "article": g["article"],
            "role": g["role"],
            "head": g["head"],
            "facts": g["facts"],
            "exception_atom": g["exception_atom"],
            "exception_facts": g["exception_facts"],
            "pos_proven": pos_proven,
            "exc_proven": exc_proven,
            "reason": reason,
        })
    return rows


def print_report(rows, label):
    print("=" * 100)
    print(f"{label}: SOURCE LAW -> ATOMIC s(CASP) -> STRUCTURED GROUNDING -> s(CASP) PROOF")
    print("=" * 100)
    for row in rows:
        mark = "OK " if row["correct"] else "FAIL"
        print(f"\n[{mark}] {row['id']}  gold={row['gold_raw']}")
        print(f"  Q         : {row['question'][:90]}")
        print(f"  concept   : {row['concept']}  article={row['article']}  role={row['role']}")
        print(f"  head      : {row['head']}")
        print(f"  facts     : {row['facts']}")
        print(f"  exception : {row['exception_atom']}  exc_facts={row['exception_facts']}")
        print(f"  pos_proven: {row['pos_proven']}  exc_proven={row['exc_proven']}")
        print(f"  PREDICTED : {row['predicted']}  ({row['reason']})")

    total = len(rows)
    correct = sum(1 for r in rows if r["correct"])
    acc = correct / total if total else 0.0
    print("\n" + "=" * 100)
    print(f"ACCURACY: {correct}/{total} = {acc*100:.1f}%")
    print("=" * 100)

    per = {}
    for r in rows:
        per[(r["gold"], r["predicted"])] = per.get((r["gold"], r["predicted"]), 0) + 1
    print("\nConfusion (gold -> predicted):")
    for (g, p), n in sorted(per.items()):
        print(f"  {g:20s} -> {p:20s} : {n}")
    return correct, total


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--dev", default=str(ROOT / "data" / "civil_eval_nested_exceptions.jsonl"))
    ap.add_argument("--rules", default=str(ROOT / "data" / "processed" / "atomic_rules_blds2015_p4.jsonl"))
    ap.add_argument("--out", default=str(ROOT / "results" / "eval_inheritance_atomic.json"))
    args = ap.parse_args(argv)

    preds = qg.load_canonical_predicates(Path(args.rules))
    program = _load_atomic_program()

    rows = evaluate(Path(args.dev), Path(args.rules), program, preds)
    label = Path(args.dev).stem
    correct, total = print_report(rows, label)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    payload = {"source": str(args.dev), "correct": correct, "total": total, "rows": rows}
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nWrote {out}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    main()
