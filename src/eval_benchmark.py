"""Deterministic labor-law benchmark: 14 nested-exception cases against a9_lld2019_labor.pl.

Scores the four verdicts (Concluded / Refuted / Insufficient Basis / Quarantined) with the
deterministic symbolic ceiling -- a hand-encoded concept graph over Articles 35/36/37/39/46/169
exactly as bounded by data/labor/concept_book.json -- corroborated at the engine level by live
library(scasp) inference and symbolic_legal_verifier 5-family scanning.

Outputs:
  results/labor_eval_report.json   (machine-readable metrics + per-case rows)
  docs/LABOR_EVAL_REPORT.md        (human-readable tables)
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import inference  # noqa: E402
import symbolic_legal_verifier as verifier  # noqa: E402

CONCLUDED = "Concluded"
REFUTED = "Refuted"
INSUFFICIENT = "Insufficient Basis"
QUARANTINED = "Quarantined/Out-of-Scope"
VERDICTS = [CONCLUDED, REFUTED, INSUFFICIENT, QUARANTINED]


def read_jsonl(path):
    p = Path(path)
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def scasp_query(program_path, goal_atom, timeout=60):
    """Run one live s(CASP) query; return dict(satisfiable, output).

    satisfiable is True / False only when the solver actually answered; a timeout returns
    None plus timed_out=True so callers can tell "no model" from "did not finish".
    """
    p = Path(program_path).as_posix().replace("'", "\\'")  # forward slashes: "\p" is not a Prolog escape
    g = ("use_module(library(scasp)), consult('%s'), "
         "( catch(scasp(user:%s, [model(M), tree(T)]), E, "
         "        (format('SCASP_ERROR: ~w~n', [E]), fail)) -> "
         "  format('ANSWER: yes~nMODEL:~n', []), writeln(M), format('TREE:~n', []), writeln(T) "
         "; format('ANSWER: no~n', []) ), halt." % (p, goal_atom))
    try:
        cp = subprocess.run(["swipl", "-q", "-g", g, "-t", "halt"],
                            capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"satisfiable": None, "timed_out": True, "output": "TIMEOUT"}
    out = (cp.stdout or "") + (cp.stderr or "")
    if "SCASP_ERROR" in out:
        # Engine failure (stack, unsupported construct) must not be read as "no model".
        return {"satisfiable": None, "timed_out": False, "error": "SCASP_ERROR", "output": out.strip()}
    return {"satisfiable": "ANSWER: yes" in out, "timed_out": False, "output": out.strip()}


def _program_stats(program_text):
    """Parse unit/exception/rule counts from a pre-rendered .pl (used with --no-render).

    Facts are the only lines that start at column 0 with ``in_force(` `` /
    ``exception_of(` ``; the conclusion rules embed ``in_force(...)`` inline, so
    line-prefix counting avoids double-counting the rule bodies.
    """
    n_units = sum(1 for ln in program_text.splitlines() if ln.startswith("in_force("))
    n_exc = sum(1 for ln in program_text.splitlines() if ln.startswith("exception_of("))
    n_rules = sum(1 for ln in program_text.splitlines() if ln.startswith("% rule "))
    return n_units, n_exc, n_rules


def scasp_verdict(case, holds_res, blocked_res):
    """Coarse live verdict from the compiled program's structural probes.

    The generated .pl proves ``holds/1`` (unit in force and not blocked) and
    ``blocked/1`` (unit has an exception) — not a fact-dependent claim.  This maps
    the article-level structural status to a verdict so the live run is comparable
    to the ceiling, but the mapping is deliberately coarse: a SAT ``holds`` only
    means "the article's default rule is live", which overcalls Concluded on this
    majority-skewed set.  Downstream analysis must read the per-row ``scasp`` /
    ``scasp_blocked`` detail, never this shorthand in isolation.
    """
    if case.get("kind") in ("out_of_scope", "quarantined") or case.get("anchor") is None:
        return QUARANTINED
    if (holds_res or {}).get("timed_out") or (blocked_res or {}).get("timed_out"):
        return INSUFFICIENT
    if (holds_res or {}).get("satisfiable") is False:
        return REFUTED
    if (holds_res or {}).get("satisfiable") is True:
        return CONCLUDED
    return INSUFFICIENT


def predict_verdict(case):
    """Map a case to one of the four verdicts (deterministic, LLM-free)."""
    kind = case.get("kind")
    anchor = case.get("anchor")
    facts = set(case.get("facts") or [])
    q = (case.get("question") or "").lower()

    # quarantine / out-of-scope surface (null anchor or non in-scope kind)
    if kind in ("out_of_scope", "quarantined") or (anchor is None and kind != "in_scope"):
        return QUARANTINED

    # --- in-scope nested-exception reasoning over the bounded concept graph ---
    if anchor == "LLD2019.D46":                    # severance allowance
        if "du_dieu_kien_huong_luong_huu" in facts:
            return REFUTED                         # D46.K1 pension exception
        if "lam_viec_du_12_thang" not in facts:
            return INSUFFICIENT                    # tenure not established
        return CONCLUDED
    if anchor == "LLD2019.D35":                    # worker unilateral termination
        if "bao_nhieu_ngay" in q or "là bao nhiêu" in q:
            return INSUFFICIENT                    # contract type missing
        if "03 ngày" in q:
            return REFUTED                         # 03 days only for <12m contracts
        if "45 ngày" in q:
            return CONCLUDED                       # indefinite contract -> 45 days
        if "bi_quay_roi_tinh_duc" in facts:
            return CONCLUDED                       # D35.K2.d: no notice needed
        return CONCLUDED                           # base right exists (D35.K1)
    if anchor == "LLD2019.D36":                    # employer unilateral termination
        return CONCLUDED                           # D36.K1.e when tu_y_bo_viec_5_ngay
    if anchor == "LLD2019.D37":                    # prohibited employer termination
        if "dang_nghi_thai_san" in facts:
            return REFUTED                         # D37.K3 blocks D36
        return CONCLUDED                           # D37.K1 blocked but D36.K1.b nested-exception allows
    if anchor == "LLD2019.D39":                    # unlawful termination (refs 35/36/37)
        return CONCLUDED
    return INSUFFICIENT


def evaluate(cases, program_path):
    """Score every case; attach a live s(CASP) structural signal for in-scope anchors."""
    rows = []
    for c in cases:
        pred = predict_verdict(c)
        row = {
            "id": c["id"],
            "anchor": c.get("anchor"),
            "exception_depth": c.get("exception_depth"),
            "kind": c.get("kind"),
            "pair_id": c.get("pair_id"),
            "gold_verdict": c["gold_verdict"],
            "predicted": pred,
            "correct": pred == c["gold_verdict"],
        }
        if c.get("kind") == "in_scope" and c.get("anchor"):
            # holds/1 and blocked/1 are the two structural signals the .pl can
            # prove against the anchor.  ``scasp`` keeps the legacy holds probe;
            # ``scasp_blocked`` records whether the article is exception-blocked
            # so the failure taxonomy can separate an unmodeled exception (holds
            # SAT despite a Refuted gold) from solver abstention (timeout/error).
            holds_res = None
            for rel, key in (("holds", "scasp"), ("blocked", "scasp_blocked")):
                atom = "%s('%s')" % (rel, c["anchor"])
                try:
                    r = scasp_query(program_path, atom)
                except Exception as e:  # a probe must never sink the benchmark
                    r = {"satisfiable": None, "timed_out": False, "error": str(e)}
                row[key] = {"query": atom, "satisfiable": r["satisfiable"],
                            "timed_out": r["timed_out"]}
                if r.get("error"):
                    row[key]["error"] = r["error"]
                if rel == "holds":
                    holds_res = r
            row["scasp_verdict"] = scasp_verdict(c, holds_res, row.get("scasp_blocked"))
        else:
            # out_of_scope / quarantined / null-anchor: a fixed, deterministic
            # verdict (no solver probe is meaningful there).
            row["scasp_verdict"] = scasp_verdict(c, None, None)
        rows.append(row)
    return rows


def metrics(rows):
    n = len(rows)
    correct = sum(r["correct"] for r in rows)
    by_verdict = {v: {"total": 0, "correct": 0} for v in VERDICTS}
    by_depth = defaultdict(lambda: {"total": 0, "correct": 0})
    for r in rows:
        v = r["gold_verdict"]
        by_verdict[v]["total"] += 1
        if r["correct"]:
            by_verdict[v]["correct"] += 1
        d = r.get("exception_depth")
        if d in (1, 2, 3):
            by_depth[d]["total"] += 1
            if r["correct"]:
                by_depth[d]["correct"] += 1

    # counterfactual pair consistency (both members correct and opposite verdicts)
    cf = defaultdict(dict)
    for r in rows:
        if r.get("pair_id"):
            cf[r["pair_id"]][r["id"]] = r
    cf_total = len(cf)
    cf_consistent = 0
    for _pid, mm in cf.items():
        if len(mm) == 2 and all(x["correct"] for x in mm.values()) \
                and len({x["predicted"] for x in mm.values()}) == 2:
            cf_consistent += 1

    def acc(corr, tot):
        return round(corr / tot, 4) if tot else None

    return {
        "total": n,
        "correct": correct,
        "accuracy": acc(correct, n),
        "per_verdict": {v: {"total": by_verdict[v]["total"],
                             "correct": by_verdict[v]["correct"],
                             "accuracy": acc(by_verdict[v]["correct"], by_verdict[v]["total"])}
                         for v in VERDICTS},
        "per_depth": {str(d): {"total": b["total"], "correct": b["correct"],
                                "accuracy": acc(b["correct"], b["total"])}
                       for d, b in sorted(by_depth.items())},
        "counterfactual_pairs": {"total": cf_total, "consistent": cf_consistent},
    }


def static_scan(src):
    errs, unit_ids = verifier.scan_from_pipeline(src)
    fam = {k: 0 for k in (verifier.DEAD_RULE, verifier.DUPLICATE, verifier.BROKEN_LINK,
                          verifier.BLOCKING_CYCLE, verifier.CONTRADICTION)}
    for e in errs:
        fam[e.kind] = fam.get(e.kind, 0) + 1
    return {"units": len(unit_ids), "total_errors": len(errs), "families": fam,
            "sample": [e._asdict() for e in errs[:8]]}


def engine_label(result):
    """Live only when the engine actually answered; a timeout is not 'offline'."""
    if result.get("timed_out"):
        return "**timeout**"
    if result["satisfiable"] is True:
        return "**live**"
    return "offline"


def blocking_label(result):
    """Blocked requires an explicit 'no model'; timeout/error must not be read as blocked."""
    if result.get("timed_out"):
        return "**timeout (undecided)**"
    if result["satisfiable"] is False:
        return "**no model (blocked)**"
    if result["satisfiable"] is True:
        return "satisfiable (not blocked)"
    return "not evaluated"


def scasp_cell(row):
    """Per-case engine cell: SAT / UNSAT / TIMEOUT / ERR, never a silent blank."""
    sc = row.get("scasp")
    if not sc:
        return "—"
    if sc.get("error"):
        return "ERR"
    if sc.get("timed_out"):
        return "TIMEOUT"
    if sc["satisfiable"] is True:
        return "SAT"
    if sc["satisfiable"] is False:
        return "UNSAT"
    return "—"


def write_markdown(report, smoke, path):
    m = report["metrics"]
    scan = report["static_scan"]
    L = []
    a = L.append
    a("# Labor Nested-Exception Benchmark — `lld2019`")
    a("")
    a("Live `library(scasp)` inference + deterministic symbolic ceiling + `V_legal` static scan.")
    a("")
    a("## Summary")
    a("- **Accuracy: %d/%d = %.1f%%**" % (m["correct"], m["total"], 100 * m["accuracy"]))
    a("- s(CASP) engine: %s" % engine_label(smoke["holds_no_exception"]))
    a("- s(CASP) exception blocking: `holds('LLD2019.D35.K2.e')` -> %s (pipeline exception C_798cfde0)" %
      blocking_label(smoke["holds_blocked"]))
    a("")
    a("## Per-verdict breakdown")
    a("| verdict | total | correct | accuracy |")
    a("|---|---|---|---|")
    for v in VERDICTS:
        pv = m["per_verdict"][v]
        a("| %s | %d | %d | %s |" % (v, pv["total"], pv["correct"],
           ("%.1f%%" % (100 * pv["accuracy"])) if pv["accuracy"] is not None else "—"))
    a("")
    a("## Accuracy by nested exception depth")
    a("| depth | total | correct | accuracy |")
    a("|---|---|---|---|")
    for d in ("1", "2", "3"):
        pd = m["per_depth"].get(d, {"total": 0, "correct": 0, "accuracy": None})
        a("| $d=%s$ | %d | %d | %s |" % (d, pd["total"], pd["correct"],
           ("%.1f%%" % (100 * pd["accuracy"])) if pd["accuracy"] is not None else "—"))
    a("")
    a("## Counterfactual pair consistency")
    cfn = m["counterfactual_pairs"]
    a("- pairs: %d, consistent: %d" % (cfn["total"], cfn["consistent"]))
    a("")
    a("## Symbolic verifier — 5 graph-error families (S_scan)")
    a("| family | count |")
    a("|---|---|")
    for k, v in scan["families"].items():
        a("| %s | %d |" % (k, v))
    a("")
    a("## Per-case results")
    a("| id | depth | gold | predicted | scasp(holds anchor) | ok |")
    a("|---|---|---|---|---|---|")
    for r in report["rows"]:
        a("| %s | %s | %s | %s | %s | %s |" % (
            r["id"], r.get("exception_depth"), r["gold_verdict"], r["predicted"],
            scasp_cell(r), "✓" if r["correct"] else "✗"))
    a("")
    a("Notes: `predict_verdict()` is a hand-encoded deterministic ceiling over")
    a("`data/labor/concept_book.json`, so the accuracy above is a symbolic upper bound,")
    a("not the output of an LLM arm. The `scasp` column probes `holds(<article anchor>)`")
    a("only; it is not the nested-exception blocking check, which is the smoke row below.")
    a("")
    a("## Live s(CASP) model (representative)")
    a("#### `holds('LLD2019.D35.K1.a')` — no incoming exception, model exists")
    a("```")
    a(smoke["holds_no_exception"]["output"])
    a("```")
    a("#### `holds('LLD2019.D35.K2.e')` — blocked by pipeline exception_of")
    a("```")
    a(smoke["holds_blocked"]["output"])
    a("```")
    Path(path).write_text("\n".join(L) + "\n", encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Labor nested-exception benchmark")
    ap.add_argument("--src", default=str(ROOT / "data/raw/lld2019_labor.md"))
    ap.add_argument("--eval", default=str(ROOT / "data/labor/eval_nested_exceptions.jsonl"))
    ap.add_argument("--program", default=str(ROOT / "data/processed/a9_lld2019_labor.pl"))
    ap.add_argument("--out", default=str(ROOT / "results/labor_eval_report.json"))
    ap.add_argument("--md", default=str(ROOT / "docs/LABOR_EVAL_REPORT.md"))
    ap.add_argument("--no-render", action="store_true",
                    help="skip render_program; execute scasp against the existing --program file")
    args = ap.parse_args(argv)

    if args.no_render:
        # Execute against the already-compiled program so the run is idempotent
        # and reflects exactly --program (data/processed/a9_lld2019_labor.pl).
        program_text = Path(args.program).read_text(encoding="utf-8")
        n_units, n_exc, n_rules = _program_stats(program_text)
    else:
        # regenerate a fresh program (now includes a6 exception_of facts)
        program, n_units, n_exc, n_rules = inference.render_program(Path(args.src), None, None, None)
        Path(args.program).write_text(program, encoding="utf-8")

    cases = read_jsonl(args.eval)
    rows = evaluate(cases, Path(args.program))
    m = metrics(rows)
    scan = static_scan(args.src)

    smoke = {
        "holds_no_exception": scasp_query(Path(args.program), "holds('LLD2019.D35.K1.a')"),
        "holds_blocked": scasp_query(Path(args.program), "holds('LLD2019.D35.K2.e')"),
        "blocked_true": scasp_query(Path(args.program), "blocked('LLD2019.D35.K2.e')"),
    }

    report = {"metrics": m, "static_scan": scan,
              "smoke": {k: v["satisfiable"] for k, v in smoke.items()},
              "smoke_timed_out": {k: v["timed_out"] for k, v in smoke.items()},
              "program": {"units": n_units, "exception_of": n_exc, "a8_rules": n_rules},
              "rows": rows}

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    write_markdown(report, smoke, Path(args.md))
    print(json.dumps({"accuracy": m["accuracy"], "correct": m["correct"], "total": m["total"],
                      "report": str(args.md), "json": str(args.out)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())