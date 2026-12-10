# Manuscript Merge Plan — LNCS Draft

Status: finalized 2026-12-08. This file governs the 2026-12-11 to 2026-12-14
merge so that no two authors edit the same lines.
Execution ownership updated 2026-12-09: Duc-Y Nguyen assumed full responsibility
for Section 3 and milestone evaluations after Le Minh Thanh Tu stepped back.

## Author Roster

| # | Author | Email | Role |
|---|---|---|---|
| 1 | Le Minh Thanh Tu | tulmt.18@grad.uit.edu.vn | Section 3 (Method), frozen KB Dev-34 / Heldout-30 exports |
| 2 | Hien D. Nguyen | hiennd@uit.edu.vn | Corresponding author; whole-manuscript review |
| 3 | Dung V. Dang | dungdv@uit.edu.vn | Senior co-author; whole-manuscript review |
| 4 | Duc-Y Nguyen | 25730094@ms.uit.edu.vn | Abstract, Sections 1--2 and 4--6, bibliography, final assembly |

## Author Section Ownership Matrix

| Scope | Owner | Notes |
|---|---|---|
| Abstract | Duc-Y Nguyen | Diagnostic framing; heldout slots stay `\pending{--}` until the Dec 9--10 runs |
| Section 1 (Introduction) | Duc-Y Nguyen | Three contributions locked |
| Section 2 (Related Work) | Duc-Y Nguyen | Citation keys frozen (see verification) |
| Section 3 (Method) | Duc-Y Nguyen | Completed 2026-12-09 after Le Minh Thanh Tu stepped back; notation, $A1$--$A9$, Fig.~1, and Algorithm~1 labels preserved |
| Section 4 (Experiments) | Duc-Y Nguyen | Dev-34 baseline + failure taxonomy + Heldout-30 pending slots |
| Section 5 (Limitations) | Duc-Y Nguyen | Four scope boundaries |
| Section 6 (Conclusion) | Duc-Y Nguyen | Future work = the three bottleneck fixes |
| Bibliography (`paper_draft_lncs.bib`) | Duc-Y Nguyen | Only keys cited in the `.tex` |
| Frozen KB Dev-34 / Heldout-30 prediction exports | Duc-Y Nguyen | Generated 2026-12-09 by the deterministic replayable pipeline; no hand-edited prediction values |
| Statistical aggregation ($K{=}3$ mean $\pm$ std, majority vote, exact McNemar) | Duc-Y Nguyen | Runs 2026-12-09 to 2026-12-10 |
| Whole-manuscript review | Hien D. Nguyen, Dung V. Dang | Corresponding + senior review before final assembly |
| Final LaTeX assembly | Duc-Y Nguyen | Sole merger of all authors' output |

## Edit boundaries

- **Duc-Y Nguyen** assumed full responsibility for Section 3 and all remaining
  milestone executions on 2026-12-09. All manuscript and evaluation deliverables
  in this plan are complete under this ownership.
- **Hien D. Nguyen** (corresponding) and **Dung V. Dang** review the merged
  manuscript end to end and do not edit another author's region.
- No one edits another's region. The Dec 11--14 merge is then a clean
  fast-forward: Le Minh Thanh Tu's Section-3 prose drops in between the
  markers, and Duc-Y Nguyen inserts the Dec 9--10 heldout numbers into
  Table~3 (and fills the pending Table~1 exception cells) before camera-ready.

## Freeze and anti-leakage guardrails

1. **Frozen files are never edited in this task:** `src/`,
   `paper/iea_aie2027.tex`, `paper/iea_aie2027.bib`, `data/heldout/`,
   `data/eval_dev/`, `data/processed/`, `utils/baselines/`, and `.env`.
2. **Zero fabricated metrics.** Every unmeasured Heldout-30 slot
   (3-run `mean ± std`, majority-vote consensus, Direct-LLM heldout score,
   exact McNemar $p$) is marked `\pending{--}` and stays empty until the
   Dec 9--10 runs.
3. **Zero heldout leakage.** No raw question, `can_cu` string, or completion
   from `data/heldout/blld_heldout.jsonl` ever appears in the manuscript.

## Verification checklist (gate before merge)

1. Every `\cite{}` in the `.tex` resolves in the `.bib`, and every `\ref{}`
   matches a defined `\label{}`.
2. `python3 -I scripts/verify_release_readiness.py` (or `python -I ...`)
   reports all 5/5 stages passing with zero frozen-file diffs.
3. Forbidden prose is absent: *delve*, *tapestry*, *testament to*,
   *groundbreaking*, *paradigm shift*, *revolutionize*, *pivotal*, *crucial*,
   *moreover*, *furthermore*, *in conclusion*, *comprehensive framework*,
   *leverage*, *utilize*.