"""BibTeX & citation sync verifier for manuscript integrity.

Why: before the Dec 11-14 merge into paper/, every \\cite{key} in .tex/.md
must resolve to a @type{key, entry in a .bib file (or \\bibitem{key} in .tex),
and no key may appear in multiple .bib files.  This script catches:
  - Duplicate keys across .bib files (ambiguous resolution)
  - Missing keys (\\cite{X} with no matching entry)
  - Unused entries in docs/related_work_bib.bib (dead weight)

Exits non-zero on missing or duplicate keys; unused entries are warnings.
"""
import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent

# ---- Parsers ---------------------------------------------------------------

_CITE_RE = re.compile(r"\\cite\{([^}]+)\}")
_BIBENTRY_RE = re.compile(r"@\w+\{(\s*[^,\s]+)\s*,", re.IGNORECASE)
_BIBITEM_RE = re.compile(r"\\bibitem\{([^}]+)\}")


def parse_cite_keys(text):
    """Extract all citation keys from \\cite{...} commands."""
    keys = set()
    for m in _CITE_RE.finditer(text):
        for k in m.group(1).split(","):
            k = k.strip()
            # Skip placeholders like "..." used in documentation
            if k and k != "...":
                keys.add(k)
    return keys


def parse_bib_keys(text):
    """Extract entry keys from @type{key, patterns in .bib content."""
    keys = set()
    for m in _BIBENTRY_RE.finditer(text):
        keys.add(m.group(1).strip())
    return keys


def parse_bibitem_keys(text):
    """Extract keys from \\bibitem{key} in .tex files (inline bibliography)."""
    keys = set()
    for m in _BIBITEM_RE.finditer(text):
        keys.add(m.group(1).strip())
    return keys


# ---- File discovery --------------------------------------------------------

def _default_cite_sources():
    """Manuscript files that contain \\cite{...} commands."""
    candidates = [
        _ROOT / "paper" / "iea_aie2027.tex",
        _ROOT / "paper" / "eval_final_results.tex",
        _ROOT / "docs" / "related_work_draft.md",
    ]
    return [p for p in candidates if p.exists()]


def _default_bib_sources():
    """All .bib files under paper/ and docs/related_work_bib.bib."""
    bibs = list((_ROOT / "paper").glob("*.bib"))
    docs_bib = _ROOT / "docs" / "related_work_bib.bib"
    if docs_bib.exists():
        bibs.append(docs_bib)
    return bibs


def _default_bibitem_sources():
    """.tex files with inline \\bibitem entries."""
    candidates = [
        _ROOT / "paper" / "iea_aie2027.tex",
    ]
    return [p for p in candidates if p.exists()]


# ---- Core verification -----------------------------------------------------

def verify(cite_sources=None, bib_sources=None, bibitem_sources=None):
    """Run all three checks; return (errors, warnings) lists.

    errors   → cause non-zero exit (missing keys, duplicate keys)
    warnings → informational (unused entries in related_work_bib.bib)
    """
    cite_sources = _default_cite_sources() if cite_sources is None else cite_sources
    bib_sources = _default_bib_sources() if bib_sources is None else bib_sources
    bibitem_sources = _default_bibitem_sources() if bibitem_sources is None else bibitem_sources

    errors, warnings = [], []

    # 1. Collect all \\cite{...} keys across manuscript sources.
    all_cited = set()
    for p in cite_sources:
        text = p.read_text(encoding="utf-8")
        all_cited |= parse_cite_keys(text)

    # 2. Collect all bib entry keys, tracking which file each came from.
    bib_key_files = defaultdict(list)  # key -> [file, ...]
    for p in bib_sources:
        text = p.read_text(encoding="utf-8")
        for k in parse_bib_keys(text):
            bib_key_files[k].append(p)

    # Also collect \\bibitem{key} from .tex inline bibliographies.
    for p in bibitem_sources:
        text = p.read_text(encoding="utf-8")
        for k in parse_bibitem_keys(text):
            bib_key_files[k].append(p)

    all_bib_keys = set(bib_key_files)

    # 3. Duplicate keys: same key in multiple .bib files.
    for key, files in sorted(bib_key_files.items()):
        # Deduplicate: same file may appear once for bibitem + once for cite.
        unique_files = sorted(set(str(f) for f in files))
        bib_file_count = sum(1 for f in unique_files if f.endswith(".bib"))
        if bib_file_count > 1:
            errors.append(
                f"DUPLICATE key {key!r} in multiple .bib files: "
                f"{', '.join(unique_files)}")

    # 4. Missing keys: cited but no bib entry anywhere.
    missing = sorted(all_cited - all_bib_keys)
    for key in missing:
        errors.append(f"MISSING key {key!r}: cited but no bib entry found")

    # 5. Unused entries in docs/related_work_bib.bib (warning only).
    docs_bib = _ROOT / "docs" / "related_work_bib.bib"
    if docs_bib.exists():
        docs_keys = parse_bib_keys(docs_bib.read_text(encoding="utf-8"))
        unused = sorted(docs_keys - all_cited)
        for key in unused:
            warnings.append(
                f"UNUSED key {key!r} in docs/related_work_bib.bib")

    return errors, warnings



# ---- CLI -------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Verify BibTeX/citation sync across manuscript files")
    ap.add_argument("--cite-sources", nargs="*", default=None,
                    help="Override .tex/.md files to scan for \\cite{}")
    ap.add_argument("--bib-sources", nargs="*", default=None,
                    help="Override .bib files to scan for entries")
    ap.add_argument("--bibitem-sources", nargs="*", default=None,
                    help="Override .tex files to scan for \\bibitem{}")
    ap.add_argument("--strict", action="store_true", default=True,
                    help="Exit non-zero on errors (default)")
    args = ap.parse_args(argv)

    cite_srcs = ([Path(p) for p in args.cite_sources]
                 if args.cite_sources else None)
    bib_srcs = ([Path(p) for p in args.bib_sources]
                if args.bib_sources else None)
    bibitem_srcs = ([Path(p) for p in args.bibitem_sources]
                    if args.bibitem_sources else None)

    errors, warnings = verify(cite_srcs, bib_srcs, bibitem_srcs)

    for w in warnings:
        print(f"WARNING: {w}", file=sys.stderr)
    for e in errors:
        print(f"ERROR: {e}", file=sys.stderr)

    total_cited = len(set().union(*(
        parse_cite_keys(Path(p).read_text(encoding="utf-8"))
        for p in (cite_srcs or _default_cite_sources())
    ))) if (cite_srcs or _default_cite_sources()) else 0
    print(f"\nSummary: {total_cited} cited keys, "
          f"{len(errors)} errors, {len(warnings)} warnings")

    if errors and args.strict:
        return 1
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
