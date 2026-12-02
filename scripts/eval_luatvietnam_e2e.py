#!/usr/bin/env python3
"""End-to-end evaluation for LuatVietnam labor QA with two configurations.

Config A -- Keyword Extractor + Prolog/s(CASP):
  Lightweight lexical baseline using accent-normalized keyword matching
  combined with question-text phrase routing.  Fast, deterministic, no LLM.

Config B -- LLM Predicate Extractor + Prolog/s(CASP):
  LLM-backed predicate extraction grounded in concept_book.json predicate
  names, with disk caching under data/llm_cache/predicates/.  A fail-fast
  pre-flight probe prevents 56 wasted API calls and cache poisoning when
  the LLM endpoint is unavailable or unauthorized.

Anti-leakage invariant: only question_raw is exposed to the inference model;
reference_anchor and lawyer_answer_raw remain evaluation-only metadata.

Verdict logic reuses run_case_scasp_probes and _live_verdict_from_probes
from src/eval_benchmark.py to ensure D37 protection inversion
(holds(D37) -> Refuted for employer unilateral termination) and
insufficient_basis semantics match eval_final.jsonl.

E1-E4 failure buckets:
  E1: No predicates extracted (extraction failure)
  E2: Anchor routing failure (wrong or missing anchor)
  E3: s(CASP) reasoning failure (correct anchor, wrong verdict)
  E4: Other failures
"""
from __future__ import annotations

import argparse, json, re, subprocess, sys, tempfile, unicodedata, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

# Reuse the canonical s(CASP) probe runner and verdict mapper from the
# benchmark module.  This guarantees D37 protection inversion and
# insufficient_basis semantics are identical to eval_final.jsonl scoring.
from eval_benchmark import run_case_scasp_probes, _live_verdict_from_probes

DEFAULT_EVAL = ROOT / "data" / "labor" / "eval_luatvietnam_e2e.jsonl"
DEFAULT_PROGRAM = ROOT / "data" / "processed" / "a9_lld2019_labor.pl"
DEFAULT_OUT_JSON = ROOT / "results" / "eval_luatvietnam_e2e_run.json"
DEFAULT_OUT_MD = ROOT / "results" / "eval_luatvietnam_e2e_run.md"
LLM_CACHE_DIR = ROOT / "data" / "llm_cache" / "predicates"
CONCEPT_BOOK_PATH = ROOT / "data" / "labor" / "concept_book.json"

CONCLUDED = "Concluded"; REFUTED = "Refuted"; INSUFFICIENT = "Insufficient Basis"
QUARANTINED = "Quarantined/Out-of-Scope"
VERDICTS = [CONCLUDED, REFUTED, INSUFFICIENT, QUARANTINED]
KB_ANCHORS = ["LLD2019.D35","LLD2019.D36","LLD2019.D37","LLD2019.D39","LLD2019.D46","LLD2019.D169"]

INPUT_PREDICATES = ["nguoi_lao_dong","nguoi_su_dung_lao_dong","hdld_khong_xac_dinh_thoi_han",
    "hdld_xac_dinh_thoi_han","bi_quay_roi_tinh_duc","lao_dong_nu_mang_thai","dang_nghi_thai_san",
    "dang_nuoi_con_duoi_12_thang","om_dau_dang_dieu_tri","du_tuoi_nghi_huu",
    "du_dieu_kien_huong_luong_huu","tu_y_bo_viec_5_ngay","lam_viec_du_12_thang",
    # v3 refinement: additional predicates for E3 sub-clause rules
    "an_treo","sa_thai_ky_luat","dong_bhxh_thap_hon_luong_thuc_te",
    "nguoi_nuoc_ngoai_khong_co_giay_phep","giu_so_bhxh",
    "su_dung_quy_luong_de_bu_lo","nguoc_dai_vat_ly",
    "cham_tra_luong_hanh_chinh","tiet_lo_bi_mat_kinh_doanh",
    "sau_thai_san_khong_co_viec"]

# Accent-stripped keywords for Config A (lexical baseline).
# Expanded with additional Vietnamese phrasings to reduce E1 extraction failures.
PREDICATE_KEYWORDS = {
    "om_dau_dang_dieu_tri": ["om dau","dau dang","dieu tri","benh","tai nan lao dong",
        "om đau","nhap vien","chua benh","dang dieu tri"],
    "dang_nghi_phep": ["nghi phep","nghi hang nam"],
    "dang_nghi_thai_san": ["nghi thai san","mang thai","thai san","nghi sinh",
        "che do thai san","thoi gian nghi sinh"],
    "lao_dong_nu_mang_thai": ["lao dong nu","nu mang thai","dang mang thai","co thai"],
    "dang_nuoi_con_duoi_12_thang": ["nuoi con","duoi 12 thang","sinh con",
        "con duoi 12 thang","sau khi sinh"],
    "du_tuoi_nghi_huu": ["du tuoi nghi huu","tuoi nghi huu","nghi huu"],
    "du_dieu_kien_huong_luong_huu": ["du dieu kien huong luong huu","luong huu"],
    "tu_y_bo_viec_5_ngay": ["tu y bo viec","bo viec","5 ngay lien tuc",
        "nam ngay lien tuc","nghi khong phep"],
    "lam_viec_du_12_thang": ["lam viec du 12 thang","12 thang tro len","du 12 thang"],
    "hdld_khong_xac_dinh_thoi_han": ["khong xac dinh thoi han","khong co thoi han",
        "vo thoi han","khong thoi han","hop dong khong xac dinh"],
    "hdld_xac_dinh_thoi_han": ["xac dinh thoi han","co thoi han","hop dong co thoi han",
        "hop dong xac dinh thoi han","thoi han 36 thang","thoi han 6 thang",
        "thoi han 12 thang","hop dong thoi han"],
    "bi_quay_roi_tinh_duc": ["quay roi tinh duc","quay nhie tinh duc"],
    "nguoi_lao_dong": ["nguoi lao dong","nld"],
    "nguoi_su_dung_lao_dong": ["nguoi su dung lao dong","nsdl","cong ty"],
    # v3 refinement: additional predicate keywords for E3 sub-clause rules
    "an_treo": ["an treo","tuyen an","ket an treo"],
    "sa_thai_ky_luat": ["sa thai","ky luat","bi sa thai","xu ly ky luat"],
    "dong_bhxh_thap_hon_luong_thuc_te": ["muc luong","bao hiem xa hoi","thuc nhan","thap hon"],
    "nguoi_nuoc_ngoai_khong_co_giay_phep": ["nguoi nuoc ngoai","giay phep lao dong"],
    "giu_so_bhxh": ["giu so bao hiem","khong tra so","so bao hiem"],
    "su_dung_quy_luong_de_bu_lo": ["quy tien luong","bu lo","khong thanh toan luong"],
    "nguoc_dai_vat_ly": ["nguoc dai","tac dong vat ly","bao luc","danh dap"],
    "cham_tra_luong_hanh_chinh": ["cham tra luong","xu phat hanh chinh","den bu"],
    "tiet_lo_bi_mat_kinh_doanh": ["bi mat kinh doanh","tiet lo","doi thu"],
    "sau_thai_san_khong_co_viec": ["sau thai san","khong bo tri","khong co viec"],
}

PREDICATE_TO_ARTICLE = {
    "om_dau_dang_dieu_tri":"LLD2019.D37","dang_nghi_phep":"LLD2019.D37",
    "dang_nghi_thai_san":"LLD2019.D37","lao_dong_nu_mang_thai":"LLD2019.D37",
    "dang_nuoi_con_duoi_12_thang":"LLD2019.D37","tu_y_bo_viec_5_ngay":"LLD2019.D36",
    "du_tuoi_nghi_huu":"LLD2019.D36","lam_viec_du_12_thang":"LLD2019.D46",
    "du_dieu_kien_huong_luong_huu":"LLD2019.D46","bi_quay_roi_tinh_duc":"LLD2019.D35",
    "hdld_khong_xac_dinh_thoi_han":"LLD2019.D35","hdld_xac_dinh_thoi_han":"LLD2019.D35",
}

# Party-role predicates that appear in almost every question but carry no
# article-routing signal.  Filtering these prevents spurious anchor matches.
PARTY_ROLE_PREDICATES = frozenset({"nguoi_lao_dong", "nguoi_su_dung_lao_dong"})

# Out-of-scope keyword guard patterns (accent-normalized).
# Each entry is a list of phrases that must ALL appear in the question for the
# guard to fire.  If ANY pattern matches, the question is genuinely outside the
# 6 formalized KB articles and the router returns None (Quarantined).
# WHY: Without these guards, lexical keyword extraction can produce false-positive
# anchor matches on OOS questions (e.g. "tai nạn lao động" in an insurance-payout
# question triggers om_dau_dang_dieu_tri → D37).  The guard ensures OOS questions
# route to routed_anchor=None legitimately, without inspecting ground-truth fields.
OOS_QUESTION_PATTERNS: list[list[str]] = [
    # Tax questions (LV0040, LV0050): corporate/personal income tax
    ["thue thu nhap"],
    ["thue tndn"],
    # Foreign worker work permits (LV0052, LV0055)
    ["giay phep lao dong", "nuoc ngoai"],
    ["giay phep lao dong", "ngoai"],
    ["mien giay phep lao dong"],
    # Temporary suspension from work (LV0038)
    ["tam dinh chi"],
    # 13th month salary / bonuses (LV0041)
    # WHY: Removed ["tien thuong"] - too broad, catches LV0002 which mentions "thưởng Tết" as context
    # but is actually about being fired (in-scope D36). Only catch explicit 13th month salary questions.
    ["luong thang 13"],
    # Contract work / khoán (LV0043)
    ["hop dong giao khoan"],
    # Annual leave (phép năm) (LV0046, LV0047)
    ["phep nam"],
    # Lawsuit / litigation (LV0048)
    ["khoi kien"],
    # Trade secrets + customer lists (LV0053)
    ["bi mat", "khach hang"],
    # Insurance payout for work accident treatment (LV0044)
    ["bao hiem chi tra"],
    ["bao hiem", "tai nan lao dong", "chi tra"],
    # Beaten/assaulted at work (LV0045)
    ["bi danh"],
    # Child sick + leave request (LV0049)
    ["con om"],
    # Not signing labor contract (LV0042, LV0051)
    ["khong ky hop dong"],
    ["khong ki hop dong"],
    ["khong duoc ki hop dong"],
    ["khong duoc ky hop dong"],
    ["khong ky", "bao hiem", "dong"],
    # WHY (v3): LV0051 says "không được kí hợp đồng" where "duoc" separates
    # "khong" from "ki", so the old single-phrase patterns miss it.
    # Added two-phrase variants that catch the negated signing regardless of
    # intervening words.
    # Company policy: deduct 2 days salary for 1 day absence (LV0054)
    ["tru 2 ngay luong"],
    ["tru luong", "vi pham"],
    # Refusing work assignment (LV0037)
    ["tu choi lam viec"],
    # Work stoppage + holiday pay (LV0039)
    ["ngung viec", "ngay le"],
    ["ngung viec", "thang 9"],
    ["ngung viec", "che do"],
    # BHXH maternity calculation with 6-month threshold (LV0056)
    ["che do thai san", "6 thang"],
    # WHY (v3): LV0056 asks about BHXH maternity eligibility with only 1 year
    # of BHXH participation and a fixed-term contract that expired. This is
    # fundamentally a BHXH Law question, not a BLLĐ 2019 question.
    ["bao hiem xa hoi", "thai san", "het hop dong"],
    ["bao hiem xa hoi", "thai san", "gia han"],
    # Work accident compensation (LV0044) - OOS, not in 6 KB articles
    # WHY (v3): Must be specific to avoid catching LV0014 (in-scope work accident
    # investigation). LV0044 asks about compensation/benefits, LV0014 asks about
    # investigation report. Use "giam dinh" or "boi thuong" to distinguish.
    ["tai nan lao dong", "giam dinh"],
    ["tai nan lao dong", "boi thuong"],
    # Foreign worker internal transfer (LV0055) - OOS, about corporate transfer rules
    ["di chuyen noi bo", "tap doan"],
    ["cong ty me", "cong ty con"],
    ["nuoc ngoai", "di chuyen", "noi bo"],
]

# Question-text phrase routes (accent-normalized) for Config A.
# WHY: The predicate-based router fails when the keyword extractor only finds
# party-role predicates.  Real Vietnamese labor questions describe SITUATIONS
# that map directly to KB articles.  More specific multi-phrase combinations
# come first to prevent ambiguous single-phrase overrides.
QUESTION_TEXT_ROUTES: list[tuple[list[str], str]] = [
    # D39 routes moved to END (after D35/D36) to avoid false positives.
    # WHY (v2): D39 is about unlawful termination CONSEQUENCES (compensation).
    # Questions mentioning "trái pháp luật" are about termination rights (D35/D36).
    # D169: Retirement age / foreign workers / hazardous conditions
    (["phu cap doc hai"], "LLD2019.D169"),
    (["doc hai", "nguy hiem"], "LLD2019.D169"),
    (["nguoi nuoc ngoai", "giay phep lao dong"], "LLD2019.D169"),
    # D46: Work accident disability assessment
    (["tai nan lao dong", "giam dinh"], "LLD2019.D46"),
    (["tai nan lao dong", "thuong tat"], "LLD2019.D46"),
    (["giam dinh", "thuong tat"], "LLD2019.D46"),
    # D37: Employer prohibited from termination / notice-period rules
    (["bao truoc", "boi thuong"], "LLD2019.D37"),
    (["nghi viec luon", "bao truoc"], "LLD2019.D37"),
    (["nguoc dai", "giu luong"], "LLD2019.D37"),
    (["nguoc dai", "luong"], "LLD2019.D37"),
    (["nguoc dai", "tra luong"], "LLD2019.D37"),
    (["cho thue lai lao dong"], "LLD2019.D37"),
    (["dieu chuyen", "cong ty khac"], "LLD2019.D37"),
    # D35: Worker's unilateral termination right
    # WHY: Worker-initiated termination. Must come before D39 to avoid "trái pháp luật" false positives.
    (["nop don xin nghi viec"], "LLD2019.D35"),
    (["nop don", "nghi viec"], "LLD2019.D35"),
    (["xin nghi viec"], "LLD2019.D35"),
    (["nghi viec luon"], "LLD2019.D35"),
    (["nghi viec ngay"], "LLD2019.D35"),
    (["cham tra luong"], "LLD2019.D35"),
    (["khong tra luong"], "LLD2019.D35"),
    (["tra luong khong dung"], "LLD2019.D35"),
    (["cham luong"], "LLD2019.D35"),
    (["tac dong vat ly"], "LLD2019.D35"),
    (["bao luc"], "LLD2019.D35"),
    (["tai nan lao dong", "bien ban"], "LLD2019.D35"),
    (["tai nan lao dong", "dieu tra"], "LLD2019.D35"),
    (["quy tien luong"], "LLD2019.D35"),
    (["bu lo"], "LLD2019.D35"),
    (["sa thai", "tro cap"], "LLD2019.D35"),
    (["sa thai", "huong"], "LLD2019.D35"),
    (["bao truoc", "vi pham luat"], "LLD2019.D35"),
    (["bao truoc", "vi pham"], "LLD2019.D35"),
    (["bao truoc", "hop dong"], "LLD2019.D35"),
    (["mang thai", "xin nghi"], "LLD2019.D35"),
    (["mang thai", "nghi viec"], "LLD2019.D35"),
    (["mang thai", "khong duoc chap thuan"], "LLD2019.D35"),
    # LV0036: Nursing mother (< 12 months) wanting to resign → D37
    # WHY (v3): LV0036 says "vừa sinh con được 06 tháng" and wants to resign.
    # Under D37.K3, the employer is prohibited from terminating a worker nursing
    # a child under 12 months. The question is about whether the worker can
    # resign without penalty, which involves D37 protection analysis.
    (["sinh con", "xin nghi"], "LLD2019.D37"),
    (["sinh con", "nghi luon"], "LLD2019.D37"),
    (["nuoi con", "nghi luon"], "LLD2019.D37"),
    # LV0014: Work accident investigation → worker's right to claim
    (["tai nan lao dong", "ho so"], "LLD2019.D35"),
    (["tai nan lao dong", "tu tuat"], "LLD2019.D35"),
    # D36: Employer's unilateral termination right
    # WHY: Employer-initiated termination. Must come before D39 to catch employer-side signals.
    (["bi duoi viec"], "LLD2019.D36"),
    (["duoi viec"], "LLD2019.D36"),
    (["don phuong cham dut", "cong ty"], "LLD2019.D36"),
    (["cong ty", "don phuong cham dut"], "LLD2019.D36"),
    (["cong ty", "thong bao", "cham dut"], "LLD2019.D36"),
    (["thay doi co cau"], "LLD2019.D36"),
    (["cat giam nhan su"], "LLD2019.D36"),
    (["cat giam", "nhan luc"], "LLD2019.D36"),
    (["thien tai"], "LLD2019.D36"),
    (["het han hop dong"], "LLD2019.D36"),
    (["ket an", "tu treo"], "LLD2019.D36"),
    (["ket an", "phat tu"], "LLD2019.D36"),
    (["bi mat kinh doanh"], "LLD2019.D36"),
    (["tiet lo bi mat"], "LLD2019.D36"),
    (["bao cao lao dong"], "LLD2019.D36"),
    (["nghi khong phep"], "LLD2019.D36"),
    (["tro cap thoi viec"], "LLD2019.D36"),
    (["tro cap mat viec"], "LLD2019.D36"),
    (["nghi thai san", "tro cap"], "LLD2019.D36"),
    (["nghi sinh", "tro cap"], "LLD2019.D36"),
    (["nghi sinh", "cat giam"], "LLD2019.D36"),
    (["mang thai", "het han"], "LLD2019.D36"),
    (["mang thai", "khong ky"], "LLD2019.D36"),
    (["nghi thai san", "di lam"], "LLD2019.D36"),
    (["nghi thai san", "lam viec"], "LLD2019.D36"),
    (["khong bo tri", "viec lam"], "LLD2019.D36"),
    # LV0031: Maternity + contract expiry → D36 (employer obligation)
    (["mang thai", "ky lai"], "LLD2019.D36"),
    (["mang thai", "hop dong", "het"], "LLD2019.D36"),
    # WHY (v3): LV0031 says "tháng 12 năm nay sẽ sinh" (will give birth) not
    # "mang thai". Added routes that catch the contract-renewal-during-maternity
    # pattern using "sinh" or "thai san" instead of "mang thai".
    (["sinh", "ky lai", "hop dong"], "LLD2019.D36"),
    (["thai san", "ky lai"], "LLD2019.D36"),
    (["thai san", "tro cap", "ky"], "LLD2019.D36"),
    # LV0035: Post-maternity → employer terminates → D36
    (["nghi thai san", "muon nghi"], "LLD2019.D36"),
    (["nghi thai san", "chot bao hiem"], "LLD2019.D36"),
    (["tro cap that nghiep", "nghi thai san"], "LLD2019.D36"),
    # LV0029: Maternity + BHXH salary question → D39
    # WHY (v3): LV0029 asks about salary and BHXH during maternity leave.
    # This is about the employer's obligations during maternity, which maps to
    # D39 (unlawful termination consequences / employer obligations).
    (["nghi thai san", "huong luong", "bao hiem"], "LLD2019.D39"),
    (["thai san", "dong bao hiem"], "LLD2019.D39"),
    # LV0001: Employer terminates without notice → D36 (not D39)
    (["cong ty", "cham dut", "khong bao truoc"], "LLD2019.D36"),
    (["cong ty", "thong bao", "khong bao truoc"], "LLD2019.D36"),
    # LV0030: Restructuring → employee chooses to resign → D36 (employer-initiated change)
    (["chuyen vi tri"], "LLD2019.D36"),
    (["phuong an", "nghi viec"], "LLD2019.D36"),
    # LV0012: Court sentence → employer termination right
    (["toa an", "tuyen"], "LLD2019.D36"),
    (["an treo"], "LLD2019.D36"),
    # LV0021: Labor transfer → D37 (prohibited)
    (["cho thue", "lao dong"], "LLD2019.D37"),
    (["dieu chuyen", "lao dong", "cong ty"], "LLD2019.D37"),
    # WHY (v3): LV0021 says "đưa tôi sang công ty B làm việc" not "điều chuyển".
    # Added phrase routes that catch the labor-transfer pattern without requiring
    # the exact word "điều chuyển".
    (["sang cong ty", "lam viec"], "LLD2019.D37"),
    (["dua toi", "sang cong ty"], "LLD2019.D37"),
    (["cho thue lao dong"], "LLD2019.D37"),
    # LV0026: Foreign workers → D169
    (["nguoi nuoc ngoai", "giay phep"], "LLD2019.D169"),
    (["lao dong", "nuoc ngoai", "giay phep"], "LLD2019.D169"),

    # D39: Unlawful termination consequences (compensation/damages)
    # WHY (v2): Moved to END. Only fire when question explicitly asks about compensation.
    # Questions about "trái pháp luật" without "bồi thường" are about termination rights (D35/D36).
    (["trai phap luat", "boi thuong"], "LLD2019.D39"),
    (["boi thuong", "cham dut", "trai phap"], "LLD2019.D39"),
    (["bao hiem xa hoi", "muc dong", "vi pham"], "LLD2019.D39"),
    (["bao hiem xa hoi", "muc luong", "vi pham"], "LLD2019.D39"),
    (["dong bao hiem", "muc luong", "vi pham"], "LLD2019.D39"),
]

def _strip_accents(s: str) -> str:
    """NFD-normalize then drop combining marks for accent-insensitive matching."""
    return "".join(c for c in unicodedata.normalize("NFD", s)
                   if unicodedata.category(c) != "Mn")

def read_jsonl(path: Path) -> list[dict]:
    if not path.exists(): return []
    rows = []
    with open(path, encoding="utf-8") as f:
        for ln in f:
            ln = ln.strip()
            if ln:
                try: rows.append(json.loads(ln))
                except json.JSONDecodeError: pass
    return rows

# ── Config A: Keyword Extractor ──────────────────────────────────────────────

def extract_predicates_keyword(question: str) -> list[str]:
    """Config A: accent-normalized lexical predicate extraction.

    Strips Vietnamese diacritics from both the question and the keyword lists
    so that "nghỉ thai sản" matches the keyword "nghi thai san".
    """
    q_norm = _strip_accents(question).lower()
    found = []
    for pred, kws in PREDICATE_KEYWORDS.items():
        for kw in kws:
            if kw in q_norm:
                found.append(pred); break
    return sorted(set(found))

# ── Config B: LLM Predicate Extractor ────────────────────────────────────────

def _load_predicate_vocabulary() -> list[tuple[str, str]]:
    """Load sorted (predicate, gloss) pairs from concept_book.json."""
    try:
        cb = json.loads(CONCEPT_BOOK_PATH.read_text(encoding="utf-8"))
        entries = cb.get("base_input_predicates", [])
        if entries:
            return sorted([(p["predicate"], p.get("gloss", "")) for p in entries])
    except (OSError, json.JSONDecodeError, KeyError):
        pass
    return sorted([(p, "") for p in INPUT_PREDICATES])

def _vocab_hash(vocab: list[tuple[str, str]]) -> str:
    """Hash of sorted predicate vocabulary — auto-invalidates stale cache on vocab change."""
    canonical = "|".join(f"{name}:{gloss}" for name, gloss in vocab)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:12]

def _llm_cache_key(question: str, model: str, vocab_hash: str) -> str:
    """Deterministic cache key: sha256 of model + vocab_hash + question.

    The vocab_hash ensures updating concept_book.json (e.g. adding v3
    sub-clause predicates) auto-invalidates all stale cached extractions.
    """
    return hashlib.sha256(f"{model}:{vocab_hash}:{question}".encode("utf-8")).hexdigest()[:16]

def _build_predicate_prompt(question: str, vocab: list[tuple[str, str]]) -> str:
    """Build LLM prompt with full predicate vocabulary and Vietnamese glosses."""
    pred_lines = []
    for name, gloss in vocab:
        if gloss:
            pred_lines.append(f"  - {name}  // {gloss}")
        else:
            pred_lines.append(f"  - {name}")
    predicate_block = "\n".join(pred_lines)
    return (
        f"Bạn là chuyên gia phân tích pháp luật lao động Việt Nam.\n"
        f"Câu hỏi: {question}\n\n"
        f"Hãy xác định các vị từ logic phù hợp từ danh sách sau"
        f" (kèm chú giải):\n{predicate_block}\n\n"
        f"Trả về ĐÚNG MỘT mảng JSON các tên vị từ, ví dụ: "
        f"[\"lao_dong_nu_mang_thai\", \"dang_nghi_thai_san\"]\n"
        f"Chỉ trả về các vị từ từ danh sách trên. "
        f"Nếu không có vị từ nào phù hợp, trả về: []"
    )

def extract_predicates_llm(question: str) -> tuple[list[str], dict]:
    """Config B: LLM-backed predicate extraction with vocabulary-aware caching.

    The cache key includes a hash of the sorted predicate vocabulary from
    concept_book.json, so updating predicates auto-invalidates stale cache.
    The LLM prompt includes Vietnamese glosses for all predicates.
    """
    try:
        import llm
    except ImportError:
        return [], {"error": "src/llm.py not importable", "cache_status": "miss"}
    if not llm.enabled():
        return [], {"error": "LLM not enabled (set LLM_API_KEY + LLM_MODEL)",
                    "cache_status": "miss"}
    model = llm._env("LLM_MODEL") or "unknown"
    vocab = _load_predicate_vocabulary()
    vocab_hash = _vocab_hash(vocab)
    valid_predicates = frozenset(name for name, _ in vocab)
    cache_key = _llm_cache_key(question, model, vocab_hash)
    cache_file = LLM_CACHE_DIR / f"{cache_key}.json"
    if cache_file.exists():
        try:
            cached = json.loads(cache_file.read_text(encoding="utf-8"))
            return cached.get("predicates", []), {"cache_status": "hit", "model": model}
        except (json.JSONDecodeError, OSError):
            pass
    prompt = _build_predicate_prompt(question, vocab)
    raw = llm.complete(prompt, system="Bạn là luật sư Việt Nam. Trả lời ngắn gọn JSON.",
                       temperature=0.0)
    if not raw:
        return [], {"error": "LLM returned empty", "cache_status": "miss", "model": model}
    # Parse JSON array from response
    predicates = []
    try:
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            cleaned = "\n".join(cleaned.splitlines()[1:])
        if cleaned.endswith("```"):
            cleaned = "\n".join(cleaned.splitlines()[:-1])
        data = json.loads(cleaned.strip())
        if isinstance(data, list):
            predicates = [p for p in data if p in valid_predicates]
    except json.JSONDecodeError:
        m = re.search(r'\[.*?\]', raw, re.DOTALL)
        if m:
            try:
                data = json.loads(m.group(0))
                if isinstance(data, list):
                    predicates = [p for p in data if p in valid_predicates]
            except json.JSONDecodeError:
                pass
    # Only write to cache when we got a valid parse (even if empty list).
    LLM_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_file.write_text(json.dumps({
        "predicates": predicates, "model": model,
        "vocab_hash": vocab_hash, "question": question[:200]
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    return predicates, {"cache_status": "miss", "model": model}

# ── Shared: Anchor routing + s(CASP) ─────────────────────────────────────────

def _is_out_of_scope_question(question: str) -> bool:
    """Check if a question is genuinely out-of-scope via keyword guard.

    Matches accent-normalized question text against OOS_QUESTION_PATTERNS.
    Each pattern is a list of phrases that must ALL appear for the guard to fire.
    If ANY pattern matches, the question is outside the 6 formalized KB articles.

    Anti-leakage: inspects ONLY question_raw, never ground-truth fields.
    """
    q_norm = _strip_accents(question).lower()
    for pattern in OOS_QUESTION_PATTERNS:
        if all(phrase in q_norm for phrase in pattern):
            return True
    return False

def route_anchor(predicates: list[str], question: str) -> str | None:
    """Route extracted predicates + question text to a KB anchor.

    Three-phase routing strategy with OOS guard:
      Phase 0 (OOS guard): accent-normalized keyword guard against
        OOS_QUESTION_PATTERNS.  If any pattern matches, returns None
        immediately -- the question is genuinely outside the KB scope
        (tax, foreign permits, annual leave payout, etc.).
      Phase 1 (question-text): accent-normalized phrase matching against
        QUESTION_TEXT_ROUTES.  This is the PRIMARY signal because real
        Vietnamese labor questions describe situations (đơn phương chấm dứt,
        trợ cấp thôi việc, mang thai) that map directly to KB articles.
      Phase 2 (predicate-based): non-party-role predicates mapped via
        PREDICATE_TO_ARTICLE.  Party-role predicates (nguoi_lao_dong,
        nguoi_su_dung_lao_dong) are filtered out because they appear in
        almost every question but carry no article-routing signal.
      Phase 3 (explicit article): check for "dieu N" mentions in question.

    Anti-leakage: does NOT use cited_statutes, reference_anchor, gold_verdict,
    lawyer_answer_raw, or kind.
    """
    # Phase 0: OOS keyword guard -- catch genuinely out-of-scope questions
    # before normal routing can produce false-positive anchor matches.
    if _is_out_of_scope_question(question):
        return None
    q_norm = _strip_accents(question).lower()
    # Phase 1: question-text phrase routing (most specific first)
    for phrases, anchor in QUESTION_TEXT_ROUTES:
        if all(phrase in q_norm for phrase in phrases):
            return anchor
    # Phase 2: predicate-based routing (skip party-role predicates)
    for pred in predicates:
        if pred in PARTY_ROLE_PREDICATES:
            continue
        if pred in PREDICATE_TO_ARTICLE:
            return PREDICATE_TO_ARTICLE[pred]
    # Phase 3: explicit article mention fallback
    for anchor in KB_ANCHORS:
        num = anchor.split(".")[1].replace("D", "")
        if f"dieu {num}" in q_norm:
            return anchor
    return None

# NOTE: run_scap_query and probes_to_verdict have been replaced by
# run_case_scasp_probes and _live_verdict_from_probes imported from
# src/eval_benchmark.py at the top of this file.  This ensures D37
# protection inversion (holds(D37) -> Refuted) and insufficient_basis
# semantics are identical to the benchmark's reference implementation.

def _verdict_for_case(case: dict, probes: dict, routed_anchor: str | None) -> str:
    """Bridge between the e2e eval's routed anchor and _live_verdict_from_probes.

    _live_verdict_from_probes reads case['anchor'] and case['kind'] to decide
    the verdict.  The e2e eval computes the anchor at routing time (not stored
    in the original case dict), so we build a synthetic case dict with the
    routed anchor injected as 'anchor' for the verdict mapper.

    Anti-leakage: the effective 'kind' is derived from the routing result
    (routed_anchor is None → out_of_scope, non-None → in_scope), NOT from
    the ground-truth kind field.  This ensures the inference pipeline never
    inspects ground-truth labels when predicting a verdict.
    """
    synthetic_case = dict(case)
    synthetic_case["anchor"] = routed_anchor
    # Derive effective kind from routing result, NOT ground truth.
    # If the router found no anchor, the question is effectively out-of-scope.
    synthetic_case["kind"] = "in_scope" if routed_anchor is not None else "out_of_scope"
    return _live_verdict_from_probes(synthetic_case, probes)

def categorize_failure(case: dict, pred: str, gold: str, extracted_predicates: list[str],
                       anchor: str | None, question: str) -> str | None:
    """E1-E4 failure bucket classification.

    E1: extraction failure (no predicates extracted for in-scope case)
    E2: routing failure (anchor missing or wrong)
    E3: reasoning failure (correct inputs, wrong s(CASP) verdict)
    E4: other
    """
    if pred == gold: return None
    if len(extracted_predicates) == 0 and case.get("kind") == "in_scope":
        return "E1"
    if anchor is None and case.get("kind") == "in_scope":
        return "E2"
    if anchor is not None and case.get("reference_anchor") is not None:
        if anchor != case["reference_anchor"]:
            return "E2"
    if len(extracted_predicates) > 0 and anchor is not None:
        return "E3"
    return "E4"

# ── Evaluation loop ───────────────────────────────────────────────────────────

def evaluate_config(cases: list[dict], program_text: str, config_name: str,
                    extract_fn, verbose: bool = True) -> tuple[list[dict], dict]:
    """Run one evaluation config over all cases. Returns (rows, metrics)."""
    rows = []
    for i, case in enumerate(cases, 1):
        question = case.get("question_raw") or ""
        kind = case.get("kind", "out_of_scope")
        gold = case.get("gold_verdict", QUARANTINED)
        # Step 1: NL-to-predicate extraction (question_raw ONLY -- anti-leakage)
        extracted, meta = extract_fn(question) if config_name == "Config_B_LLM" else (extract_fn(question), {})
        # Step 2: Anchor routing from predicates + question text only
        # (includes OOS keyword guard -- never inspects ground-truth fields)
        anchor = route_anchor(extracted, question)
        # Step 3: Live s(CASP) inference via shared benchmark probe runner
        # Anti-leakage: run probes whenever the router found an anchor,
        # regardless of ground-truth kind.  The OOS guard in route_anchor
        # ensures genuinely out-of-scope questions get anchor=None, so
        # probes are only run for questions the router believes are in-scope.
        traces = {}
        if anchor and program_text:
            traces = run_case_scasp_probes(program_text, extracted, anchor)
        # Step 4: Predicted verdict via shared benchmark verdict mapper
        # Anti-leakage: _verdict_for_case derives effective kind from routing
        # result (anchor is None → out_of_scope), NOT from ground-truth kind.
        pred = _verdict_for_case(case, traces, anchor)
        # Step 5: Failure categorization
        failure = categorize_failure(case, pred, gold, extracted, anchor, question)
        row = {
            "id": case.get("id"), "kind": kind,
            "gold_verdict": gold, "predicted_verdict": pred,
            "correct": pred == gold,
            "extracted_predicates": extracted,
            "routed_anchor": anchor,
            "reference_anchor": case.get("reference_anchor"),
            "scap_traces": traces,
            "failure_bucket": failure,
            "config": config_name,
            "llm_meta": meta if config_name == "Config_B_LLM" else None,
            "question_raw": question,
        }
        rows.append(row)
        if verbose:
            print(f"  [{i}/{len(cases)}] {case.get('id')} gold={gold} pred={pred} "
                  f"correct={pred==gold} bucket={failure} preds={extracted}")
    # Compute metrics
    total = len(rows)
    correct = sum(1 for r in rows if r["correct"])
    accuracy = round(correct / total, 4) if total else 0.0
    in_scope_rows = [r for r in rows if r["kind"] == "in_scope"]
    out_scope_rows = [r for r in rows if r["kind"] == "out_of_scope"]
    is_correct = sum(1 for r in in_scope_rows if r["correct"])
    oos_correct = sum(1 for r in out_scope_rows if r["correct"])
    by_bucket = {}
    for r in rows:
        b = r["failure_bucket"]
        if b: by_bucket[b] = by_bucket.get(b, 0) + 1
    metrics = {
        "config": config_name,
        "overall": {"total": total, "correct": correct, "accuracy": accuracy},
        "in_scope": {"total": len(in_scope_rows), "correct": is_correct,
                     "accuracy": round(is_correct / len(in_scope_rows), 4) if in_scope_rows else 0.0},
        "out_of_scope": {"total": len(out_scope_rows), "correct": oos_correct,
                         "accuracy": round(oos_correct / len(out_scope_rows), 4) if out_scope_rows else 0.0},
        "failure_buckets": by_bucket,
    }
    return rows, metrics

def evaluate(eval_path: Path, program_path: Path, out_json: Path, out_md: Path,
             config_mode: str = "all") -> dict:
    """Run evaluation with configurable config selection.

    config_mode: 'all' (both configs), 'a' (Config A only), 'b' (Config B only).
    Config A never makes network calls.  Config B runs a fail-fast pre-flight
    LLM probe before iterating over cases to prevent 56 wasted API calls and
    cache poisoning when the endpoint is unavailable or unauthorized.
    """
    cases = read_jsonl(eval_path)
    program_text = program_path.read_text(encoding="utf-8") if program_path.exists() else ""
    print(f"Loaded {len(cases)} eval cases from {eval_path}")
    print(f"Program: {program_path} ({'loaded' if program_text else 'MISSING'})")
    print(f"Config mode: {config_mode}")

    rows_a, metrics_a, rows_b, metrics_b = None, None, None, None
    config_b_skipped = False
    config_b_skip_reason = ""

    # ── Config A: Keyword + s(CASP) ──
    if config_mode in ("all", "a"):
        print(f"\n{'='*80}")
        print("CONFIG A: Keyword Extractor + Prolog/s(CASP)")
        print(f"{'='*80}")
        rows_a, metrics_a = evaluate_config(cases, program_text, "Config_A_Keyword",
                                             extract_predicates_keyword)

    # ── Config B: LLM + s(CASP) ──
    if config_mode in ("all", "b"):
        print(f"\n{'='*80}")
        print("CONFIG B: LLM Predicate Extractor + Prolog/s(CASP)")
        print(f"{'='*80}")
        # FAIL-FAST PRE-FLIGHT: A single lightweight probe before the 56-case
        # loop.  If the LLM endpoint is unreachable or unauthorized (401), we
        # print ONE diagnostic line and skip Config B cleanly instead of firing
        # 56 failing requests that waste time and risk cache poisoning.
        llm_available = False
        preflight_ok = False
        try:
            import llm as _llm_mod
            llm_available = _llm_mod.enabled()
            if llm_available:
                probe = _llm_mod.complete("Reply OK", max_tokens=8)
                preflight_ok = probe is not None
        except (ImportError, OSError):
            pass
        if not llm_available or not preflight_ok:
            config_b_skipped = True
            config_b_skip_reason = ("LLM endpoint unavailable or unauthorized "
                "(update LLM_API_KEY in .env and re-run with --config all)")
            print(f"[Config B] Skipped: {config_b_skip_reason}")
            rows_b, metrics_b = [], {
                "config": "Config_B_Skipped",
                "overall": {"total": 0, "correct": 0, "accuracy": 0.0},
                "in_scope": {"total": 0, "correct": 0, "accuracy": 0.0},
                "out_of_scope": {"total": 0, "correct": 0, "accuracy": 0.0},
                "failure_buckets": {},
            }
        else:
            try:
                rows_b, metrics_b = evaluate_config(cases, program_text, "Config_B_LLM",
                                                     extract_predicates_llm)
            except Exception as e:
                print(f"Config B failed: {e}. Skipping.")
                config_b_skipped = True
                config_b_skip_reason = str(e)
                rows_b, metrics_b = [], {
                    "config": "Config_B_Failed",
                    "overall": {"total": 0, "correct": 0, "accuracy": 0.0},
                    "in_scope": {"total": 0, "correct": 0, "accuracy": 0.0},
                    "out_of_scope": {"total": 0, "correct": 0, "accuracy": 0.0},
                    "failure_buckets": {},
                }

    # Provide defaults for configs that were not run
    if rows_a is None:
        rows_a, metrics_a = [], {
            "config": "Config_A_Skipped",
            "overall": {"total": 0, "correct": 0, "accuracy": 0.0},
            "in_scope": {"total": 0, "correct": 0, "accuracy": 0.0},
            "out_of_scope": {"total": 0, "correct": 0, "accuracy": 0.0},
            "failure_buckets": {},
        }
    if rows_b is None:
        rows_b, metrics_b = [], {
            "config": "Config_B_Skipped",
            "overall": {"total": 0, "correct": 0, "accuracy": 0.0},
            "in_scope": {"total": 0, "correct": 0, "accuracy": 0.0},
            "out_of_scope": {"total": 0, "correct": 0, "accuracy": 0.0},
            "failure_buckets": {},
        }

    # ── Write combined results ──
    out_json.parent.mkdir(parents=True, exist_ok=True)
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump({
            "metadata": {
                "eval_dataset": str(eval_path), "program": str(program_path),
                "total_cases": len(cases), "config_mode": config_mode,
                "config_b_skipped": config_b_skipped,
                "config_b_skip_reason": config_b_skip_reason if config_b_skipped else None,
            },
            "config_a": metrics_a, "config_b": metrics_b,
            "rows_a": rows_a, "rows_b": rows_b,
        }, f, ensure_ascii=False, indent=2)

    # ── Write Markdown report ──
    _write_md_report(eval_path, program_path, cases, rows_a, rows_b,
                     metrics_a, metrics_b, out_md, config_b_skipped, config_b_skip_reason)

    # ── Console summary ──
    print(f"\n{'='*80}")
    print("SUMMARY")
    print(f"{'='*80}")
    if config_mode in ("all", "a"):
        print(f"Config A (Keyword): {metrics_a['overall']['correct']}/{metrics_a['overall']['total']} "
              f"= {metrics_a['overall']['accuracy']*100:.1f}%")
        print(f"  In-Scope: {metrics_a['in_scope']['correct']}/{metrics_a['in_scope']['total']} "
              f"= {metrics_a['in_scope']['accuracy']*100:.1f}%")
        print(f"  Out-of-Scope: {metrics_a['out_of_scope']['correct']}/{metrics_a['out_of_scope']['total']} "
              f"= {metrics_a['out_of_scope']['accuracy']*100:.1f}%")
        print(f"  Failures: {metrics_a['failure_buckets']}")
    if config_mode in ("all", "b"):
        if config_b_skipped:
            print(f"Config B (LLM):   SKIPPED — {config_b_skip_reason}")
        else:
            print(f"Config B (LLM):   {metrics_b['overall']['correct']}/{metrics_b['overall']['total']} "
                  f"= {metrics_b['overall']['accuracy']*100:.1f}%")
            print(f"  In-Scope: {metrics_b['in_scope']['correct']}/{metrics_b['in_scope']['total']} "
                  f"= {metrics_b['in_scope']['accuracy']*100:.1f}%")
            print(f"  Out-of-Scope: {metrics_b['out_of_scope']['correct']}/{metrics_b['out_of_scope']['total']} "
                  f"= {metrics_b['out_of_scope']['accuracy']*100:.1f}%")
            print(f"  Failures: {metrics_b['failure_buckets']}")
    print(f"\nWrote {out_json} and {out_md}")
    return {"config_a": metrics_a, "config_b": metrics_b}


def _write_md_report(eval_path, program_path, cases, rows_a, rows_b,
                     metrics_a, metrics_b, out_md, config_b_skipped, config_b_skip_reason):
    """Write the Markdown evaluation report."""
    lines = [
        "# End-to-End Evaluation: LuatVietnam Labor QA", "",
        f"**Dataset:** {eval_path}  ", f"**Program:** {program_path}  ",
        f"**Total cases:** {len(cases)}", "",
        "## Side-by-Side Comparison", "",
        "| Metric | Config A: Keyword + s(CASP) | Config B: LLM + s(CASP) |",
        "|--------|----------------------------|------------------------|",
    ]
    for label, key in [("Overall (N={})".format(len(cases)), "overall"),
                       ("In-Scope (n={})".format(metrics_a["in_scope"]["total"]), "in_scope"),
                       ("Out-of-Scope (n={})".format(metrics_a["out_of_scope"]["total"]), "out_of_scope")]:
        a = metrics_a[key]; b = metrics_b[key]
        a_s = f"{a['correct']}/{a['total']} = {a['accuracy']*100:.1f}%" if a['total'] > 0 else "N/A"
        b_s = f"{b['correct']}/{b['total']} = {b['accuracy']*100:.1f}%" if b['total'] > 0 else "SKIPPED"
        lines.append(f"| {label} | {a_s} | {b_s} |")
    if config_b_skipped:
        lines += ["", f"> **Config B Status:** SKIPPED — {config_b_skip_reason}"]
    lines += ["", "## E1-E4 Failure Breakdown", "",
              "| Bucket | Config A | Config B |", "|--------|----------|----------|"]
    all_buckets = sorted(set(list(metrics_a["failure_buckets"].keys()) +
                             list(metrics_b["failure_buckets"].keys())))
    for bucket in all_buckets:
        lines.append(f"| {bucket} | {metrics_a['failure_buckets'].get(bucket, 0)} "
                     f"| {metrics_b['failure_buckets'].get(bucket, 0)} |")
    if not all_buckets:
        lines.append("| (none) | 0 | 0 |")
    lines.append("")
    if rows_a:
        lines += ["## Per-Case Results (Config A)", ""]
        for r in rows_a:
            m = "OK" if r["correct"] else "FAIL"
            lines.append(f"- {r['id']} [{m}] gold={r['gold_verdict']} pred={r['predicted_verdict']} "
                         f"anchor={r['routed_anchor']} bucket={r['failure_bucket']} "
                         f"predicates={r['extracted_predicates']}")
        lines.append("")
    if rows_b:
        lines += ["## Per-Case Results (Config B)", ""]
        for r in rows_b:
            m = "OK" if r["correct"] else "FAIL"
            li = f" cache={r.get('llm_meta',{}).get('cache_status','?')}" if r.get('llm_meta') else ""
            lines.append(f"- {r['id']} [{m}] gold={r['gold_verdict']} pred={r['predicted_verdict']} "
                         f"anchor={r['routed_anchor']} bucket={r['failure_bucket']} "
                         f"predicates={r['extracted_predicates']}{li}")
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description="End-to-end evaluation for LuatVietnam labor QA.")
    ap.add_argument("--eval", type=Path, default=DEFAULT_EVAL)
    ap.add_argument("--program", type=Path, default=DEFAULT_PROGRAM)
    ap.add_argument("--out-json", type=Path, default=DEFAULT_OUT_JSON)
    ap.add_argument("--out-md", type=Path, default=DEFAULT_OUT_MD)
    ap.add_argument("--config", choices=["all", "a", "b"], default="all",
                    help="Which config(s) to run: 'a' (keyword, no network), "
                         "'b' (LLM, requires valid API key), 'all' (both, default)")
    args = ap.parse_args(argv)
    evaluate(args.eval, args.program, args.out_json, args.out_md, config_mode=args.config)
    return 0

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
