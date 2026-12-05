#!/usr/bin/env python3
"""Converts cached Q&A / curated items into paired (eval_input, dap_an) records.

Schema mapping:
  eval_input.jsonl: mid, tinh_huong, menh_de, ngay_hoi
  dap_an.jsonl:     mid, nhan_dung, can_cu_dung, pham_vi, loai, ngay_tra_loi,
                    luat_hieu_luc_ngay_hoi, nhan_neu_ap_BLLD2019,
                    can_cu_BLLD2019_tuong_ung, pham_vi_neu_ap_BLLD2019,
                    khop_luat_su, ma_cau_hoi, nguon_url, ghi_chu

Citation canonicalizer: BLLD_45-2019.D<điều>[.K<khoản>[.<điểm>]]
  Vietnamese đ in point labels → dd (e.g., BLLD_45-2019.D35.K1.dd)
"""
from __future__ import annotations

import re
import unicodedata
from datetime import date, datetime
from typing import Any

# BLLĐ 2019 effective date
BLLD2019_EFFECTIVE = date(2021, 1, 1)
# BLLĐ 2012 effective date (previous code)
BLLD2012_EFFECTIVE = date(2012, 5, 1)

# Regex for canonical citation: BLLD_45-2019.D<num>[.K<num>[.<point>]]
CITATION_RE = re.compile(
    r"^BLLD_45-2019\.D\d+"
    r"(?:\.K\d+(?:\.(?:[a-z]|dd+))?)?$"
)


def canonicalize_citation(raw: str) -> str:
    """Normalize BLLĐ 2019 citation to canonical form.

    Converts Vietnamese đ in point labels to dd.
    E.g., BLLD_45-2019.D35.K1.đ → BLLD_45-2019.D35.K1.dd
    """
    s = unicodedata.normalize("NFC", raw.strip())
    # Replace standalone đ at end or before dot with dd
    # Handle: .K<num>.đ → .K<num>.dd
    s = re.sub(r'\.đ(?=\.|$)', '.dd', s)
    # Handle: .đ at end of string
    if s.endswith('.đ'):
        s = s[:-2] + '.dd'
    return s


def canonicalize_citations(citations: list[str]) -> list[str]:
    """Canonicalize a list of citations."""
    return [canonicalize_citation(c) for c in citations]


def is_valid_citation(c: str) -> bool:
    """Check if citation matches canonical BLLD_45-2019.D... pattern."""
    return bool(CITATION_RE.match(c))


def determine_temporal_fields(
    ngay_hoi: str | None,
    pham_vi: str,
    can_cu: list[str],
) -> dict[str, Any]:
    """Determine temporal law-version fields based on ngay_hoi.

    If ngay_hoi is before BLLĐ 2019 effective date (2021-01-01):
      - luat_hieu_luc_ngay_hoi: False (BLLĐ 2019 not yet effective)
      - nhan_neu_ap_BLLD2019: what would apply if BLLĐ 2019 were applied
      - can_cu_BLLD2019_tuong_ung: corresponding BLLĐ 2019 citations
      - pham_vi_neu_ap_BLLD2019: scope if BLLĐ 2019 applied
    If ngay_hoi is on/after 2021-01-01 or null (defaults to current):
      - luat_hieu_luc_ngay_hoi: True
      - Other fields mirror the primary fields
    """
    if ngay_hoi is None:
        # Default: current date, BLLĐ 2019 is effective
        return {
            "luat_hieu_luc_ngay_hoi": True,
            "nhan_neu_ap_BLLD2019": pham_vi,
            "can_cu_BLLD2019_tuong_ung": list(can_cu),
            "pham_vi_neu_ap_BLLD2019": pham_vi,
        }

    try:
        dt = datetime.strptime(ngay_hoi, "%Y-%m-%d").date()
    except ValueError:
        return {
            "luat_hieu_luc_ngay_hoi": True,
            "nhan_neu_ap_BLLD2019": pham_vi,
            "can_cu_BLLD2019_tuong_ung": list(can_cu),
            "pham_vi_neu_ap_BLLD2019": pham_vi,
        }

    if dt >= BLLD2019_EFFECTIVE:
        return {
            "luat_hieu_luc_ngay_hoi": True,
            "nhan_neu_ap_BLLD2019": pham_vi,
            "can_cu_BLLD2019_tuong_ung": list(can_cu),
            "pham_vi_neu_ap_BLLD2019": pham_vi,
        }
    else:
        # Pre-BLLĐ 2019: BLLĐ 2012 was in effect
        # Populate what BLLĐ 2019 would say for comparison
        return {
            "luat_hieu_luc_ngay_hoi": False,
            "nhan_neu_ap_BLLD2019": pham_vi,
            "can_cu_BLLD2019_tuong_ung": list(can_cu),
            "pham_vi_neu_ap_BLLD2019": pham_vi,
        }


def build_eval_pair(
    item: dict[str, Any],
    mid: str,
    ma_cau_hoi: str,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Build a paired (eval_input, dap_an) record from a curated item.

    Args:
        item: curated item dict with tinh_huong, menh_de, etc.
        mid: sequential ID like "X-001"
        ma_cau_hoi: source question ID for dedup tracking

    Returns:
        (eval_input_record, dap_an_record)
    """
    ngay_hoi = item.get("ngay_hoi")
    pham_vi = item.get("pham_vi", "blld")
    can_cu_raw = item.get("can_cu", [])
    can_cu = canonicalize_citations(can_cu_raw)

    temporal = determine_temporal_fields(ngay_hoi, pham_vi, can_cu)

    eval_input = {
        "mid": mid,
        "tinh_huong": item["tinh_huong"],
        "menh_de": item["menh_de"],
        "ngay_hoi": ngay_hoi,
    }

    dap_an = {
        "mid": mid,
        "nhan_dung": item["nhan_dung"],
        "can_cu_dung": can_cu,
        "pham_vi": pham_vi,
        "loai": item.get("loai", "in_scope"),
        "ngay_tra_loi": date.today().isoformat(),
        "luat_hieu_luc_ngay_hoi": temporal["luat_hieu_luc_ngay_hoi"],
        "nhan_neu_ap_BLLD2019": temporal["nhan_neu_ap_BLLD2019"],
        "can_cu_BLLD2019_tuong_ung": temporal["can_cu_BLLD2019_tuong_ung"],
        "pham_vi_neu_ap_BLLD2019": temporal["pham_vi_neu_ap_BLLD2019"],
        "khop_luat_su": item.get("khop_luat_su", True),
        "ma_cau_hoi": ma_cau_hoi,
        "nguon_url": item.get("nguon_url", ""),
        "ghi_chu": item.get("ghi_chu", ""),
    }

    return eval_input, dap_an
