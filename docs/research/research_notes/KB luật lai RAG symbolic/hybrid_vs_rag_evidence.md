# Hybrid / neuro-symbolic legal QA versus LLM+RAG: what the evidence shows (statute yes/no with citation)

Evidence grading used below. "Read" = I fetched the page and read the figure there. "Snippet" = figure seen only in a search-result summary, not verified on the page. "Own" = authors evaluate their own system. "Indep" = third-party evaluation. Sizes are test-set sizes; at 70-110 items one question is about 1 point, so differences of a few points are noise.

Label convention for the report writer (project rule): findings are [ĐÃ CHẠY]-free (nothing was run, only literature read). Facts are tagged [ĐỌC TRANG] or [SNIPPET]; inferences are [ĐỀ XUẤT]; gaps are [CHƯA ĐO].

## 1. COLIEE Task 3/4 (2023-2025): who wins, LLM vs RAG vs logic-based

### Takeaway
Every Task 4 (yes/no entailment against Japanese Civil Code articles) winner I could find is an LLM with prompting; no logic-based or neuro-symbolic system tops a leaderboard. Top accuracy rose from 0.78 (2023) to 0.90 (2025) on small test sets (about 73-101 questions), so the label accuracy of 93/110 (about 85%) in the student's baseline is in the range of the best COLIEE systems.

### Cited Findings
- COLIEE 2023, Task 4: 101 questions; best formal-run accuracy 0.7822 (79/101), JNLP3 using zero-shot LLM (flan-alpaca-xxl) with PromptSource prompts. Second formal team KIS 0.6931 used fine-tuned LUKE/BERT with rule-based components. Trivial "answer No to all" baseline 0.5149. Organisers conclude LLMs are "at least comparable or better than existing models" and warn about possible training-data overlap with exam questions and non-reproducible GPT-4 services (higher non-formal runs 0.8119, 0.8108). [ĐỌC TRANG; organisers' overview, independent of teams] — [COLIEE 2023 overview, PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC11026282/). Note: the page is internally inconsistent about the exam year (2022 vs 2023) and Task 3 top F2 (0.764 in table vs 0.757 in conclusion).
- COLIEE 2023, Task 3 (retrieval): 100 test questions; best F2 0.764 (CAPTAIN, ensemble of LLM-based rankers: Tohoku BERT + monoT5). The top four systems used LLM-based ranking ensembles; the rest used keyword IR. [ĐỌC TRANG] — same source as above.
- COLIEE 2024: 8 teams / 24 runs per organiser slides; winner CAPTAIN2 (flan-T5 with three prompts and voting). Test set reported as 109 queries from the 2023 bar exam. [SNIPPET only; the slide PDFs were unreadable by my fetch tool] — [Task 4 summary slides](https://jurisinformaticscenter.github.io/jurisin2024/COLIEE2024_task4summary.pdf), [Task 3 summary slides](https://jurisinformaticscenter.github.io/jurisin2024/COLIEE2024_task3summary.pdf). Top 2024 accuracy not obtained.
- COLIEE 2025, Task 4: top accuracy 0.9041 (team KIS3), LLM plus prompt engineering; official BaseLine 0.5068. Leaderboard on a participant paper lists 10 teams; the organisers' overview snippet says 11 teams / 29 runs (conflict). Test set 74 per the participant paper, though 0.7397 = 54/73, so the item count is 73 or 74 (conflict). [ĐỌC TRANG for NOWJ paper leaderboard; SNIPPET for organiser overview] — [NOWJ@COLIEE 2025, arXiv 2509.08025](https://arxiv.org/html/2509.08025v1), [COLIEE 2025 overview, Springer](https://link.springer.com/article/10.1007/s12626-026-00199-9) (paywalled/redirect, not read).
- NOWJ 2025 (6th, 0.7397) tried zero/few-shot Qwen-2-72B, Llama-3-70B, Mixtral-8x7B with majority vote; authors say few-shot effect is "inconsistent and unreliable". Dev accuracies spread 0.73-0.86 depending on model/prompt/year, i.e. variance across settings is as large as the gaps between teams. [ĐỌC TRANG, own, same source as above].
- ArgLLMs (argumentation framework: LLM generates pro/con arguments, deterministic gradual-semantics inference over a quantitative bipolar argumentation framework) applied to COLIEE 2025 Task 4: accuracy "similar to the chain-of-thought baseline" and better than over half of official submissions; value claimed is faithful, contestable explanations. A small expert review judged the correct-side arguments sound and faithful in 17 of 20 explanations. [Abstract READ via Crossref, own evaluation, 20-item expert pilot] — [Lindsay et al., JURIX/Legal Knowledge and Information Systems (IOS Press) Dec 2025, DOI 10.3233/FAIA251582](https://api.crossref.org/works/10.3233%2FFAIA251582); method origin [Freedman et al., AAAI 2025, arXiv 2405.02079](https://arxiv.org/abs/2405.02079v2).
- COLIEE 2026 exists (NOWJ@COLIEE 2026, arXiv 2607.16603; another 2026 ensemble paper arXiv 2607.11400) but PDFs were unreadable; no 2026 results obtained. [CHƯA ĐO]
- I found no COLIEE paper in which a logic/Prolog-based (e.g. PROLEG) system competes on Task 4 and wins. A PROLEG position paper states its open problem is supplying case facts to formalised rules. [SNIPPET] — [PROLEG/LPLR paper, CEUR Vol-3437](https://ceur-ws.org/Vol-3437/paper2LPLR.pdf).

### Inferences
- [ĐỀ XUẤT] On the COLIEE evidence the symbolic case is not "higher yes/no label accuracy": LLM prompting already leads and ArgLLMs only match CoT. Any symbolic value claim for the thesis must be about attribution/citation, auditability, as-of-date, or contestability.
- [ĐỀ XUẤT] Because COLIEE test sets are 73-110 items and organisers flag contamination, the thesis's 94/110 closed-book label accuracy is plausibly inflated by memorisation of Vietnamese law/exam-like text; the same caveat applies to every number here.
- [ĐỀ XUẤT] COLIEE Task 4 gives the relevant articles or a retrieval step and scores only the label; it does not score citation correctness, so it does not test the student's 50/110 label+citation metric.

### Gaps
- [CHƯA ĐO] COLIEE 2024 top Task 4 accuracy and exact test size; COLIEE 2025 organiser numbers (paywall); COLIEE 2026 results; any logic-based COLIEE entry with scores.

## 2. Legal RAG hallucination and citation faithfulness: errors a verifier could catch

### Takeaway
Even commercial legal RAG tools produce incorrect or misgrounded answers in roughly 17-33% of responses, and the main error causes (naive retrieval, inapplicable authority, reasoning errors) match the label-right-but-citation-wrong gap in the student's data. Several of these are checkable by deterministic means (does the quoted text exist in the cited article, is the article in force on the date), but the evidence that a symbolic layer, as opposed to a plain verification gate, is needed is absent.

### Cited Findings
- Stanford RegLab/HAI preregistered evaluation, over 200 queries (80 general research, 70 jurisdiction/time-specific, 22 false-premise, 30 factual recall). Hallucination defined as incorrect information or a false assertion that a source supports a proposition. Lexis+ AI 65% accurate; Westlaw AI-Assisted Research 41-42% accurate, hallucinating about one third of responses; Ask Practical Law AI 19-20% accurate; legal tools hallucinate 17-33%; GPT-4 hallucinated more than the legal tools. Incomplete (refusal/ungrounded): Lexis 18%, Westlaw 25%, Practical Law 62%. Inter-rater kappa 0.77 on 48 sampled responses. Cause shares among hallucinated responses (not mutually exclusive): naive retrieval 0.47/0.20/0.34, inapplicable authority 0.38/0.23/0.34, reasoning error 0.28/0.61/0.49, sycophancy 0.06/0.00/0.03 (Lexis/Westlaw/Practical Law). [ĐỌC TRANG; independent of vendors; US case-law and mixed queries, not statute yes/no; closed commercial products] — [Magesh et al., J. Empirical Legal Studies 22:216, 2025; arXiv 2405.20362](https://arxiv.org/html/2405.20362v1).
- ALCE: roughly half of ChatGPT/GPT-4 long-form generations on ELI5 were not fully supported by the passages they cited. [SNIPPET; general-domain, not legal; authors' own metrics with NLI judge that under-counts partial support] — [Gao et al., EMNLP 2023, arXiv 2305.14627](https://arxiv.org/abs/2305.14627).
- Temporal failures in statutory QA (German statutes, 312 expert-validated QA pairs, 115 post-cutoff amendment, 113 pre-amendment, 84 multi-provision): closed-book Claude Sonnet 3.7 24.35% outcome correctness and ChatGPT-5.1 40.00% on post-cutoff amendment questions; RAG with an as-of-date filter reached 86.96% (Claude, RAG-kNN). Pre-amendment: closed-book 0.28-0.54, RAG 0.42-0.83. Ablating the temporal filter caused a "substantial drop" (no figure). The mitigation is regex date extraction plus filtering the corpus to versions valid on the date, with ordinary embedding or table-of-contents retrieval, not a logic engine. LLM judge validated against one expert (192 answers, kappa 0.751). Questions are binary-ish so chance inflates outcome scores. [ĐỌC TRANG; preprint, own evaluation; unofficial statute source buzer.de] — ["Asking For An Old Friend", arXiv 2605.23497](https://arxiv.org/html/2605.23497).
- "Temporal misgrounding" (retrieving/citing the in-force version when an earlier or future one is needed) is documented for French tax law as a versioned-corpus benchmark; CLaw (306 Chinese national statutes, all historical versions) reports most LLMs struggle to reproduce provisions faithfully. [SNIPPET only] — [arXiv 2608.09393](https://arxiv.org/pdf/2608.09393), [CLaw, arXiv 2509.21208](https://arxiv.org/html/2509.21208v1).
- Under-specified inputs: on Colorado unemployment-insurance eligibility scenarios, standard RAG approaches averaged 15% accuracy when information was insufficient; stricter prompting made systems refuse even clear cases; SPEC (Structured Prompting for Evidence Checklists: list missing information before deciding) reached 89% overall and deferred appropriately. Four AI platforms tested; benchmark built with the state agency. [Abstract READ; own evaluation by RegLab authors (Ho lab), ICAIL 2026; dataset size not obtained] — [Afane et al., arXiv 2604.19895](https://arxiv.org/abs/2604.19895).
- Over-refusal risk: a small instruction-tuned model prompted to refuse on insufficient context refused 53.16% of the time even with correct context. [SNIPPET; DPO study, arXiv 2603.19251] — [link](https://arxiv.org/pdf/2603.19251). Know-Or-Not also reports LLMs keep answering out-of-knowledge-base questions despite instructions. [SNIPPET] — [arXiv 2505.13545](https://arxiv.org/html/2505.13545v2).
- InsufficiencyBench (ICML 2026 listing): 202 items (58 base, 144 deficient variants) testing whether models name missing legally material facts. [SNIPPET] — [ICML 2026](https://icml.cc/virtual/2026/80642).

### Inferences
- [ĐỀ XUẤT] The student's gap (93/110 label vs 50/110 label+citation, closed-book 94 vs 36) resembles the "misgrounded / inapplicable authority" categories of Magesh et al. and the ALCE finding of about half of citations unsupported. The measurable weakness of LLM+RAG is attribution, not the label.
- [ĐỀ XUẤT] Errors that a deterministic verifier can catch: quote not present in the cited article (string match); cited article not among retrieved or not in force on the date (metadata); numeric threshold mismatch (extract numbers from the quoted text). These need no formal logic, only quote and metadata checks.
- [ĐỀ XUẤT] The strongest published "as-of-date" gain (24% to 87%) comes from a deterministic metadata filter on RAG, which is a counterpoint to any claim that the date handling needs s(CASP). The student must argue what s(CASP) adds beyond a date filter.
- [ĐỀ XUẤT] The abstention gain (15% to 89%) came from structured checklist prompting, again not symbolic; but it is evaluated by the authors, on a non-Vietnamese, non-Labour-Code domain.

### Gaps
- [CHƯA ĐO] No study isolating numeric-threshold or exception/conflicting-provision errors in statute yes/no RAG with rates. No peer-reviewed number for quote-verification gates (see section 5).

## 3. GraphRAG / KG-augmented legal QA and LLM+solver designs

### Takeaway
Solver-verification designs help on synthetic logic benchmarks but depend entirely on formalisation quality; in legal settings the reported benefits appear only when experts guide the formalisation, and results are on very small query sets. KG-augmented legal RAG shows modest gains in a few weakly-verified studies; I found no clean statute-yes/no head-to-head.

### Cited Findings
- Logic-LM (LLM translates to symbolic form, deterministic solver infers, self-refinement from solver errors): averaged over five datasets (ProofWriter, PrOntoQA, FOLIO, LogicalDeduction, AR-LSAT) +39.2% over standard prompting and +18.4% over chain-of-thought. These are synthetic or exam-logic datasets, not legal text. The released code falls back to CoT when the generated program fails to execute, so accuracy is partly the baseline's. [Abstract READ; authors' own; EMNLP Findings 2023] — [arXiv 2305.12295](https://arxiv.org/abs/2305.12295); fallback claim from [GitHub repo](https://www.github.com/teacherpeterpan/Logic-LLM) via search snippet [SNIPPET].
- LINC (LLM as semantic parser to FOL, Prover9 proves) evaluated on FOLIO and ProofWriter with StarCoder+, GPT-3.5, GPT-4; claims improvement over baselines. [SNIPPET; numbers not obtained; non-legal] — [arXiv 2310.15164](https://arxiv.org/pdf/2310.15164v1).
- LLM+Prolog on insurance coverage (Chubb policy, 9 queries; Stanford Cardinal Care ART/CI rules, 2,020 test cases): vanilla LLM 0.78-0.88 on the Chubb queries; unguided LLM-to-Prolog generally worse than vanilla (GPT-4o 0.60, DeepSeek-R1 0.63); expert-guided Prolog reached 1.00 for GPT-4o, o1, o3-mini on the 9 Chubb queries, but on the large ART/CI sets guided accuracy was 0.37-0.95 depending on model (o1 0.95/0.87; GPT-4o 0.56/0.37; DeepSeek-R1 0.72/0.47) with no vanilla baseline for those sets. Failure modes: exclusions encoded as conjunctions, missing recency criteria, exception over-applied, syntax errors. [ĐỌC TRANG; own evaluation; tiny Chubb set] — [Towards Robust Legal Reasoning, arXiv 2502.17638](https://arxiv.org/html/2502.17638v1); earlier version [arXiv 2410.09904](https://arxiv.org/html/2410.09904v1).
- DeonticBench: 6,232 tasks (US federal tax, airline baggage, US immigration, state housing law). Models can answer by free-form reasoning or by translating statute+facts to executable Prolog. Best frontier/coding LLMs reach only 44.4% on the hard SARA Numeric subset and 46.6 macro-F1 on Housing; supervised fine-tuning and RL improve Prolog generation but "current RL methods still fail to solve these tasks reliably". The abstract does not state that the Prolog route beats direct reasoning. [Abstract READ; authors' own benchmark] — [arXiv 2604.04443](https://arxiv.org/abs/2604.04443).
- Tax-law LLM-to-Prolog (IRC section 121): LLM formalisation plus Prolog solver detected a known inconsistency in the statute; frontier reasoning models parse better than non-reasoning models; unanswered if SWI-Prolog execution fails. [SNIPPET] — [arXiv 2511.11954](https://arxiv.org/pdf/2511.11954).
- KG-RAG vs section-aware vector RAG on a statute corpus: accuracy 0.417 vs 0.329, citation precision 0.661 vs 0.333, equal governing-section recall (0.510), about 2x latency; the abstract allegedly notes a retrieval-path qualification. [SNIPPET ONLY, UNVERIFIED: the search summary attributed this to a Thai PDPA study at CEUR Vol-4079 paper6, but the PDF I fetched showed Universitas Indonesia / GDP Labs author emails, so the attribution or URL may be wrong; treat as unverified.] — [CEUR Vol-4079 paper6](https://ceur-ws.org/Vol-4079/paper6.pdf). Absolute accuracy is low (0.33-0.42).
- Hybrid graph+RAG Neo4j system on Indian law: 70% pass (6.09/10) vs 37.5% (4.16/10) RAG-only, judged by an LLM. [SNIPPET; weak evidence: LLM-as-judge, own evaluation] — arXiv listing from search (not fetched).
- German federal statute graph covers 90.3% of ground-truth citations (coverage, not QA accuracy). [SNIPPET] LegalGraphRAG (arXiv 2605.28120) targets charge prediction, not statute QA. [SNIPPET]
- Faithfulness bottleneck: a 2026 ContractNLI study comparing LLM classification, LLM formal reasoning and Z3 reports "scope laundering" across all models, raising doubts that LLM-based formal reasoning is a proxy for symbolic execution. [SNIPPET, low confidence] — [arXiv 2605.16052](https://arxiv.org/pdf/2605.16052).

### Inferences
- [ĐỀ XUẤT] The symbolic route's accuracy ceiling is set by LLM-to-logic translation. The student's 12/110 symbolic result is consistent with the unguided-formalisation results (worse than vanilla) and with DeonticBench's difficulty findings; it is not an outlier.
- [ĐỀ XUẤT] The only legal positives (guided Prolog 1.00) rest on 9 queries with expert-written helper rules; the large-set results (0.37-0.95) do not demonstrate superiority over plain LLM because no vanilla baseline was run there.
- [ĐỀ XUẤT] Symbolic value is demonstrated, if at all, for deterministic computation (tax/numeric rules, consistency detection), not for open-textured yes/no questions.

### Gaps
- [CHƯA ĐO] SatLM numbers, LLM-ARC, proof-carrying-answer designs, LINC numbers: not found/obtained. No verified GraphRAG-vs-RAG statute yes/no comparison with independent evaluation.

## 4. Negative or mixed results (what not to repeat)

### Takeaway
Unguided LLM-to-logic translation underperforms plain prompting; fallbacks to the LLM mask solver failures; small hand-checkable test sets give optimistic pictures; and prompting-based refusal can overshoot into over-refusal.

### Cited Findings
- Unguided LLM+Prolog worse than vanilla; guided helps only with expert documentation, errors persist at scale. [ĐỌC TRANG] — arXiv 2502.17638 (section 3).
- ArgLLMs, an argumentation-based neuro-symbolic layer, did not beat CoT on COLIEE accuracy. [Abstract READ] — Lindsay et al. 2025 (section 1).
- DeonticBench: frontier models below 50% on rule-reasoning subsets even with Prolog option. [Abstract READ] — arXiv 2604.04443.
- Logic-LM-style pipelines fall back to CoT on solver failure, so reported gains mix two systems. [SNIPPET] — Logic-LM repo.
- COLIEE: fine-tuned and rule-based hybrids (KIS 0.6931 in 2023) trailed zero-shot LLMs. [ĐỌC TRANG] — COLIEE 2023 overview.
- Over-refusal: refuse-if-insufficient prompting refused 53.16% even on sufficient context (small model). [SNIPPET] — arXiv 2603.19251.

### Inferences
- [ĐỀ XUẤT] Do not claim symbolic gains from per-class or small-sample wins; report the vanilla baseline on the identical items, and count solver-fallbacks separately.

### Gaps
- [CHƯA ĐO] Published systematic negative-result papers specifically on legal neuro-symbolic QA are scarce; negative findings here are mostly side observations inside papers that were otherwise positive.

## 5. Practical hybrid patterns and any reported numbers

### Takeaway
The patterns with numbers are RAG-primary with date filtering (24% to 87% on post-cutoff German statute questions) and structured-checklist abstention (15% to 89%); both are non-symbolic prompting/metadata techniques. I found no measured numbers for a quote-verification gate or for a symbolic override restricted to deterministic classes.

### Cited Findings
- RAG with deterministic as-of-date filtering: see section 2 (arXiv 2605.23497). [ĐỌC TRANG, own, preprint]
- Evidence-checklist abstention (SPEC): see section 2 (arXiv 2604.19895). [Abstract READ, own]
- ArgLLMs as a contestable explanation layer over an LLM: accuracy parity with CoT, 17/20 expert-approved explanations. [Abstract READ, own]
- Guided LLM-to-Prolog with expert helper rules for a bounded rule set (insurance coverage): 1.00 on 9 queries, 0.37-0.95 on 2,020-case sets. [ĐỌC TRANG, own]
- Stanford study notes vendors' RAG claims of "hallucination-free" are overstated, supporting an external verification step, but it does not test one. [ĐỌC TRANG, independent]

### Inferences
- [ĐỀ XUẤT] A credible architecture from this evidence: RAG-primary to produce label and citation; a deterministic gate checking that the quoted span exists in the cited article and the article is in force on the date; abstention via a missing-facts checklist; symbolic evaluation only for questions that reduce to numeric thresholds or closed rule sets where a hand-checked rule base exists. Each component is individually supported only by weak or adjacent evidence, and none has a published legal-statute yes/no number.
- [ĐỀ XUẤT] To justify s(CASP), the thesis needs its own measurement on the 110 questions: e.g. accuracy of the symbolic override on the deterministic class versus RAG on the same items, and the count of RAG wrong-citation cases a verifier would have caught.

### Gaps
- [CHƯA ĐO] No reported numbers for quote-verification gates, symbolic override on deterministic classes, or "insufficient information" labels in statute yes/no benchmarks beyond SPEC (domain-specific). No independent replication of SPEC or of the temporal-filter paper.

## Overall critical note
Where symbolic value is NOT demonstrated: (a) yes/no label accuracy (COLIEE leaders are LLM prompting); (b) over plain LLM on open-textured legal text; (c) as-of-date and abstention gains, which came from metadata filters and checklist prompting. Where it is plausibly valuable but weakly evidenced: auditable derivations, contestability (ArgLLMs, 20-item pilot), deterministic computation with expert-written rules (tax/insurance). Source reliability: several 2026 preprints (arXiv IDs 2604-2608) were seen only via snippets or abstract pages and have not been peer-reviewed; several PDFs (COLIEE 2024 slides, NOWJ 2026, ICAIL 2026 full text, DeonticBench full text) were unreadable by the fetch tool.
