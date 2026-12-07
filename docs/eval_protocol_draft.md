# Evaluation Protocol Draft — `docs/eval_protocol_draft.md`

**Date:** 2026-12-07  
**Status:** DRAFT — for Dec 11–14 merge into `paper/iea_aie2027.tex`  
**Target section:** §4 Experiments (expansion of existing subsections)

---

## 1. Evaluation Surface Design

### 1.1 Four-Way Verdict Taxonomy

| Verdict | Vietnamese label | Meaning | When assigned |
|---|---|---|---|
| **Concluded** | `ket_luan_duoc` | Provision fires; conclusion holds | All premises satisfied, no exception blocks |
| **Refuted** | `bi_bac` | Provision blocked by known exception | `blocked(U)` succeeds via `has_exception(U)` |
| **Insufficient Basis** | `chua_du_can_cu` | Facts don't establish all premises | One or more premises unprovable |
| **Quarantined / Out-of-Scope** | `khong_tra_loi` | Question outside compiled KB | No matching rule in KB |

### 1.2 Exception Depth Stratification

- **$d=1$:** Anchor provision has at most one layer of exceptions.
- **$d=2$:** Exception that itself admits an exception.
- **$d=3$:** Three-level nesting.
- **Other:** Counterfactual pairs, out-of-scope, quarantined.

### 1.3 Counterfactual Pair Design

| Pair | Changed fact | Expected verdict flip |
|---|---|---|
| Notice period | 45 → 30 days (open-ended contract) | Concluded → Refuted |
| Effective date | Pre-2021-01-01 → Post-2021-01-01 | Version switch (Art. 169 Cl. 2–3) |

---

## 2. Dataset Composition

### 2.1 Cross-Domain Gold Set (54 cases)

| Corpus | File | N | Source law |
|---|---|---|---|
| Base Labor | `eval_nested_exceptions.jsonl` | 14 | BLLĐ 45/2019: Arts. 35–37, 39, 46, 169 |
| Expanded Labor | `eval_labor_expanded_39.jsonl` | 39 | BLLĐ 45/2019 + Decree 135/2020 |
| Civil Code | `civil_eval_nested_exceptions.jsonl` | 15 | BLDS 2015 Part IV (Inheritance) |

**Note:** 39-case expanded labor includes 14 base + 25 new. Unique total: 54.

### 2.2 Depth × Verdict Distribution

| Corpus | d=1 | d=2 | d=3 | other | Total |
|---|---|---|---|---|---|
| Labor (39) | 21 | 12 | 5 | 1 | 39 |
| Civil (15) | 7 | 6 | 2 | 0 | 15 |

Civil set adds inheritance-specific exceptions: D621 disqualification,
D644 compulsory heirs, D620 disclaimer.

---

## 3. Four-Arm Ablation Design

| Arm | Graph | s(CASP) | Verifier feedback | η |
|---|---|---|---|---|
| 1. Direct LLM | ✗ | ✗ | N/A | 0 |
| 2. Concept-graph + CoT | ✓ | ✓ (η=0) | None | 0 |
| 3. Binary verifier | ✓ | ✓ | Reward only | 2 |
| 4. Detailed symbolic | ✓ | ✓ | α-tagged messages | 2 |

**LLM-Gating Contract:** Without a configured API key, the harness aborts
rather than emitting dummy 0% artifacts. Per-case checkpoints enable resume.

### Symbolic Ceiling (14 Base Cases)

| Verdict | Correct / Total | Per-depth |
|---|---|---|
| Concluded | 6/6 | d=1: 8/8 |
| Refuted | 3/3 | d=2: 3/3 |
| Insufficient Basis | 2/2 | d=3: 2/2 |
| Quarantined | 3/3 | CF pair: 1/1 |
| **Total** | **14/14 = 100%** | |

---

## 4. Baseline Results (Dev-34 Direct-LLM)

### 4.1 Aggregate

| Metric | Value |
|---|---|
| Total | 34 |
| Correct | 26 |
| Accuracy | 76.47% (26/34) |
| Cache hits | 34 (replay, 0 API calls) |

### 4.2 Confusion Matrix (rows = gold, cols = predicted)

| Gold ↓ \ Pred → | ket_luan_duoc | bi_bac | chua_du_can_cu | khong_tra_loi |
|---|---|---|---|---|
| **ket_luan_duoc** (22) | 22 | 0 | 0 | 0 |
| **bi_bac** (8) | 5 | 3 | 0 | 0 |
| **chua_du_can_cu** (3) | 3 | 0 | 0 | 0 |
| **khong_tra_loi** (1) | 0 | 0 | 0 | 1 |

### 4.3 Per-Label P / R / F1

| Label | P | R | F1 |
|---|---|---|---|
| ket_luan_duoc | 0.733 | 1.000 | 0.846 |
| bi_bac | 1.000 | 0.375 | 0.545 |
| chua_du_can_cu | 0.000 | 0.000 | 0.000 |
| khong_tra_loi | 1.000 | 1.000 | 1.000 |

### 4.4 Dominant Failure Mode: Affirmative Bias

All 8 errors: LLM predicts `ket_luan_duoc` when gold is non-affirmative.
IDs: B03, B05, B07, B08, B12, B24, B25, B29.

---

## 5. Anti-Leakage Protocol

| Split | N | Purpose | Reporting |
|---|---|---|---|
| `dev_migrated` | 34 | Pipeline tuning | Marked `(dev-only)` |
| `held_out_new` | 10 | Unseen evaluation | Primary results |
| `held_out_gold` | 3 | High-confidence gold | Primary results |

**Rules:** Dev-34 numbers never in heldout tables. Heldout `cau_hoi` strings
never in `.tex`. Auditor: `scripts/audit_paper_numbers.py` (pass/fail).

---

## 6. LNCS Table Staging & Insertion Points

| Table | Label | Source | Insert after |
|---|---|---|---|
| Dev-34 confusion | — | `docs/dev34_single_table.tex` | L246 |
| Heldout paired (K=1) | `tab:paired-heldout` | `docs/heldout_paired_table.tex` | New subsection |
| Heldout aggregate (K>1) | `tab:ns-aggregate-heldout` | `docs/heldout_paired_table.tex` | New subsection |

---

## 7. Reproducibility Checklist

- [x] 54 gold cases with anchor provisions, depths, facts, verdicts, kinds
- [x] s(CASP) programs: `a9_lld2019_labor.pl`, `a9_blds2015_p4.pl`
- [x] Run reports: `docs/run_reports/` (Sonnet), `docs/run_reports_ckey/` (DeepSeek)
- [x] `scripts/audit_paper_numbers.py --strict` passes
- [x] `scripts/extract_kb_stats.py` regenerated with Civil Code section
- [x] Anti-leakage: heldout check passes
- [ ] API key: required for four-arm ablation; harness aborts without it
