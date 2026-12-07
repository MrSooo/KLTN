"""Single-command evaluation orchestrator.

Why: running inference, scoring, and NS comparison as separate CLI invocations
is error-prone. This chains them in one deterministic pass with heldout
anti-leakage enforcement (SHA-256 in header, no raw data in report).

Pipeline:
  1. (heldout) validate schema/scope via heldout_freeze, capture SHA-256
  2. baseline inference/replay via llm_direct.run_batch
  3. score via score_baseline.score_file
  4. (optional) paired comparison via compare_systems.compare
  5. write aggregate report (Markdown or LaTeX — no raw data)
"""
import argparse
import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from utils.baselines.llm_direct import run_batch, load_questions  # noqa: E402
from utils.baselines.score_baseline import score_file  # noqa: E402
from utils.baselines.compare_systems import (  # noqa: E402
    compare, _load_ns_predictions, _load_baseline_predictions,
    _build_gold_map, _LEAKAGE_TOKENS,
)
from utils.baselines.heldout_freeze import freeze  # noqa: E402


def _check_no_leakage(text):
    """Reject reports that accidentally serialise protected fields."""
    for token in _LEAKAGE_TOKENS:
        if token in text:
            raise ValueError(f"Anti-leakage violation in report: {token!r}")


def _format_md(split, receipt, metrics, comparison=None):
    """Markdown aggregate report — IDs, counts, percentages only."""
    L = [f"# Eval Report — split: **{split}**", ""]
    if receipt:
        L += [f"**SHA-256:** `{receipt['sha256']}`",
              f"**Records:** {receipt['record_count']}", ""]
    L += [f"**Accuracy:** {metrics['accuracy']}  "
          f"({metrics['correct']}/{metrics['total']})", ""]
    L += ["| Label | P | R | F1 |", "|---|---|---|---|"]
    for label, m in metrics["per_label"].items():
        L.append(f"| {label} | {m['precision']:.4f} | "
                 f"{m['recall']:.4f} | {m['f1']:.4f} |")
    if comparison:
        L += ["", "## Paired Comparison", "",
              f"- NS accuracy: {comparison['ns_accuracy']}",
              f"- BL accuracy: {comparison['bl_accuracy']}",
              f"- Delta (NS-BL): {comparison['delta']}"]
    text = "\n".join(L) + "\n"
    _check_no_leakage(text)
    return text


def _format_tex(split, receipt, metrics, comparison=None):
    """LaTeX table with split tag in caption/label."""
    sl = split.replace("_", r"\_")
    cap_parts = [f"Baseline on \\textbf{{{sl}}}. $N={metrics['total']}$, "
                 f"acc=${metrics['accuracy']}$."]
    if receipt:
        cap_parts.insert(0, f"SHA-256: {{\\tt {receipt['sha256'][:16]}}}.")
    L = [r"% Eval report -- split: " + split,
         r"\begin{table}[ht]", r"\centering",
         r"\caption{" + " ".join(cap_parts) + "}",
         r"\label{tab:eval-" + sl + "}",
         r"\begin{tabular}{@{}lccc@{}}", r"\toprule",
         r"Label & P & R & F1 \\", r"\midrule"]
    for label, m in metrics["per_label"].items():
        d = label.replace("_", r"\_")
        L.append(f"{d} & {m['precision']:.4f} & {m['recall']:.4f} "
                 f"& {m['f1']:.4f} \\\\")
    L += [r"\bottomrule", r"\end{tabular}", r"\end{table}"]
    if comparison:
        L.append(f"% Paired: NS={comparison['ns_accuracy']}, "
                 f"BL={comparison['bl_accuracy']}, "
                 f"Delta={comparison['delta']}")
    text = "\n".join(L) + "\n"
    _check_no_leakage(text)
    return text


def run_pipeline(split, questions_path, baseline_out, mode, report_out,
                 ns_predictions_path=None, skip_scope=False):
    """Execute inference -> score -> optional compare -> report.

    Returns a summary dict; writes the report file as a side-effect.
    Raises ValueError if heldout validation fails.
    """
    questions_path = Path(questions_path)
    baseline_out = Path(baseline_out)
    report_out = Path(report_out)

    # 1. Heldout gate — validate schema, capture digest before any inference
    receipt = None
    if split == "heldout":
        receipt = freeze(questions_path, skip_scope=skip_scope)
        if not receipt["valid"]:
            raise ValueError(
                f"Heldout validation failed: "
                f"{receipt['schema_errors']} schema errors")

    # 2. Baseline inference / replay
    bl_summary = run_batch(questions_path, mode, output_path=baseline_out)

    # 3. Score predictions against gold
    metrics = score_file(baseline_out, questions_path)

    # 4. Optional paired NS vs BL comparison
    comparison = None
    if ns_predictions_path:
        questions = load_questions(questions_path)
        gold = _build_gold_map(questions)
        ns_preds = _load_ns_predictions(Path(ns_predictions_path))
        bl_preds = _load_baseline_predictions(baseline_out)
        comparison = compare(ns_preds, bl_preds, gold, split)

    # 5. Write aggregate report — format detected from extension
    text = (_format_tex(split, receipt, metrics, comparison)
            if report_out.suffix.lower() == ".tex"
            else _format_md(split, receipt, metrics, comparison))
    report_out.parent.mkdir(parents=True, exist_ok=True)
    report_out.write_text(text, encoding="utf-8", newline="\n")

    return {"split": split, "freeze": receipt, "baseline": bl_summary,
            "metrics": metrics, "comparison": comparison,
            "report_path": str(report_out)}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Single-command eval pipeline")
    ap.add_argument("--split", required=True, choices=("dev", "heldout"))
    ap.add_argument("--questions", required=True,
                    help="Questions file (.json or .jsonl)")
    ap.add_argument("--baseline-out", required=True,
                    help="Baseline predictions JSON output path")
    ap.add_argument("--ns-predictions", default=None,
                    help="NS JSONL predictions (optional; triggers compare)")
    ap.add_argument("--mode", choices=("replay", "cache_or_live"),
                    default="replay")
    ap.add_argument("--report-out", required=True,
                    help="Report output path (.md or .tex)")
    ap.add_argument("--skip-scope", action="store_true",
                    help="Skip lldnn scope validation for heldout")
    args = ap.parse_args(argv)

    result = run_pipeline(
        split=args.split, questions_path=args.questions,
        baseline_out=args.baseline_out, mode=args.mode,
        report_out=args.report_out,
        ns_predictions_path=args.ns_predictions,
        skip_scope=args.skip_scope)
    print(json.dumps({"split": result["split"],
                       "accuracy": result["metrics"]["accuracy"],
                       "report": result["report_path"]},
                      ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())

