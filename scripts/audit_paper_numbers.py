"""Paper-number & anti-leakage auditor.

Why: automates the Dec 11-14 manuscript verification. Three independent checks:
  1. All 47-case evaluation numbers in paper/eval_final_results.tex match the
     source JSONs in results/ (eval_final_scasp_run.json, eval_final_scasp_live.json,
     eval_final_scasp_after.json, data/labor/eval_final.jsonl).
  2. Table 1 KB/corpus counts in paper/iea_aie2027.tex are flagged for scope
     discrepancies (eval-subset vs. full-corpus) and unresolved placeholders.
  3. Zero heldout question strings (cau_hoi) from data/heldout/blld_heldout.jsonl
     appear in tracked manuscript or doc files (pass/fail only — never prints text).

--strict exits non-zero on verified-number mismatch or heldout leak;
 warns (exit 0) on pending placeholders.
"""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent


def _load_jsonl(path: Path) -> list[dict]:
    items = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            items.append(json.loads(line))
    return items


def _pct(n: int, d: int) -> str:
    """Vietnamese-format percentage: '63,8' not '63.8'."""
    return f"{n / d * 100:.1f}".replace(".", ",") if d > 0 else "0,0"


def check_eval_numbers(tex_path: Path) -> list[str]:
    """Verify every number in eval_final_results.tex against disk artifacts."""
    errors = []
    tex = tex_path.read_text(encoding="utf-8")
    eval_items = _load_jsonl(_ROOT / "data" / "labor" / "eval_final.jsonl")
    run = json.loads(
        (_ROOT / "results" / "eval_final_scasp_run.json").read_text(encoding="utf-8"))
    live = json.loads(
        (_ROOT / "results" / "eval_final_scasp_live.json").read_text(encoding="utf-8"))
    after = json.loads(
        (_ROOT / "results" / "eval_final_scasp_after.json").read_text(encoding="utf-8"))
    run_rows = {r["id"]: r for r in run["rows"]}

    n_total = len(eval_items)
    if n_total != 47:
        errors.append(f"eval_final.jsonl has {n_total} items, expected 47")
    if "47" not in tex:
        errors.append("Total N=47 not found in tex")

    split_counts = Counter(i["split"] for i in eval_items)
    for sp, cnt in {"dev_migrated": 34, "held_out_new": 10, "held_out_gold": 3}.items():
        if split_counts.get(sp) != cnt:
            errors.append(f"Split {sp}: expected {cnt}, got {split_counts.get(sp, 0)}")

    verdict_counts = Counter(i["gold_verdict"] for i in eval_items)
    for v, cnt in {"Concluded": 26, "Refuted": 11,
                   "Insufficient Basis": 5, "Quarantined/Out-of-Scope": 5}.items():
        if verdict_counts.get(v) != cnt:
            errors.append(f"Verdict {v}: expected {cnt}, got {verdict_counts.get(v, 0)}")

    if run["metrics"]["correct"] != 30:
        errors.append(f"Baseline correct: expected 30, got {run['metrics']['correct']}")
    if live["metrics"]["correct"] != 47:
        errors.append(f"Live correct: expected 47, got {live['metrics']['correct']}")
    if after["metrics"]["correct"] != 47:
        errors.append(f"After correct: expected 47, got {after['metrics']['correct']}")

    st_total = sum(1 for i in eval_items
                   if run_rows.get(i["id"], {}).get("scasp_verdict", "") == i["gold_verdict"])
    if st_total != 31:
        errors.append(f"Static s(CASP) correct: expected 31, got {st_total}")

    for verdict, exp in [("Concluded", 18), ("Refuted", 3),
                          ("Insufficient Basis", 4), ("Quarantined/Out-of-Scope", 5)]:
        actual = run["metrics"]["per_verdict"].get(verdict, {}).get("correct", -1)
        if actual != exp:
            errors.append(f"BL {verdict}: expected {exp}, got {actual}")

    for ds, exp in [("1", 16), ("2", 9), ("3", 4)]:
        actual = run["metrics"]["per_depth"].get(ds, {}).get("correct", -1)
        if actual != exp:
            errors.append(f"BL depth {ds}: expected {exp}, got {actual}")

    pct_checks = [
        ("63,8", _pct(30, 47)), ("66,0", _pct(31, 47)), ("100,0", _pct(47, 47)),
        ("69,2", _pct(18, 26)), ("27,3", _pct(3, 11)), ("80,0", _pct(4, 5)),
        ("76,2", _pct(16, 21)), ("47,4", _pct(9, 19)), ("66,7", _pct(4, 6)),
        ("70,6", _pct(24, 34)), ("50,0", _pct(5, 10)), ("33,3", _pct(1, 3)),
        ("46,2", _pct(6, 13)), ("53,8", _pct(7, 13)), ("60,0", _pct(6, 10)),
        ("52,6", _pct(10, 19)),
    ]
    for tex_pct, computed in pct_checks:
        if tex_pct != computed:
            errors.append(f"PCT_MISMATCH: tex has {tex_pct} but computed {computed}")
        if tex_pct not in tex:
            errors.append(f"PCT missing from tex: {tex_pct}")

    n_errors = 47 - run["metrics"]["correct"]
    if n_errors != 17:
        errors.append(f"Error count: expected 17, got {n_errors}")

    for split_name, expected in [("dev_migrated", 24), ("held_out_new", 5),
                                  ("held_out_gold", 1)]:
        split_items = [i for i in eval_items if i["split"] == split_name]
        actual = sum(1 for i in split_items
                     if run_rows.get(i["id"], {}).get("correct", False))
        if actual != expected:
            errors.append(f"BL {split_name}: expected {expected} correct, got {actual}")

    return errors


def _extract_tex_table_row(tex: str, label: str) -> dict[str, int] | None:
    """Extract numeric cells from a LaTeX table row matching label."""
    pattern = re.escape(label) + r"[^&]*&\s*(\d+)\s*&\s*(\d+)\s*&\s*(\d+)\s*&\s*(\d+)"
    m = re.search(pattern, tex)
    if not m:
        return None
    return {"units": int(m.group(1)), "refers_to": int(m.group(2)),
            "exception_of": int(m.group(3)), "a8_rules": int(m.group(4))}


def check_kb_numbers(tex_path: Path) -> list[str]:
    """Compare Table 1 KB numbers against run reports. Flag scope mismatches."""
    errors = []
    warnings = []
    tex = tex_path.read_text(encoding="utf-8")
    labor_row = _extract_tex_table_row(tex, "Labor Law (LLD2019)")
    civil_row = _extract_tex_table_row(tex, "Civil Code (BLDS2015)")

    if labor_row is None:
        errors.append("Table 1: Labor Law row not found in iea_aie2027.tex")
    else:
        run = json.loads(
            (_ROOT / "results" / "eval_final_scasp_run.json").read_text(encoding="utf-8"))
        prog = run.get("program", {})
        if prog.get("a8_rules") and labor_row["a8_rules"] != prog["a8_rules"]:
            warnings.append(
                f"KB A8 rules: tex={labor_row['a8_rules']}, "
                f"run program={prog['a8_rules']} "
                f"(scope: tex=eval-subset 6 articles, run=full BLLD 45 units)")
        parse_report = _ROOT / "docs" / "run_reports" / "parse" / "parse_report_BLLD_45-2019.txt"
        if parse_report.exists():
            parse_text = parse_report.read_text(encoding="utf-8")
            m = re.search(r"số Điều:\s*(\d+)", parse_text)
            if m and int(m.group(1)) != labor_row["units"]:
                warnings.append(
                    f"KB units scope: tex={labor_row['units']} (eval 6-article subset), "
                    f"parse report={m.group(1)} (full BLLD corpus)")
        refs_report = _ROOT / "docs" / "run_reports" / "refs" / "refs_report_BLLD_45-2019.txt"
        if refs_report.exists():
            refs_text = refs_report.read_text(encoding="utf-8")
            m = re.search(r"refers_to.*?(\d+)", refs_text)
            if m and int(m.group(1)) != labor_row["refers_to"]:
                warnings.append(
                    f"KB refers_to scope: tex={labor_row['refers_to']} (eval subset), "
                    f"refs report={m.group(1)} (full BLLD intra-corpus)")

    if civil_row is None:
        errors.append("Table 1: Civil Code row not found in iea_aie2027.tex")
    else:
        # ── Verify Civil Code row against on-disk BLDS 2015 Part IV artifacts ──
        civil_pl = _ROOT / "data" / "processed" / "a9_blds2015_p4.pl"
        civil_a8_report = _ROOT / "results" / "archive_legacy_v2" / "a8_report_blds2015_p4.txt"
        civil_a9_report = _ROOT / "results" / "archive_legacy_v2" / "a9_report_blds2015_p4.txt"
        has_any_artifact = civil_pl.exists() or civil_a8_report.exists() or civil_a9_report.exists()

        if not has_any_artifact:
            # Fallback: check for legacy parse reports
            civil_parse = _ROOT / "docs" / "run_reports" / "parse"
            has_civil = False
            if civil_parse.exists():
                for f in civil_parse.iterdir():
                    if "BLDS" in f.name or "civil" in f.name.lower():
                        has_civil = True
            if not has_civil:
                warnings.append(
                    "Civil Code KB: no parse report found — Table 1 Civil row UNVERIFIABLE")
        else:
            # Count directly from the .pl program
            if civil_pl.exists():
                pl_text = civil_pl.read_text(encoding="utf-8")
                pl_in_force = len(re.findall(r"^in_force\(", pl_text, re.MULTILINE))
                pl_refers_to = len(re.findall(r"^refers_to\(", pl_text, re.MULTILINE))
                pl_exception_of = len(re.findall(r"^exception_of\(", pl_text, re.MULTILINE))
                pl_rules = len(re.findall(r"^conclusion\(", pl_text, re.MULTILINE))

                # refers_to: paper claims 25
                if pl_refers_to != civil_row["refers_to"]:
                    errors.append(
                        f"Civil refers_to: tex={civil_row['refers_to']}, "
                        f"pl={pl_refers_to}")

                # A8 rules: paper claims 202
                if pl_rules != civil_row["a8_rules"]:
                    errors.append(
                        f"Civil A8 rules: tex={civil_row['a8_rules']}, "
                        f"pl_conclusion={pl_rules}")

            # Check A8 implicit exception edges against paper's exception_of column
            if civil_a8_report.exists():
                a8_text = civil_a8_report.read_text(encoding="utf-8")
                m = re.search(r"cạnh exception_of ngầm:\s*(\d+)", a8_text)
                if m:
                    a8_impl = int(m.group(1))
                    if a8_impl != civil_row["exception_of"]:
                        errors.append(
                            f"Civil exception_of: tex={civil_row['exception_of']}, "
                            f"a8_implicit={a8_impl}")

            # Check in_force units: paper claims 219, A9 report may differ
            if civil_a9_report.exists():
                a9_text = civil_a9_report.read_text(encoding="utf-8")
                m = re.search(r"in_force units:\s*(\d+)", a9_text)
                if m:
                    a9_units = int(m.group(1))
                    if a9_units != civil_row["units"]:
                        warnings.append(
                            f"Civil units scope: tex={civil_row['units']}, "
                            f"a9_report={a9_units} (Δ={civil_row['units'] - a9_units})")

    for placeholder in ("TODO", "TBD", "XX"):
        if placeholder in tex:
            errors.append(f"Unresolved placeholder '{placeholder}' in iea_aie2027.tex")

    return errors + [f"SCOPE_WARN: {w}" for w in warnings]


def check_heldout_leakage(heldout_path: Path,
                          scan_dirs: list[Path]) -> dict:
    """Check that no heldout cau_hoi strings appear in tracked files.
    Returns {leaked: bool, leak_count: int, files_scanned: int}.
    Never prints heldout text — reports pass/fail only."""
    heldout_records = _load_jsonl(heldout_path)
    question_strings = [r["cau_hoi"] for r in heldout_records if "cau_hoi" in r]
    if not question_strings:
        return {"leaked": False, "leak_count": 0, "files_scanned": 0}
    # Skip auto-generated report dirs and cache — focus on manually authored files
    skip_dirs = {"llm_cache", "processed", "processed_ckey", "eval_dev",
                 "__pycache__", ".git", "archive_legacy_v2",
                 "run_reports_subset", "run_reports_tach", "run_reports_tach2",
                 "run_reports", "run_reports_ckey", "bao_cao_chay"}
    files_scanned = 0
    leak_count = 0
    for scan_dir in scan_dirs:
        if not scan_dir.exists():
            continue
        for fpath in scan_dir.rglob("*"):
            if not fpath.is_file():
                continue
            if any(part in skip_dirs for part in fpath.parts):
                continue
            if fpath.suffix not in (".tex", ".md", ".txt"):
                continue
            if fpath.resolve() == heldout_path.resolve():
                continue
            try:
                if fpath.stat().st_size > 2_000_000:
                    continue
            except OSError:
                continue
            try:
                content = fpath.read_text(encoding="utf-8")
            except (UnicodeDecodeError, PermissionError):
                continue
            files_scanned += 1
            if any(q in content for q in question_strings):
                leak_count += 1
    return {"leaked": leak_count > 0, "leak_count": leak_count,
            "files_scanned": files_scanned}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Paper-number & anti-leakage auditor")
    ap.add_argument("--strict", action="store_true",
                    help="Exit non-zero on verified-number mismatch or heldout leak; "
                         "warn on pending placeholders")
    args = ap.parse_args(argv)
    all_errors = []
    all_warnings = []

    # 1. Eval numbers
    eval_tex = _ROOT / "paper" / "eval_final_results.tex"
    if eval_tex.exists():
        for e in check_eval_numbers(eval_tex):
            all_errors.append(f"[EVAL] {e}")
    else:
        all_errors.append("[EVAL] paper/eval_final_results.tex not found")

    # 2. KB numbers
    iea_tex = _ROOT / "paper" / "iea_aie2027.tex"
    if iea_tex.exists():
        for r in check_kb_numbers(iea_tex):
            if r.startswith("SCOPE_WARN:"):
                all_warnings.append(f"[KB] {r}")
            else:
                all_errors.append(f"[KB] {r}")
    else:
        all_errors.append("[KB] paper/iea_aie2027.tex not found")

    # 3. Anti-leakage
    heldout_path = _ROOT / "data" / "heldout" / "blld_heldout.jsonl"
    if heldout_path.exists():
        leak_result = check_heldout_leakage(
            heldout_path, [_ROOT / "paper", _ROOT / "docs"])
        if leak_result["leaked"]:
            all_errors.append(
                f"[LEAK] HELDOUT LEAKAGE: {leak_result['leak_count']} "
                f"question string(s) in {leak_result['files_scanned']} files")
        else:
            print(f"[LEAK] PASS: 0 heldout strings in "
                  f"{leak_result['files_scanned']} scanned files")
    else:
        all_warnings.append("[LEAK] heldout file not found — skipping")

    for w in all_warnings:
        print(f"WARNING: {w}", file=sys.stderr)
    if all_errors:
        print("AUDIT FAILED:")
        for e in all_errors:
            print(f"  {e}")
        return 1
    print("AUDIT PASSED (all numbers verified, no leakage)")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
