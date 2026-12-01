#!/usr/bin/env python3
"""Scope filter & ground-truth labeling for crawled LuatVietnam labor QA pairs.

Verdict extraction uses accent-normalized keyword matching: Vietnamese lawyer
answers carry full diacritics (e.g. "co quyen" with accents) while the keyword
lists are stored unaccented for maintainability. Stripping combining marks via
NFD before matching fixes the original bug where .lower() alone let every
in-scope case fall through to the "Insufficient Basis" default.

Vietnamese lawyer conclusion patterns (why these keywords, in this order):
  - REFUTED keywords checked first because negation "khong co quyen" contains
    the substring "co quyen"; checking REFUTED first prevents false Concluded.
  - CONCLUDED keywords capture affirmative legal conclusions.
  - INSUFF keywords fire only when the lawyer explicitly states missing
    facts/documents prevent a definitive answer.
"""
from __future__ import annotations

import argparse, json, re, random, sys, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RAW = ROOT / "data" / "raw" / "labor" / "luatvietnam_labor_qa_raw.jsonl"
DEFAULT_OUT = ROOT / "data" / "labor" / "eval_luatvietnam_e2e.jsonl"
KB = frozenset({35, 36, 37, 39, 46, 169})
# \\s* (not \\s+) because some crawled pages render "Dieu36" with no space
RE_DIEU = re.compile(r"\u0110i\u1ec1u\s+(\d+)", re.I)
RE_BLLD = re.compile(r"B\u1ed9\s+lu\u1eadt\s+Lao\s+\u0111\u1ed9ng|45/2019/QH14|BLL\u0110", re.I)

# Accent-stripped keywords matched against NFD-normalized lowercased text.
# Order: REFUTED before CONCLUDED because "khong co quyen" contains "co quyen".
REFUTED = ["khong co quyen","khong the thuc hien","khong duoc phep","vi pham",
           "sai quy dinh","sai luat","trai phap lut","trai quyen",
           "khong dung quy dinh","khong hop phap","khong phai boi thuong",
           "khong duoc huong","khong co co so","khong chap nhan"]
CONCLUDED = ["co quyen","duoc phep","chinh xac","dung quy dinh","dung luat",
             "hop phap","hop ly","co co so","duoc huong","phai boi thuong",
             "co hieu luc","quy dinh nhu vay","la dung","la hop phap",
             "dam bao quyen","tra tro cap","co trach nhiem"]
INSUFF = ["can them thong tin","thieu thong tin","khong the ket luan",
          "khong xac dinh duoc","khong co du co so","chua du co so",
          "can xem xet them","can duoc tu van truc tiep"]

def _strip_accents(s: str) -> str:
    """NFD-normalize then drop combining marks -> accent-free ASCII-friendly text."""
    return "".join(c for c in unicodedata.normalize("NFD", s)
                   if unicodedata.category(c) != "Mn")

def read_jsonl(p: Path) -> list[dict]:
    if not p.exists(): return []
    out = []
    with open(p, encoding="utf-8") as f:
        for ln in f:
            ln = ln.strip()
            if ln:
                try: out.append(json.loads(ln))
                except json.JSONDecodeError: pass
    return out

def art_nums(text: str) -> set[int]:
    return {int(m.group(1)) for m in RE_DIEU.finditer(text)}

def classify_scope(cited: list[str], text: str) -> str:
    nums = art_nums(" ".join(cited) + " " + text)
    kb = nums & KB
    non = nums - KB
    if kb and not non: return "in_scope"
    if kb and non: return "in_scope" if RE_BLLD.search(text) else "out_of_scope"
    # Fallback: substring match catches "Dieu 36" even when regex misses
    # (e.g. unusual whitespace, zero-width chars from HTML scraping).
    if not kb and RE_BLLD.search(text):
        if any(f"\u0110i\u1ec1u {num}" in text or f"Dieu {num}" in text for num in KB):
            return "in_scope"
    return "out_of_scope"

def _find_anchor(cited: list[str], text: str) -> str | None:
    """Determine the reference_anchor from cited_statutes + full text.

    Uses both regex extraction and substring fallback to avoid null anchors
    when the regex misses due to unusual whitespace in crawled HTML.
    """
    combined = " ".join(cited) + " " + text
    nums = sorted(art_nums(combined) & KB)
    if nums:
        return f"LLD2019.D{nums[0]}"
    # Substring fallback for each KB article
    for num in sorted(KB):
        if f"\u0110i\u1ec1u {num}" in combined or f"Dieu {num}" in combined:
            return f"LLD2019.D{num}"
    return None

def verdict(ans: str | None, kind: str) -> tuple[str, str]:
    """Classify lawyer conclusion into {Concluded, Refuted, Insufficient Basis}.

    Accent-stripped text is searched sentence-by-sentence so the returned
    rationale is the *exact* Vietnamese sentence that triggered the label.
    """
    if kind == "out_of_scope":
        return "Quarantined/Out-of-Scope", "Out of KB scope."
    if not ans:
        return "Insufficient Basis", "No lawyer answer text."
    # Accent-normalize once; match unaccented keywords against it.
    ans_norm = _strip_accents(ans).lower()
    # Split on sentence boundaries keeping original text for rationale quotes.
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", ans) if s.strip()]
    sents_norm = [_strip_accents(s).lower() for s in sents]
    # REFUTED first: "khong co quyen" must not be caught by CONCLUDED "co quyen".
    for kws, label in ((REFUTED, "Refuted"), (CONCLUDED, "Concluded"),
                       (INSUFF, "Insufficient Basis")):
        for kw in kws:
            if kw in ans_norm:
                for s_orig, s_norm in zip(sents, sents_norm):
                    if kw in s_norm:
                        return label, s_orig.strip()
    # Fallback: inspect the last 3 sentences for overall sentiment.
    # Vietnamese lawyers typically end with a definitive conclusion.
    tail_sents = sents_norm[-3:] if len(sents_norm) >= 3 else sents_norm
    tail = " ".join(tail_sents)
    if any(kw in tail for kw in ["khong duoc", "khong co quyen", "vi pham",
                                  "trai phap", "sai quy dinh"]):
        return "Refuted", sents[-1].strip() if sents else ans[:120]
    if any(kw in tail for kw in ["co quyen", "duoc phep", "dung quy dinh",
                                  "la dung", "duoc huong"]):
        return "Concluded", sents[-1].strip() if sents else ans[:120]
    return "Insufficient Basis", f"No keyword matched. {sents[0].strip()[:120] if sents else ''}"

def prepare(raw_path, out_path, oos_sample=20, seed=42) -> dict[str, int]:
    raw = read_jsonl(raw_path)
    random.seed(seed)
    in_sc, out_sc = [], []
    for r in raw:
        txt = " ".join(filter(None, [r.get("question_raw", ""), r.get("lawyer_answer_raw", "")]))
        k = classify_scope(r.get("cited_statutes", []), txt)
        r["kind"] = k
        (in_sc if k == "in_scope" else out_sc).append(r)
    print(f"Loaded {len(raw)} raw: in_scope={len(in_sc)} out_of_scope={len(out_sc)}")
    if len(out_sc) > oos_sample:
        oos = random.sample(out_sc, oos_sample)
    else:
        oos = out_sc
    recs = []; rid = 0
    for r in in_sc + oos:
        rid += 1; kind = r["kind"]
        txt = " ".join(filter(None, [r.get("question_raw", ""), r.get("lawyer_answer_raw", "")]))
        v, rat = verdict(r.get("lawyer_answer_raw"), kind)
        # Anchor uses both regex + substring fallback to avoid null for in-scope items
        anchor = _find_anchor(r.get("cited_statutes", []), txt) if kind == "in_scope" else None
        recs.append({
            "id": f"LV{rid:04d}",
            "source_url": r["source_url"],
            "source_slug": r["source_slug"],
            "title": r["title"],
            "published_date": r.get("published_date"),
            "question_raw": r.get("question_raw"),
            "kind": kind,
            "cited_statutes": r.get("cited_statutes", []),
            "reference_anchor": anchor,
            "lawyer_answer_raw": r.get("lawyer_answer_raw"),
            "gold_verdict": v,
            "verdict_rationale": rat,
        })
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"Wrote {len(recs)} eval records to {out_path}")
    # Print audit table of all in-scope items
    in_scope_recs = [r for r in recs if r["kind"] == "in_scope"]
    print(f"\n{'='*120}")
    print(f"AUDIT TABLE: {len(in_scope_recs)} in-scope items")
    print(f"{'='*120}")
    print(f"{'ID':<10} {'Anchor':<18} {'Gold Verdict':<28} {'Rationale (first 80 chars)':<80}")
    print(f"{'-'*10} {'-'*18} {'-'*28} {'-'*80}")
    for r in in_scope_recs:
        rat_short = r["verdict_rationale"][:80].replace("\n", " ")
        print(f"{r['id']:<10} {str(r['reference_anchor']):<18} {r['gold_verdict']:<28} {rat_short:<80}")
    # Verdict distribution
    from collections import Counter
    v_dist = Counter(r["gold_verdict"] for r in recs)
    print(f"\nVerdict distribution across all {len(recs)} cases:")
    for v, c in v_dist.most_common():
        print(f"  {v}: {c}")
    return {
        "total_raw": len(raw),
        "in_scope": len(in_sc),
        "out_of_scope_total": len(out_sc),
        "out_of_scope_sampled": len(oos),
        "eval_total": len(recs),
        "eval_in_scope": sum(1 for r in recs if r["kind"] == "in_scope"),
        "eval_out_of_scope": sum(1 for r in recs if r["kind"] == "out_of_scope"),
    }

def main(argv=None):
    ap = argparse.ArgumentParser(description="Scope filter & labeling for LuatVietnam labor QA.")
    ap.add_argument("--raw-path", type=Path, default=DEFAULT_RAW)
    ap.add_argument("--out-path", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--out-of-scope-sample", type=int, default=20)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args(argv)
    if args.out_path.exists() and not args.force:
        print(f"Exists: {args.out_path}; use --force", file=sys.stderr); return 1
    if args.out_path.exists() and args.force:
        args.out_path.unlink()
    st = prepare(args.raw_path, args.out_path, args.out_of_scope_sample, args.seed)
    print(json.dumps(st, ensure_ascii=False, indent=2)); return 0

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
