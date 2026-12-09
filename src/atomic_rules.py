"""Atomic predicate decomposition compiler for Vietnamese Inheritance Law (BLDS2015).

Transforms compound Vietnamese rule heads/bodies from a8_rules_blds2015_p4.jsonl into
atomic s(CASP) rules with explicit typed arguments and nested exception predicates.
"""
from __future__ import annotations

import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import parse
import corpus

CANONICAL_PREDICATES = {
    "person":            (("P",), "la ca nhan"),
    "deceased":          (("D",), "nguoi de lai di san da chet"),
    "estate":            (("E",), "tai san la di san"),
    "heir":              (("H",), "la nguoi thua ke"),
    "heir_level_1":      (("H", "D"), "thuoc hang thua ke thu nhat cua nguoi chet"),
    "heir_level_2":      (("H", "D"), "thuoc hang thua ke thu hai cua nguoi chet"),
    "heir_level_3":      (("H", "D"), "thuoc hang thua ke thu ba cua nguoi chet"),
    "spouse":            (("H", "D"), "la vo/chong cua nguoi chet"),
    "child":             (("H", "D"), "la con cua nguoi chet"),
    "parent":            (("H", "D"), "la cha/me cua nguoi chet"),
    "grandchild":        (("H", "D"), "la chau cua nguoi chet (thua ke the vi)"),
    "alive_at_opening":  (("H",), "con song vao thoi diem mo thua ke"),
    "conceived_before":  (("H", "D"), "da thanh thai truoc khi nguoi chet"),
    "born_after":        (("H", "D"), "sinh ra va con song sau thoi diem mo thua ke"),
    "has_will":          (("D", "W"), "nguoi de lai di san co lap di chuc"),
    "will_names_heir":   (("W", "H"), "di chuc chi dinh nguoi thua ke"),
    "will_valid":        (("W",), "di chuc co hieu luc"),
    "renounced":         (("H", "E"), "nguoi thua ke da tu choi nhan di san"),
    "disqualified":      (("H", "D"), "khong duoc quyen huong di san"),
    "killed_intentionally": (("H", "D"), "ket an co uy xam pham tinh mang nguoi de lai di san"),
    "killed_other_heir": (("H", "H2", "D"), "ket an co uy xam pham tinh mang nguoi thua ke khac"),
    "serious_violation_duty": (("H", "D"), "vi pham nghi trong nghia vu nuoi duong nguoi de lai di san"),
    "deceived_will":     (("H", "D", "W"), "lua doi, cuong ep hoac chan can nguoi de lai di san trong viec lap di chuc"),
    "forged_will":       (("H", "W"), "gia mao di chuc yeu huong di san trai y chi nguoi de lai"),
    "altered_will":      (("H", "W"), "sua chua di chuc yeu huong di san trai y chi nguoi de lai"),
    "destroyed_will":    (("H", "W"), "huy di chuc yeu huong di san trai y chi nguoi de lai"),
    "hidden_will":       (("H", "W"), "che giau di chuc yeu huong di san trai y chi nguoi de lai"),
    "deceased_knew_still_willed": (("H", "D", "W"), "nguoi de lai di san da biet nhung van cho huong theo di chuc"),
    "renounced_blocks_minimum":  (("H", "E"), "nguoi tu choi nhan di san khong ap dung phan toi thieu 2/3"),
    "inherits_by_will":  (("H", "E"), "thua ke theo di chuc"),
    "inherits_by_law":   (("H", "E"), "thua ke theo phap lut"),
    "minimum_share":     (("H", "E"), "duoc huong phan di san toi thieu theo phap lut (2/3 suat)"),
    "estate_to_state":   (("E",), "di san thuoc ve Nha nuoc"),
    "death_time":        (("D", "T"), "thoi diem mo thua ke la thoi diem nguoi chet"),
    "death_declared":    (("D", "T"), "toa an tuyen bao nguoi chet"),
}
UNIT_BLOCKED = "blocked"
UNIT_HOLDS = "holds"
_SPLIT_MARKERS = (";", "va", "hoac")


def _slugify_vi(text: str) -> str:
    t = text.strip().lower()
    t = re.sub(r"[àáạảãâầấậẫậăằắặẵặ]", "a", t)
    t = re.sub(r"[èéẹẽêềếệễ]", "e", t)
    t = re.sub(r"[ìíịĩ]", "i", t)
    t = re.sub(r"[òóọõôồốộỗộơờớợỡợ]", "o", t)
    t = re.sub(r"[ùúụũưừứựữ]", "u", t)
    t = re.sub(r"[ỳýỵỹ]", "y", t)
    t = re.sub(r"đ", "d", t)
    t = re.sub(r"[^a-z0-9]+", "_", t)
    t = re.sub(r"_+", "_", t).strip("_")
    return t or "rule"


def _atomic_name(head_text: str, source: str, rule_id: str) -> str:
    base = _slugify_vi(head_text)
    if len(base) > 40:
        base = base[:40]
    return f"{base}_{source.replace('.', '_')}_{rule_id.split('.')[-1]}"


def decompose_head(head_text: str) -> list[str]:
    parts = [p.strip() for p in head_text.split(";") if p.strip()]
    if len(parts) > 1:
        return parts
    return [head_text.strip()]


def _extract_conditions(body_items: list[str]) -> list[str]:
    seen = set()
    out = []
    for b in body_items:
        b = b.strip()
        if not b or b in seen:
            continue
        seen.add(b)
        out.append(b)
    return out


def _check_completeness(source_text: str, body_items: list[str], head_text: str) -> list[str]:
    missing = []
    sentences = [s.strip() for s in re.split(r"[.!?]", source_text) if s.strip()]
    for s in sentences:
        sl = s.lower()
        if sl in head_text.lower():
            continue
        cond_markers = ("khi ", "truong hop", "neu ", "dieu kien", "phai ", "khong ",
                        "tru ", "ngoai tru ", "sau day", "gom ")
        if any(m in sl for m in cond_markers):
            s_words = set(re.findall(r"\w+", sl))
            matched = False
            for bi in body_items:
                bi_words = set(re.findall(r"\w+", bi.lower()))
                if s_words & bi_words and len(s_words & bi_words) >= min(2, len(s_words) // 2):
                    matched = True
                    break
            if not matched:
                missing.append(s)
    return missing


def compile_atomic_rules(rules_path: Path) -> tuple[list[dict], list[str]]:
    raw = parse.read_jsonl(rules_path)
    rules = []
    notes = []
    head_counter: dict[str, int] = defaultdict(int)

    exc_of_unit: dict[str, str] = {}
    stem_parts = rules_path.stem.split("_")
    exc_stem = "_".join(stem_parts[2:]) if len(stem_parts) > 2 else rules_path.stem
    exc_candidates = [
        rules_path.parent / f"a8_implicit_exceptions_{exc_stem}.jsonl",
    ]
    exc_rows = []
    for ep in exc_candidates:
        if ep.exists():
            exc_rows += parse.read_jsonl(ep)
    # Build exception edges: target unit -> exception unit, and propagate to sub-clauses.
    for er in exc_rows:
        if er.get("p") == "exception_of":
            o = er["o"]          # target unit (e.g. BLDS2015.D621.K1)
            s_exc = er["s"]      # exception unit (e.g. BLDS2015.D621.K2.EX1)
            exc_of_unit[o] = s_exc
            # also map every rule source that is a sub-unit of o
            for r in raw:
                if r.get("source", "").startswith(o + "."):
                    exc_of_unit.setdefault(r["source"], s_exc)

    for r in raw:
        rid = r.get("id", "")
        unit = r.get("source", "")
        head_text = r.get("head", "")
        body_items = _extract_conditions(r.get("body", []) or [])
        source_text = r.get("text", "")

        heads = decompose_head(head_text)
        if len(heads) > 1:
            notes.append(f"{rid}: head compound tach thanh {len(heads)} vi tu nguyen tu")

        import unicodedata as _ud
        _hn = _ud.normalize("NFD", head_text.lower())
        _hn = "".join(c for c in _hn if _ud.category(c) != "Mn").replace("\u0111", "d")
        is_exception = any(kw in _hn for kw in (
            "khong duoc quyen", "khong duoc huong", "khong ap dung", "bi mat quyen",
            "khong thuoc dien", "khong co quyen"
        ))

        exception_of = exc_of_unit.get(unit)

        for h_idx, htext in enumerate(heads):
            head_counter[htext] += 1
            if len(heads) > 1 or _slugify_vi(htext) != _slugify_vi(head_text):
                atom_name = _atomic_name(htext, unit, rid)
            else:
                atom_name = _slugify_vi(htext) or f"rule_{unit.replace('.', '_')}_{rid.split('.')[-1]}"
            if head_counter[atom_name] > 1:
                atom_name = f"{atom_name}_{head_counter[atom_name]}"

            head_args = ["X", "Y"]

            body_atoms = []
            body_args = []
            body_glosses = []
            for bi in body_items:
                bname = _slugify_vi(bi)
                if not bname:
                    bname = f"cond_{len(body_atoms)}"
                body_atoms.append(bname)
                body_args.append(["X"])
                body_glosses.append(bi)

            missing = _check_completeness(source_text, body_items, head_text)
            complete = len(missing) == 0
            if not complete:
                notes.append(f"{rid}: thieu dieu kien trong source_text: {missing[:3]}")

            rules.append({
                "id": f"{rid}.A{h_idx + 1:02d}" if len(heads) > 1 else rid,
                "unit": unit,
                "head_atom": atom_name,
                "head_args": head_args,
                "head_gloss": htext,
                "body_atoms": body_atoms,
                "body_args": body_args,
                "body_glosses": body_glosses,
                "is_exception": is_exception,
                "exception_of": exception_of,
                "source_text": source_text,
                "complete": complete,
                "missing_conditions": missing,
            })

    return rules, notes


_EXC_MARKER = re.compile(r"\.(?:EX?\d+|TT)$")


def _exception_base_unit(src: str) -> str:
    """Strip a synthetic exception marker (`.EX1`, `.E1`, `.TT`) from an exception
    source id to recover the legal unit whose rule(s) implement that exception."""
    return _EXC_MARKER.sub("", src)


def render_s_casp(rules: list[dict], exception_edges: list[tuple[str, str]]) -> str:
    lines = [
        "% s(CASP) program generated by src/atomic_rules.py (atomic predicate decomposition)",
        "% BLDS2015 Inheritance Law - atomic predicates with explicit nested exceptions",
        ":- use_module(library(scasp)).",
        "",
    ]

    head_names = sorted({r["head_atom"] for r in rules})
    if head_names:
        decl = ", ".join(f"{p}/2" for p in head_names)
        lines.append(f":- discontiguous {decl}.")
        lines.append("")

    # Body premises are *input* predicates: the query harness supplies their
    # instances. Keep them dynamic (arity-1) but never auto-assert them, so an
    # ungrounded premise fails under negation-as-failure instead of being free.
    input_preds = sorted({b for r in rules for b in r["body_atoms"]} - set(head_names))
    if input_preds:
        decl = ", ".join(f"{p}/1" for p in input_preds)
        lines.append(f":- dynamic {decl}.")
        lines.append("")

    units = sorted({r["unit"] for r in rules})
    for u in units:
        lines.append(f"in_force('{u}').")
    lines.append("")

    for s, o in exception_edges:
        lines.append(f"exception_of('{s}', '{o}').")
    if exception_edges:
        lines.append("")

    lines.append("% block default rule of U iff some exception targets U (negation-as-failure)")
    lines.append("blocked(U) :- exception_of(_, U).")
    lines.append("holds(U) :- in_force(U), not blocked(U).")
    lines.append("")

    # Exception content lives at the source's stripped base unit (e.g.
    # BLDS2015.D621.K2.EX1 -> BLDS2015.D621.K2). A rule that is itself the *target*
    # of src (r["exception_of"] == src) is a NAF self-negation cycle, so we exclude
    # it and the exception predicate degrades to `false` (its "trừ ..." content is
    # already a premise of the base rule, e.g. D620.K1 "không nhằm trốn tránh").
    exc_sources = sorted({r["exception_of"] for r in rules if r["exception_of"]})
    exc_source_heads = {}
    for src in exc_sources:
        base_unit = _exception_base_unit(src)
        exc_source_heads[src] = sorted({
            r["head_atom"] for r in rules
            if r["unit"] == base_unit and r["exception_of"] != src
        })

    for r in rules:
        head = r["head_atom"]
        args = ", ".join(r["head_args"])
        head_lit = f"{head}({args})"

        body_lits = []
        for bname, bargs in zip(r["body_atoms"], r["body_args"]):
            body_lits.append(f"{bname}({', '.join(bargs)})")

        if r["exception_of"]:
            exc_pred = f"exception_{_slugify_vi(r['exception_of'])}"
            body_lits.append(f"not {exc_pred}(X, Y)")

        line = f"{head_lit} :- {', '.join(body_lits)}." if body_lits else f"{head_lit}."
        lines.append(f"% {r['id']} {r['unit']} ({'EXCEPTION' if r['is_exception'] else 'BASE'})")
        lines.append(line)
        lines.append("")

    # Define every referenced exception predicate from its source unit's rule head(s).
    if exc_sources:
        lines.append("% Explicit nested-exception predicate definitions (exception_of source units)")
        for src in exc_sources:
            exc_pred = f"exception_{_slugify_vi(src)}"
            heads = exc_source_heads.get(src, [])
            if heads:
                for h in heads:
                    lines.append(f"{exc_pred}(X, Y) :- {h}(X, Y).")
            else:
                lines.append(f"{exc_pred}(X, Y) :- false.")

    return "\n".join(lines) + "\n"


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="Atomic predicate decomposition compiler for BLDS2015")
    ap.add_argument("rules", help="path to a8_rules_blds2015_p4.jsonl")
    ap.add_argument("--out", default=None, help="output directory (default: data/processed)")
    ap.add_argument("--check-program", action="store_true",
                    help="also run swipl syntax check on generated .pl")
    args = ap.parse_args(argv)

    rules_path = Path(args.rules)
    out_dir = Path(args.out) if args.out else corpus.PROCESSED_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    rules, notes = compile_atomic_rules(rules_path)

    exception_edges = []
    for r in rules:
        if r["exception_of"]:
            exception_edges.append((r["unit"], r["exception_of"]))

    pl_text = render_s_casp(rules, exception_edges)

    parts = rules_path.stem.split("_"); stem_part = "_".join(parts[2:]) if len(parts) > 2 else rules_path.stem
    jsonl_path = out_dir / f"atomic_rules_{stem_part}.jsonl"
    parse.write_jsonl(jsonl_path, rules)

    pl_path = out_dir / f"atomic_rules_{stem_part}.pl"
    pl_path.write_text(pl_text, encoding="utf-8", newline="\n")

    complete = sum(1 for r in rules if r["complete"])
    incomplete = sum(1 for r in rules if not r["complete"])
    exc_count = sum(1 for r in rules if r["is_exception"])
    report_lines = [
        f"Atomic predicate decomposition: {rules_path.name}",
        f"atomic rules: {len(rules)} (complete={complete}, incomplete={incomplete}, exceptions={exc_count})",
        f"exception edges: {len(exception_edges)}",
        f"output JSONL: {jsonl_path}",
        f"output PL: {pl_path}",
        "",
        "Notes:",
    ] + [f"  {n}" for n in notes] + [
        "",
        "Incomplete rules (missing conditions):",
    ] + [f"  {r['id']} {r['unit']}: {r['missing_conditions']}" for r in rules if not r["complete"]]
    rp = out_dir / f"atomic_rules_report_{stem_part}.txt"
    rp.write_text("\n".join(report_lines) + "\n", encoding="utf-8")

    print("\n".join(report_lines))

    if args.check_program:
        import subprocess
        swipl = "C:/Program Files/swipl/bin/swipl" if sys.platform == "win32" else "swipl"
        cp = subprocess.run([swipl, "-q", "-g", f"consult('{pl_path.as_posix()}'), halt", "-t", "halt(1)"],
                            capture_output=True, text=True, encoding="utf-8")
        msg = (cp.stdout + cp.stderr).strip()
        ok = cp.returncode == 0 and "error" not in msg.lower()
        print(f"\ns(CASP) consult: {'OK' if ok else 'FAIL: ' + msg[:300]}")
        if not ok:
            sys.exit(1)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
