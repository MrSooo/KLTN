# KB Statistics Summary — Table 1 Reconciliation

**Generated:** 2026-12-04T18:37:47

Sources: `docs/run_reports/` (Sonnet/default) and `docs/run_reports_ckey/` (DeepSeek/ckey)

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

## Scope Notes

- **Sonnet (run_reports/):** Default LLM run, full BLLD corpus.
- **ckey (run_reports_ckey/):** DeepSeek-v4.1-flash, full BLLD corpus (881 units, 1142 rules).
- Paper Table 1 uses eval-subset numbers (6 articles); full-corpus numbers above are for reconciliation only.

