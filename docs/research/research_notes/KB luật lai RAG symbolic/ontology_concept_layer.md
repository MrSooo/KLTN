# Closed concept/ontology layer for a legal KB with LLMs (incl. Vietnamese resources)

Evidence grades used below: **A** = primary source, text actually read via fetch (peer-reviewed or full arXiv HTML); **B** = arXiv/CEUR preprint read via fetch, but claim is the authors' own, no replication; **C** = seen only in a search snippet or abstract, full text not read; **D** = my inference (not a finding). Dates are venue years. Many 2026 items are very recent preprints (arXiv ids 26xx); treat as unreviewed unless stated. Several PDFs (Legal-Onto 2022 full text, French-law CEUR paper, Dang et al ACIIDS 2025, CEUR Vol-4092 thesaurus paper) came back as unreadable binary, so those are graded C. No Vietnamese legal Q&A pages were collected. One cited paper (arXiv 2611.11426) is built on Q&A data; I used only its citation-resolution finding, not its data.

---

## 1. Ontology learning / term extraction from legislation with LLMs: closed deduplicated vocabularies, quality evaluation, hypernym induction, grounding (closed-choice vs open generation)

### Takeaway
No paper I found reports a "closed legal vocabulary from a single statute" pipeline with measured term precision. The closest pattern is two-stage: open extraction on a sample, then normalise into a fixed schema, then re-run extraction in closed mode against that schema, with human review. Evidence that closed-choice (candidate-constrained) selection reduces hallucinated labels is consistent but generic (entity linking), not legal-specific; its cost is that it depends on candidate recall.

### Cited Findings
- LLMs4OL 2024 challenge (ISWC 2024) defined three tasks: term typing (A), taxonomy discovery (B), non-taxonomic relation extraction (C); 8 teams in 2025 edition; the organisers report LLMs strong on term typing and taxonomy discovery, and hybrid LLM+rule/retrieval approaches did well. Grade B/C (overview read only via snippet) — [LLMs4OL 2024 overview](https://arxiv.org/pdf/2409.10146), [2025 system paper](https://arxiv.org/html/2508.19428v1)
- A LLMs4OL 2025 system treats taxonomy induction as predicting an is-a adjacency matrix over a GIVEN list of types (closed candidate set). Test F1 for taxonomy discovery is low-to-moderate: 0.56 (MatOnto) best, 0.12 (FoodOn) to 0.30 (SchemaOrg) otherwise (LoRA 0.6B encoder); frozen 4B encoder as low as 0.04 (DOID). Term typing with retrieval-augmented few-shot reached F1 0.6053 on MatOnto vs 0.1188 for embeddings alone. Authors note overgeneralisation on OBI and a large validation-to-test gap. Grade B (general domains, not legal) — [arXiv 2508.19428](https://arxiv.org/html/2508.19428v1)
- Hypernym/is-a induction by LLMs is far from reliable even in the best challenge system (F1 mostly 0.1-0.56), so hierarchy should not be induced unsupervised; use deterministic structure (prefix containment for sub-types) plus human check. Grade D, from the figures above.
- French maintenance-regulation KG (SEMANTiCS 2026, preprint): stage 1 open extraction of typed entities/triples from a sample corpus, label normalisation by embedding fusion, induced object properties with domain/range signatures; stage 2 closed extraction guided by the induced ontology over the full corpus. Fewer than 20% of triples introduce unseen properties in stage 2; class alignment near-complete (R_class about 99.97-99.99%). Fusion shrank entities (Mistral embeddings 74,035 -> 20,827; OpenAI 53,804 -> 38,339). Legal references and numeric labels were excluded from fusion. Authors flag that over-normalising predicates "can hide distinctions that are critical". No human validation reported. Grade B — [arXiv 2607.24551](https://arxiv.org/html/2607.24551)
- Multilingual legal termbase (CN/JA/EN, 35 statutes, 160-article experiment subset): LLM extraction gave 1,311 terms (GPT-4.1) -> 862 after standardisation (34.2% duplicates); hallucinated "spurious terms" 7.0% (39/554) for GPT-4.1 on one law, 0% for Gemini-2.5-pro on another; full-corpus standardisation 41,423 -> 18,845 entries. No precision/recall vs gold reported (authors say open-ended task has no fixed gold); quality scored mostly by LLM judges, with 5 expert reviewers rating 100 random terms per model; no inter-annotator agreement reported. Grade B — [arXiv 2512.12950](https://arxiv.org/html/2512.12950v1)
- GrOIL (CIKM 2026, preprint): 7-stage pipeline builds an OWL TBox from documents, LLM restricted to narrow graph-grounded tasks "without any unconstrained generation step", each term keeps a decision chain to source passages for human review; competency-question coverage 0.85 vs 0.63 (direct LLM) and 0.62 (multi-agent LLM) on a term-life contract, 0.77 vs 0.40/0.44 on a second. Keyword "closed-vocabulary prompting" appears in the PDF metadata; the paper's own definition not read. Insurance contracts, not statutes. Grade B/C — [arXiv 2608.22135](https://arxiv.org/abs/2608.22135)
- Closed-choice vs open generation in entity linking: generative decoders can output entities outside the candidate set; constraining decoding to valid entities improves results (grammar-constrained decoding); candidate-selection pipelines (LELA, EntGPT) retrieve candidates, re-rank, then let LLM choose; smaller k gives higher selection accuracy but lower candidate recall. Another study finds candidate-dependent systems brittle when candidate sets are removed. Grade C (snippets) — [Grammar-constrained decoding](https://arxiv.org/pdf/2305.13971), [LELA](https://arxiv.org/html/2601.05192), [no-candidate-set EL](https://arxiv.org/pdf/2404.11061)
- Statute-structure-first ontology: a 2025 neuro-symbolic accountability paper uses the statute's own structure as the skeleton, segments provisions, extracts operative terms, maps to ontology vocabulary, then has an LLM produce a constraint tied to the source citation. Grade C (snippet) — [arXiv 2512.12109](https://arxiv.org/pdf/2512.12109)
- Evaluating ontology quality: OntoClean meta-property labelling by LLMs, GPT-4 about 96% accuracy on identity and rigidity labels (derived from reported inaccuracy ~4%), GPT-3.5 only ~30-40% on identity/unity; benchmarks were tiny (Mini Pizza ontology, a small upper ontology); runs repeated 30 times; hierarchical input needed (flat lists gave unusable outputs). Grade B, small toy benchmarks — [arXiv 2403.15864](https://arxiv.org/html/2403.15864v1)
- NeOn-GPT study: LLM-generated ontologies differ from expert gold ontologies especially in hierarchy depth and domain-concept coverage. Grade C — [eprints.soton neon_gpt_2](https://eprints.soton.ac.uk/511839/1/neon_gpt_2_final.pdf)
- Bologna study (1,393 competency questions/stories/ontologies cross-checked by two ontology engineers): LLM-based evaluation roughly matches average-user performance, and human performance drops when LLM guidance is wrong. Grade C — [arXiv 2507.14552](https://arxiv.org/html/2507.14552v1)

### Inferences
- [ĐỀ XUẤT] For this KB, "closed" works best as: vocabulary built deterministically (definition articles, article titles, header phrases, repeated head nouns) -> human approves -> LLM only SELECTS an id from a small per-unit candidate list (or abstains), then a machine gate checks the id is in the list and the span is byte-exact in the unit. This matches the two-stage pattern (open sample -> closed extraction) and GrOIL's "no unconstrained generation" stance, but no source tests it on Vietnamese statutes.
- [ĐỀ XUẤT] Add an explicit "none/other" option plus a measured abstain rate; the EL literature shows the cost of closed sets is candidate recall, so the recall of the candidate generator should be measured on a human-labelled sample.
- Hierarchy: given F1 0.04-0.56 for LLM taxonomy discovery, derive sub-type by string-prefix containment (e.g. "người lao động cao tuổi" under "người lao động") and have humans approve the exceptions. Grade D.
- Over-normalisation is a documented risk (French paper), so keep numbers, legal-reference strings and negated/qualified forms out of fusion, as that paper did.

### Gaps
- No LLM ontology-learning paper on a statute with reported term-level precision, junk rate, or hierarchy accuracy against a human gold. [CHƯA ĐO]
- I could not read the French-law CEUR paper (Vol-4293 paper62), CEUR Vol-4092 paper11 (legal thesaurus with concept/definition/scope fragments), or Text2KG Vol-4233 paper 10 (deontic OWL with competency questions); only search snippets available.
- No source quantifying how often LLMs yield truncated or dangling-connective "concepts"; this junk pattern is not described under that name in the literature I found.

---

## 2. Embedding-based synonym merging in legal text: thresholds, antonym/role failure, safer alternatives

### Takeaway
Cosine thresholds for merging are used in practice (0.7 in the French legal KG paper) but with documented over-merge risk, and general embedding models are demonstrably weak on antonyms/negation, so an employer/employee merge is a known failure class. No source tests employer vs employee specifically.

### Cited Findings
- French legal KG merged entity and property labels when cosine similarity > 0.7 (theta_E = theta_P = 0.7) using text-embedding-3-large and mistral-embed-2312; entities grouped by class first; canonical label = most frequent variant; legal references and numeric labels never fused; merge errors not quantified; authors warn over-normalising predicates hides distinctions. Grade B — [arXiv 2607.24551](https://arxiv.org/html/2607.24551)
- Universal embedding models often score a sentence closer to its negation than to a true paraphrase: on STSB pairs rated similar (0.8-1.0) the paraphrase was closer than the negation in only 77.25% of cases, mid-range 51.57%; SemAntoNeg (negation + antonym + double negation) accuracy averaged 58.64% for universal embedders and 33.32% for contextual baselines (random = 33.33%). A parameter-free adapter trained on 200 samples raised universal models to 73.74%. Grade B — [arXiv 2504.00584](https://arxiv.org/html/2504.00584)
- SemAntoNeg original (BlackboxNLP 2022): 3,152-entry test suite; NLI-fine-tuned encoders beat embedding-tuned ones; paraphrase-specific models were mediocre; scores varied widely (paraphrase-mpnet-base-v2 76.1, paraphrase-multilingual-MiniLM-L12-v2 61.8). Grade C (snippet) — [ACL Anthology 2022.blackboxnlp-1.20](https://aclanthology.org/2022.blackboxnlp-1.20)
- Word-level: across BERT, word2vec, GloVe and OpenAI text-embedding-3, the cosine-similarity distributions of antonym pairs and synonym pairs closely resemble each other (only small differences). Grade B — [arXiv 2603.24150](https://arxiv.org/html/2603.24150v1)
- Biomedical sentence-embedding study (BMC Bioinformatics 2019): antonym/negation sentence pairs scored higher average cosine than pairs experts rated highly similar, for every model tested. Grade C (reported via search snippet; PDF unreadable) — [arXiv 2110.15708](https://arxiv.org/pdf/2110.15708)
- Merge quality in LLM-built graphs is a known issue: a human-smuggling KG paper reports LLM graphs have duplicate nodes, with an ablation showing 16.33% average entity-resolution degradation when its modules are removed. Grade C — [arXiv 2510.26486](https://arxiv.org/html/2510.26486v1)
- Vietnamese-group (Dang et al, Informatica 2026) merge test is not embedding-based: triples are dropped if subject, relation and object are identical or synonymous, with no stated threshold, thesaurus or embedding model. Grade A (first 100k of 115k chars read) — [Informatica 37(1)](https://www.informatica.vu.lt/journal/INFORMATICA/article/1398/text)

### Inferences
- [ĐỀ XUẤT] Never auto-merge role nouns by embedding. Employer/employee share almost all context ("hợp đồng lao động", "quyền", "nghĩa vụ"), which is exactly where distributional similarity is highest. Use (a) lexical containment (a term is a sub-type of another if the other is a whole-word prefix/head), (b) the law's own definition articles (Article 3 style "X là ..."), (c) a human review list for any pair a machine proposes.
- [ĐỀ XUẤT] If embeddings are used at all, use them only to RANK candidate pairs for a small human review set, never as the decision. A reported threshold from another language/domain (0.7) cannot be transferred without a Vietnamese check. No Vietnamese threshold evidence found.
- Antonym-role pairs can be added to an explicit "never-merge" list (người lao động / người sử dụng lao động) as a machine gate. Grade D.

### Gaps
- No evaluation of embedding merge thresholds on Vietnamese legal terms, and no test on PhoBERT or Vietnamese sentence embedders for antonym roles.
- No legal-domain paper measuring false-merge rate versus threshold; the French paper does not quantify merge errors.

---

## 3. Atomic propositions / claim decomposition and checking source coverage

### Takeaway
Decomposition methods exist and some measure coverage of the source, but all are for English open-domain text and use LLM judges. Dense X shows atomic propositions help retrieval; Claimify gives the only explicit source-coverage metric. For a statute, coverage is better checked deterministically (byte-exact span presence and unit-wide span accounting).

### Cited Findings
- Dense X Retrieval (Chen et al., EMNLP 2024): propositions defined as atomic, self-contained factoids; proposition-level indexing improved Recall@20 by +10.1 (unsupervised dense retrievers) and +2.7 (supervised) over passages. Authors' own experiments, English Wikipedia (FactoidWiki). Grade B/C (abstract via search snippet) — [arXiv 2312.06648](https://arxiv.org/abs/2312.06648)
- Claimify (Metropolitansky and Larson, ACL 2025): four stages (selection, disambiguation, decomposition, plus context creation); extracts claims only when confident of the intended reading (sentences that cannot be disambiguated are excluded: 2.4-5.4% depending on model); coverage measured at element level (each sentence broken into elements, an element is covered if the claims contain it explicitly or implicitly); GPT-4o: 99.0% claims entailed by source, element-level coverage accuracy 87.9% (macro F1 83.7%), sentence-level 91.8%; removing the Selection stage dropped element-level macro F1 to 54.4%. Coverage was assessed with LLM-based labelling validated on 81% of sentences where labels matched humans. Grade A/B — [ACL Anthology 2025.acl-long.348](https://aclanthology.org/2025.acl-long.348/), [arXiv 2502.10855](https://arxiv.org/html/2502.10855)
- Tension between decomposition and decontextualisation: adding context makes a claim less atomic (DnDScore); FActScore results vary with the decomposition method used (DecompScore); DecMetrics notes current evaluations ignore overlap between claims and whether the decomposed set is complete. Grade C (snippets) — [DnDScore arXiv 2412.13175](https://export.arxiv.org/pdf/2412.13175), [DecMetrics](https://arxiv.org/html/2509.04483)
- In the legal-frame setting, a transformer extracted FLINT frames from the Dutch Aliens Act at 80% accuracy vs 42% for a rule-based method. Grade C, attribution uncertain (one of the Flint search results; not verified which) — [candidate: CEUR Vol-3526 paper-03](https://ceur-ws.org/Vol-3526/paper-03.pdf)

### Inferences
- [ĐỀ XUẤT] Coverage of a unit by its propositions can be checked by machine without an LLM judge: every proposition must carry byte offsets inside the unit; compute the fraction of unit characters (or tokens, minus a stoplist of connectives) covered by union of spans; list uncovered content tokens (numbers, modal verbs, negations) for review. This replaces Claimify-style LLM element labelling, which AGENT_RULES 2.5/4 would not allow as a measure. No paper does exactly this on statutes. Grade D.
- Decontextualisation hurts atomicity (DnDScore), consistent with the project choice to keep actions/facts as local byte-exact spans rather than global atoms.

### Gaps
- No decomposition/coverage evaluation on Vietnamese or on statutory text found.
- I did not read DnDScore/DecMetrics full text; figures not extracted.

---

## 4. Legal ontologies/frameworks for deontic roles and definitions: LKIF-Core, LegalRuleML, Legal-Onto, FIBO-style, Flint

### Takeaway
Every framework separates (i) a small closed set of role/concept classes, (ii) definitions as constitutive statements, and (iii) norms with typed slots. They all assume the role vocabulary is defined once and referenced, not extracted per sentence.

### Cited Findings
- LKIF-Core: library of 15 modules (not one monolith); top module based on LRI-Core with fewer ontological commitments; a legal-role module extends a role module with legal roles/professions; deontic concepts at statement level: right, permission, obligation, prohibition. Grade C (search + GitHub listing) — [LKIF-Core GitHub](https://github.com/RinkeHoekstra/lkif-core), [LKIF core overview](https://researchcollaborations.elsevier.com/en/publications/lkif-core-principled-ontology-development-for-the-legal-domain/)
- LegalRuleML: statements split into facts and norms; norms specialise into constitutive statements (definitions), prescriptive statements and penalty statements; described as a successor to LKIF tailored from RuleML. Grade C — [arXiv 2305.12203](https://arxiv.org/pdf/2305.12203), [arXiv 2001.11245](https://arxiv.org/pdf/2001.11245)
- Flint (Van Doesburg et al, 2016): three frame classes — acts, facts, duties; an act frame holds actor, action, preconditions and resulting changes, with complex preconditions delegated to a fact frame; based on Hohfeld; an RDF/OWL ontology exists. Grade C — [Deontic paradoxes in Flint, arXiv 2212.05893](https://arxiv.org/pdf/2212.05893.pdf)
- eFLINT (v4, 2026 per paper): Fact types (true/false instances), Act types (fact types whose instances can be performed; implicit actor), Duty types (holder and claimant plus violation conditions), `Conditioned by` preconditions (conjunctive), postconditions `Creates/Terminates/Obfuscates`, `Extend` for adding clauses, derivation `Derived from` / `Holds when` (multiple rules combine disjunctively). Cites Hohfeld, Jones and Sergot, Searle. Grade B — [arXiv 2511.12276](https://arxiv.org/html/2511.12276)
- Legal-Onto / Rela-model (Vietnamese): foundation components are concepts, relations between concepts, operators and inference rules (Rela-model by Do and Nguyen, extended to law as "Legal Rela-model"); Legal-Onto (ENASE 2022) combines a relational-knowledge ontology with a graph of keyphrases modelled as a conceptual graph, applied to Vietnamese Land Law. The 2022 full text could not be read. Grade C — [Legal-Onto, SCITEPRESS 2022](https://www.scitepress.org/Papers/2022/110663/)
- The Informatica 2026 version uses ontology as the conceptual layer and a knowledge graph as the implementation layer; nodes = ontology concepts plus document keyphrases; edges = expert-defined concept relations plus keyphrase co-occurrence in the same article; TF-IDF edge weights. The ontology is expert-built. Grade A — [Informatica 37(1)](https://www.informatica.vu.lt/journal/INFORMATICA/article/1398/text)
- Definition handling in statutes: Legal-BERT paragraph classifier for definition detection in the U.S. Code; a legal-thesaurus paper splits a definition into concept, definition and scope fragments. Grade C — [CEUR Vol-4092 paper11](https://ceur-ws.org/Vol-4092/paper11.pdf)
- Text2KG paper encodes deontic norms with disjoint compliant/violating subclasses, using UK Highway Code, checked by competency questions and syntax validation. Grade C — [CEUR Vol-4233](https://ceur-ws.org/Vol-4233/Text2KG_Paper_ID_10.pdf)
- I did not find FIBO-style legal-definition slots in a fetched source. Search did not surface FIBO.

### Inferences
- [ĐỀ XUẤT] Slot template for a vocabulary entry, assembled from these frameworks and not taken from any single paper: id, canonical label, type (role | state | quantity | defined term), definition span (byte-exact, from definition article) or "none", scope (article/law), parent (by prefix containment), surface variants (byte-exact, human-approved), never-merge-with list. Roles map to LKIF legal-role/Flint actor; states map to Flint fact; quantities map to numeric facts with unit; defined terms map to LegalRuleML constitutive statements.
- Hohfeldian slots (holder/claimant/actor/act/precondition) belong to the norm layer, not the concept layer; keeping concept vocabulary small and norm slots typed follows Flint/eFLINT.

### Gaps
- Could not verify FIBO conventions or LegalRuleML slot-level detail from primary sources; LKIF facts are from search/GitHub only.

---

## 5. Vietnamese NLP resources; what the Dang/Nguyen group claims and how they evaluate

### Takeaway
Segmentation (VnCoreNLP) and PhoBERT exist and are the standard, but there is contested evidence on whether word segmentation is appropriate, and I found no Vietnamese legal term-extraction or definition-extraction dataset. The supervisor group's Informatica 2026 paper is expert-built ontology plus KG; it does not describe embedding/thesaurus merging or LLM construction.

### Cited Findings
- VnCoreNLP: Java toolkit (segmentation, POS, NER, dependency parsing); RDRSegmenter reported 97.90% F1 for word segmentation (2018). PhoBERT (2020) was pre-trained on RDRSegmenter-segmented text and recommends it for downstream use. Grade A/B (search snippets, well-known) — [VnCoreNLP arXiv 1801.01331](https://arxiv.org/pdf/1801.01331), [PhoBERT arXiv 2003.00744](https://arxiv.org/pdf/2003.00744)
- AAAI 2025 (Nguyen, Nguyen, Nguyen): argues Vietnamese words are not constructed from syllables and that word segmentation is not appropriate for Vietnamese text understanding; segmentation-free ViWordFormer matches/surpasses segmented baselines on understanding tasks; a later ACL paper notes comparisons were limited to simpler architectures. Grade B/C — [AAAI 39(22) 34581](https://ojs.aaai.org/index.php/AAAI/article/view/34581), [citing ACL 2026 paper](https://aclanthology.org/2026.acl-long.472.pdf)
- Vietnamese legal IR used VnCoreNLP + fine-tuned PhoBERT + BM25+ (retrieval, not term extraction). Grade C — [arXiv 2209.14494](https://arxiv.org/pdf/2209.14494)
- Vietnamese legal resources found: ViLegalNLI (42,012 premise-hypothesis pairs from statutes), VLQA (3,000+ citizen questions annotated by professionals; Q&A resource, NOT to be collected), VLSP 2023 LTER (legal textual entailment), VLegal-Bench (benchmark for LLM Vietnamese legal reasoning), VLSP 2025 legal SLM corpora. None is a term/definition-extraction resource. Grade C — [VLQA arXiv 2507.19995](https://arxiv.org/abs/2507.19995v1), [VLSP 2023 LTER arXiv 2403.03435](https://arxiv.org/pdf/2403.03435), [VLegal-Bench arXiv 2512.14554](https://arxiv.org/html/2512.14554v4)
- Vietnamese legal ontologies: ViLO (core ontology of Vietnamese legal documents, Vietnam Journal of Computer Science 2022, built with domain experts, validated with FOCA); a Labour-law ontology for search (PeerJ CS 2024); Ngo, Nguyen, Le-Khac (Vietnam J. Computer Science 2024) ontology-based knowledge map for linked data from about 325,000 legal documents. Grade C (page fetches returned 403 so only snippets) — [ViLO DOAJ](https://doaj.org/article/8d84d88452424430ab3720955b5fd484), [PeerJ cs-1786](https://peerj.com/articles/cs-1786), [VJCS 2024 DOAJ](https://doaj.org/article/40a17b6c71f94dae8712238e707be504)
- Dang et al (Pham, Dang V. Dung, Ngo, Nguyen, Do, Selamat, Hien D. Nguyen), "Ontology-Based Knowledge Graph Approach for Legal Queries", Informatica 37(1):159-192, Jan 2026: Legal-Onto built by experts, KG with 90 concepts, 49 relations, 616 nodes, 1,239 edges on Vietnamese road-traffic law (36 articles, 306 clauses, 762 points); 166 of 201 queries correct (82.6%); Top-5 accuracy 0.561, Top-50 0.671, with a baseline "TPS" higher at Top-50 (0.688); compared with ChatGPT-4o and Gemini 2.5 on 171 queries (Gemini 93.3% on conceptual questions, ~25.8% of its violation answers needed updating). Triples repeating without new content are removed and relations with same meaning merged; no formal test of "meaningless" given; no embeddings or thesaurus; the reviewer notes internal inconsistencies between text and Table 3. Grade A (about 87% of text read) — [Informatica 37(1)](https://www.informatica.vu.lt/journal/INFORMATICA/article/1398/text)
- Another ACIIDS 2025 paper "Knowledge graph-based legal query system with LLM and RAG" by the same group appears only as a reference title; its content was not retrieved. Grade C (title only) — cited inside the Informatica paper.
- Structure-first alternative from a Vietnamese group (HCMUT) ViHERMES (Feb 2026): regulatory KG built deterministically (Document/Clause/Article nodes, rule-pattern edges like "sửa đổi Điều X" for amends/replaces/refers-to); no LLM in graph construction, no entity dedup step; F1 0.8334 on its own LLM-generated multihop benchmark. Grade B — [arXiv 2602.07361](https://arxiv.org/html/2602.07361)
- Vietnamese legal citation/version study (arXiv 2611.11426, Nov 2026 preprint): 67,868 cited provisions of which 61,487 resolved to a dated version; 36% of 78,361 answers with resolved citations cite a law no longer in force; every node and edge records source and method. Relevant as provenance practice; built on Q&A data not to be collected. Grade B — [arXiv 2611.11426](https://arxiv.org/abs/2611.11426)

### Inferences
- The brief's description of the supervisor group ("LLM-based graph construction with embedding/thesaurus synonym merging") is NOT confirmed by the paper I read; the Informatica paper merges by identity/synonymy judgment without stating method. Whether the ACIIDS 2025 paper does so is [CHƯA ĐO]; ask the group or read it.
- Their evaluation is end-to-end query accuracy on one law, not term-level precision or hierarchy accuracy; there is no reported junk-concept rate. A closed-vocabulary KB that reports vocabulary precision plus end-to-end accuracy would be a clear methodological addition. Grade D.
- Legal-Onto's concept count (90 concepts for a 36-article law) is small and expert-defined, i.e. already the "closed vocabulary" pattern proposed here, which supports the design direction. Grade D.
- Because AAAI 2025 questions segmentation and PhoBERT requires it, keep segmentation as an optional analysis aid (e.g. syllable-n-gram containment), not as the unit of the vocabulary. Grade D.

### Gaps
- No Vietnamese legal term list or definition-extraction dataset located; "ViLegal" as a named resource not found as such.
- Legal-Onto 2022 evaluation, ViLO classes, PeerJ ontology details unread (PDF binary / 403).
- Whether the group's synonym merging uses embeddings in the ACIIDS 2025 paper is unknown.

---

## 6. Human review cost: a defensible protocol for a student approving a closed vocabulary

### Takeaway
A closed vocabulary of a few hundred entries is small enough to review as a census; sampling is for the assignment layer (unit-to-concept links). The literature gives few concrete protocols; most LLM-ontology papers report no agreement statistics.

### Cited Findings
- The legal termbase paper used 5 expert reviewers over 100 randomly sampled terms per model and reported no inter-annotator agreement. Grade B — [arXiv 2512.12950](https://arxiv.org/html/2512.12950v1)
- One ontology-extension paper reports Fleiss weighted observed agreement among evaluators; sample size and values not retrieved. Grade C, source attribution uncertain (search result list, snippet not tied to a URL with certainty; candidate: OntoExtend) — [arXiv 2607.17963](https://arxiv.org/pdf/2607.17963)
- A taxonomy-scaling study found LLM classifications were superior in all examined cases (all 9 false negatives and 7 false positives in the human labels were human errors) and proposes auto-accepting high-confidence LLM predictions while flagging ambiguous ones for experts. Grade C, attribution uncertain (snippet not tied to a specific URL; candidate: this paper) — [arXiv 2506.08422](https://arxiv.org/pdf/2506.08422)
- GrOIL keeps a decision chain per term back to source passages "to support human review". Grade B — [arXiv 2608.22135](https://arxiv.org/abs/2608.22135)
- Claimify validated its LLM labels against human annotation and used the 81% of sentences where they agreed. Grade B — [arXiv 2502.10855](https://arxiv.org/html/2502.10855)

### Inferences
- Binomial arithmetic computed by me (Wilson 95% intervals; `python3 -I`, not a cited finding) [ĐÃ CHẠY, scratch calculation]: 0 errors in 50 reviewed items bounds the true error rate at <= 7.1%; 0/100 -> <= 3.7%; 5/100 -> 2.2%-11.2%; 10/100 -> 5.5%-17.4%; 0/300 -> <= 1.3%. Rule of three: 0 errors in n items gives about 3/n at 95%.
- [ĐỀ XUẤT] Protocol: (1) census review of every vocabulary entry (a few hundred, with definition span and example unit shown side by side; a student can do about 100 per hour of focused work, an assumption not a finding); (2) a seeded random sample of 100 unit->concept assignments per batch, reviewed with the byte-exact span next to the chosen id, report error rate with Wilson interval; (3) all pairs proposed for merging or sub-typing reviewed individually; (4) second reviewer (supervisor or a peer) labels a 50-item sub-sample to report Cohen's kappa for the two-label decision "accept/reject" (kappa from a 50-item sample is imprecise; report the interval); (5) freeze thresholds before looking at results (consistent with AGENT_RULES 6.1).
- The agent must not read the human sample for the project owner (project rules reserve semantic review to the owner); the tooling should only draw the seeded sample and render a deterministic Vietnamese back-translation card.

### Gaps
- No source gave a recommended review sample size for LLM-built ontologies or an agreement benchmark for term acceptance; the numbers above are statistical arithmetic, not an established protocol. [CHƯA ĐO]
- Reviewer throughput figures not found.

---

## Process notes
- Tool budget exceeded the usual 15 calls (about 30) because of seven sub-questions; several fetches returned unreadable PDFs or 403, so those items are Grade C and flagged.
- The three arXiv ids with prefixes 2607/2608/2611 (SEMANTiCS 2026, CIKM 2026, Vietnamese ontology) are preprints dated within the last six months relative to 2026-12; no peer-review outcome checked.
