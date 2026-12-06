"""LNCS LaTeX table exporter for aggregate evaluation metrics.

Why: score_baseline.py and compare_systems.py emit JSON with correct numbers
but ad-hoc LaTeX.  For camera-ready we need LNCS-compliant table snippets
with booktabs rules, split-isolated captions/labels, and a hard anti-leakage
boundary rejecting payloads with raw question/prediction fields.

Split isolation: --split {dev,heldout} is mandatory.  The split tag appears
in both caption and label so dev metrics can never be mislabelled as heldout.
"""
import argparse
import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from utils.baselines.llm_direct import VERDICT_LABELS  # noqa: E402

_LABEL_DISPLAY = {
    "ket_luan_duoc": "Concluded",
    "bi_bac": "Refuted",
    "chua_du_can_cu": "Insuf.\\ Basis",
    "khong_tra_loi": "Q/OoS",
}

_SPLIT_CAPTION = {
    "dev": "Development Set (Dev-{n})",
    "heldout": "Heldout Test Set (Heldout-{n})",
}

_FORBIDDEN_KEYS = {"cau_hoi", "can_cu", "explanation", "verdict_raw"}
_FORBIDDEN_STRINGS = ('"cau_hoi"', '"can_cu"', '"explanation"', '"verdict_raw"',
                       "cau_hoi", "can_cu", "verdict_raw")


def _scan_for_leakage(obj, path=""):
    """Recursively scan JSON for forbidden key names."""
    found = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in _FORBIDDEN_KEYS:
                found.append(f"{path}.{k}" if path else k)
            found.extend(_scan_for_leakage(v, f"{path}.{k}" if path else k))
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            found.extend(_scan_for_leakage(item, f"{path}[{i}]"))
    return found


def _assert_clean_tex(text):
    """Post-render: zero forbidden strings in generated LaTeX."""
    for token in _FORBIDDEN_STRINGS:
        if token in text:
            raise ValueError(
                f"Anti-leakage violation in .tex output: {token!r} found")
    return text


def _split_label(split, n):
    return _SPLIT_CAPTION[split].format(n=n)


def _tex_label(prefix, split):
    return f"tab:{prefix}-{split}"


def _fmt(v, decimals=4):
    if isinstance(v, (int, float)):
        return f"{v:.{decimals}f}"
    return str(v)


def render_single_system(metrics, split):
    """Per-label P/R/F1 + overall accuracy for one system."""
    leaks = _scan_for_leakage(metrics)
    if leaks:
        raise ValueError(f"Anti-leakage: forbidden keys in input: {leaks}")
    if split not in _SPLIT_CAPTION:
        raise ValueError(f"Invalid split: {split!r}; must be dev or heldout")

    n = metrics["total"]
    acc = metrics["accuracy"]
    cap = _split_label(split, n)
    label = _tex_label("single", split)

    L = [
        r"% Single-system table -- split: " + split,
        r"\begin{table}[ht]",
        r"\centering",
        r"\caption{" + cap + r". Per-label P/R/F1; $N=" + str(n)
        + r"$, accuracy=$" + _fmt(acc) + r"$." + "}",
        r"\label{" + label + r"}",
        r"\begin{tabular}{@{}lccc@{}}",
        r"\toprule",
        r"\textbf{Label} & P & R & F1 \\",
        r"\midrule",
    ]
    for lbl in VERDICT_LABELS:
        m = metrics["per_label"].get(lbl, {})
        display = _LABEL_DISPLAY.get(lbl, lbl.replace("_", r"\_"))
        L.append(f"{display} & {_fmt(m.get('precision', 0))} "
                 f"& {_fmt(m.get('recall', 0))} & {_fmt(m.get('f1', 0))} \\\\")
    L += [r"\bottomrule", r"\end{tabular}", r"\end{table}", ""]

    text = "\n".join(L) + "\n"
    return _assert_clean_tex(text)


def render_paired(result, split=None):
    """NS vs Direct-LLM paired table with macro/per-class metrics and 2x2."""
    leaks = _scan_for_leakage(result)
    if leaks:
        raise ValueError(f"Anti-leakage: forbidden keys in input: {leaks}")

    sp = split or result.get("split", "dev")
    if sp not in _SPLIT_CAPTION:
        raise ValueError(f"Invalid split: {sp!r}; must be dev or heldout")

    n = result["total"]
    ns_acc = result["ns_accuracy"]
    bl_acc = result["bl_accuracy"]
    delta = result["delta"]
    cap = _split_label(sp, n)
    label = _tex_label("paired", sp)

    ct = result.get("contingency", {})
    if ct and isinstance(next(iter(ct.values()), None), list):
        counts = {k: len(v) for k, v in ct.items()}
    else:
        counts = ct

    L = [
        r"% Paired comparison table -- split: " + sp,
        r"\begin{table}[ht]",
        r"\centering",
        r"\caption{" + cap + r".  NS = neuro-symbolic; BL = direct-LLM. "
        r"$N=" + str(n) + r"$, $\Delta=" + _fmt(delta) + r"$." + "}",
        r"\label{" + label + r"}",
        r"\begin{tabular}{@{}lcccccc@{}}",
        r"\toprule",
        r"& \multicolumn{3}{c}{\textbf{Neuro-symbolic}} &"
        r" \multicolumn{3}{c}{\textbf{Baseline}} \\",
        r"\textbf{Label} & P & R & F1 & P & R & F1 \\",
        r"\midrule",
    ]
    for lbl in VERDICT_LABELS:
        ns = result.get("per_label_ns", {}).get(lbl, {})
        bl = result.get("per_label_bl", {}).get(lbl, {})
        display = _LABEL_DISPLAY.get(lbl, lbl.replace("_", r"\_"))
        L.append(f"{display} & {_fmt(ns.get('precision', 0))} "
                 f"& {_fmt(ns.get('recall', 0))} & {_fmt(ns.get('f1', 0))} "
                 f"& {_fmt(bl.get('precision', 0))} & {_fmt(bl.get('recall', 0))} "
                 f"& {_fmt(bl.get('f1', 0))} \\\\")
    L += [r"\bottomrule", r"\end{tabular}", ""]
    L.append(r"\begin{tabular}{@{}ll@{}}")
    L.append(r"\toprule")
    L.append(r"NS accuracy & $" + _fmt(ns_acc) + r"$ \\")
    L.append(r"BL accuracy & $" + _fmt(bl_acc) + r"$ \\")
    L.append(r"$\Delta$ (NS $-$ BL) & $" + _fmt(delta) + r"$ \\")
    L.append(r"\bottomrule")
    L.append(r"\end{tabular}")
    L.append("")
    L.append(r"\begin{tabular}{@{}lc@{}}")
    L.append(r"\toprule")
    L.append(r"\textbf{Contingency} & \textbf{Count} \\")
    L.append(r"\midrule")
    L.append(r"Both Correct & " + str(counts.get("both_correct", 0)) + r" \\")
    L.append(r"NS Only & " + str(counts.get("ns_only_correct", 0)) + r" \\")
    L.append(r"Baseline Only & " + str(counts.get("baseline_only_correct", 0)) + r" \\")
    L.append(r"Both Wrong & " + str(counts.get("both_wrong", 0)) + r" \\")
    L.append(r"\bottomrule")
    L.append(r"\end{tabular}")
    # McNemar note: discordant counts + exact p-value in table footer
    b = result.get("mcnemar_b", counts.get("ns_only_correct", 0))
    c = result.get("mcnemar_c", counts.get("baseline_only_correct", 0))
    p_val = result.get("mcnemar_p")
    if p_val is None:
        # Compute on the fly if not pre-supplied (defensive fallback)
        from utils.baselines.compare_systems import mcnemar_p as _mp
        p_val = round(_mp(b, c), 6)
    sig = "^{*}" if p_val < 0.05 else ""
    L.append(r"\vspace{2pt}")
    L.append(r"{\footnotesize Discordant: $b=" + str(b) + r"$, $c=" + str(c)
             + r"$; McNemar $p=" + f"{p_val:.4f}" + r"$" + sig + "}")
    L.append(r"\end{table}")
    L.append("")

    text = "\n".join(L) + "\n"
    return _assert_clean_tex(text)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Export aggregate metrics as LNCS LaTeX table snippets")
    ap.add_argument("--split", required=True, choices=("dev", "heldout"),
                    help="Split tag embedded in caption and label")
    ap.add_argument("--single-json", default=None,
                    help="Path to score_baseline.py --json output")
    ap.add_argument("--paired-json", default=None,
                    help="Path to compare() full result JSON")
    ap.add_argument("--aggregate-json", default=None,
                    help="Path to aggregate_ns_runs result JSON (K>1 runs)")
    ap.add_argument("--output", "-o", default=None,
                    help="Output .tex file (default: stdout)")
    args = ap.parse_args(argv)

    if not args.single_json and not args.paired_json and not args.aggregate_json:
        ap.error("At least one of --single-json, --paired-json, or --aggregate-json required")

    parts = []
    if args.single_json:
        data = json.loads(Path(args.single_json).read_text(encoding="utf-8"))
        parts.append(render_single_system(data, args.split))
    if args.paired_json:
        data = json.loads(Path(args.paired_json).read_text(encoding="utf-8"))
        parts.append(render_paired(data, args.split))
    if args.aggregate_json:
        data = json.loads(Path(args.aggregate_json).read_text(encoding="utf-8"))
        parts.append(render_aggregate(data, args.split))

    text = "\n".join(parts)
    if args.output:
        p = Path(args.output)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8", newline="\n")
    else:
        sys.stdout.write(text)

def render_aggregate(result, split=None):
    """K-run NS aggregation table with mean+/-std and majority-vote consensus.

    Why separate from render_paired: the aggregate table has a different structure
    (mean+/-std row, consensus accuracy, agreement rate) that doesn't fit the
    paired NS-vs-BL layout."""
    leaks = _scan_for_leakage(result)
    if leaks:
        raise ValueError(f"Anti-leakage: forbidden keys in input: {leaks}")

    sp = split or result.get("split", "dev")
    if sp not in _SPLIT_CAPTION:
        raise ValueError(f"Invalid split: {sp!r}; must be dev or heldout")

    k = result.get("k_runs", 1)
    n = result["total"]
    mean_a = result["mean_accuracy"]
    std_a = result["std_accuracy"]
    consensus_acc = result["consensus_accuracy"]
    bl_acc = result["bl_accuracy"]
    delta = result["delta"]
    cap = _split_label(sp, n)
    label = f"tab:ns-aggregate-{sp}"

    L = [
        r"% NS aggregation table (" + str(k) + r" runs) -- split: " + sp,
        r"\begin{table}[ht]", r"\centering",
        r"\caption{" + str(k) + r"-run NS aggregation on \textbf{"
        + sp.replace("_", r"\_") + r"} split.  "
        + r"NS = neuro-symbolic (majority vote); BL = direct-LLM. "
        + r"$N=" + str(n) + r"$, mean=$" + f"{mean_a:.4f}\\pm{std_a:.4f}"
        + r"$, $\Delta=" + f"{delta:.4f}" + r"$.}",
        r"\label{" + label + r"}",
        r"\begin{tabular}{@{}lccc@{}}", r"\toprule",
        r"& \multicolumn{3}{c}{\textbf{Consensus P/R/F1}} \\",
        r"\textbf{Label} & P & R & F1 \\", r"\midrule",
    ]
    for lbl in VERDICT_LABELS:
        m = result.get("per_label_consensus", {}).get(lbl, {})
        display = _LABEL_DISPLAY.get(lbl, lbl.replace("_", r"\_"))
        L.append(f"{display} & {_fmt(m.get('precision', 0))} "
                 f"& {_fmt(m.get('recall', 0))} & {_fmt(m.get('f1', 0))} \\\\")
    L += [r"\bottomrule", r"\end{tabular}", ""]
    # Summary sub-table
    L += [r"\begin{tabular}{@{}ll@{}}", r"\toprule"]
    L.append(r"NS mean $\pm$ std & $" + f"{mean_a:.4f}\\pm{std_a:.4f}" + r"$ \\")
    L.append(r"NS consensus & $" + f"{consensus_acc:.4f}" + r"$ \\")
    L.append(r"BL accuracy & $" + f"{bl_acc:.4f}" + r"$ \\")
    L.append(r"$\Delta$ & $" + f"{delta:.4f}" + r"$ \\")
    agr = result.get("agreement", {})
    L.append(r"Agreement (unanimous) & "
             + str(agr.get("unanimous_count", 0)) + r"/" + str(n) + r" \\")
    b = result.get("mcnemar_b", 0)
    c = result.get("mcnemar_c", 0)
    p = result.get("mcnemar_p", 1.0)
    sig = "^{*}" if p < 0.05 else ""
    L.append(r"McNemar $p$ & $" + f"{p:.4f}" + r"$" + sig + r" \\")
    L += [r"\bottomrule", r"\end{tabular}", r"\end{table}", ""]

    text = "\n".join(L) + "\n"
    return _assert_clean_tex(text)

    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
