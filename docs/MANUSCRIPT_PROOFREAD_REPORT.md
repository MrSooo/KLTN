# Manuscript Proofread Report — `paper/iea_aie2027.tex`

**Date:** 2026-12-07  
**Source file:** `paper/iea_aie2027.tex` (290 lines, read-only)  
**Venue target:** IEA/AIE 2027, LNCS proceedings (Springer)

---

## 1. LNCS & Page Budget Check

### Documentclass

```latex
\documentclass[runningheads]{llncs}   % L1
```

- **Correct** for LNCS/Springer proceedings. The `runningheads` option enables
  page headers with author names — appropriate for a submitted (non-anonymous)
  draft. For camera-ready double-blind, switch to `[runningheads,envcountreset]`
  or remove author info per venue instructions.
- Font encoding: `T5` (Vietnamese) + `utf8` inputenc — correct for Vietnamese
  content in s(CASP) rule comments.
- Packages: `amsmath,amssymb,booktabs,multirow,hyperref,microtype` — all
  standard and LNCS-compatible.

### Estimated Page Count

| Component | Lines in .tex | Estimated pages (2-col LNCS) |
|---|---|---|
| Title + Abstract + Keywords | L11–L42 | ~0.7 |
| §1 Introduction | L44–L68 | ~1.2 |
| §2 Related Work | L70–L83 | ~0.8 |
| §3 Architecture (incl. 3 subsecs) | L85–L149 | ~2.5 |
| §4 Experiments (7 subsecs, 3 tables) | L151–L271 | ~5.5 |
| Bibliography (6 entries) | L273–L287 | ~0.5 |
| **Total** | **290** | **~11.2** |

### Page Budget Assessment

- **IEA/AIE standard LNCS limit:** 12–14 pages (including references).
- **Current estimate: ~11.2 pages** — within budget with ~1–3 pages headroom.
- **Risk factors:**
  - §4 Experiments is dense: 3 tables + 7 subsections in ~5.5 pages. If the
    Related Work expansion (3 paragraphs from `docs/related_work_draft.md`) is
    merged, add ~1.0 page → total ~12.2 pages. Still within 14-page hard limit.
  - The display math on L87–L89 (pipeline chain) and L120–L123 (grounded NAF
    rules) each consume ~0.3 lines of vertical space. Acceptable.
  - **Float density risk:** 3 tables all marked `[t]` — LNCS may push some to
    page bottoms. Consider moving Table 3 (`tab:depth`) to a `table*` if it
    overflows the column.

### Recommendations (Dec 11–14)

1. After Related Work merge, re-estimate page count. If >13 pages, consider
   trimming §4.7 (Error analysis) by 2–3 sentences.
2. Verify `\author{...}` anonymization for double-blind submission.

---

## 2. Cross-Reference & Macro Integrity

### Labels Defined

| Line | Label | Type |
|---|---|---|
| L85 | `\label{sec:architecture}` | section |
| L151 | `\label{sec:experiments}` | section |
| L182 | `\label{tab:kb}` | table |
| L213 | `\label{tab:temporal}` | table |
| L245 | `\label{tab:depth}` | table |

### References Used

| Line | Reference | Target | Status |
|---|---|---|---|
| L53 | `\S\ref{sec:architecture}` | L85 | ✓ OK |
| L57 | `\S\ref{sec:architecture}` | L85 | ✓ OK |
| L61 | `\S\ref{sec:experiments}` | L151 | ✓ OK |
| L64 | `\S\ref{sec:experiments}` | L151 | ✓ OK |
| L164 | `Table~\ref{tab:kb}` | L182 | ✓ OK |
| L196 | `Table~\ref{tab:temporal}` | L213 | ✓ OK |
| L229 | `Table~\ref{tab:depth}` | L245 | ✓ OK |

### Verdict

- **5 labels defined, 7 references** — all labels are referenced; no unused labels.
- **No undefined references** — every `\ref{...}` resolves to a defined `\label{...}`.
- **No `\eqref{...}` or `\pageref{...}` used** — N/A.
- **Table numbering:** Table 1 (L171, `tab:kb`), Table 2 (L202, `tab:temporal`),
  Table 3 (L234, `tab:depth`) — sequential, no gaps. ✓
- **No figures** in the current manuscript.

### Math / Notation Consistency

| Symbol | First use | Consistency |
|---|---|---|
| $A1$–$A9$ | L25, L88–L103 | Consistent throughout |
| $\mathit{blocked}(U)$ | L29, L121–L127 | Consistent |
| $\mathit{holds}(U)$ | L38, L122, L192 | Consistent |
| $\mathit{exception\_of}(s,o)$ | L58, L118 | Consistent |
| $\mathit{has\_exception}/1$ | L30, L119 | Consistent |
| $\eta=2$ | L144, L148, L256, L267 | Consistent |
| $d\in\{1,2,3\}$ | L35, L161, L229, L269 | Consistent |

**No notation inconsistencies found.**

---

## 3. Terminology & Editorial Audit

### 3.1 Neuro-symbolic vs. Neurosymbolic

| Location | Spelling | Context |
|---|---|---|
| L11 (title) | `Neurosymbolic` | Title |
| L21 (abstract) | `neurosymbolic` | Abstract |

The draft in `docs/related_work_draft.md` uses "neuro-symbolic" (L56, L63, L65).
When merging, **standardize to "neurosymbolic"** (one word, no hyphen) to match
the title and abstract, OR adopt "neuro-symbolic" everywhere — but pick one.

**Fix for Dec 11–14:** In `docs/related_work_draft.md`, replace "neuro-symbolic"
→ "neurosymbolic" at L56, L63, L65 before merging into the .tex.

### 3.2 s(CASP) Rendering

All occurrences use `\textsc{s(CASP)}` — **consistent** throughout:
L23, L41, L58, L79, L103, L125, L192, L266.

### 3.3 BLLĐ 2019 / BLDS 2015 Naming

- The .tex uses namespace prefixes `LLD2019` and `BLDS2015` (no spaces, no
  diacritics) in code/math contexts — **consistent**.
- The full names "Labor Law" and "Civil Code" are used in prose — **consistent**.
- Vietnamese abbreviations "BLLĐ 2019" / "BLDS 2015" do **not** appear in the
  .tex (they appear only in `docs/` files and scripts). No inconsistency.

### 3.4 Verdict Labels

The .tex uses English verdict labels consistently:
- `Concluded` (L34, L140, L221)
- `Refuted` (L34, L140, L221)
- `Insufficient Basis` (L34, L140, L221)
- `Quarantined/Out-of-Scope` (L34, L140, L221)

Vietnamese labels `ket_luan_duoc`/`bi_bac`/`chua_du_can_cu`/`khong_tra_loi`
appear only in `docs/DEV34_BASELINE_ERROR_ANALYSIS.md` and code — **not in the
.tex**. No cross-contamination.

### 3.5 Leftover TODO / XXX / Placeholders

**Zero instances** of `TODO`, `TBD`, `XXX`, `FIXME`, or placeholder strings
found in `paper/iea_aie2027.tex`. ✓

### 3.6 Bibliography

- Uses inline `\begin{thebibliography}{8}` with `\bibitem{...}` entries (L273–L287).
- 6 bibitems: `guha2024legalbench`, `pan2023logiclm`, `agarwal2023linc`,
  `sartor2005legal`, `dung1995acceptable`, `arias2018sasp`.
- No `\cite{...}` commands in the body — references use bracket notation
  `[Guha et al.]`, `[Pan et al.]`, etc. (L71–L79).
- **Issue:** Related Work uses informal bracket references instead of
  `\cite{...}`. When merging the related work draft, convert all `[X et al.]`
  to `\cite{...}` commands.

### 3.7 Minor Editorial Issues

| Line | Issue | Suggested Fix |
|---|---|---|
| L71–L83 | Related Work uses `[Guha et al.]` not `\cite{...}` | Replace with `\cite{...}` during merge |
| L155–L156 | `$14$ base $+$ $25$ curated` — mixed math/text | Consider `$14 + 25$` for cleaner rendering |
| L221 | `$14/14=100\%$` | `$14/14 = 100\%$` (with spaces) is more readable |
| L248 | Table 3 `other` column | Only 1 entry (Labor=1, Civil=0); consider `d{=}0` or `unclassified` |

---

## 4. Summary & Action Items for Dec 11–14

| Priority | Action | Effort |
|---|---|---|
| **P0** | Merge Related Work draft with `\cite{...}` commands | 30 min |
| **P0** | Standardize "neurosymbolic" (no hyphen) across draft + .tex | 10 min |
| **P1** | Add scope footnote to Table 1 (Labor = eval-subset, Civil = P4 only) | 15 min |
| **P1** | Resolve Civil units discrepancy: paper=219, artifact=215 (Δ=4) | 20 min |
| **P2** | Re-estimate page count after Related Work merge | 10 min |
| **P2** | Consider renaming Table 3 `other` column | 5 min |
| **P3** | Verify anonymization for double-blind submission | 10 min |

**Overall assessment:** The manuscript is in good shape — all cross-references
resolve, notation is consistent, no placeholder strings remain, and the page
budget is within LNCS limits. The main action items are the Related Work merge
and the Civil Code units discrepancy resolution.
