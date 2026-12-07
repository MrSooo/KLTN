"""Single-command milestone evaluation orchestrator.

Why: the Dec 8 (dev) and Dec 9-10 (heldout) paired evaluation pipelines each
require chaining baseline replay -> compare_systems -> export_paper_tables ->
verify_release_readiness.  Running these as separate CLI invocations is
error-prone; this script chains them in one deterministic pass.

Heldout pre-check: when --split heldout, the freeze manifest is verified BEFORE
any inference or scoring to guarantee the heldout set has not been tampered with.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))


def _run_cmd(label, cmd, cwd=None):
    """Run a subprocess, print label, return exit code."""
    cwd = cwd or _ROOT
    print(f"\n{'=' * 60}")
    print(f"[MILESTONE] {label}")
    print(f"{'=' * 60}")
    result = subprocess.run(cmd, cwd=str(cwd), timeout=600)
    if result.returncode != 0:
        print(f"[MILESTONE] FAILED: {label} (exit {result.returncode})")
    return result.returncode


def _run_capture(cmd, cwd=None):
    """Run subprocess, capture stdout. Returns (returncode, stdout, stderr)."""
    cwd = cwd or _ROOT
    result = subprocess.run(cmd, cwd=str(cwd),
                            capture_output=True, text=True, timeout=300)
    return result.returncode, result.stdout, result.stderr


def _defaults(split):
    """Split-dependent default paths."""
    if split == "dev":
        q = _ROOT / "data" / "eval_dev" / "blld_questions.json"
        bl = _ROOT / "results" / "baseline_direct_dev34.json"
    else:
        q = _ROOT / "data" / "heldout" / "blld_heldout.jsonl"
        bl = _ROOT / "results" / "baseline_direct_heldout.json"
    return q, bl



def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Milestone evaluation orchestrator (dev or heldout)")
    ap.add_argument("--split", required=True, choices=("dev", "heldout"))
    ap.add_argument("--ns-predictions", nargs="+", required=True,
                    help="NS JSONL predictions (1+ paths; K>1 dispatches to aggregator)")
    ap.add_argument("--mode", choices=("replay", "cache_or_live"),
                    default="replay")
    ap.add_argument("--out-dir", default="docs")
    ap.add_argument("--questions", default=None)
    ap.add_argument("--baseline-out", default=None)
    args = ap.parse_args(argv)

    py = sys.executable
    split = args.split
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    def_q, def_bl = _defaults(split)
    questions_path = Path(args.questions) if args.questions else def_q
    baseline_out = Path(args.baseline_out) if args.baseline_out else def_bl
    ns_predictions_list = [Path(p) for p in args.ns_predictions]
    ns_predictions = ns_predictions_list[0]  # primary for single-run path
    k = len(ns_predictions_list)

    md_out = out_dir / f"{split}_paired_comparison.md"
    json_out = out_dir / f"{split}_paired_metrics.json"
    tex_out = out_dir / f"{split}_paired_table.tex"

    # Step 0: heldout manifest pre-check (before any inference)
    if split == "heldout":
        manifest = _ROOT / "docs" / "HELDOUT_FREEZE_MANIFEST.json"
        rc = _run_cmd("Heldout freeze manifest verification", [
            py, "-I", "utils/baselines/heldout_freeze.py",
            str(questions_path), "--verify-manifest", str(manifest)])
        if rc != 0:
            print("[MILESTONE] ABORT: manifest verification failed")
            return 1

    # Step 1: baseline inference/replay + scoring via run_eval_pipeline
    rc = _run_cmd("Baseline inference + scoring", [
        py, "-I", "utils/baselines/run_eval_pipeline.py",
        "--split", split, "--questions", str(questions_path),
        "--baseline-out", str(baseline_out), "--mode", args.mode,
        "--ns-predictions", str(ns_predictions),
        "--report-out", str(md_out)])
    if rc != 0:
        return 1

    # Step 2: compare_systems --json -> metrics JSON
    # When K > 1, dispatch to aggregate_ns_runs for multi-run aggregation
    if k > 1:
        ns_pred_args = []
        for p in ns_predictions_list:
            ns_pred_args.extend(["--ns-predictions", str(p)])
        # aggregate_ns_runs takes --ns-predictions with nargs="+"
        agg_cmd = [
            py, "-I", "utils/baselines/aggregate_ns_runs.py",
            "--ns-predictions"] + [str(p) for p in ns_predictions_list] + [
            "--bl-predictions", str(baseline_out),
            "--questions", str(questions_path),
            "--split", split, "--output-md", str(md_out), "--json"]
        rc, stdout, stderr = _run_capture(agg_cmd)
    else:
        rc, stdout, stderr = _run_capture([
            py, "-I", "utils/baselines/compare_systems.py",
            "--ns-predictions", str(ns_predictions),
            "--bl-predictions", str(baseline_out),
            "--questions", str(questions_path),
            "--split", split, "--output-md", str(md_out), "--json"])
    if rc != 0:
        print(f"[MILESTONE] FAILED: compare_systems\n{stderr}")
        return 1
    json_out.write_text(stdout, encoding="utf-8", newline="\n")

    # Step 3: export_paper_tables -> LaTeX
    rc = _run_cmd("Export LaTeX table", [
        py, "-I", "utils/baselines/export_paper_tables.py",
        "--split", split, "--paired-json", str(json_out),
        "--output", str(tex_out)])
    if rc != 0:
        return 1

    # Step 4: final release-readiness gate (anti-leakage + all checks)
    rc = _run_cmd("Final release-readiness gate", [
        py, "-I", "scripts/verify_release_readiness.py"])
    if rc != 0:
        print("[MILESTONE] WARNING: release-readiness gate failed")
        return 1

    print(f"\n[MILESTONE] ALL PASSED — split={split}")
    print(f"  Markdown: {md_out}")
    print(f"  JSON:     {json_out}")
    print(f"  LaTeX:    {tex_out}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
