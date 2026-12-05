#!/usr/bin/env python3
"""Multi-source Vietnamese Labor Law eval expansion pipeline.
Generates data/eval_expanded/eval_input.jsonl and data/eval_expanded/dap_an.jsonl.
Guardrails: never ingest luatvietnam.vn; all code under scripts/eval_expansion/.
"""
from __future__ import annotations
import json, re, sys, unicodedata
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "data" / "eval_expanded"
EVAL_INPUT_PATH = OUTPUT_DIR / "eval_input.jsonl"
DAP_AN_PATH = OUTPUT_DIR / "dap_an.jsonl"

BLOCKED_DOMAINS = frozenset({"luatvietnam.vn", "www.luatvietnam.vn"})
VALID_DAP_AN = frozenset({"ket_luan_duoc", "bi_bac", "chua_du_can_cu", "khong_tra_loi"})
VALID_NHAN_DUNG = VALID_DAP_AN
VALID_PHAM_VI = frozenset({"blld", "lldnn", "blld_lldnn", "ngoai_pham_vi"})
VALID_LOAI = frozenset({"in_scope", "out_of_scope", "quarantined",
    "ket_luan_o_tieu_de", "sai_vai", "liet_ke_bi_nuot",
    "ten_phan_manh", "ngoai_le_cheo", "doi_chung"})
CITATION_RE = re.compile(r"^BLLD_45-2019\.D\d+(?:\.K\d+(?:\.(?:[a-z]|dd+))?)?$")
BLLD2019_EFFECTIVE = "2021-01-01"

EXISTING_DEDUP_PATHS = [
    ROOT / "data" / "eval_dev" / "blld_questions.json",
    ROOT / "data" / "eval_dev" / "lldnn_questions.json",
    ROOT / "data" / "labor" / "eval_final.jsonl",
    ROOT / "data" / "labor" / "eval_labor_expanded_39.jsonl",
]

def _normalize_text(s: str) -> str:
    return unicodedata.normalize("NFC", s).strip().lower()

def _check_blocked_source(nguon: str) -> bool:
    return any(d in nguon.lower() for d in BLOCKED_DOMAINS)

def _canonicalize(c: str) -> str:
    """dd normalization: Vietnamese d-with-stroke in point labels -> dd."""
    s = unicodedata.normalize("NFC", c.strip())
    s = re.sub(r'\.\u0111(?=\.|$)', '.dd', s)
    if s.endswith('.\u0111'): s = s[:-2] + '.dd'
    return s

def _validate_item(item: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    required = ["tinh_huong", "menh_de", "nhan_dung", "can_cu", "pham_vi",
                 "loai", "khop_luat_su", "ma_cau_hoi", "nguon_url", "ghi_chu"]
    for f in required:
        if f not in item:
            errors.append(f"Missing field: {f}")
    if item.get("nhan_dung") not in VALID_DAP_AN:
        errors.append(f"Invalid dap_an: {item.get('nhan_dung')}")
    if item.get("pham_vi") not in VALID_PHAM_VI:
        errors.append(f"Invalid pham_vi: {item.get('pham_vi')}")
    if item.get("loai") not in VALID_LOAI:
        errors.append(f"Invalid loai: {item.get('loai')}")
    if not isinstance(item.get("can_cu"), list):
        errors.append("can_cu must be a list")
    if _check_blocked_source(item.get("nguon_url", "")):
        errors.append(f"Blocked source: {item.get('nguon_url')}")
    return errors

def generate_mid(prefix: str, idx: int) -> str:
    return f"{prefix}-{idx:03d}"

def _load_existing_texts() -> set[str]:
    seen: set[str] = set()
    for p in EXISTING_DEDUP_PATHS:
        if not p.exists(): continue
        text = p.read_text(encoding="utf-8")
        if p.suffix == ".json":
            try:
                data = json.loads(text)
                if isinstance(data, dict):
                    for q in data.get("cau_hoi", []):
                        for k in ("cau_hoi", "phi"):
                            v = q.get(k, "")
                            if v: seen.add(_normalize_text(v))
            except json.JSONDecodeError: pass
        elif p.suffix == ".jsonl":
            for line in text.strip().split("\n"):
                if not line.strip(): continue
                try:
                    rec = json.loads(line)
                    for k in ("question", "cau_hoi", "note"):
                        v = rec.get(k, "")
                        if v: seen.add(_normalize_text(v))
                except json.JSONDecodeError: continue
    return seen

def _temporal(ngay_hoi, pham_vi, can_cu):
    """Temporal law-version mapping: pre/post 2021-01-01."""
    if ngay_hoi is None or str(ngay_hoi) >= BLLD2019_EFFECTIVE:
        return True, pham_vi, list(can_cu), pham_vi
    return False, pham_vi, list(can_cu), pham_vi

def build_eval_input(items: list[dict]) -> list[dict]:
    return [{"mid": generate_mid("X", i+1), "tinh_huong": it["tinh_huong"],
             "menh_de": it["menh_de"], "ngay_hoi": it.get("ngay_hoi")}
            for i, it in enumerate(items)]

def build_dap_an(items: list[dict]) -> list[dict]:
    recs = []
    for i, it in enumerate(items):
        cc = [_canonicalize(c) for c in it.get("can_cu", [])]
        eff, pv, cc2, pv2 = _temporal(it.get("ngay_hoi"), it.get("pham_vi","blld"), cc)
        recs.append({"mid": generate_mid("X", i+1), "nhan_dung": it["nhan_dung"],
            "can_cu_dung": cc, "pham_vi": it.get("pham_vi","blld"),
            "loai": it.get("loai","in_scope"), "ngay_tra_loi": date.today().isoformat(),
            "luat_hieu_luc_ngay_hoi": eff, "nhan_neu_ap_BLLD2019": pv,
            "can_cu_BLLD2019_tuong_ung": cc2, "pham_vi_neu_ap_BLLD2019": pv2,
            "khop_luat_su": it.get("khop_luat_su", True),
            "ma_cau_hoi": it.get("ma_cau_hoi",""), "nguon_url": it.get("nguon_url",""),
            "ghi_chu": it.get("ghi_chu","")})
    return recs

def write_jsonl(path: Path, records: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False, separators=(",",":")) + "\n")

def run_pipeline() -> dict:
    sys.path.insert(0, str(ROOT))
    from scripts.eval_expansion.curated_items import CURATED_ITEMS
    print("=" * 60)
    print("Multi-Source Vietnamese Labor Law Eval Expansion Pipeline")
    print("=" * 60)
    valid = [it for it in CURATED_ITEMS if not _validate_item(it)]
    print(f"\n[1] {len(valid)}/{len(CURATED_ITEMS)} items passed validation")
    existing = _load_existing_texts()
    print(f"[2] Loaded {len(existing)} existing texts for dedup")
    deduped, dup_ct, seen_local = [], 0, set()
    for it in valid:
        th = _normalize_text(it["tinh_huong"])
        md = _normalize_text(it["menh_de"])
        is_dup = any(th in e or e in th for e in existing)
        if not is_dup:
            is_dup = any(md in e or e in md for e in existing)
        if not is_dup:
            is_dup = th in seen_local
        if is_dup: dup_ct += 1
        else: deduped.append(it); seen_local.add(th)
    print(f"    {dup_ct} duplicates removed, {len(deduped)} unique")
    blocked = sum(1 for it in deduped if _check_blocked_source(it.get("nguon_url","")))
    assert blocked == 0, "BLOCKED source detected!"
    ei = build_eval_input(deduped)
    da = build_dap_an(deduped)
    assert len(ei) == len(da)
    for a, b in zip(ei, da): assert a["mid"] == b["mid"]
    write_jsonl(EVAL_INPUT_PATH, ei)
    write_jsonl(DAP_AN_PATH, da)
    stats = {"total": len(deduped),
        "nhan_dung": dict(Counter(it["nhan_dung"] for it in deduped)),
        "sources": dict(Counter(it.get("nguon_url","") for it in deduped))}
    print(f"\n[3] Output: {EVAL_INPUT_PATH}, {DAP_AN_PATH}")
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    return stats

def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    s = run_pipeline()
    return 0 if s["total"] > 0 else 1

if __name__ == "__main__":
    raise SystemExit(main())
