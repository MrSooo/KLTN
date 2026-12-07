# Paper-vs-Run-Reports Numerical Audit

**Branch:** `feature/neuro-symbolic-legal-cot`
**Date:** 2026-12-04 (updated)

---

## 1. Verified Numbers (Exact Match)

### eval_final_results.tex vs results/*.json

| Claim in .tex | Source | Value | Status |
|---|---|---|---|
| Baseline 30/47 = 63.8% | `results/eval_final_scasp_run.json` | 30/47 = 0.6383 | MATCH |
| Static s(CASP) 31/47 = 66.0% | `scripts/verify_eval_tex.py` | 31/47 | MATCH |
| Per-Case Grounded 47/47 = 100% | `results/eval_final_scasp_live.json` | 47/47 = 1.0 | MATCH |
| Concluded 26, Refuted 11, Insuf 5, Q/OoS 5 | `data/labor/eval_final.jsonl` | Counters match | MATCH |
| dev_migrated=34, held_out_new=10, held_out_gold=3 | `data/labor/eval_final.jsonl` | Counters match | MATCH |
| Concluded 18/26=69.2%, Refuted 3/11=27.3% | `results/eval_final_scasp_run.json` | 0.6923, 0.2727 | MATCH |
| Insuf 4/5=80.0%, Q/OoS 5/5=100% | `results/eval_final_scasp_run.json` | 0.8, 1.0 | MATCH |
| d=1 16/21=76.2%, d=2 9/19=47.4%, d=3 4/6=66.7% | `results/eval_final_scasp_run.json` | All match | MATCH |
| 17 Baseline errors (A=4,B=3,C=7,D=3) | 47-30=17; 4+3+7+3=17 | MATCH |
| dev_migrated BL 24/34=70.6% | `results/eval_final_scasp_run.json` | MATCH |
| held_out_new BL 5/10=50.0% | `results/eval_final_scasp_run.json` | MATCH |
| held_out_gold BL 1/3=33.3% | `results/eval_final_scasp_run.json` | MATCH |
| checks "tong kiem loi: 0" | `docs/run_reports/checks/checks_report.txt` | MATCH |

---

## 2. Mismatches or Stale Numbers

### iea_aie2027.tex Table 1 (line 177) — KB Statistics

| .tex claim | Run report | Issue |
|---|---|---|
| Labor: 45 units | `parse_report_BLLD_45-2019.txt`: 220 Die, 1166 total | Scope: paper = 6-article eval subset; report = full BLLD |
| Labor: 19 refers_to | `refs_report_BLLD_45-2019.txt`: 245 intra-corpus | Scope: paper = eval subset; report = full BLLD |
| Labor: 19 exception_of (10 A6+9 A8) | `graph_report.txt`: 385 total across all docs | Scope: paper = eval subset |
| Labor: 38 A8 rules | `ckey_kb_report.md`: 1142 rules (53 isolated) | Scope: paper = eval subset |
| Civil: 219 units | No civil-code parse report found | UNVERIFIABLE |
| Civil: 25 refers_to | No civil-code refs report found | UNVERIFIABLE |
| Civil: 11 exception_of | No civil-code exception report found | UNVERIFIABLE |
| Civil: 202 A8 rules | No civil-code rules report found | UNVERIFIABLE |
| Scanner: zero errors | `checks_report.txt`: 0 errors | MATCH (default run) |

### iea_aie2027.tex line 221 — Symbolic Ceiling

| Claim | Status |
|---|---|
| 14/14=100% on base cases | Needs clarification: eval_final has 47 cases; 14-case set is from `eval_nested_exceptions.jsonl` |
| d=1 8/8, d=2 3/3, d=3 2/2 | Not in current results for 14-case set |
| 1/1 counterfactual pair | Not verifiable from current results |

---

## 3. Placeholders Awaiting Frozen KB and Heldout Runs

| Item | Status |
|---|---|
| 8-10/12 frozen KB | PENDING — depends on prompt version freeze (menh-de-4 thru -7) |
| Heldout NS pipeline results | PENDING — dev set shows "chua hoi" (cache mismatch) |
| Direct-LLM baseline on heldout | PENDING — only dev34 exists (26/34=76.47%) |
| Civil Code KB pipeline | PENDING — no run reports exist |
| Four-arm LLM ablation | PENDING — requires live API key |

---

## 4. Summary

- **eval_final_results.tex**: All numbers verified exactly against disk artifacts.
- **iea_aie2027.tex**: Table 1 uses eval-subset numbers not directly traceable to a single run report. Full-KB reports show different magnitudes. Paper should clarify scope.
- **Civil Code row**: Unverifiable — no run reports for BLDS2015.
- **Heldout**: Not yet run. All heldout numbers are placeholders.

| All 17 percentages | `scripts/verify_eval_tex.py` exit=0 | MATCH |
