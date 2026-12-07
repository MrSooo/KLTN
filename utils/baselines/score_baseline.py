"""Deterministic baseline scorer — grading parity with src/answering.py.

Why a separate module: the main evaluator (answering.py) scores via ket_qua == chuan
on the neuro-symbolic pipeline output.  The baseline produces verdict labels through
a different path (LLM JSON -> normalise_verdict), so we need an independent scorer
that uses the *same* four-label taxonomy and normalisation for comparability.

Anti-leakage boundary: every public function and CLI output emits ONLY aggregate
counts, percentages, and record IDs for mismatches.  Question text (cau_hoi), gold
rationale (can_cu), and raw LLM completions are never included.

ID-join invariant: predictions and gold are matched strictly by `id`.  Missing IDs,
duplicate IDs, or count mismatches raise immediately.
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

# Reuse exact normalisation from the baseline runner — grading parity.
from utils.baselines.llm_direct import VERDICT_LABELS, normalise_verdict, load_questions


def _load_predictions(path: Path) -> list[dict]:
    """Load baseline prediction JSON ({summary, results} or bare list)."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, list):
        return data
    if isinstance(data, dict) and "results" in data:
        return data["results"]
    raise ValueError(f"{path}: expected list or object with 'results' key")


def _build_gold_map(questions: list[dict]) -> dict[str, str]:
    """id -> normalised gold label.  Fail fast on duplicates."""
    gold: dict[str, str] = {}
    for q in questions:
        qid = q["id"]
        if qid in gold:
            raise ValueError(f"Duplicate gold id: {qid}")
        gold[qid] = q.get("dap_an", "")
    return gold


def _build_pred_map(predictions: list[dict]) -> dict[str, dict]:
    """id -> prediction row.  Fail fast on duplicates."""
    preds: dict[str, dict] = {}
    for r in predictions:
        rid = r.get("id")
        if rid is None:
            raise ValueError(f"Prediction row missing 'id': {r!r}")
        if rid in preds:
            raise ValueError(f"Duplicate prediction id: {rid}")
        preds[rid] = r
    return preds


def score(predictions: list[dict], questions: list[dict]) -> dict:
    """Score baseline predictions against gold labels.

    Returns metrics: total, correct, accuracy, per_label P/R/F1, 4x4 confusion
    matrix, mismatched_ids, cache_hits, api_calls.
    Raises on ID set mismatch.
    """
    gold_map = _build_gold_map(questions)
    pred_map = _build_pred_map(predictions)

    gold_ids, pred_ids = set(gold_map), set(pred_map)
    missing, extra = gold_ids - pred_ids, pred_ids - gold_ids
    if missing or extra:
        parts = []
        if missing:
            parts.append(f"missing predictions for: {sorted(missing)}")
        if extra:
            parts.append(f"extra predictions without gold: {sorted(extra)}")
        raise ValueError(f"ID mismatch: {'; '.join(parts)}")

    labels = list(VERDICT_LABELS)
    confusion = {g: {p: 0 for p in labels} for g in labels}
    tp, fp, fn = Counter(), Counter(), Counter()
    correct = 0
    mismatched_ids: list[str] = []
    cache_hits = api_calls = 0

    for qid in sorted(gold_ids):
        gold_label = gold_map[qid]
        pred_row = pred_map[qid]
        pred_label = normalise_verdict(pred_row.get("verdict", ""))

        if "cache_hit" in pred_row:
            if pred_row["cache_hit"]:
                cache_hits += 1
            else:
                api_calls += 1

        confusion[gold_label][pred_label] += 1
        if pred_label == gold_label:
            correct += 1
            tp[gold_label] += 1
        else:
            mismatched_ids.append(qid)
            fp[pred_label] += 1
            fn[gold_label] += 1

    total = len(gold_ids)
    per_label: dict[str, dict] = {}
    for label in labels:
        p = tp[label] / (tp[label] + fp[label]) if (tp[label] + fp[label]) else 0.0
        r = tp[label] / (tp[label] + fn[label]) if (tp[label] + fn[label]) else 0.0
        f1 = 2 * p * r / (p + r) if (p + r) else 0.0
        per_label[label] = {
            "tp": tp[label], "fp": fp[label], "fn": fn[label],
            "precision": round(p, 4), "recall": round(r, 4), "f1": round(f1, 4),
        }

    return {
        "total": total, "correct": correct,
        "accuracy": round(correct / total, 4) if total else None,
        "per_label": per_label, "confusion": confusion,
        "mismatched_ids": mismatched_ids,
        "cache_hits": cache_hits, "api_calls": api_calls,
    }

def format_report(metrics: dict, title: str = "Baseline Score Report") -> str:
    """Human-readable report.  Anti-leakage: only IDs, counts, percentages."""
    lines = [title, "=" * len(title)]
    lines.append(f"Total: {metrics['total']}, Correct: {metrics['correct']}, "
                 f"Accuracy: {metrics['accuracy']}")
    if metrics.get("cache_hits") or metrics.get("api_calls"):
        lines.append(f"Cache hits: {metrics['cache_hits']}, "
                     f"API calls: {metrics['api_calls']}")
    lines.append("")
    labels = list(VERDICT_LABELS)
    lines.append("Per-label metrics:")
    lines.append(f"  {'label':<22s} {'TP':>4s} {'FP':>4s} {'FN':>4s} "
                 f"{'P':>7s} {'R':>7s} {'F1':>7s}")
    for label, m in metrics["per_label"].items():
        lines.append(f"  {label:<22s} {m['tp']:>4d} {m['fp']:>4d} {m['fn']:>4d} "
                     f"{m['precision']:>7.4f} {m['recall']:>7.4f} "
                     f"{m['f1']:>7.4f}")
    lines.append("")
    lines.append("Confusion matrix (rows=gold, cols=predicted):")
    header = f"  {'':>22s}" + "".join(f" {l:>18s}" for l in labels)
    lines.append(header)
    for g in labels:
        row = f"  {g:>22s}"
        row += "".join(f" {metrics['confusion'][g][p]:>18d}" for p in labels)
        lines.append(row)
    lines.append("")
    if metrics["mismatched_ids"]:
        lines.append(f"Mismatched record IDs ({len(metrics['mismatched_ids'])}): "
                     f"{', '.join(metrics['mismatched_ids'])}")
    else:
        lines.append("All records matched correctly.")
    return "\n".join(lines) + "\n"


def score_file(pred_path: Path, questions_path: Path) -> dict:
    """Load predictions and questions from files, return metrics."""
    predictions = _load_predictions(pred_path)
    questions = load_questions(questions_path)
    return score(predictions, questions)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Score baseline predictions against gold labels")
    ap.add_argument("--predictions", required=True,
                    help="Path to baseline prediction JSON")
    ap.add_argument("--questions", required=True,
                    help="Path to gold question dataset")
    ap.add_argument("--json", action="store_true",
                    help="Output metrics as JSON instead of text")
    args = ap.parse_args(argv)
    metrics = score_file(Path(args.predictions), Path(args.questions))
    if args.json:
        print(json.dumps(metrics, ensure_ascii=False, indent=2))
    else:
        print(format_report(metrics))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())


