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


# ── BLDS 2015 Part IV (Civil Code Inheritance) artifact parsers ──────────

def _count_pl_predicate(pl_path, predicate):
    """Count lines starting with ``predicate('`` in a .pl program file."""
    t = _read(pl_path)
    if not t:
        return None
    return len(re.findall(rf"^{re.escape(predicate)}\(", t, re.MULTILINE))


def parse_civil_a8_report(archive_dir):
    """Parse results/archive_legacy_v2/a8_report_blds2015_p4.txt."""
    t = _read(archive_dir / "a8_report_blds2015_p4.txt")
    if not t:
        return {}
    units = _pi(t, r"đơn vị đang hiệu lực có text:\s*(\d+)")
    props = _pi(t, r"mệnh đề:\s*(\d+)")
    preds = _pi(t, r"vị từ:\s*(\d+)")
    impl_exc = _pi(t, r"cạnh exception_of ngầm:\s*(\d+)")
    rules = _pi(t, r"quy tắc R:\s*(\d+)")
    quarantine = _pi(t, r"tập cách ly Q:\s*(\d+)")
    return {"civil_a8_units_with_text": units,
            "civil_a8_propositions": props,
            "civil_a8_predicates": preds,
            "civil_a8_implicit_exception_edges": impl_exc,
            "civil_a8_rules": rules,
            "civil_a8_quarantine": quarantine}


def parse_civil_a9_report(archive_dir):
    """Parse results/archive_legacy_v2/a9_report_blds2015_p4.txt."""
    t = _read(archive_dir / "a9_report_blds2015_p4.txt")
    if not t:
        return {}
    in_force = _pi(t, r"in_force units:\s*(\d+)")
    exc_of = _pi(t, r"exception_of:\s*(\d+)")
    a8_rules = _pi(t, r"A8 rules in_force:\s*(\d+)")
    return {"civil_a9_in_force_units": in_force,
            "civil_a9_exception_of_total": exc_of,
            "civil_a9_rules_in_force": a8_rules}


def parse_civil_pl_program(processed_dir):
    """Count facts directly from data/processed/a9_blds2015_p4.pl."""
    pl = processed_dir / "a9_blds2015_p4.pl"
    if not pl.exists():
        return {}
    return {"civil_pl_in_force": _count_pl_predicate(pl, "in_force"),
            "civil_pl_refers_to": _count_pl_predicate(pl, "refers_to"),
            "civil_pl_exception_of": _count_pl_predicate(pl, "exception_of"),
            "civil_pl_rules": _count_pl_predicate(pl, "conclusion")}


def extract_civil_kb():
    """Aggregate Civil Code (BLDS 2015 Part IV) KB stats from all on-disk artifacts."""
    processed = _ROOT / "data" / "processed"
    archive = _ROOT / "results" / "archive_legacy_v2"
    stats = {"label": "Civil Code (BLDS2015 P4)"}
    stats.update(parse_civil_a8_report(archive))
    stats.update(parse_civil_a9_report(archive))
    stats.update(parse_civil_pl_program(processed))
    return stats


def render_markdown(stats_list, out_path, civil_stats=None):
    """Render side-by-side reconciliation table with Civil Code section."""
    L = ["# KB Statistics Summary — Table 1 Reconciliation", "",
         f"**Generated:** {datetime.now().isoformat(timespec='seconds')}", "",
         "Sources: `docs/run_reports/` (Sonnet/default) and "
         "`docs/run_reports_ckey/` (DeepSeek/ckey)", "",
         "## Labor Law (BLLD 45-2019)", "",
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

    # ── Civil Code (BLDS 2015 Part IV) section ──
    L += ["", "## Civil Code (BLDS 2015 Part IV — Inheritance)", ""]
    if civil_stats:
        cs = civil_stats
        L += ["| Metric | Value | Source |",
              "|---|---|---|"]
        rows = [
            ("in_force units (A9 compiled)", cs.get("civil_a9_in_force_units"), "a9_report"),
            ("in_force units (.pl counted)", cs.get("civil_pl_in_force"), "a9_blds2015_p4.pl"),
            ("in_force units w/ text (A8)", cs.get("civil_a8_units_with_text"), "a8_report"),
            ("refers_to edges (.pl counted)", cs.get("civil_pl_refers_to"), "a9_blds2015_p4.pl"),
            ("exception_of total (.pl counted)", cs.get("civil_pl_exception_of"), "a9_blds2015_p4.pl"),
            ("exception_of implicit (A8)", cs.get("civil_a8_implicit_exception_edges"), "a8_report"),
            ("A8 rules", cs.get("civil_a8_rules"), "a8_report"),
            ("A8 rules in_force (A9)", cs.get("civil_a9_rules_in_force"), "a9_report"),
            ("A8 rules (.pl conclusion count)", cs.get("civil_pl_rules"), "a9_blds2015_p4.pl"),
            ("A8 propositions", cs.get("civil_a8_propositions"), "a8_report"),
            ("A8 predicates", cs.get("civil_a8_predicates"), "a8_report"),
            ("A8 quarantine set", cs.get("civil_a8_quarantine"), "a8_report"),
        ]
        for name, val, src in rows:
            L.append(f"| {name} | {val if val is not None else '—'} | `{src}` |")

        # Paper reconciliation
        L += ["", "### Paper Table 1 vs. On-Disk Artifacts", ""]
        L += ["| Paper claim | Artifact value | Match? |",
              "|---|---|---|"]
        paper_units = 219
        paper_refs = 25
        paper_exc = 11
        paper_rules = 202
        a9_units = cs.get("civil_a9_in_force_units")
        pl_refs = cs.get("civil_pl_refers_to")
        a8_impl = cs.get("civil_a8_implicit_exception_edges")
        a8_rules = cs.get("civil_a8_rules")
        L.append(f"| Civil units = {paper_units} | A9 in_force = {a9_units} | "
                 f"{'✓' if a9_units == paper_units else f'✗ (Δ={paper_units - (a9_units or 0)})'} |")
        L.append(f"| Civil refers_to = {paper_refs} | .pl refers_to = {pl_refs} | "
                 f"{'✓' if pl_refs == paper_refs else '✗'} |")
        L.append(f"| Civil exception_of = {paper_exc} | A8 implicit = {a8_impl} | "
                 f"{'✓' if a8_impl == paper_exc else '✗'} |")
        L.append(f"| Civil A8 rules = {paper_rules} | A8 report = {a8_rules} | "
                 f"{'✓' if a8_rules == paper_rules else '✗'} |")
    else:
        L.append("No BLDS 2015 Part IV artifacts found.")

    L += ["", "## Scope Notes", "",
          "- **Sonnet (run_reports/):** Default LLM run, full BLLD corpus.",
          "- **ckey (run_reports_ckey/):** DeepSeek-v4.1-flash, full BLLD "
          "corpus (881 units, 1142 rules).",
          "- Paper Table 1 uses eval-subset numbers (6 articles); "
          "full-corpus numbers above are for reconciliation only.",
          "- **Civil Code (BLDS 2015 P4):** Inheritance Part IV only "
          "(Articles 609–662). Stats from `data/processed/a9_blds2015_p4.pl` "
          "and `results/archive_legacy_v2/a8_report_blds2015_p4.txt`.",
          "- Paper `exception_of` column for Civil Code uses A8 implicit "
          "exception count (11), not the total compiled exception_of facts (24).",
          ""]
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
    civil_stats = extract_civil_kb()
    text = render_markdown(stats, args.out, civil_stats=civil_stats)
    print(text)
    print(f"\nWritten to {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())

