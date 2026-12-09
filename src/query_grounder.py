"""Structured, paraphrase-resilient grounding for Inheritance Law (BLDS2015 Part IV).

Unlike the previous verbatim-substring gloss matcher, this module maps Vietnamese
surface paraphrases to a fixed set of *inheritance concepts*, each of which names
the canonical s(CASP) head atom, the premise facts to assert, and the nested
exception predicate that can defeat / rescue it. It never inspects a gold article
id, gold verdict, or rationale field -- only the question text may enter.

Two orthogonal gates are kept separate:

* scope/topic routing -- out-of-scope queries (labor-law, or Civil Code articles
  outside 609-662) yield ``scope="out_of_scope"`` and no verdict;
* premise-sufficiency gating -- an in-scope concept whose required body premises
  are absent from the question yields ``sufficient=False`` -> "chua_du_can_cu".
"""
from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import parse

ENTITY = "p1"

_ATOMS = {
    "lap_di_chuc": "ca_nhan_co_quyen_lap_di_chuc_d_dinh_doat_tai_san_c_a_minh",
    "tu_choi_di_san": "nguoi_thua_ke_co_quyen_tu_choi_nhan_di_san",
    "di_chuc_hieu_luc": "di_chuc_co_hieu_luc_tu_thoi_di_m_m_thua_ke",
    "d621_cam_huong_k1c": "nguoi_bi_ket_an_ve_hanh_vi_co_y_xam_pham_tinh_mang_nguoi_thua_ke_khac_nham_hu_ng_mot_phan_hoac_toan_bo_phan_di_san_ma_nguoi_thua_ke_do_co_quyen_hu_ng_thi_khong_duoc_quyen_hu_ng_di_san",
    "d621_ngoai_le_k2": "nhung_nguoi_quy_dinh_tai_khoan_1_dieu_nay_duoc_hu_ng_di_san",
    "d644_hai_phan_ba": "nguoi_thuoc_dien_quy_dinh_duoc_hu_ng_phan_di_san_bang_hai_phan_ba_suat_c_a_mot_nguoi_thua_ke_theo_phap_luat_neu_di_san_duoc_chia_theo_phap_luat",
    "d644_khong_ap_dung": "quy_dinh_tai_khoan_1_dieu_644_khong_ap_dung_doi_voi_nguoi_do",
    "d651_hang_mot": "x_thuoc_hang_thua_ke_thu_nhat",
    "d651_hang_hai": "nguoi_duoc_xet_thuoc_hang_thua_ke_thu_hai_c_a_nguoi_chet",
    "d652_the_vi": "chau_duoc_hu_ng_phan_di_san_ma_cha_hoac_me_c_a_chau_duoc_hu_ng_neu_con_song",
    "d623_thoi_hieu_30": "thoi_hieu_d_nguoi_thua_ke_yeu_cau_chia_di_san_la_30_nam_k_tu_thoi_di_m_m_thua_ke",
}

_EXC_D644 = "exception_blds2015_d644_k2_e1"
_EXC_D621 = "exception_blds2015_d621_k2_ex1"

_CONCEPTS = [
    {
        "key": "d621_cam_huong_k1c",
        "role": "disqualification",
        "article": "D621",
        "head": _ATOMS["d621_cam_huong_k1c"],
        "topic": [
            ["xam pham tinh mang nguoi thua ke khac", "danh chet nguoi thua ke khac",
             "giet nguoi thua ke khac", "ket an co y xam pham tinh mang nguoi thua ke khac"],
        ],
        "premises": [
            ("nguoi_do_bi_ket_an_ve_hanh_vi_co_y_xam_pham_tinh_mang_nguoi_thua_ke_khac",
             ["xam pham tinh mang nguoi thua ke khac", "danh chet nguoi thua ke khac",
              "giet nguoi thua ke khac", "ket an co y xam pham tinh mang nguoi thua ke khac"], True),
            ("hanh_vi_do_nham_hu_ng_mot_phan_hoac_toan_bo_phan_di_san_ma_nguoi_thua_ke_do_co_quyen_hu_ng",
             ["nham huong di san", "deo tranh di san", "de tranh di san", "nham huong", "tranh di san"], True),
        ],
        "exception_atom": _EXC_D621,
        "exception_premises": [
            ("nguoi_d_lai_di_san_da_biet_hanh_vi_c_a_nhung_nguoi_do",
             ["da biet hanh vi", "biet chuyen", "biet hanh vi", "da biet"], True),
            ("nguoi_d_lai_di_san_van_cho_nhung_nguoi_do_hu_ng_di_san_theo_di_chuc",
             ["van cho huong theo di chuc", "van de lai tai san theo di chuc",
              "van cho huong di san theo di chuc", "van cho huong",
              "van de lai tai san"], True),
        ],
    },
    {
        "key": "d621_cam_huong_k1a_missing",
        "role": "disqualification",
        "article": "D621",
        "head": None,
        "topic": [
            ["xam pham tinh mang nguoi de lai di san", "kim chet nguoi de lai di san",
             "giet nguoi de lai di san", "ket an co y xam pham tinh mang nguoi de lai di san"],
        ],
        "premises": [],
        "reason": "kb_thieu_quy_tac_d621_k1a",
    },
    {
        "key": "d644_hai_phan_ba",
        "role": "entitlement",
        "article": "D644",
        "head": _ATOMS["d644_hai_phan_ba"],
        "topic": [
            ["phan di san toi thieu", "hai phan ba suat", "2/3 suat", "phan toi thieu",
             "khong phu thuoc noi dung di chuc", "khong duoc nguoi lap di chuc cho huong"],
        ],
        "premises": [
            ("nguoi_do_thuoc_nhung_nguoi_duoc_quy_dinh_tai_khoan_1_dieu_644",
             ["con chua thanh nien", "con thanh nien ma khong co kha nang lao dong",
              "cha me", "vo chong", "thuoc dien quy dinh tai khoan 1 dieu 644",
              "nguoi thua ke khong phu thuoc noi dung di chuc"], True),
            ("nguoi_lap_di_chuc_khong_cho_nguoi_do_hu_ng_di_san_hoac_ch_cho_nguoi_do_hu_ng_phan_di_san_it_hon_hai_phan_ba_suat_c_a_mot_nguoi_thua_ke_theo_phap_luat_neu_di_san_duoc_chia_theo_phap_luat",
             ["khong duoc nguoi lap di chuc cho huong", "khong cho huong di san",
              "cho huong it hon hai phan ba suat", "khong duoc cho huong",
              "nguoi lap di chuc khong cho huong", "khong phu thuoc noi dung di chuc",
              "nguoi thua ke khong phu thuoc noi dung di chuc"], True),
        ],
        "exception_atom": _EXC_D644,
        "exception_premises": [
            ("nguoi_do_tu_choi_nhan_di_san_theo_quy_dinh_tai_dieu_620",
             ["tu choi nhan di san", "da tu choi nhan di san", "tu choi di san"], True),
            ("nguoi_do_la_nguoi_khong_co_quyen_hu_ng_di_san_theo_quy_dinh_tai_khoan_1_dieu_621",
             ["mat quyen huong di san", "khong co quyen huong di san theo dieu 621",
              "bi mat quyen huong di san", "khong duoc quyen huong di san"], True),
        ],
    },
    {
        "key": "d652_the_vi",
        "role": "entitlement",
        "article": "D652",
        "head": _ATOMS["d652_the_vi"],
        "topic": [
            ["chet truoc nguoi de lai di san", "chet truoc hoac cung thoi diem",
             "con cua nguoi de lai di san chet truoc", "chet cung thoi diem voi nguoi de lai di san"],
        ],
        "premises": [
            ("con_c_a_nguoi_d_lai_di_san_chet_truoc_hoac_cung_mot_thoi_di_m_voi_nguoi_d_lai_di_san",
             ["chet truoc nguoi de lai di san", "chet truoc hoac cung thoi diem",
              "con cua nguoi de lai di san chet truoc", "chet cung thoi diem voi nguoi de lai di san"], True),
        ],
    },
    {
        "key": "d652_the_vi_bi_bac",
        "role": "negative_entitlement",
        "article": "D652",
        "head": _ATOMS["d652_the_vi"],
        "topic": [
            ["con cua nguoi de lai di san con song", "con con song tai thoi diem mo thua ke",
             "con van con song", "van con song", "nguoi de lai di san con song"],
        ],
        "premises": [],
    },
    {
        "key": "d651_vo_hang_mot",
        "role": "entitlement",
        "article": "D651",
        "head": _ATOMS["d651_hang_mot"],
        "topic": [["vo cua nguoi chet", "vo thuoc hang thua ke thu nhat"]],
        "premises": [
            ("x_la_vo_c_a_nguoi_chet", ["vo cua nguoi chet", "la vo", "vo"], True),
        ],
    },
    {
        "key": "d651_chau_hang_hai",
        "role": "entitlement",
        "article": "D651",
        "head": _ATOMS["d651_hang_hai"],
        "topic": [["chau ruot", "chau thuoc hang thua ke thu hai"]],
        "premises": [
            ("nguoi_duoc_xet_la_chau_ruot_c_a_nguoi_chet", ["chau ruot", "la chau"], True),
            ("nguoi_chet_la_ong_noi_c_a_nguoi_duoc_xet",
             ["ong noi", "ba noi", "ong ngoai", "ba ngoai"], True),
        ],
    },
    {
        "key": "lap_di_chuc",
        "role": "entitlement",
        "article": "D609",
        "head": _ATOMS["lap_di_chuc"],
        "topic": [["co quyen lap di chuc", "quyen lap di chuc", "duoc lap di chuc", "duoc phep lap di chuc"]],
        "premises": [
            ("ch_th_la_ca_nhan", ["ca nhan", "la ca nhan"], True),
        ],
    },
    {
        "key": "tu_choi_di_san",
        "role": "entitlement",
        "article": "D620",
        "head": _ATOMS["tu_choi_di_san"],
        "topic": [["quyen tu choi nhan di san", "tu choi nhan di san", "duoc tu choi nhan di san"]],
        "premises": [
            ("viec_tu_choi_khong_nham_tron_tranh_viec_thuc_hien_nghia_vu_tai_san_c_a_minh_doi_voi_nguoi_khac",
             ["khong nham tron tranh", "tu choi nhan di san", "nguoi thua ke co quyen tu choi"], True),
        ],
    },
    {
        "key": "di_chuc_hieu_luc",
        "role": "entitlement",
        "article": "D643",
        "head": _ATOMS["di_chuc_hieu_luc"],
        "topic": [["co hieu luc", "hieu luc"], ["mo thua ke", "thoi diem mo thua ke"]],
        "premises": [
            ("co_di_chuc", ["co di chuc", "di chuc"], True),
            ("thoi_di_m_m_thua_ke_da_bat_dau", ["thoi diem mo thua ke", "mo thua ke"], True),
        ],
    },
    {
        "key": "d623_thoi_hieu_thieu",
        "role": "entitlement",
        "article": "D623",
        "head": _ATOMS["d623_thoi_hieu_30"],
        "topic": [["yeu cau chia di san", "con duoc yeu cau chia di san", "thoi hieu yeu cau chia di san"]],
        "premises": [
            ("di_san_la_bat_dong_san", ["bat dong san"], True),
            ("di_san_la_dong_san", ["dong san"], True),
        ],
    },
]

_OOS_MARKERS = (
    "lao dong", "hop dong lao dong", "hdld", "don phuong cham dut", "cham dut hop dong",
    "thue", "bao hiem xa hoi", "bhxh", "cho thue lai lao dong", "quay roi tinh duc",
)

_INHERITANCE_ARTICLES = (609, 662)


def _norm(s):
    s = unicodedata.normalize("NFD", s or "")
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return s.lower().replace("\u0111", "d").replace("\u0110", "D")


def load_canonical_predicates(jsonl_path):
    """Return {atom_name: {head_gloss, body_atoms, body_glosses, ...}} (diagnostics)."""
    preds = {}
    for r in parse.read_jsonl(jsonl_path):
        head = r["head_atom"]
        if head not in preds:
            preds[head] = {
                "head_args": r["head_args"],
                "body_atoms": r["body_atoms"],
                "body_args": r["body_args"],
                "head_gloss": r["head_gloss"],
                "body_glosses": r["body_glosses"],
                "unit": r["unit"],
                "is_exception": r["is_exception"],
                "exception_of": r["exception_of"],
            }
    return preds


def load_rules_for_routing(jsonl_path):
    mapping = {}
    for r in parse.read_jsonl(jsonl_path):
        unit = r["unit"]
        m = re.search(r"\.D(\d+)", unit)
        if m:
            mapping[unit] = "D" + m.group(1)
    return mapping


def _detect_out_of_scope(q_norm):
    """Return (is_oos, reason): non-inheritance topics and article-number bounds."""
    if any(m in q_norm for m in _OOS_MARKERS):
        return True, "ngoai_pham_vi_luat_lao_dong"
    m = re.search(r"dieu[ ]+(\d+)", q_norm)
    if m:
        n = int(m.group(1))
        if n > 662:
            return True, "dieu_khong_ton_tai"
        if n < _INHERITANCE_ARTICLES[0]:
            return True, "dieu_ngoai_phan_quy_dinh_thua_ke"
    return False, ""


def _concept_matches(concept, q_norm):
    """Topic routing: every phrase-group must be satisfied by the question."""
    for group in concept["topic"]:
        if not any(p in q_norm for p in group):
            return False
    return True


def _ground_premises(premises, q_norm):
    """Return (asserted_atoms, missing_required_atoms)."""
    asserted, missing = [], []
    for atom, triggers, required in premises:
        if any(t in q_norm for t in triggers):
            asserted.append(atom)
        elif required:
            missing.append(atom)
    return asserted, missing


def ground_question(question, preds=None, unit_to_article=None):
    """Ground a question into a canonical inheritance concept and its facts.

    ``preds`` / ``unit_to_article`` are accepted for API compatibility and used
    only to validate emitted head atoms (never for verdicts).
    """
    q_norm = _norm(question)

    is_oos, oos_reason = _detect_out_of_scope(q_norm)
    if is_oos:
        return {
            "question": question, "scope": "out_of_scope", "concept": None,
            "article": None, "unit": None, "role": None, "head": None,
            "facts": [], "exception_atom": None, "exception_facts": [],
            "sufficient": False, "reason": oos_reason, "grounding_ok": False,
        }

    chosen = None
    for concept in _CONCEPTS:
        if _concept_matches(concept, q_norm):
            chosen = concept
            break

    if chosen is None:
        return {
            "question": question, "scope": "in_scope", "concept": None,
            "article": None, "unit": None, "role": None, "head": None,
            "facts": [], "exception_atom": None, "exception_facts": [],
            "sufficient": False, "reason": "khong_co_vi_tu_thua_ke_hop_le",
            "grounding_ok": False,
        }

    facts, missing = _ground_premises(chosen.get("premises", []), q_norm)
    exc_facts, _ = _ground_premises(chosen.get("exception_premises", []), q_norm)

    head = chosen.get("head")
    if head is not None and preds is not None and head not in preds:
        head = None
        missing = missing or ["<invalid head>"]

    reason = chosen.get("reason") or ("thieu_du_kien" if missing else "")

    return {
        "question": question,
        "scope": "in_scope",
        "concept": chosen["key"],
        "article": chosen.get("article"),
        "unit": None,
        "role": chosen.get("role"),
        "head": head,
        "facts": facts,
        "exception_atom": chosen.get("exception_atom"),
        "exception_facts": exc_facts,
        "sufficient": (head is not None) and (not missing),
        "reason": reason or "",
        "predicate_matches": [chosen["key"]],
        "grounding_ok": True,
    }


def build_scasp_queries(grounding, preds=None):
    """Render s(CASP) query strings and fact assertions from a grounding dict."""
    head = grounding.get("head")
    exc = grounding.get("exception_atom")
    pos = f"{head}({ENTITY}, {ENTITY})" if head else None
    exc_q = f"{exc}({ENTITY}, {ENTITY})" if exc else None

    def _facts(atom_list):
        return "\n".join(f"{a}({ENTITY})." for a in atom_list)

    return {
        "pos": pos,
        "exc": exc_q,
        "base_facts": _facts(grounding.get("facts", [])),
        "exc_facts": _facts(grounding.get("exception_facts", [])),
    }


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="Query grounder for BLDS2015 inheritance law")
    ap.add_argument("rules_jsonl", help="path to atomic_rules_blds2015_p4.jsonl")
    ap.add_argument("--question", help="single question to ground")
    ap.add_argument("--dev-file", help="JSONL dev file with questions to ground")
    args = ap.parse_args(argv)

    preds = load_canonical_predicates(Path(args.rules_jsonl))

    questions = []
    if args.question:
        questions.append(args.question)
    if args.dev_file:
        for r in parse.read_jsonl(Path(args.dev_file)):
            q = r.get("question") or r.get("cau_hoi") or ""
            if q:
                questions.append(q)

    for i, q in enumerate(questions, 1):
        g = ground_question(q, preds)
        ql = build_scasp_queries(g, preds)
        print(f"\nQ{i}: {q[:100]}")
        print(f"  concept     : {g['concept']}")
        print(f"  scope       : {g['scope']}  article={g['article']}  reason={g['reason']}")
        print(f"  role        : {g['role']}  sufficient={g['sufficient']}")
        print(f"  head        : {g['head']}")
        print(f"  facts       : {g['facts']}")
        print(f"  exception   : {g['exception_atom']}  facts={g['exception_facts']}")
        print(f"  s(CASP) pos : {ql['pos']}")
        print(f"  s(CASP) exc : {ql['exc']}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
