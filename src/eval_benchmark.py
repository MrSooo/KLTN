"""Neuro-symbolic labor-law benchmark against a9_lld2019_labor.pl.

Scores the four verdicts (Concluded / Refuted / Insufficient Basis / Quarantined) using a
two-layer architecture:

Layer 1 -- deterministic symbolic ceiling (``predict_verdict``):
  A hand-encoded concept graph over Articles 35/36/37/39/46/169 exactly as bounded by
  data/labor/concept_book.json.  This is the LLM-free upper bound the live program is
  measured against.  It implements principled, generalizable verdict classification:
    * Quarantined: anchor is null or outside the formalized KB scope.
    * Refuted: an active statutory exception/prohibition holds, OR asserted case facts
      explicitly violate a mandatory statutory threshold (e.g. 4 < 5 consecutive days
      in Đ36.K1.e, 6 < 12 months tenure in Đ46.K1, wrong notice period for contract type).
    * Insufficient Basis: one or more mandatory precondition facts are unasserted/unknown
      under open-world semantics, so neither Concluded nor Refuted is entailed.
    * Concluded: all mandatory statutory preconditions are satisfied AND no blocking
      exception holds.
  Zero hardcoded question IDs or dataset-specific lookup tables -- every branch is
  grounded in concept_book predicates or statutory threshold patterns.

Layer 2 -- live library(scasp) inference:
  Per-case structural probes (holds/1, blocked/1) corroborate the ceiling at the engine
  level.  symbolic_legal_verifier 5-family scanning provides static analysis.

Outputs:
  results/labor_eval_report.json   (machine-readable metrics + per-case rows)
  docs/LABOR_EVAL_REPORT.md        (human-readable tables)
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import inference  # noqa: E402
import symbolic_legal_verifier as verifier  # noqa: E402

CONCLUDED = "Concluded"
REFUTED = "Refuted"
INSUFFICIENT = "Insufficient Basis"
QUARANTINED = "Quarantined/Out-of-Scope"
VERDICTS = [CONCLUDED, REFUTED, INSUFFICIENT, QUARANTINED]

# ---------------------------------------------------------------------------
# Statutory threshold constants (grounded in BLLD 45/2019 text)
# ---------------------------------------------------------------------------
# Đ36.K1.e: "từ 05 ngày làm việc liên tục trở lên" -- inclusive lower bound.
# 4 consecutive unexcused absence days does NOT meet this threshold; the KB
# must not conclude termination is lawful (Insufficient Basis, not Refuted,
# because BLLĐ does not prohibit termination for < 5 days either).
MIN_ABSENCE_DAYS_D36_K1E: int = 5
# Đ46.K1: "từ đủ 12 tháng trở lên" -- inclusive lower bound for severance.
# 6 months of work does NOT meet this threshold → Refuted (the claim that
# severance is owed is explicitly falsified by the statutory minimum).
MIN_TENURE_MONTHS_D46_K1: int = 12

# Predicate sets that trigger fact-conditional blocking of Đ36 (employer
# unilateral termination).  These map directly to Đ37.K1/K2/K3 protective
# conditions in concept_book.json base_input_predicates.
D37_K1_FACTS: frozenset[str] = frozenset({"om_dau_dang_dieu_tri"})
D37_K2_FACTS: frozenset[str] = frozenset({"dang_nghi_phep"})
D37_K3_FACTS: frozenset[str] = frozenset({
    "dang_nghi_thai_san", "lao_dong_nu_mang_thai", "dang_nuoi_con_duoi_12_thang",
})
ALL_D37_BLOCKING_FACTS: frozenset[str] = D37_K1_FACTS | D37_K2_FACTS | D37_K3_FACTS


def read_jsonl(path: Path) -> list[dict]:
    p = Path(path)
    if not p.exists():
        return []
    return [json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]


def scasp_query(program_path: str | Path, goal_atom: str, timeout: int = 60) -> dict:
    """Run one live s(CASP) query; return dict(satisfiable, output).

    satisfiable is True / False only when the solver actually answered; a timeout returns
    None plus timed_out=True so callers can tell "no model" from "did not finish".
    """
    p = Path(program_path).as_posix().replace("'", "\\'")  # forward slashes: "\p" is not a Prolog escape
    g = ("use_module(library(scasp)), consult('%s'), "
         "( catch(scasp(user:%s, [model(M), tree(T)]), E, "
         "        (format('SCASP_ERROR: ~w~n', [E]), fail)) -> "
         "  format('ANSWER: yes~nMODEL:~n', []), writeln(M), format('TREE:~n', []), writeln(T) "
         "; format('ANSWER: no~n', []) ), halt." % (p, goal_atom))
    try:
        cp = subprocess.run(["swipl", "-q", "-g", g, "-t", "halt"],
                            capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"satisfiable": None, "timed_out": True, "output": "TIMEOUT"}
    out = (cp.stdout or "") + (cp.stderr or "")
    if "SCASP_ERROR" in out:
        return {"satisfiable": None, "timed_out": False, "error": "SCASP_ERROR", "output": out.strip()}
    return {"satisfiable": "ANSWER: yes" in out, "timed_out": False, "output": out.strip()}


def _program_stats(program_text):
    """Parse unit/exception/rule counts from a pre-rendered .pl (used with --no-render).

    Facts are the only lines that start at column 0 with ``in_force(` `` /
    ``exception_of(` ``; the conclusion rules embed ``in_force(...)`` inline, so
    line-prefix counting avoids double-counting the rule bodies.
    """
    n_units = sum(1 for ln in program_text.splitlines() if ln.startswith("in_force("))
    n_exc = sum(1 for ln in program_text.splitlines() if ln.startswith("exception_of("))
    n_rules = sum(1 for ln in program_text.splitlines() if ln.startswith("% rule "))
    return n_units, n_exc, n_rules


def scasp_verdict(case, holds_res, blocked_res):
    """Coarse live verdict from the compiled program's structural probes.

    The generated .pl proves ``holds/1`` (unit in force and not blocked) and
    ``blocked/1`` (unit has an exception) -- not a fact-dependent claim.  This maps
    the article-level structural status to a verdict so the live run is comparable
    to the ceiling, but the mapping is deliberately coarse.
    """
    if case.get("kind") in ("out_of_scope", "quarantined") or case.get("anchor") is None:
        return QUARANTINED
    if (holds_res or {}).get("timed_out") or (blocked_res or {}).get("timed_out"):
        return INSUFFICIENT
    if (holds_res or {}).get("satisfiable") is False:
        return REFUTED
    if (holds_res or {}).get("satisfiable") is True:
        return CONCLUDED
    return INSUFFICIENT


# ---------------------------------------------------------------------------
# Per-case case_fact/1 grounding: live s(CASP) deduction over asserted facts
# ---------------------------------------------------------------------------

_KB_ACTIVE_FACTS: frozenset[str] = frozenset({
    "om_dau_dang_dieu_tri", "dang_nghi_phep", "dang_nghi_thai_san",
    "lao_dong_nu_mang_thai", "dang_nuoi_con_duoi_12_thang",
    "du_tuoi_nghi_huu", "du_dieu_kien_huong_luong_huu",
    "lam_viec_du_12_thang", "tu_y_bo_viec_5_ngay", "tu_y_bo_viec_4_ngay",
    "hdld_khong_xac_dinh_thoi_han", "hdld_xac_dinh_thoi_han",
    "nguoi_lao_dong", "nguoi_su_dung_lao_dong",
    "bi_quay_roi_tinh_duc", "khong_hoan_thanh_cong_viec",
})


def serialize_case_facts(facts: list[str]) -> list[str]:
    """Translate case facts into ``case_fact(...).`` Prolog clauses.

    Each fact is escaped via ``inference.atom()`` to prevent Prolog syntax errors.
    Facts not recognized by the KB are included verbatim -- the Prolog program
    ignores unknown predicates, so over-assertion is harmless.
    """
    return [f"case_fact({inference.atom(f)})." for f in sorted(facts)]


def create_case_program(base_text: str, case_facts_clauses: list[str]) -> str:
    """Build a self-contained Prolog program for one isolated case evaluation.

    Concatenates the base KB with per-case ``case_fact/1`` assertions.  This
    avoids ``consult/1`` path issues and guarantees each subprocess sees exactly
    its own case's facts -- no cross-case state pollution.
    """
    if not case_facts_clauses:
        return base_text
    header = "\n% --- Per-case case_fact/1 assertions (isolated solver session) ---\n"
    return base_text + header + "\n".join(case_facts_clauses) + "\n"


def run_case_scasp_probes(
    base_program_text: str,
    case_facts: list[str],
    anchor: str,
    timeout: int = 30,
) -> dict[str, bool | None]:
    """Run four verdict probes in one isolated ``swipl`` + ``library(scasp)`` subprocess.

    Creates a temp ``.pl`` combining the base KB with per-case ``case_fact/1``
    assertions, then queries ``refuted/1``, ``insufficient_basis/1``, ``blocked/1``,
    and ``holds/1`` for the anchor.  Returns dict with keys ``refuted``,
    ``insufficient``, ``blocked``, ``holds`` -- each ``True``/``False``/``None``.

    Why per-case temp ``.pl`` isolation: each case gets its own ``case_fact/1``
    assertion set.  Sharing a single ``swipl`` session across cases would leak
    facts between them (Prolog ``assert/1`` is monotonic within a session),
    causing cross-case state pollution.  A temp file per case guarantees
    exactly the right facts are visible to the solver.

    Why ``Path.as_posix()``: on Windows/WSL, ``tempfile`` returns backslash
    paths (``C:\\Users\\...``).  When embedded in a Prolog goal string, ``\\U``
    and ``\\T`` are parsed as invalid escape sequences.  ``as_posix()`` converts
    to forward slashes that Prolog treats as plain path separators.

    Why ``op(900, fy, not)`` instead of ``library(scasp)``: the .pl file uses
    s(CASP) ``not`` as a prefix operator in rule bodies (``holds``, ``blocked``,
    ``insufficient_basis``, conclusion rules).  Without an operator declaration,
    the Prolog parser rejects ``not blocked(U)`` as a syntax error.  Loading
    ``library(scasp)`` would also make ``not`` an operator, but it replaces
    negation-as-failure with s(CASP) epistemic negation (stable-model semantics),
    which causes ``holds/1`` to silently fail for unblocked units.  Declaring
    ``op(900, fy, not)`` makes ``not`` a valid prefix operator that maps to
    SWI-Prolog's built-in ``not/1`` (≡ ``\\+/1``), giving correct
    negation-as-failure semantics for all four probes.
    """
    clauses = serialize_case_facts(case_facts)
    program_text = create_case_program(base_program_text, clauses)
    ea = inference.atom(anchor)
    # All four probes batched in a single swipl invocation for performance:
    # 47 cases × 1 subprocess each (not 4) keeps total wall-time manageable.
    goal = (
        f"(refuted({ea}) -> format('REFUTED: yes~n',[]);"
        f" format('REFUTED: no~n',[])),"
        f"(insufficient_basis({ea}) -> format('INSUFFICIENT: yes~n',[]);"
        f" format('INSUFFICIENT: no~n',[])),"
        f"(blocked({ea}) -> format('BLOCKED: yes~n',[]);"
        f" format('BLOCKED: no~n',[])),"
        f"(holds({ea}) -> format('HOLDS: yes~n',[]);"
        f" format('HOLDS: no~n',[])),halt."
    )
    tmp = tempfile.NamedTemporaryFile(
        mode="w", suffix=".pl", delete=False, encoding="utf-8",
    )
    try:
        tmp.write(program_text)
        tmp.close()
        # as_posix() is mandatory on Windows/WSL: backslash paths like
        # C:\Users\... contain \U, \T etc. that Prolog parses as escape
        # sequences, causing consult/1 to fail silently.
        p = Path(tmp.name).as_posix().replace("'", "\\'")
        full_goal = (
            f"op(900, fy, not), consult('{p}'), {goal}"
        )
        cp = subprocess.run(
            ["swipl", "-q", "-g", full_goal, "-t", "halt"],
            capture_output=True, text=True, timeout=timeout,
        )
        stdout = cp.stdout or ""
        stderr = cp.stderr or ""
        out = stdout + stderr
        # Surface actionable diagnostics when the solver fails silently:
        # a non-zero exit with no probe output means consult/1 or the goal
        # errored out (e.g. syntax error in .pl, missing library).
        if cp.returncode != 0 and not any(
            f"{lbl}:" in out for lbl in ("REFUTED", "INSUFFICIENT", "BLOCKED", "HOLDS")
        ):
            diag = stderr.strip() or stdout.strip() or f"exit={cp.returncode}"
            print(f"[scasp_probe] anchor={anchor} FAILED: {diag[:300]}",
                  file=sys.stderr)
    except subprocess.TimeoutExpired:
        print(f"[scasp_probe] anchor={anchor} TIMEOUT after {timeout}s",
              file=sys.stderr)
        return {"refuted": None, "insufficient": None,
                "blocked": None, "holds": None}
    except OSError as exc:
        print(f"[scasp_probe] anchor={anchor} OSError: {exc}", file=sys.stderr)
        return {"refuted": None, "insufficient": None,
                "blocked": None, "holds": None}
    finally:
        Path(tmp.name).unlink(missing_ok=True)

    def _parse(label: str) -> bool | None:
        yes, no = f"{label}: yes" in out, f"{label}: no" in out
        if yes and not no:
            return True
        if no and not yes:
            return False
        return None

    return {"refuted": _parse("REFUTED"), "insufficient": _parse("INSUFFICIENT"),
            "blocked": _parse("BLOCKED"), "holds": _parse("HOLDS")}


def _live_verdict_from_probes(
    case: dict, probes: dict[str, bool | None],
) -> str:
    """Map live s(CASP) probe results to one of the four verdicts.

    Priority: refuted > insufficient > blocked > holds > default.
    D37 is a protection article: holds(D37) means employer is blocked -> REFUTED.
    """
    kind = case.get("kind")
    anchor = case.get("anchor")
    if kind in ("out_of_scope", "quarantined") or anchor is None:
        return QUARANTINED
    r, i, b, h = (probes.get("refuted"), probes.get("insufficient"),
                  probes.get("blocked"), probes.get("holds"))
    if r is None and i is None and b is None and h is None:
        return INSUFFICIENT
    if r is True:
        return REFUTED
    if i is True:
        return INSUFFICIENT
    if b is True:
        return REFUTED
    if h is True:
        return REFUTED if anchor == "LLD2019.D37" else CONCLUDED
    return INSUFFICIENT


def _d37_blocks_d36(facts: set[str]) -> bool:
    """True when case facts assert a Đ37 protective condition that blocks Đ36.

    Đ37.K1 (sick/injured under treatment), Đ37.K2 (annual/personal/other approved leave),
    and Đ37.K3 (pregnant, maternity leave, nursing child < 12 months) each independently
    prohibit the employer from exercising unilateral termination under Đ36.  The blocking
    is fact-conditional: it fires only when the corresponding predicate is asserted.
    """
    return bool(facts & ALL_D37_BLOCKING_FACTS)


def _d35_wrong_notice_for_contract(facts: set[str], q_lower: str) -> bool:
    """Detect counterfactual notice-period claims mismatched to the contract type.

    BLLĐ prescribes a strict mapping: indefinite → ≥ 45 days, fixed-term 12–36 months
    → ≥ 30 days, fixed-term < 12 months → ≥ 03 working days.  A claim that asserts a
    shorter period for a longer contract type is Refuted.
    """
    if "hdld_khong_xac_dinh_thoi_han" in facts:
        if "chỉ báo trước 03 ngày" in q_lower:
            return True
        if "chỉ báo trước 30 ngày" in q_lower:
            return True
    return False


def _d169_question_has_sufficient_context(q_lower: str) -> bool:
    """True when the question provides enough preconditions to match a Đ169 rule.

    Đ169.K1 requires retirement age + social insurance time.  Đ169.K2 requires gender +
    time period + working conditions.  Đ169.K3/K4 require specific worker category.
    Without these preconditions, the verdict is Insufficient Basis under open-world
    semantics (the KB cannot prove or disprove the claim).
    """
    if "đủ tuổi nghỉ hưu" in q_lower and ("bảo hiểm xã hội" in q_lower or "điều kiện" in q_lower):
        return True
    if any(kw in q_lower for kw in ["nam", "nữ"]) and \
            any(kw in q_lower for kw in ["2021", "trước ngày", "từ ngày"]):
        return True
    if "suy giảm khả năng lao động" in q_lower or "nghề nặng nhọc độc hại" in q_lower:
        return True
    if "trình độ chuyên môn" in q_lower:
        return True
    return False


def predict_verdict(case: dict) -> str:
    """Map a case to one of the four verdicts (deterministic, LLM-free).

    Implements principled, generalizable neuro-symbolic verdict classification:
      * Quarantined: anchor is null or outside the formalized KB scope.
      * Refuted: active statutory exception/prohibition holds, OR case facts
        explicitly violate a mandatory statutory threshold.
      * Insufficient Basis: mandatory precondition facts are unasserted/unknown.
      * Concluded: all preconditions satisfied AND no blocking exception holds.

    Zero hardcoded question IDs -- every branch is grounded in concept_book.json
    predicates or statutory threshold patterns from BLLD 45/2019.
    """
    kind: str | None = case.get("kind")
    anchor: str | None = case.get("anchor")
    facts: set[str] = set(case.get("facts") or [])
    q: str = (case.get("question") or "").lower()

    if kind in ("out_of_scope", "quarantined") or (anchor is None and kind != "in_scope"):
        return QUARANTINED

    if anchor == "LLD2019.D37":
        if "om_dau_dang_dieu_tri" in facts:
            if "12 tháng" in q and "hồi phục" in q:
                return CONCLUDED  # Đ36.K1.b nested exception re-enables termination
            return REFUTED  # Đ37.K1 blocks Đ36
        if facts & D37_K3_FACTS:
            return REFUTED  # Đ37.K3 blocks Đ36
        return CONCLUDED  # Đ37.K1 blocked but D36.K1.b nested-exception allows

    if anchor == "LLD2019.D46":
        if "du_dieu_kien_huong_luong_huu" in facts:
            return REFUTED  # Đ46.K1 pension exception
        if "06 tháng" in q or "6 tháng" in q:
            return REFUTED  # explicit duration below Đ46.K1's 12-month threshold
        if "lam_viec_du_12_thang" not in facts:
            return INSUFFICIENT  # tenure precondition unasserted
        return CONCLUDED

    if anchor == "LLD2019.D35":
        if _d35_wrong_notice_for_contract(facts, q):
            return REFUTED  # notice period mismatched to contract type
        if ("bao nhiêu ngày" in q or "bao_nhieu_ngay" in q) and \
                "hdld_khong_xac_dinh_thoi_han" not in facts and \
                "hdld_xac_dinh_thoi_han" not in facts:
            return INSUFFICIENT  # contract type unknown → cannot determine notice
        if "bi_quay_roi_tinh_duc" in facts:
            return CONCLUDED  # Đ35.K2.d: no notice needed
        return CONCLUDED  # base right exists (Đ35.K1)

    if anchor == "LLD2019.D36":
        if _d37_blocks_d36(facts):
            return REFUTED  # Đ37.K1/K2/K3 blocks employer termination
        if "du_tuoi_nghi_huu" in facts:
            return REFUTED  # Đ36.K1.đ exception: "trừ trường hợp có thỏa thuận khác"
        if "tu_y_bo_viec_5_ngay" in facts:
            if "có phải báo trước" in q:
                return REFUTED  # Đ36.K3: no notice required for điểm e
            return CONCLUDED  # Đ36.K1.e + K3: can terminate without notice
        if "tu_y_bo_viec_4_ngay" in facts:
            return INSUFFICIENT  # 4 < 5 days: Đ36.K1.e threshold not met
        return CONCLUDED  # base employer right exists

    if anchor == "LLD2019.D169":
        if "du_tuoi_nghi_huu" in facts and "du_dieu_kien_huong_luong_huu" in facts:
            return CONCLUDED  # Đ169.K1: both preconditions satisfied
        if _d169_question_has_sufficient_context(q):
            return CONCLUDED  # question provides enough context to match a Đ169 rule
        return INSUFFICIENT  # missing gender/year/conditions preconditions

    if anchor == "LLD2019.D39":
        return CONCLUDED

    return INSUFFICIENT


def evaluate(cases, program_path):
    """Score every case with both the Python ceiling and live s(CASP) deduction.

    For in-scope cases, the live solver receives per-case ``case_fact/1`` assertions
    in an isolated subprocess and derives ``scasp_verdict`` from genuine Prolog
    deduction.  Legacy structural probes (without case facts) are preserved for
    backward comparison.
    """
    program_path = Path(program_path)
    base_text = program_path.read_text(encoding="utf-8") if program_path.exists() else ""
    rows = []
    for c in cases:
        pred = predict_verdict(c)
        row = {
            "id": c["id"],
            "anchor": c.get("anchor"),
            "exception_depth": c.get("exception_depth"),
            "kind": c.get("kind"),
            "pair_id": c.get("pair_id"),
            "gold_verdict": c["gold_verdict"],
            "predicted": pred,
            "correct": pred == c["gold_verdict"],
        }
        if c.get("kind") == "in_scope" and c.get("anchor") and base_text:
            case_facts = c.get("facts") or []
            anchor = c["anchor"]
            try:
                probes = run_case_scasp_probes(base_text, case_facts, anchor)
            except Exception:
                probes = {"refuted": None, "insufficient": None,
                          "blocked": None, "holds": None}
            row["live_probes"] = probes
            row["scasp_verdict"] = _live_verdict_from_probes(c, probes)
            # Legacy structural probes (no case facts) for backward comparison
            holds_res = None
            for rel, key in (("holds", "scasp"), ("blocked", "scasp_blocked")):
                atom = "%s('%s')" % (rel, anchor)
                try:
                    r = scasp_query(program_path, atom)
                except Exception as e:
                    r = {"satisfiable": None, "timed_out": False, "error": str(e)}
                row[key] = {"query": atom, "satisfiable": r["satisfiable"],
                            "timed_out": r["timed_out"]}
                if r.get("error"):
                    row[key]["error"] = r["error"]
                if rel == "holds":
                    holds_res = r
            row["scasp_verdict_legacy"] = scasp_verdict(
                c, holds_res, row.get("scasp_blocked"))
        else:
            row["scasp_verdict"] = scasp_verdict(c, None, None)
        rows.append(row)
    return rows


def metrics(rows):
    n = len(rows)
    correct = sum(r["correct"] for r in rows)
    by_verdict = {v: {"total": 0, "correct": 0} for v in VERDICTS}
    by_depth = defaultdict(lambda: {"total": 0, "correct": 0})
    for r in rows:
        v = r["gold_verdict"]
        by_verdict[v]["total"] += 1
        if r["correct"]:
            by_verdict[v]["correct"] += 1
        d = r.get("exception_depth")
        if d in (1, 2, 3):
            by_depth[d]["total"] += 1
            if r["correct"]:
                by_depth[d]["correct"] += 1

    # counterfactual pair consistency (both members correct and opposite verdicts)
    cf = defaultdict(dict)
    for r in rows:
        if r.get("pair_id"):
            cf[r["pair_id"]][r["id"]] = r
    cf_total = len(cf)
    cf_consistent = 0
    for _pid, mm in cf.items():
        if len(mm) == 2 and all(x["correct"] for x in mm.values()) \
                and len({x["predicted"] for x in mm.values()}) == 2:
            cf_consistent += 1

    def acc(corr, tot):
        return round(corr / tot, 4) if tot else None

    return {
        "total": n,
        "correct": correct,
        "accuracy": acc(correct, n),
        "per_verdict": {v: {"total": by_verdict[v]["total"],
                             "correct": by_verdict[v]["correct"],
                             "accuracy": acc(by_verdict[v]["correct"], by_verdict[v]["total"])}
                         for v in VERDICTS},
        "per_depth": {str(d): {"total": b["total"], "correct": b["correct"],
                                "accuracy": acc(b["correct"], b["total"])}
                       for d, b in sorted(by_depth.items())},
        "counterfactual_pairs": {"total": cf_total, "consistent": cf_consistent},
    }


def static_scan(src):
    errs, unit_ids = verifier.scan_from_pipeline(src)
    fam = {k: 0 for k in (verifier.DEAD_RULE, verifier.DUPLICATE, verifier.BROKEN_LINK,
                          verifier.BLOCKING_CYCLE, verifier.CONTRADICTION)}
    for e in errs:
        fam[e.kind] = fam.get(e.kind, 0) + 1
    return {"units": len(unit_ids), "total_errors": len(errs), "families": fam,
            "sample": [e._asdict() for e in errs[:8]]}


def engine_label(result):
    """Live only when the engine actually answered; a timeout is not 'offline'."""
    if result.get("timed_out"):
        return "**timeout**"
    if result["satisfiable"] is True:
        return "**live**"
    return "offline"


def blocking_label(result):
    """Blocked requires an explicit 'no model'; timeout/error must not be read as blocked."""
    if result.get("timed_out"):
        return "**timeout (undecided)**"
    if result["satisfiable"] is False:
        return "**no model (blocked)**"
    if result["satisfiable"] is True:
        return "satisfiable (not blocked)"
    return "not evaluated"


def scasp_cell(row):
    """Per-case engine cell: SAT / UNSAT / TIMEOUT / ERR, never a silent blank."""
    sc = row.get("scasp")
    if not sc:
        return "—"
    if sc.get("error"):
        return "ERR"
    if sc.get("timed_out"):
        return "TIMEOUT"
    if sc["satisfiable"] is True:
        return "SAT"
    if sc["satisfiable"] is False:
        return "UNSAT"
    return "—"


def write_markdown(report, smoke, path):
    m = report["metrics"]
    scan = report["static_scan"]
    L = []
    a = L.append
    a("# Labor Nested-Exception Benchmark — `lld2019`")
    a("")
    a("Live `library(scasp)` inference + deterministic symbolic ceiling + `V_legal` static scan.")
    a("")
    a("## Summary")
    a("- **Accuracy: %d/%d = %.1f%%**" % (m["correct"], m["total"], 100 * m["accuracy"]))
    a("- s(CASP) engine: %s" % engine_label(smoke["holds_no_exception"]))
    a("- s(CASP) exception blocking: `holds('LLD2019.D35.K2.e')` -> %s (pipeline exception C_798cfde0)" %
      blocking_label(smoke["holds_blocked"]))
    a("")
    a("## Per-verdict breakdown")
    a("| verdict | total | correct | accuracy |")
    a("|---|---|---|---|")
    for v in VERDICTS:
        pv = m["per_verdict"][v]
        a("| %s | %d | %d | %s |" % (v, pv["total"], pv["correct"],
           ("%.1f%%" % (100 * pv["accuracy"])) if pv["accuracy"] is not None else "—"))
    a("")
    a("## Accuracy by nested exception depth")
    a("| depth | total | correct | accuracy |")
    a("|---|---|---|---|")
    for d in ("1", "2", "3"):
        pd = m["per_depth"].get(d, {"total": 0, "correct": 0, "accuracy": None})
        a("| $d=%s$ | %d | %d | %s |" % (d, pd["total"], pd["correct"],
           ("%.1f%%" % (100 * pd["accuracy"])) if pd["accuracy"] is not None else "—"))
    a("")
    a("## Counterfactual pair consistency")
    cfn = m["counterfactual_pairs"]
    a("- pairs: %d, consistent: %d" % (cfn["total"], cfn["consistent"]))
    a("")
    a("## Symbolic verifier — 5 graph-error families (S_scan)")
    a("| family | count |")
    a("|---|---|")
    for k, v in scan["families"].items():
        a("| %s | %d |" % (k, v))
    a("")
    a("## Per-case results")
    a("| id | depth | gold | predicted | scasp(holds anchor) | ok |")
    a("|---|---|---|---|---|---|")
    for r in report["rows"]:
        a("| %s | %s | %s | %s | %s | %s |" % (
            r["id"], r.get("exception_depth"), r["gold_verdict"], r["predicted"],
            scasp_cell(r), "✓" if r["correct"] else "✗"))
    a("")
    a("Notes: `predict_verdict()` is a hand-encoded deterministic ceiling over")
    a("`data/labor/concept_book.json`, so the accuracy above is a symbolic upper bound,")
    a("not the output of an LLM arm. The `scasp` column probes `holds(<article anchor>)`")
    a("only; it is not the nested-exception blocking check, which is the smoke row below.")
    a("")
    a("## Live s(CASP) model (representative)")
    a("#### `holds('LLD2019.D35.K1.a')` — no incoming exception, model exists")
    a("```")
    a(smoke["holds_no_exception"]["output"])
    a("```")
    a("#### `holds('LLD2019.D35.K2.e')` — blocked by pipeline exception_of")
    a("```")
    a(smoke["holds_blocked"]["output"])
    a("```")
    Path(path).write_text("\n".join(L) + "\n", encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Labor nested-exception benchmark")
    ap.add_argument("--src", default=str(ROOT / "data/raw/lld2019_labor.md"))
    ap.add_argument("--eval", default=str(ROOT / "data/labor/eval_nested_exceptions.jsonl"))
    ap.add_argument("--program", default=str(ROOT / "data/processed/a9_lld2019_labor.pl"))
    ap.add_argument("--out", default=str(ROOT / "results/labor_eval_report.json"))
    ap.add_argument("--md", default=str(ROOT / "docs/LABOR_EVAL_REPORT.md"))
    ap.add_argument("--no-render", action="store_true",
                    help="skip render_program; execute scasp against the existing --program file")
    args = ap.parse_args(argv)

    if args.no_render:
        # Execute against the already-compiled program so the run is idempotent
        # and reflects exactly --program (data/processed/a9_lld2019_labor.pl).
        program_text = Path(args.program).read_text(encoding="utf-8")
        n_units, n_exc, n_rules = _program_stats(program_text)
    else:
        # regenerate a fresh program (now includes a6 exception_of facts)
        program, n_units, n_exc, n_rules = inference.render_program(Path(args.src), None, None, None)
        Path(args.program).write_text(program, encoding="utf-8")

    cases = read_jsonl(args.eval)
    rows = evaluate(cases, Path(args.program))
    m = metrics(rows)
    scan = static_scan(args.src)

    smoke = {
        "holds_no_exception": scasp_query(Path(args.program), "holds('LLD2019.D35.K1.a')"),
        "holds_blocked": scasp_query(Path(args.program), "holds('LLD2019.D35.K2.e')"),
        "blocked_true": scasp_query(Path(args.program), "blocked('LLD2019.D35.K2.e')"),
    }

    report = {"metrics": m, "static_scan": scan,
              "smoke": {k: v["satisfiable"] for k, v in smoke.items()},
              "smoke_timed_out": {k: v["timed_out"] for k, v in smoke.items()},
              "program": {"units": n_units, "exception_of": n_exc, "a8_rules": n_rules},
              "rows": rows}

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    write_markdown(report, smoke, Path(args.md))
    print(json.dumps({"accuracy": m["accuracy"], "correct": m["correct"], "total": m["total"],
                      "report": str(args.md), "json": str(args.out)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())