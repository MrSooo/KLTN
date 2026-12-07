"""Cache-backed direct-LLM baselines for the KLTN legal QA system.

Why this package exists (Dec 3–7 sprint, ahead of the Dec 8 KB freeze):
  The main system answers questions through a multi-stage pipeline (KB construction →
  s(CASP) reasoning → verdict classification). To measure how much value the KB adds,
  we need a *baseline* that skips the KB and asks a capable LLM the same question directly.

  This baseline routes ALL LLM completions through the repository's existing cached client
  (src/llm_client.py), so:
    - In `replay` mode: zero live API calls, 100% deterministic from cache hits.
    - In `cache_or_live` mode: uses cache when available, falls back to live API otherwise.

  This ensures the Dec 8 dry-run on the 34-question dev set and the Dec 9–10 heldout
  evaluation are reproducible and zero-cost on cache hits.

Anti-leakage note:
  The baseline receives ONLY the raw legal question and a standard instruction.
  It does NOT see s(CASP) rules, KB vocabulary, gold labels, or reference anchors.
  This ensures a fair comparison with the main system.

Modules:
  llm_direct.py    — direct-LLM baseline runner (cache/replay by default)
  heldout_freeze.py — heldout schema/scope validator + SHA-256 freeze receipt
  score_baseline.py — deterministic scorer with grading parity vs answering.py
  compare_systems.py — paired NS vs baseline comparator (2x2 contingency)
  aggregate_ns_runs.py — K-run NS aggregator (mean±std, majority-vote, McNemar)
  run_eval_pipeline.py — single-command orchestrator (inference → score → compare → report)
  export_paper_tables.py — LNCS LaTeX table exporter (split-isolated, anti-leakage)
"""
