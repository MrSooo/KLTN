"""Paired neuro-symbolic vs direct-LLM baseline comparator.

Why: score_baseline.py grades one system at a time.  To quantify the KB's
contribution we need a *paired* comparison on the same question IDs.

Input formats (parsed into canonical id->verdict maps):
  NS (answering.py): JSONL rows with {id, ket_qua}.  Already canonical.
  Baseline (llm_direct.py): JSON {summary, results}; verdict normalised.

ID-join invariant: both prediction sets must match gold exactly.  Missing,
extra, or duplicate IDs raise immediately.

Anti-leakage: reports emit ONLY IDs, verdict labels, counts, percentages.
No cau_hoi, can_cu, raw completions, or Prolog traces.
"""
import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path

# Ensure project root is on sys.path so `from utils.baselines...` works
# when invoked directly (python -I utils/baselines/compare_systems.py ...).
_ROOT = Path(__file__).resolve().parent.parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from utils.baselines.llm_direct import VERDICT_LABELS, normalise_verdict, load_questions

LABELS = list(VERDICT_LABELS)
_LEAKAGE_TOKENS = ('"cau_hoi"', '"can_cu"', '"explanation"', '"citations"',
                   '"mo_hinh"', '"ly_do"', '"phi"', '"su_kien"', '"verdict_raw"')

# answering.py can emit non-verdict status tokens in ket_qua:
#   "chua_hoi" = no LLM answer yet (vocab/prompt mismatch)
#   "loi"      = gate check failed (bad phi or name)
# Both mean the NS pipeline produced no usable verdict; map to abstention.
_NS_STATUS_TO_ABSTAIN = {"chua_hoi", "loi"}


def _load_ns_predictions(path: Path) -> dict[str, str]:
    """JSONL (answering.py): id -> ket_qua.  Fail on duplicates.

    answering.py may emit status tokens ('chua_hoi', 'loi') instead of a real
    verdict when the LLM cache is stale or the gate rejects the response.
    These are not comparable verdicts; normalise them to abstention so the
    paired comparison counts them as misses rather than crashing or, worse,
    silently matching a gold label by accident.
    """
    preds: dict[str, str] = {}
    for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        stripped = raw.strip()
        if not stripped:
            continue
        row = json.loads(stripped)
        rid = row.get("id")
        if rid is None:
            raise ValueError(f"{path} line {lineno}: missing 'id'")
        if rid in preds:
            raise ValueError(f"Duplicate NS prediction id: {rid}")
        ket_qua = row.get("ket_qua", "khong_tra_loi")
        # Normalise NS-specific status tokens to abstention.
        if ket_qua in _NS_STATUS_TO_ABSTAIN:
            ket_qua = "khong_tra_loi"
        preds[rid] = ket_qua
    return preds


def _load_baseline_predictions(path: Path) -> dict[str, str]:
    """JSON (llm_direct.py): id -> normalised verdict.  Fail on duplicates."""
    data = json.loads(path.read_text(encoding="utf-8"))
    rows = data if isinstance(data, list) else data.get("results", [])
    preds: dict[str, str] = {}
    for r in rows:
        rid = r.get("id")
        if rid is None:
            raise ValueError(f"Baseline prediction missing 'id': {r!r}")
        if rid in preds:
            raise ValueError(f"Duplicate baseline prediction id: {rid}")
        preds[rid] = normalise_verdict(r.get("verdict", ""))
    return preds


def _build_gold_map(questions: list[dict]) -> dict[str, str]:
    gold: dict[str, str] = {}
    for q in questions:
        qid = q["id"]
        if qid in gold:
            raise ValueError(f"Duplicate gold id: {qid}")
        gold[qid] = q.get("dap_an", "")
    return gold


def _validate_id_sets(ns_preds, bl_preds, gold, split):
    """All three ID sets must be identical."""
    ns_ids, bl_ids, gold_ids = set(ns_preds), set(bl_preds), set(gold)
    parts: list[str] = []
    for name, a, b in [("NS vs gold", ns_ids, gold_ids),
                       ("BL vs gold", bl_ids, gold_ids),
                       ("NS vs BL", ns_ids, bl_ids)]:
        miss, extra = b - a, a - b
        if miss:
            parts.append(f"{name} missing: {sorted(miss)}")
        if extra:
            parts.append(f"{name} extra: {sorted(extra)}")
    if parts:
        raise ValueError("ID mismatch (" + split + "):\n  " + "\n  ".join(parts))


def mcnemar_p(b: int, c: int) -> float:
    """Exact two-sided McNemar p-value via binomial tail on discordant pairs.

    Why exact: N=30/34 is too small for chi-sq approximation; the continuity-
    corrected variant still has ~5% relative error at b+c<20.  Enumerating the
    binomial PMF with math.comb is O(n) and numerically stable at these sizes.

    H0: both systems have equal accuracy → b,c ~ Binomial(b+c, 0.5).
    Two-sided: sum PMF for outcomes at least as extreme as observed in both tails.
    Degenerate case b+c=0 → no discordant pairs → p=1.0 (cannot reject H0).
    """
    n = b + c
    if n == 0:
        return 1.0
    # P(X <= min(b,c)) under Binomial(n, 0.5) — the smaller tail
    lo = min(b, c)
    p_one_tail = sum(math.comb(n, k) for k in range(lo + 1)) / (2 ** n)
    # Two-sided: double the smaller tail, cap at 1.0
    return min(2.0 * p_one_tail, 1.0)


def compare(ns_preds, bl_preds, gold, split):
    """Paired comparison: accuracy, delta, per-label P/R/F1, 2x2 contingency."""
    _validate_id_sets(ns_preds, bl_preds, gold, split)
    ids = sorted(gold)
    total = len(ids)
    ns_correct = bl_correct = 0
    both_correct, ns_only, bl_only, both_wrong = [], [], [], []
    ns_tp, ns_fp, ns_fn = Counter(), Counter(), Counter()
    bl_tp, bl_fp, bl_fn = Counter(), Counter(), Counter()

    for qid in ids:
        g, ns_v, bl_v = gold[qid], ns_preds[qid], bl_preds[qid]
        ns_ok, bl_ok = ns_v == g, bl_v == g
        if ns_ok:
            ns_correct += 1; ns_tp[g] += 1
        else:
            ns_fp[ns_v] += 1; ns_fn[g] += 1
        if bl_ok:
            bl_correct += 1; bl_tp[g] += 1
        else:
            bl_fp[bl_v] += 1; bl_fn[g] += 1
        if ns_ok and bl_ok: both_correct.append(qid)
        elif ns_ok and not bl_ok: ns_only.append(qid)
        elif not ns_ok and bl_ok: bl_only.append(qid)
        else: both_wrong.append(qid)

    ns_acc = round(ns_correct / total, 4) if total else None
    bl_acc = round(bl_correct / total, 4) if total else None
    delta = round(ns_acc - bl_acc, 4) if (ns_acc is not None and bl_acc is not None) else None

    def _prf(tp, fp, fn):
        p = tp / (tp + fp) if (tp + fp) else 0.0
        r = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = 2 * p * r / (p + r) if (p + r) else 0.0
        return {"precision": round(p, 4), "recall": round(r, 4), "f1": round(f1, 4)}

    # McNemar: exact binomial on discordant pairs — stable at N=30/34
    b, c = len(ns_only), len(bl_only)
    return {
        "split": split, "total": total,
        "ns_accuracy": ns_acc, "ns_correct": ns_correct,
        "bl_accuracy": bl_acc, "bl_correct": bl_correct,
        "delta": delta,
        "per_label_ns": {l: _prf(ns_tp[l], ns_fp[l], ns_fn[l]) for l in LABELS},
        "per_label_bl": {l: _prf(bl_tp[l], bl_fp[l], bl_fn[l]) for l in LABELS},
        "contingency": {
            "both_correct": both_correct, "ns_only_correct": ns_only,
            "baseline_only_correct": bl_only, "both_wrong": both_wrong,
        },
        "mcnemar_b": b, "mcnemar_c": c,
        "mcnemar_p": round(mcnemar_p(b, c), 6),
    }


def _check_anti_leakage(text):
    for token in _LEAKAGE_TOKENS:
        if token in text:
            raise ValueError(f"Anti-leakage violation: {token!r} in output")


def format_markdown(result):
    """Markdown report with split tag in header; IDs only in contingency."""
    s = result["split"]
    subtitle = ("*(Dev-only scores; never mix into heldout table.)*"
                if s == "dev" else "*(Heldout split.)*")
    L = [
        f"# Paired System Comparison -- split: **{s}**",
        subtitle, "",
        f"**Total:** {result['total']}",
        f"**NS accuracy:** {result['ns_correct']}/{result['total']} = {result['ns_accuracy']}",
        f"**BL accuracy:** {result['bl_correct']}/{result['total']} = {result['bl_accuracy']}",
        f"**Delta (NS - BL):** {result['delta']}", "",
        "## Per-label P/R/F1", "",
        "| Label | NS P | NS R | NS F1 | BL P | BL R | BL F1 |",
        "|---|---|---|---|---|---|---|",
    ]
    for label in LABELS:
        ns, bl = result["per_label_ns"][label], result["per_label_bl"][label]
        L.append(f"| {label} | {ns['precision']:.4f} | {ns['recall']:.4f} "
                 f"| {ns['f1']:.4f} | {bl['precision']:.4f} | {bl['recall']:.4f} "
                 f"| {bl['f1']:.4f} |")
    ct = result["contingency"]
    L += ["", "## 2x2 Paired Contingency", "",
          "| Cell | Count | Record IDs |", "|---|---|---|"]
    for key, label in [("both_correct", "Both correct"),
                       ("ns_only_correct", "NS only"),
                       ("baseline_only_correct", "Baseline only"),
                       ("both_wrong", "Both wrong")]:
        ids = ct[key]
        L.append(f"| {label} | {len(ids)} | {', '.join(ids) or chr(8212)} |")
    # McNemar: discordant-pair significance
    b = result.get("mcnemar_b", len(ct["ns_only_correct"]))
    c = result.get("mcnemar_c", len(ct["baseline_only_correct"]))
    p = result.get("mcnemar_p", mcnemar_p(b, c))
    L += ["", "## McNemar Paired Significance", "",
          f"- Discordant b (NS only): {b}",
          f"- Discordant c (BL only): {c}",
          f"- Exact two-sided p: {p}"]
    text = "\n".join(L) + "\n"
    _check_anti_leakage(text)
    return text

def format_latex(result):
    r"""LaTeX table with split tag in caption and label."""
    s = result["split"]
    sl = s.replace("_", r"\_")
    L = [
        r"% Paired comparison -- split: " + s,
        r"\begin{table}[ht]", r"\centering",
        r"\caption{Paired comparison on \textbf{" + sl + r"} split. "
        r"NS = neuro-symbolic; BL = direct-LLM baseline. "
        r"$N=" + str(result["total"]) + r"$, $\Delta=" + str(result["delta"]) + r"$." + "}",
        r"\label{tab:paired-" + sl + r"}",
        r"\begin{tabular}{@{}lcccccc@{}}", r"\toprule",
        r"& \multicolumn{3}{c}{\textbf{Neuro-symbolic}} &"
        r" \multicolumn{3}{c}{\textbf{Baseline}} \\",
        r"\textbf{Label} & P & R & F1 & P & R & F1 \\",
        r"\midrule",
    ]
    for label in LABELS:
        ns, bl = result["per_label_ns"][label], result["per_label_bl"][label]
        d = label.replace("_", r"\_")
        L.append(f"{d} & {ns['precision']:.4f} & {ns['recall']:.4f} & {ns['f1']:.4f} "
                 f"& {bl['precision']:.4f} & {bl['recall']:.4f} & {bl['f1']:.4f} \\\\")
    L += [r"\bottomrule", r"\end{tabular}", r"\end{table}", ""]
    ct = result["contingency"]
    b = result.get("mcnemar_b", len(ct["ns_only_correct"]))
    c = result.get("mcnemar_c", len(ct["baseline_only_correct"]))
    p = result.get("mcnemar_p", mcnemar_p(b, c))
    L.append(f"% Contingency (split={s}): "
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
        description="Paired NS vs baseline comparator")
    ap.add_argument("--ns-predictions", required=True,
                    help="NS JSONL (answering.py output)")
    ap.add_argument("--bl-predictions", required=True,
                    help="Baseline JSON (llm_direct.py output)")
    ap.add_argument("--questions", required=True,
                    help="Gold question dataset (.json or .jsonl)")
    ap.add_argument("--split", required=True, choices=("dev", "heldout"),
                    help="Split tag embedded in all outputs")
    ap.add_argument("--output-md", default=None)
    ap.add_argument("--output-tex", default=None)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    questions = load_questions(Path(args.questions))
    gold = _build_gold_map(questions)
    ns_preds = _load_ns_predictions(Path(args.ns_predictions))
    bl_preds = _load_baseline_predictions(Path(args.bl_predictions))
    result = compare(ns_preds, bl_preds, gold, args.split)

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
               if k not in ("per_label_ns", "per_label_bl")}
        out["contingency_counts"] = {k: len(v) for k, v in result["contingency"].items()}
        # McNemar fields already in result; ensure they survive the filter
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


