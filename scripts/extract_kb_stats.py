"""Read-only KB scope statistics extractor for Table 1 reconciliation.

Why: Table 1 in iea_aie2027.tex needs KB metrics (articles, propositions,
predicates, s(CASP) rules, exception clauses) from two independent pipeline
runs (Sonnet=default in run_reports/, DeepSeek=ckey in run_reports_ckey/).
This script parses the existing text reports without modifying any input
data or .tex files, producing a side-by-side reconciliation table.
"""
import argparse
import re
import sys
from datetime import datetime
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent


def _read(path):
    try:
        return path.read_text(encoding="utf-8")
    except (FileNotFoundError, PermissionError):
        return ""


def _pi(text, pattern):
    """Extract first integer matching regex."""
    m = re.search(pattern, text)
    return int(m.group(1)) if m else None


def parse_parse_report(rd, doc="BLLD_45-2019"):
    t = _read(rd / "parse" / f"parse_report_{doc}.txt")
    if not t:
        return {}
    dieu = _pi(t, r"'dieu':\s*(\d+)")
    types = {m.group(1): int(m.group(2)) for m in re.finditer(r"'(\w+)':\s*(\d+)", t)}
    return {"articles": dieu, "total_units": sum(types.values()),
            "units_by_type": types}


def parse_concepts_report(rd, doc="BLLD_45-2019"):
    t = _read(rd / "concepts" / f"concepts_report_{doc}.txt")
    if not t:
        return {}
    return {"propositions_proposed": _pi(t, r"cụm LLM đề xuất:\s*(\d+)"),
            "propositions_table": _pi(t, r"hàng trong bảng cụm:\s*(\d+)"),
            "units_in_scope": _pi(t, r"đơn vị trong phạm vi:\s*(\d+)")}


def parse_predicates_report(rd, doc="BLLD_45-2019"):
    t = _read(rd / "predicates" / f"predicates_report_{doc}.txt")
    if not t:
        return {}
    return {"predicates": _pi(t, r"vị từ:\s*(\d+)"),
            "terms": _pi(t, r"chữ \(gộp cấp 1\):\s*(\d+)")}


def parse_rules_report(rd, doc="BLLD_45-2019"):
    t = _read(rd / "rules" / f"rules_report_{doc}.txt")
    if not t:
        return {}
    m = re.search(r"quy tắc:\s*(\d+)\s*\(cô lập\s*(\d+)\)", t)
    return {"rules": int(m.group(1)) if m else None,
            "isolated_rules": int(m.group(2)) if m else None,
            "blocking_relations": _pi(t, r"quan hệ chặn:\s*(\d+)"),
            "exception_edges_used": _pi(t, r"cạnh ngoại lệ dùng:\s*(\d+)")}


def parse_graph_report(rd):
    t = _read(rd / "graph" / "graph_report.txt")
    if not t:
        return {}
    mr = re.search(r"'refers_to':\s*(\d+)", t)
    me = re.search(r"'exception_of':\s*(\d+)", t)
    return {"total_edges": _pi(t, r"cạnh ngữ nghĩa:\s*(\d+)"),
            "refers_to": int(mr.group(1)) if mr else None,
            "exception_of": int(me.group(1)) if me else None}


def parse_exceptions(rd, doc="BLLD_45-2019"):
    t = _read(rd / "exceptions_explicit" / f"exceptions_explicit_report_{doc}.txt")
    return {"explicit_exception_edges": _pi(t, r"cạnh exception_of:\s*(\d+)") if t else None}


def parse_implicit(rd, doc="BLLD_45-2019"):
    t = _read(rd / "implicit_exceptions" / f"implicit_report_{doc}.txt")
    if not t:
        return {}
    return {"implicit_pairs_checked": _pi(t, r"cặp cùng vị từ concept.*?:\s*(\d+)"),
            "implicit_edges_received": _pi(t, r"nhận:\s*(\d+)")}


def parse_checks(rd):
    t = _read(rd / "checks" / "checks_report.txt")
    return {"check_errors": _pi(t, r"tổng kiểm lỗi:\s*(\d+)") if t else None}


def parse_refs(rd, doc="BLLD_45-2019"):
    t = _read(rd / "refs" / f"refs_report_{doc}.txt")
    if not t:
        return {}
    m = re.search(r"nối\s+(\d+)\s+cạnh", t)
    return {"ref_clusters": _pi(t, r"cụm dẫn chiếu:\s*(\d+)"),
            "ref_edges": int(m.group(1)) if m else None}



def extract_all(rd, label, doc="BLLD_45-2019"):
    """Run all parsers on one report directory."""
    s = {"label": label, "doc_id": doc}
    for fn in (parse_parse_report, parse_concepts_report, parse_predicates_report,
               parse_rules_report, parse_graph_report, parse_exceptions,
               parse_implicit, parse_checks, parse_refs):
        s.update(fn(rd, doc) if fn in (parse_parse_report, parse_concepts_report,
                 parse_predicates_report, parse_rules_report, parse_exceptions,
                 parse_implicit, parse_refs) else fn(rd))
    # Timestamp from newest .txt file
    if rd.exists():
        mtimes = [f.stat().st_mtime for f in rd.rglob("*.txt") if f.is_file()]
        if mtimes:
            s["run_timestamp"] = datetime.fromtimestamp(max(mtimes)).isoformat()
    return s


def render_markdown(stats_list, out_path):
    """Render side-by-side reconciliation table."""
    L = ["# KB Statistics Summary — Table 1 Reconciliation", "",
         f"**Generated:** {datetime.now().isoformat(timespec='seconds')}", "",
         "Sources: `docs/run_reports/` (Sonnet/default) and "
         "`docs/run_reports_ckey/` (DeepSeek/ckey)", "",
         "| Metric | Sonnet (run_reports) | ckey (run_reports_ckey) |",
         "|---|---|---|"]
    if len(stats_list) < 2:
        L.append("| (insufficient data) | — | — |")
    else:
        s, c = stats_list[0], stats_list[1]
        for name, key in [
            ("Articles (Điều)", "articles"),
            ("Total parse units", "total_units"),
            ("Propositions (table rows)", "propositions_table"),
            ("Predicates", "predicates"),
            ("Terms (gộp cấp 1)", "terms"),
            ("s(CASP) rules", "rules"),
            ("  Isolated rules", "isolated_rules"),
            ("Exception edges (explicit)", "explicit_exception_edges"),
            ("Exception edges (implicit)", "implicit_edges_received"),
            ("Exception edges (graph total)", "exception_of"),
            ("refers_to edges (graph)", "refers_to"),
            ("Reference clusters", "ref_clusters"),
            ("Blocking relations", "blocking_relations"),
            ("Check errors", "check_errors"),
            ("Run timestamp", "run_timestamp"),
        ]:
            L.append(f"| {name} | {s.get(key, '—')} | {c.get(key, '—')} |")
    L += ["", "## Scope Notes", "",
          "- **Sonnet (run_reports/):** Default LLM run, full BLLD corpus.",
          "- **ckey (run_reports_ckey/):** DeepSeek-v4.1-flash, full BLLD "
          "corpus (881 units, 1142 rules).",
          "- Paper Table 1 uses eval-subset numbers (6 articles); "
          "full-corpus numbers above are for reconciliation only.", ""]
    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Extract KB stats for Table 1")
    ap.add_argument("--out", default="docs/KB_STATS_SUMMARY.md",
                    help="Output Markdown path")
    ap.add_argument("--doc-id", default="BLLD_45-2019",
                    help="Document ID to parse (default: BLLD_45-2019)")
    args = ap.parse_args(argv)

    sonnet_dir = _ROOT / "docs" / "run_reports"
    ckey_dir = _ROOT / "docs" / "run_reports_ckey"
    stats = []
    if sonnet_dir.exists():
        stats.append(extract_all(sonnet_dir, "Sonnet (default)", args.doc_id))
    if ckey_dir.exists():
        stats.append(extract_all(ckey_dir, "ckey (DeepSeek)", args.doc_id))
    text = render_markdown(stats, args.out)
    print(text)
    print(f"\nWritten to {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())

