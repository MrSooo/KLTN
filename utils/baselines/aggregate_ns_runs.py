"""K-run neuro-symbolic aggregator for repeated NS prediction files.

Why: the NS pipeline is non-deterministic (LLM sampling, cache timing).  A single
run's accuracy is a noisy estimator; reporting mean +/- std over K >= 1 runs quantifies
variance and lets us distinguish real KB contribution from luck.  Majority-vote
consensus is the production-quality prediction; McNemar on consensus vs direct-LLM
baseline gives the paired significance test the paper needs.

Anti-leakage: outputs contain ONLY IDs, verdict labels, counts, percentages.
No cau_hoi, can_cu, raw completions, or proof traces.
"""
import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from utils.baselines.llm_direct import load_questions
from utils.baselines.compare_systems import (
    _load_ns_predictions, _load_baseline_predictions, _build_gold_map,
    _check_anti_leakage, mcnemar_p, LABELS,
)


def _validate_k_runs_id_sets(run_preds, bl_preds, gold, split):
    """All K NS run ID sets + baseline + gold must be identical.

    Why strict: if run 1 has 30 IDs and run 2 has 29, majority vote is undefined
    for the missing ID.  Fail fast rather than silently drop records."""
    gold_ids, bl_ids = set(gold), set(bl_preds)
    for i, preds in enumerate(run_preds):
        run_ids = set(preds)
        parts = []
        for name, a, b in [(f"NS-run{i} vs gold", run_ids, gold_ids),
                           (f"NS-run{i} vs BL", run_ids, bl_ids)]:
            miss, extra = b - a, a - b
            if miss:
                parts.append(f"{name} missing: {sorted(miss)}")
            if extra:
                parts.append(f"{name} extra: {sorted(extra)}")
        if parts:
            raise ValueError("ID mismatch (" + split + "):\n  " + "\n  ".join(parts))


def _mean_std(values):
    """Sample mean and sample std (ddof=1).  K=1 -> std=0.0."""
    n = len(values)
    if n == 0:
        return 0.0, 0.0
    mean = sum(values) / n
    if n == 1:
        return mean, 0.0
    var = sum((v - mean) ** 2 for v in values) / (n - 1)
    return mean, math.sqrt(var)


def _majority_vote(run_preds, ids):
    """Per-question majority vote across K runs.

    Tie-breaking (even K): highest count wins; lex-first breaks remaining ties.
    Deterministic and reproducible."""
    k = len(run_preds)
    consensus = {}
    for qid in ids:
        counts = Counter(run_preds[r][qid] for r in range(k))
        max_count = max(counts.values())
        tied = sorted(l for l, c in counts.items() if c == max_count)
        consensus[qid] = tied[0]
    return consensus

def _per_label_prf(preds, gold, ids):
    """Per-label P/R/F1 for a single prediction set."""
    tp, fp, fn = Counter(), Counter(), Counter()
    for qid in ids:
        g, p = gold[qid], preds[qid]
        if p == g:
            tp[g] += 1
        else:
            fp[p] += 1
            fn[g] += 1

    def _prf(label):
        t, f_p, f_n = tp[label], fp[label], fn[label]
        prec = t / (t + f_p) if (t + f_p) else 0.0
        rec = t / (t + f_n) if (t + f_n) else 0.0
        f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
        return {"precision": round(prec, 4), "recall": round(rec, 4),
                "f1": round(f1, 4)}

    return {l: _prf(l) for l in LABELS}


def aggregate(run_preds, bl_preds, gold, split):
    """Full K-run aggregation: per-run acc, mean+/-std, majority-vote, McNemar."""
    k = len(run_preds)
    if k < 1:
        raise ValueError("Need at least 1 NS run")

    _validate_k_runs_id_sets(run_preds, bl_preds, gold, split)
    ids = sorted(gold)
    total = len(ids)

    # Per-run accuracies
    accs = []
    for preds in run_preds:
        correct = sum(1 for qid in ids if preds[qid] == gold[qid])
        accs.append(correct / total if total else 0.0)
    mean_acc, std_acc = _mean_std(accs)

    # Majority-vote consensus
    consensus = _majority_vote(run_preds, ids)
    consensus_correct = sum(1 for qid in ids if consensus[qid] == gold[qid])
    consensus_acc = round(consensus_correct / total, 4) if total else 0.0
    consensus_prf = _per_label_prf(consensus, gold, ids)

    # Agreement rates: unanimous (all K agree) vs split
    unanimous, split_ids = [], []
    for qid in ids:
        labels = set(run_preds[r][qid] for r in range(k))
        if len(labels) == 1:
            unanimous.append(qid)
        else:
            split_ids.append(qid)
    agreement = {
        "unanimous_count": len(unanimous),
        "split_count": len(split_ids),
        "unanimous_rate": round(len(unanimous) / total, 4) if total else 0.0,
    }

    # McNemar: majority-vote NS vs direct-LLM baseline
    ns_only, bl_only, both_correct, both_wrong = [], [], [], []
    for qid in ids:
        ns_ok = consensus[qid] == gold[qid]
        bl_ok = bl_preds[qid] == gold[qid]
        if ns_ok and bl_ok:
            both_correct.append(qid)
        elif ns_ok and not bl_ok:
            ns_only.append(qid)
        elif not ns_ok and bl_ok:
            bl_only.append(qid)
        else:
            both_wrong.append(qid)

    b, c = len(ns_only), len(bl_only)
    bl_correct = sum(1 for qid in ids if bl_preds[qid] == gold[qid])
    bl_acc = round(bl_correct / total, 4) if total else 0.0

    return {
        "split": split, "total": total, "k_runs": k,
        "per_run_accuracies": [round(a, 4) for a in accs],
        "mean_accuracy": round(mean_acc, 4),
        "std_accuracy": round(std_acc, 4),
        "consensus_accuracy": consensus_acc,
        "consensus_correct": consensus_correct,
        "bl_accuracy": bl_acc, "bl_correct": bl_correct,
        "delta": round(consensus_acc - bl_acc, 4),
        "per_label_consensus": consensus_prf,
        "agreement": agreement,
        "contingency": {
            "both_correct": both_correct, "ns_only_correct": ns_only,
            "baseline_only_correct": bl_only, "both_wrong": both_wrong,
        },
        "mcnemar_b": b, "mcnemar_c": c,
        "mcnemar_p": round(mcnemar_p(b, c), 6),
    }


def format_markdown(result):
    """Markdown report with split tag, mean+/-std, majority-vote, McNemar."""
    s = result["split"]
    k = result["k_runs"]
    subtitle = ("*(Dev-only scores; never mix into heldout table.)*"
                if s == "dev" else "*(Heldout split.)*")
    per_run = ", ".join(f"{a:.4f}" for a in result["per_run_accuracies"])
    L = [
        f"# NS Aggregation ({k} runs) -- split: **{s}**",
        subtitle, "",
        f"**Total:** {result['total']}",
        f"**Per-run accuracies:** [{per_run}]",
        f"**Mean +/- std:** {result['mean_accuracy']:.4f} +/- {result['std_accuracy']:.4f}",
        f"**Consensus accuracy:** {result['consensus_correct']}/{result['total']}"
        f" = {result['consensus_accuracy']}",
        f"**BL accuracy:** {result['bl_correct']}/{result['total']}"
        f" = {result['bl_accuracy']}",
        f"**Delta (consensus - BL):** {result['delta']}", "",
        "## Agreement", "",
        f"- Unanimous: {result['agreement']['unanimous_count']}/{result['total']}"
        f" ({result['agreement']['unanimous_rate']})",
        f"- Split: {result['agreement']['split_count']}/{result['total']}", "",
        "## Per-label P/R/F1 (majority-vote consensus)", "",
        "| Label | P | R | F1 |", "|---|---|---|",
    ]
    for label in LABELS:
        m = result["per_label_consensus"][label]
        L.append(f"| {label} | {m['precision']:.4f} | {m['recall']:.4f}"
                 f" | {m['f1']:.4f} |")
    ct = result["contingency"]
    L += ["", "## 2x2 Paired Contingency (consensus vs BL)", "",
          "| Cell | Count | Record IDs |", "|---|---|---|"]
    for key, lbl in [("both_correct", "Both correct"),
                     ("ns_only_correct", "NS only"),
                     ("baseline_only_correct", "Baseline only"),
                     ("both_wrong", "Both wrong")]:
        qids = ct[key]
        L.append(f"| {lbl} | {len(qids)} | {', '.join(qids) or chr(8212)} |")
    L += ["", "## McNemar Paired Significance", "",
          f"- Discordant b (NS only): {result['mcnemar_b']}",
          f"- Discordant c (BL only): {result['mcnemar_c']}",
          f"- Exact two-sided p: {result['mcnemar_p']}"]
    text = "\n".join(L) + "\n"
    _check_anti_leakage(text)
    return text


def format_latex(result):
    """LNCS LaTeX table with mean+/-std and majority-vote consensus rows."""
    s = result["split"]
    k = result["k_runs"]
    sl = s.replace("_", r"\_")
    n = result["total"]
    mean_a, std_a = result["mean_accuracy"], result["std_accuracy"]
    delta = result["delta"]
    L = [
        r"% NS aggregation table (" + str(k) + r" runs) -- split: " + s,
        r"\begin{table}[ht]", r"\centering",
        r"\caption{" + str(k) + r"-run NS aggregation on \textbf{" + sl
        + r"} split.  NS = neuro-symbolic (majority vote); BL = direct-LLM. "
        + r"$N=" + str(n) + r"$, mean acc=$" + f"{mean_a:.4f}"
        + r"\pm" + f"{std_a:.4f}" + r"$, $\Delta=" + f"{delta:.4f}" + r"$.}",
        r"\label{tab:ns-aggregate-" + sl + r"}",
        r"\begin{tabular}{@{}lccc@{}}", r"\toprule",
        r"\textbf{Label} & P & R & F1 \\", r"\midrule",
    ]
    for label in LABELS:
        m = result["per_label_consensus"][label]
        d = label.replace("_", r"\_")
        L.append(f"{d} & {m['precision']:.4f} & {m['recall']:.4f}"
                 f" & {m['f1']:.4f} \\\\")
    L += [r"\bottomrule", r"\end{tabular}", ""]
    L += [r"\begin{tabular}{@{}ll@{}}", r"\toprule"]
    L.append(r"NS mean $\pm$ std & $" + f"{mean_a:.4f}\\pm{std_a:.4f}" + r"$ \\")
    L.append(r"NS consensus & $" + f"{result['consensus_accuracy']:.4f}" + r"$ \\")
    L.append(r"BL accuracy & $" + f"{result['bl_accuracy']:.4f}" + r"$ \\")
    L.append(r"$\Delta$ & $" + f"{delta:.4f}" + r"$ \\")
    L.append(r"Agreement (unanimous) & "
             + str(result["agreement"]["unanimous_count"]) + r"/" + str(n) + r" \\")
    b, c, p = result["mcnemar_b"], result["mcnemar_c"], result["mcnemar_p"]
    L.append(r"McNemar $p$ & $" + f"{p:.4f}" + r"$ \\")
    L += [r"\bottomrule", r"\end{tabular}", r"\end{table}", ""]
    ct = result["contingency"]
    L.append(f"% Contingency (split={s}, {k} runs): "
             f"both_correct={len(ct['both_correct'])}, "
             f"ns_only={len(ct['ns_only_correct'])}, "
             f"bl_only={len(ct['baseline_only_correct'])}, "
             f"both_wrong={len(ct['both_wrong'])}")
    L.append(f"% McNemar: b={b}, c={c}, p={p}")
    text = "\n".join(L) + "\n"
    _check_anti_leakage(text)
    return text


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="K-run NS aggregator (mean+/-std, majority-vote, McNemar)")
    ap.add_argument("--ns-predictions", nargs="+", required=True,
                    help="One or more NS JSONL prediction files")
    ap.add_argument("--bl-predictions", required=True,
                    help="Baseline JSON (llm_direct.py output)")
    ap.add_argument("--questions", required=True,
                    help="Gold question dataset (.json or .jsonl)")
    ap.add_argument("--split", required=True, choices=("dev", "heldout"))
    ap.add_argument("--output-md", default=None)
    ap.add_argument("--output-tex", default=None)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    questions = load_questions(Path(args.questions))
    gold = _build_gold_map(questions)
    bl_preds = _load_baseline_predictions(Path(args.bl_predictions))
    run_preds = [_load_ns_predictions(Path(p)) for p in args.ns_predictions]

    result = aggregate(run_preds, bl_preds, gold, args.split)

    md = format_markdown(result)
    tex = format_latex(result)
    if args.output_md:
        p = Path(args.output_md)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(md, encoding="utf-8", newline="\n")
    if args.output_tex:
        p = Path(args.output_tex)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(tex, encoding="utf-8", newline="\n")
    if args.json:
        out = {k: v for k, v in result.items()
               if k not in ("per_label_consensus",)}
        out["contingency_counts"] = {k: len(v) for k, v in result["contingency"].items()}
        for key in ("mcnemar_b", "mcnemar_c", "mcnemar_p"):
            out[key] = result[key]
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print(md)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())

