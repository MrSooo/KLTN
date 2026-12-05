#!/usr/bin/env python3
"""Validates 1-to-1 mid alignment between eval_input.jsonl and dap_an.jsonl.

Checks: mid alignment, ISO dates, nhan_dung values, BLLD_45-2019.D... citation
regex (dd for đ), non-luatvietnam.vn nguon_url, zero internal duplicates,
and prints aggregate diversity summary.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "data" / "eval_expanded"
EVAL_INPUT_PATH = OUTPUT_DIR / "eval_input.jsonl"
DAP_AN_PATH = OUTPUT_DIR / "dap_an.jsonl"

VALID_NHAN_DUNG = frozenset({"ket_luan_duoc", "bi_bac", "chua_du_can_cu", "khong_tra_loi"})
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
CITATION_RE = re.compile(r"^BLLD_45-2019\.D\d+(?:\.K\d+(?:\.(?:[a-z]|dd+))?)?$")
BLOCKED_DOMAINS = frozenset({"luatvietnam.vn"})

EVAL_INPUT_REQUIRED = {"mid", "tinh_huong", "menh_de", "ngay_hoi"}
DAP_AN_REQUIRED = {
    "mid", "nhan_dung", "can_cu_dung", "pham_vi", "loai",
    "ngay_tra_loi", "luat_hieu_luc_ngay_hoi", "nhan_neu_ap_BLLD2019",
    "can_cu_BLLD2019_tuong_ung", "pham_vi_neu_ap_BLLD2019",
    "khop_luat_su", "ma_cau_hoi", "nguon_url", "ghi_chu",
}


def _extract_article(citation: str) -> str | None:
    m = re.match(r"BLLD_45-2019\.D(\d+)", citation)
    return m.group(1) if m else None


def validate() -> list[str]:
    errors: list[str] = []
    if not EVAL_INPUT_PATH.exists():
        errors.append(f"Missing: {EVAL_INPUT_PATH}")
        return errors
    if not DAP_AN_PATH.exists():
        errors.append(f"Missing: {DAP_AN_PATH}")
        return errors

    ei_lines = [l.strip() for l in EVAL_INPUT_PATH.read_text("utf-8").split("\n") if l.strip()]
    da_lines = [l.strip() for l in DAP_AN_PATH.read_text("utf-8").split("\n") if l.strip()]

    if len(ei_lines) != len(da_lines):
        errors.append(f"Line count mismatch: eval_input={len(ei_lines)}, dap_an={len(da_lines)}")

    ei_records, da_records = [], []
    ei_mids: set[str] = set()
    da_mids: set[str] = set()
    ei_texts: set[str] = set()
    da_texts: set[str] = set()

    for i, line in enumerate(ei_lines, 1):
        try:
            rec = json.loads(line)
        except json.JSONDecodeError as e:
            errors.append(f"eval_input line {i}: invalid JSON: {e}")
            continue
        ei_records.append(rec)
        mid = rec.get("mid", "")
        if mid in ei_mids:
            errors.append(f"eval_input line {i}: duplicate mid {mid}")
        ei_mids.add(mid)
        missing = EVAL_INPUT_REQUIRED - set(rec.keys())
        if missing:
            errors.append(f"eval_input line {i}: missing fields {missing}")
        nh = rec.get("ngay_hoi")
        if nh is not None and not DATE_RE.match(str(nh)):
            errors.append(f"eval_input line {i}: invalid ngay_hoi format: {nh}")
        text_key = f"{rec.get('tinh_huong','')}|{rec.get('menh_de','')}"
        if text_key in ei_texts:
            errors.append(f"eval_input line {i}: duplicate text content")
        ei_texts.add(text_key)

    for i, line in enumerate(da_lines, 1):
        try:
            rec = json.loads(line)
        except json.JSONDecodeError as e:
            errors.append(f"dap_an line {i}: invalid JSON: {e}")
            continue
        da_records.append(rec)
        mid = rec.get("mid", "")
        if mid in da_mids:
            errors.append(f"dap_an line {i}: duplicate mid {mid}")
        da_mids.add(mid)
        missing = DAP_AN_REQUIRED - set(rec.keys())
        if missing:
            errors.append(f"dap_an line {i}: missing fields {missing}")
        nd = rec.get("nhan_dung", "")
        if nd not in VALID_NHAN_DUNG:
            errors.append(f"dap_an line {i}: invalid nhan_dung '{nd}'")
        for c in rec.get("can_cu_dung", []):
            if not isinstance(c, str) or not CITATION_RE.match(c):
                errors.append(f"dap_an line {i}: invalid citation '{c}'")
        for c in rec.get("can_cu_BLLD2019_tuong_ung", []):
            if not isinstance(c, str) or not CITATION_RE.match(c):
                errors.append(f"dap_an line {i}: invalid BLLD2019 citation '{c}'")
        ntl = rec.get("ngay_tra_loi", "")
        if not DATE_RE.match(str(ntl)):
            errors.append(f"dap_an line {i}: invalid ngay_tra_loi: {ntl}")
        if not isinstance(rec.get("luat_hieu_luc_ngay_hoi"), bool):
            errors.append(f"dap_an line {i}: luat_hieu_luc_ngay_hoi must be bool")
        if not isinstance(rec.get("khop_luat_su"), bool):
            errors.append(f"dap_an line {i}: khop_luat_su must be bool")
        url = str(rec.get("nguon_url", "")).lower()
        for bd in BLOCKED_DOMAINS:
            if bd in url:
                errors.append(f"dap_an line {i}: blocked domain in nguon_url")
        text_key = f"{rec.get('nhan_dung','')}|{'|'.join(rec.get('can_cu_dung',[]))}|{rec.get('ma_cau_hoi','')}"
        if text_key in da_texts:
            errors.append(f"dap_an line {i}: duplicate content")
        da_texts.add(text_key)

    for i, (ei, da) in enumerate(zip(ei_records, da_records), 1):
        if ei.get("mid") != da.get("mid"):
            errors.append(f"Line {i}: mid mismatch")

    return errors


def print_diversity_summary() -> None:
    da_lines = [l.strip() for l in DAP_AN_PATH.read_text("utf-8").split("\n") if l.strip()]
    ei_lines = [l.strip() for l in EVAL_INPUT_PATH.read_text("utf-8").split("\n") if l.strip()]
    nhan_dung_dist: Counter[str] = Counter()
    articles: set[str] = set()
    pre_2021 = post_2021 = null_date = 0
    sources: set[str] = set()

    for line in da_lines:
        rec = json.loads(line)
        nhan_dung_dist[rec.get("nhan_dung", "")] += 1
        for c in rec.get("can_cu_dung", []):
            art = _extract_article(c)
            if art:
                articles.add(art)
        url = rec.get("nguon_url", "")
        if url:
            sources.add(url)
    for line in ei_lines:
        rec = json.loads(line)
        nh = rec.get("ngay_hoi")
        if nh is None:
            null_date += 1
        elif str(nh) < "2021-01-01":
            pre_2021 += 1
        else:
            post_2021 += 1

    print("\n" + "=" * 60)
    print("DIVERSITY SUMMARY")
    print("=" * 60)
    print(f"Total items: {len(da_lines)}")
    print(f"Label distribution: {dict(nhan_dung_dist)}")
    print(f"Distinct BLLĐ 2019 Articles: {len(articles)} → D{', D'.join(sorted(articles, key=int))}")
    print(f"Date split: null={null_date}, pre-2021={pre_2021}, post-2021={post_2021}")
    print(f"Distinct sources: {len(sources)}")
    for s in sorted(sources):
        print(f"  - {s}")
    print("=" * 60)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    print("Validating eval_expanded output files...")
    errors = validate()
    if errors:
        print(f"\nFAILED: {len(errors)} error(s) found:")
        for e in errors:
            print(f"  ✗ {e}")
        return 1
    else:
        print(f"\nPASSED: 0 errors")
        print_diversity_summary()
        return 0


if __name__ == "__main__":
    raise SystemExit(main())

