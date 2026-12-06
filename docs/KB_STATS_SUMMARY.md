# KB Statistics Summary — Table 1 Reconciliation

**Generated:** 2026-12-07T05:09:46

Sources: `docs/run_reports/` (Sonnet/default) and `docs/run_reports_ckey/` (DeepSeek/ckey)

## Labor Law (BLLD 45-2019)

| Metric | Sonnet (run_reports) | ckey (run_reports_ckey) |
|---|---|---|
| Articles (Điều) | 220 | 220 |
| Total parse units | 1166 | 1166 |
| Propositions (table rows) | 3061 | 3061 |
| Predicates | — | 1586 |
| Terms (gộp cấp 1) | — | 1741 |
| s(CASP) rules | — | 1298 |
|   Isolated rules | — | 51 |
| Exception edges (explicit) | 0 | 0 |
| Exception edges (implicit) | — | 28 |
| Exception edges (graph total) | 385 | 385 |
| refers_to edges (graph) | 2103 | 2103 |
| Reference clusters | 186 | 186 |
| Blocking relations | — | 235 |
| Check errors | 0 | 0 |
| Run timestamp | 2026-11-28T11:42:34.216190 | 2026-11-26T20:26:46.808377 |

## Civil Code (BLDS 2015 Part IV — Inheritance)

| Metric | Value | Source |
|---|---|---|
| in_force units (A9 compiled) | 215 | `a9_report` |
| in_force units (.pl counted) | 215 | `a9_blds2015_p4.pl` |
| in_force units w/ text (A8) | 185 | `a8_report` |
| refers_to edges (.pl counted) | 25 | `a9_blds2015_p4.pl` |
| exception_of total (.pl counted) | 24 | `a9_blds2015_p4.pl` |
| exception_of implicit (A8) | 11 | `a8_report` |
| A8 rules | 202 | `a8_report` |
| A8 rules in_force (A9) | 202 | `a9_report` |
| A8 rules (.pl conclusion count) | 202 | `a9_blds2015_p4.pl` |
| A8 propositions | 363 | `a8_report` |
| A8 predicates | 562 | `a8_report` |
| A8 quarantine set | 6 | `a8_report` |

### Paper Table 1 vs. On-Disk Artifacts

| Paper claim | Artifact value | Match? |
|---|---|---|
| Civil units = 219 | A9 in_force = 215 | ✗ (Δ=4) |
| Civil refers_to = 25 | .pl refers_to = 25 | ✓ |
| Civil exception_of = 11 | A8 implicit = 11 | ✓ |
| Civil A8 rules = 202 | A8 report = 202 | ✓ |

## Scope Notes

- **Sonnet (run_reports/):** Default LLM run, full BLLD corpus.
- **ckey (run_reports_ckey/):** DeepSeek-v4.1-flash, full BLLD corpus (881 units, 1142 rules).
- Paper Table 1 uses eval-subset numbers (6 articles); full-corpus numbers above are for reconciliation only.
- **Civil Code (BLDS 2015 P4):** Inheritance Part IV only (Articles 609–662). Stats from `data/processed/a9_blds2015_p4.pl` and `results/archive_legacy_v2/a8_report_blds2015_p4.txt`.
- Paper `exception_of` column for Civil Code uses A8 implicit exception count (11), not the total compiled exception_of facts (24).

