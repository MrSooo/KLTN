#!/usr/bin/env python3
"""Deduplication & merge utility for eval_expanded pipeline.

Detects near-duplicates within eval_expanded and against external corpora
(eval_dev, labor) using multiple similarity signals:
  1. Normalized token Jaccard >= 0.55 on (tinh_huong, menh_de)
  2. SequenceMatcher ratio >= 0.80 on tinh_huong
  3. Exact (nguon_url, ma_cau_hoi) signature
  4. Canonical (can_cu_dung, nhan_dung, menh_de) signature

Freeze guardrail: never writes to data/eval_dev/, data/labor/, src/, paper/.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = ROOT / "data" / "eval_expanded" / "eval_input.jsonl"
DEFAULT_DAPAN = ROOT / "data" / "eval_expanded" / "dap_an.jsonl"
SUMMARY_PATH = ROOT / "data" / "eval_expanded" / "EXPANSION_SUMMARY.md"

CROSS_CORPUS_PATHS = [
    ROOT / "data" / "eval_dev" / "blld_questions.json",
    ROOT / "data" / "eval_dev" / "lldnn_questions.json",
    ROOT / "data" / "labor" / "eval_final.jsonl",
    ROOT / "data" / "labor" / "eval_labor_expanded_39.jsonl",
]

# Jaccard 0.55 catches paraphrases; SequenceMatcher 0.80 catches near-verbatim
JACCARD_THRESHOLD = 0.55
SEQMATCH_THRESHOLD = 0.80

FROZEN_PREFIXES = ("src/", "paper/", "utils/baselines/", "data/heldout/",
                   "data/eval_dev/", "data/processed/", ".env")

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
CITATION_RE = re.compile(r"^BLLD_45-2019\.D\d+(?:\.K\d+(?:\.(?:[a-z]|dd+))?)?$")


def _normalize(s: str) -> str:
    return unicodedata.normalize("NFC", s).strip().lower()


def _tokenize(s: str) -> set[str]:
    return set(_normalize(s).split())


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 0.0
    union = len(a | b)
    return len(a & b) / union if union else 0.0


def _seq_ratio(a: str, b: str) -> float:
    return SequenceMatcher(None, _normalize(a), _normalize(b)).ratio()


def _canonical_sig(can_cu: list[str], nhan_dung: str, menh_de: str) -> tuple:
    return (tuple(sorted(can_cu)), nhan_dung, _normalize(menh_de))


def _load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    lines = path.read_text("utf-8").strip().split("\n")
    return [json.loads(l) for l in lines if l.strip()]


def _load_cross_corpus_texts() -> list[str]:
    texts: list[str] = []
    for p in CROSS_CORPUS_PATHS:
        if not p.exists():
            continue
        raw = p.read_text("utf-8")
        if p.suffix == ".json":
            try:
                data = json.loads(raw)
                if isinstance(data, dict):
                    for q in data.get("cau_hoi", []):
                        for k in ("cau_hoi", "phi"):
                            v = q.get(k, "")
                            if v:
                                texts.append(v)
            except json.JSONDecodeError:
                pass
        elif p.suffix == ".jsonl":
            for line in raw.strip().split("\n"):
                if not line.strip():
                    continue
                try:
                    rec = json.loads(line)
                    for k in ("question", "cau_hoi", "note"):
                        v = rec.get(k, "")
                        if v:
                            texts.append(v)
                except json.JSONDecodeError:
                    continue
    return texts


def _is_frozen(path: Path) -> bool:
    rel = str(path.resolve()).replace("\\", "/")
    return any(rel.endswith(p.rstrip("/")) or f"/{p}" in f"/{rel}/"
               for p in FROZEN_PREFIXES)


def find_internal_duplicates(
    input_recs: list[dict],
    dap_an_recs: list[dict],
) -> list[tuple[int, int, str, float]]:
    """Find near-duplicate pairs within eval_expanded. Returns (idx_a, idx_b, reason, score)."""
    dupes: list[tuple[int, int, str, float]] = []
    n = len(input_recs)
    tokens, sigs, exact_keys = [], [], []
    for i, (ei, da) in enumerate(zip(input_recs, dap_an_recs)):
        combined = f"{ei.get('tinh_huong','')} {ei.get('menh_de','')}"
        tokens.append(_tokenize(combined))
        sigs.append(_canonical_sig(
            da.get("can_cu_dung", []), da.get("nhan_dung", ""), ei.get("menh_de", "")))
        exact_keys.append((da.get("nguon_url", ""), da.get("ma_cau_hoi", "")))

    for i in range(n):
        for j in range(i + 1, n):
            if exact_keys[i] == exact_keys[j] and exact_keys[i][0]:
                dupes.append((i, j, "exact_key", 1.0)); continue
            if sigs[i] == sigs[j]:
                dupes.append((i, j, "canonical_sig", 1.0)); continue
            j_sim = _jaccard(tokens[i], tokens[j])
            if j_sim >= JACCARD_THRESHOLD:
                dupes.append((i, j, "jaccard", j_sim)); continue
            s_sim = _seq_ratio(input_recs[i].get("tinh_huong",""),
                               input_recs[j].get("tinh_huong",""))
            if s_sim >= SEQMATCH_THRESHOLD:
                dupes.append((i, j, "seqmatch", s_sim))
    return dupes


def find_cross_corpus_overlaps(
    input_recs: list[dict],
    cross_texts: list[str],
) -> list[tuple[int, str, str, float]]:
    """Find overlaps between eval_expanded and cross-corpus texts."""
    overlaps: list[tuple[int, str, str, float]] = []
    cross_tokens = [_tokenize(t) for t in cross_texts]
    for i, ei in enumerate(input_recs):
        combined = f"{ei.get('tinh_huong','')} {ei.get('menh_de','')}"
        my_tokens = _tokenize(combined)
        th = ei.get("tinh_huong", "")
        for ct, ct_tok in zip(cross_texts, cross_tokens):
            j_sim = _jaccard(my_tokens, ct_tok)
            if j_sim >= JACCARD_THRESHOLD:
                overlaps.append((i, ct, "jaccard", j_sim)); continue
            s_sim = _seq_ratio(th, ct)
            if s_sim >= SEQMATCH_THRESHOLD:
                overlaps.append((i, ct, "seqmatch", s_sim)); continue
            th_n, ct_n = _normalize(th), _normalize(ct)
            if len(th_n) > 10 and len(ct_n) > 10:
                if th_n in ct_n or ct_n in th_n:
                    overlaps.append((i, ct, "substring", 1.0))
    return overlaps


def deduplicate(
    input_recs: list[dict], dap_an_recs: list[dict],
    internal_dupes: list[tuple[int, int, str, float]],
) -> tuple[list[dict], list[dict], list[int]]:
    """Remove duplicates keeping first occurrence. Returns (filtered_ei, filtered_da, dropped_indices)."""
    drop: set[int] = set()
    for i, j, _, _ in internal_dupes:
        drop.add(j)
    filtered_ei = [r for idx, r in enumerate(input_recs) if idx not in drop]
    filtered_da = [r for idx, r in enumerate(dap_an_recs) if idx not in drop]
    return filtered_ei, filtered_da, sorted(drop)


def reindex(records: list[dict], prefix: str = "X") -> list[dict]:
    """Re-index mids sequentially after dedup."""
    result = []
    for i, rec in enumerate(records, 1):
        new_rec = dict(rec)
        new_rec["mid"] = f"{prefix}-{i:03d}"
        result.append(new_rec)
    return result


def generate_summary(
    input_recs: list[dict], dap_an_recs: list[dict],
    internal_dupes: list[tuple[int, int, str, float]],
    cross_overlaps: list[tuple[int, str, str, float]],
    dropped: list[int],
) -> str:
    nd = Counter(r["nhan_dung"] for r in dap_an_recs)
    articles: set[str] = set()
    for r in dap_an_recs:
        for c in r.get("can_cu_dung", []):
            m = re.match(r"BLLD_45-2019\.D(\d+)", c)
            if m: articles.add(m.group(1))
    sources = set(r.get("nguon_url", "") for r in dap_an_recs if r.get("nguon_url"))
    pre_2021 = post_2021 = null_date = 0
    for ei in input_recs:
        nh = ei.get("ngay_hoi")
        if nh is None: null_date += 1
        elif str(nh) < "2021-01-01": pre_2021 += 1
        else: post_2021 += 1
    lines = ["# Eval Expanded — Summary", "",
             f"**Total items:** {len(input_recs)}", "",
             "## Label Distribution", "", "| Label | Count |", "|---|---|"]
    for lb in ["ket_luan_duoc", "bi_bac", "chua_du_can_cu", "khong_tra_loi"]:
        lines.append(f"| {lb} | {nd.get(lb, 0)} |")
    lines += ["", "## Temporal Split", "", "| Period | Count |", "|---|---|",
              f"| null (current) | {null_date} |",
              f"| Pre-2021 (BLLĐ 2012) | {pre_2021} |",
              f"| Post-2021 (BLLĐ 2019) | {post_2021} |",
              "", "## Source Domains", ""]
    for s in sorted(sources): lines.append(f"- {s}")
    art_str = ", ".join(f"D{a}" for a in sorted(articles, key=int))
    lines += ["", "## Distinct BLLĐ 2019 Articles", "",
              f"{len(articles)} articles: {art_str}",
              "", "## Deduplication Results", "",
              f"- Internal duplicates found: {len(internal_dupes)}",
              f"- Items dropped: {len(dropped)}",
              f"- Cross-corpus overlaps: {len(cross_overlaps)}", ""]
    if internal_dupes:
        lines += ["### Internal Duplicates", ""]
        for i, j, reason, score in internal_dupes[:20]:
            lines.append(f"- X-{i+1:03d} / X-{j+1:03d}: {reason} ({score:.2f})")
        if len(internal_dupes) > 20:
            lines.append(f"- ... and {len(internal_dupes) - 20} more")
        lines.append("")
    if cross_overlaps:
        lines += ["### Cross-Corpus Overlaps", ""]
        for idx, ct, reason, score in cross_overlaps[:20]:
            ct_s = ct[:60] + "..." if len(ct) > 60 else ct
            lines.append(f"- X-{idx+1:03d}: {reason} ({score:.2f}) — \"{ct_s}\"")
        if len(cross_overlaps) > 20:
            lines.append(f"- ... and {len(cross_overlaps) - 20} more")
        lines.append("")
    return "\n".join(lines) + "\n"


def write_jsonl(path: Path, records: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Dedup & merge for eval_expanded")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--dap-an", type=Path, default=DEFAULT_DAPAN)
    parser.add_argument("--existing-input", type=Path, default=None)
    parser.add_argument("--existing-dap-an", type=Path, default=None)
    parser.add_argument("--dry-run", action="store_true", default=True)
    parser.add_argument("--out-dir", type=Path, default=None)
    args = parser.parse_args()
    if args.out_dir:
        args.dry_run = False
    if args.out_dir and _is_frozen(args.out_dir):
        print(f"ERROR: --out-dir {args.out_dir} is under a frozen directory")
        return 1
    input_recs = _load_jsonl(args.input)
    dap_an_recs = _load_jsonl(args.dap_an)
    if not input_recs or not dap_an_recs:
        print("ERROR: Primary corpus files not found or empty"); return 1
    if len(input_recs) != len(dap_an_recs):
        print(f"ERROR: count mismatch: input={len(input_recs)}, dap_an={len(dap_an_recs)}")
        return 1
    print(f"Loaded {len(input_recs)} items from primary corpus")
    cross_texts = _load_cross_corpus_texts()
    print(f"Loaded {len(cross_texts)} cross-corpus reference texts")
    if args.existing_input and args.existing_dap_an:
        ex_ei = _load_jsonl(args.existing_input)
        ex_da = _load_jsonl(args.existing_dap_an)
        for ei, da in zip(ex_ei, ex_da):
            cross_texts.append(f"{ei.get('tinh_huong','')} {ei.get('menh_de','')}")
        print(f"Added {len(ex_ei)} items from --existing-input")
    internal_dupes = find_internal_duplicates(input_recs, dap_an_recs)
    print(f"\nInternal duplicates: {len(internal_dupes)}")
    cross_overlaps = find_cross_corpus_overlaps(input_recs, cross_texts)
    print(f"Cross-corpus overlaps: {len(cross_overlaps)}")
    filtered_ei, filtered_da, dropped = deduplicate(input_recs, dap_an_recs, internal_dupes)
    print(f"Items after dedup: {len(filtered_ei)} (dropped {len(dropped)})")
    final_ei = reindex(filtered_ei, "X")
    final_da = reindex(filtered_da, "X")
    assert len(final_ei) == len(final_da)
    for a, b in zip(final_ei, final_da):
        assert a["mid"] == b["mid"]
    summary = generate_summary(final_ei, final_da, internal_dupes, cross_overlaps, dropped)
    if args.dry_run:
        print("\n" + "=" * 60)
        print("DRY RUN — no files written")
        print("=" * 60)
        print(summary)
    else:
        out = args.out_dir
        write_jsonl(out / "eval_input.jsonl", final_ei)
        write_jsonl(out / "dap_an.jsonl", final_da)
        (out / "EXPANSION_SUMMARY.md").write_text(summary, encoding="utf-8")
        SUMMARY_PATH.write_text(summary, encoding="utf-8")
        print(f"\nOutput written to: {out}")
        print(f"Summary: {SUMMARY_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
