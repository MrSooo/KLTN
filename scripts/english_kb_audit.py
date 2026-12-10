"""English KB audit report generator.

Runs the English statutory corpus through A1-A2 (parse + edges/refs), runs S_scan
(V_legal 5-family graph scanner), validates schema completeness of all English gold
cases, and exports results/english_kb_audit.json and results/english_kb_audit.csv.

Chạy: python -I scripts/english_kb_audit.py
"""
from __future__ import annotations

import csv
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import corpus  # noqa: E402
import symbolic_legal_verifier as verifier  # noqa: E402

EN_STATUTE = "en_statute"
EN_SRC = ROOT / "data" / "raw" / f"{EN_STATUTE}.md"
EN_TRIPLES = ROOT / "data" / "processed" / "a1" / f"a1_triples_{EN_STATUTE}.jsonl"
EN_EDGES = ROOT / "data" / "processed" / "a2" / f"a2_edges_{EN_STATUTE}.jsonl"
EN_REFS = ROOT / "data" / "processed" / "a2" / f"a2_refs_{EN_STATUTE}.jsonl"
EN_GOLD = ROOT / "data" / "eval_english_nested_exceptions.jsonl"
OUT_JSON = ROOT / "results" / "english_kb_audit.json"
OUT_CSV = ROOT / "results" / "english_kb_audit.csv"

VERDICTS = ("Concluded", "Refuted", "Insufficient Basis", "Quarantined/Out-of-Scope")
REQUIRED_FIELDS = {
    "id", "anchor", "exception_depth", "question", "facts",
    "gold_verdict", "kind", "pair_id", "note",
}


def run(cmd, **kw):
    cp = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", **kw)
    if cp.returncode != 0:
        print(f"LỖI: {' '.join(cmd)}\n{cp.stdout}\n{cp.stderr}", file=sys.stderr)
        raise SystemExit(1)
    return cp.stdout


def run_a1_a2():
    print("[A1] Parse en_statute.md ...")
    run([sys.executable, "-I", "src/a1_parse.py", str(EN_SRC), "-s", "4"])
    print("[A2a] Structural edges ...")
    run([sys.executable, "-I", "src/a2_edges.py", str(EN_SRC)])
    print("[A2b] refers_to ...")
def load_english_units():
    units = {}
    with open(EN_TRIPLES, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            row = json.loads(line)
            s, p, o = row["s"], row["p"], row["o"]
            attrs = units.setdefault(s, {})
            attrs[p] = o
    return units


def load_english_edges():
    edges = []
    with open(EN_EDGES, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            row = json.loads(line)
            edges.append((row["s"], row["p"], row["o"]))
    return edges


def load_english_refs():
    refs = []
    if EN_REFS.exists():
        with open(EN_REFS, encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                row = json.loads(line)
                refs.append((row["s"], row["p"], row["o"], row.get("evidence", "")))
    return refs
def load_exceptions(units):
    exc_path = ROOT / "data" / "processed" / "a3" / f"a3_exceptions_{EN_STATUTE}.jsonl"
    exc = []
    if exc_path.exists():
        with open(exc_path, encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                row = json.loads(line)
                if row.get("s") and row.get("o"):
                    exc.append((row["s"], row["o"]))
    return exc


def load_rules():
    rules_path = ROOT / "data" / "processed" / "a8" / f"a8_rules_{EN_STATUTE}.jsonl"
    rules = []
    if rules_path.exists():
        with open(rules_path, encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                row = json.loads(line)
                rules.append(row)
    return rules


def run_s_scan(units, edges, exceptions, rules):
    from typing import NamedTuple

    class Rule(NamedTuple):
        rid: str
        source: str
        head: str
        body: tuple

    rule_objs = []
    for r in rules:
        rule_objs.append(
            Rule(
                rid=r.get("id", f"r_{r.get('source', '')}"),
                source=r.get("source", ""),
                head=r.get("head", ""),
                body=tuple(r.get("body", [])),
            )
        )
    errors = verifier.scan_errors(units, edges, rule_objs, exceptions)
    return errors


def validate_gold_cases(cases):
    problems = []
    for c in cases:
        missing = REQUIRED_FIELDS - c.keys()
        if missing:
            problems.append(f"{c.get('id', '?')}: thiếu trường {missing}")
        if c["gold_verdict"] not in VERDICTS:
            problems.append(f"{c['id']}: verdict không hợp lệ {c['gold_verdict']}")
        if c["exception_depth"] is not None and not (1 <= c["exception_depth"] <= 3):
            problems.append(f"{c['id']}: depth ngoài [1,3]")
    return problems
def main():
    branch = subprocess.run(
        ["git", "rev-parse", "--abbrev-ref", "HEAD"],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
    ).stdout.strip()
    print(f"Nhánh hiện tại: {branch}")

    run_a1_a2()

    units = load_english_units()
    edges = load_english_edges()
    refs = load_english_refs()
    exceptions = load_exceptions(units)
    rules = load_rules()

    all_edges = edges + [(s, p, o) for s, p, o, _ in refs]

    scan_errors = run_s_scan(units, all_edges, exceptions, rules)
    scan_families = Counter(e.kind for e in scan_errors)

    with open(EN_GOLD, encoding="utf-8") as f:
        cases = [json.loads(l) for l in f if l.strip()]

    schema_problems = validate_gold_cases(cases)
    schema_complete = len(schema_problems) == 0

    verdict_dist = Counter(c["gold_verdict"] for c in cases)
    depth_dist = Counter(c["exception_depth"] for c in cases if c["exception_depth"] is not None)

    report = {
        "branch": branch,
        "statute": EN_STATUTE,
        "source_file": str(EN_SRC),
        "units": len(units),
        "edges": len(all_edges),
        "structural_edges": len(edges),
        "refers_to_edges": len(refs),
        "exceptions": len(exceptions),
        "rules": len(rules),
        "scan": {
            "total_errors": len(scan_errors),
            "families": dict(scan_families),
            "zero_errors": len(scan_errors) == 0,
            "sample": [e._asdict() if hasattr(e, "_asdict") else {"kind": e.kind, "object": e.object, "detail": e.detail} for e in scan_errors[:10]],
        },
        "gold_cases": {
            "total": len(cases),
            "schema_complete": schema_complete,
            "schema_problems": schema_problems,
            "verdict_distribution": dict(verdict_dist),
            "depth_distribution": {str(k): v for k, v in sorted(depth_dist.items())},
            "all_verdicts_present": all(v in verdict_dist for v in VERDICTS),
        },
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Đã ghi {OUT_JSON}")

    with open(OUT_CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["metric", "value"])
        w.writerow(["branch", branch])
        w.writerow(["statute", EN_STATUTE])
        w.writerow(["units", len(units)])
        w.writerow(["edges", len(all_edges)])
        w.writerow(["structural_edges", len(edges)])
        w.writerow(["refers_to_edges", len(refs)])
        w.writerow(["exceptions", len(exceptions)])
        w.writerow(["rules", len(rules)])
        w.writerow(["scan_total_errors", len(scan_errors)])
        for fam in ("dead_rule", "duplicate", "broken_link", "blocking_cycle", "contradiction"):
            w.writerow([f"scan_{fam}", scan_families.get(fam, 0)])
        w.writerow(["scan_zero_errors", len(scan_errors) == 0])
        w.writerow(["gold_total", len(cases)])
        w.writerow(["gold_schema_complete", schema_complete])
        for v in VERDICTS:
            w.writerow([f"gold_verdict_{v}", verdict_dist.get(v, 0)])
        for d in (1, 2, 3):
            w.writerow([f"gold_depth_{d}", depth_dist.get(d, 0)])
        w.writerow(["gold_all_verdicts_present", all(v in verdict_dist for v in VERDICTS)])
    print(f"Đã ghi {OUT_CSV}")

    print("\n=== TÓM TẮT AUDIT ===")
    print(f"Đơn vị: {len(units)} | Cạnh: {len(all_edges)} (cấu trúc {len(edges)}, refers_to {len(refs)})")
    print(f"Ngoại lệ: {len(exceptions)} | Quy tắc: {len(rules)}")
    print(f"S_scan: {len(scan_errors)} lỗi (không có lỗi: {len(scan_errors) == 0})")
    if scan_errors:
        for e in scan_errors[:5]:
            print(f"  - {e.kind}: {e.object} :: {e.detail}")
    print(f"Gold cases: {len(cases)} | Schema hoàn chỉnh: {schema_complete}")
    print(f"Phân bố verdict: {dict(verdict_dist)}")
    print(f"Phân bố depth: {dict(depth_dist)}")
    print(f"Tất cả 4 lớp verdict có mặt: {all(v in verdict_dist for v in VERDICTS)}")

    gate_ok = (
        len(scan_errors) == 0
        and schema_complete
        and all(v in verdict_dist for v in VERDICTS)
        and 20 <= len(cases) <= 30
    )
    print(f"\nVerification gate: {'ĐẠT' if gate_ok else 'KHÔNG ĐẠT'}")
    if not gate_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    main()
    run([sys.executable, "-I", "src/a2_edges.py", str(EN_SRC), "--refers-to"])