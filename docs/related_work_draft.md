# Related Work Draft (LaTeX)

<!-- Draft for the Related Work section of iea_aie2027.tex.
     Three thematic paragraphs; reuse existing \cite keys where present.
     New suggestions marked % TODO(bib): ... — do NOT invent unverified keys. -->

---

## Paragraph 1 — LLM-based Legal QA and Hallucination/Abstention Limitations

Large language models achieve strong surface performance on English legal reasoning
benchmarks such as LegalBench~\cite{guha2024legalbench} and Bar Exam QA, yet they
remain prone to hallucination: fabricating article numbers, inventing case citations,
or asserting conclusions that contradict the very provisions they paraphrase.  For
statutory domains with a closed norm corpus---Vietnamese Labor and Civil Codes---this
is unacceptable: a wrong \emph{``according to Article~X''} is worse than no answer at
all.  Recent work on calibrated abstention (Kadavath et al.; Tian et al.) shows that
LLMs can be prompted to say ``I don't know,'' but the trigger is typically a
low-confidence logit rather than a structural mismatch between the question and the
available knowledge.  LINC~\cite{agarwal2023linc} frames legal fact-finding as logical
constraint satisfaction and reports improved faithfulness, yet it operates over
evidence texts, not over versioned norm corpora where the applicable rule itself
changes across amendment dates.  Our pipeline addresses this gap by grounding every
verdict in a deterministic symbolic proof; when no proof exists the system emits an
explicit \texttt{Insufficient~Basis} or \texttt{Quarantined} verdict rather than a
confident-sounding hallucination.

% TODO(bib): Kadavath et al., "Language Models (Mostly) Know What They Know" (2022)
% TODO(bib): Tian et al., "Confident Confidence Calibration" (2023)


## Paragraph 2 — Logic Programming and Defeasible Reasoning for Statutory Law

The idea of encoding statutory rules as logic programs dates back to early expert
systems in law (Gordon; McCarty) and was formalised through argumentation frameworks
by Dung~\cite{dung1995acceptable} and Sartor~\cite{sartor2005legal}, who showed that
defeasible reasoning---rules with exceptions that themselves admit exceptions---maps
naturally onto non-monotonic logics.  Answer-set programming (ASP) provides a
declarative semantics for such rules, and \textsc{s(CASP)}~\cite{arias2018sasp} extends
ASP with goal-directed, constraint answer-set solving that produces human-readable
justification trees rather than opaque models.  This is critical for legal AI: a judge
or practitioner must see \emph{why} a provision was blocked by an exception, not just
that the output was ``no.''  Logic-LM~\cite{pan2023logiclm} couples an LLM with a
Prolog fact checker over pure first-order logic but stops short of defeasible
negation-as-failure and answer-set decision procedures; it cannot represent
\emph{``Article~35 applies \emph{except} where Article~29 provides otherwise, unless
Article~37.K4 further restricts''}---the nested-exception pattern that pervades
Vietnamese labor law.  Our compilation from parsed statutory text to grounded
\textsc{s(CASP)} programs preserves this nested structure and makes it queryable.

% TODO(bib): Gordon, "The Subjection of Duty" (1995)
% TODO(bib): McCarty, "A Language for Legal Discourse" (1989)


## Paragraph 3 — Temporal Versioning and Neuro-Symbolic Hybrid Pipelines

Statutory law is not static: amending decrees split the normative state along
half-open temporal intervals, and a question answered ``yes'' under the 2019 Code may
become ``no'' after a 2021 decree changes the relevant clause.  Most legal NLP systems
treat the corpus as a single snapshot; version-aware reasoning is rare outside
purpose-built regulatory-tech tools.  In the neuro-symbolic strand, recent hybrid
pipelines (Lambda-Net; Reasoning-with-LM) let an LLM propose a reasoning chain and a
symbolic module verify or repair it, but none address \emph{which version of the rule}
applies at the event date.  Our pipeline closes this gap: stage~$A4$ applies amending
directives through a grammar of six revision patterns ($R1$--$R6$), producing
versioned intervals with explicit $\mathit{previous\_version}$ links; the in-force
rule set is recomputed at the query date $\tau$ before \textsc{s(CASP)} evaluation.
The result is a neuro-symbolic system that is both \emph{temporal}---it tracks which
clause version governs---and \emph{defeasible}---it resolves nested exceptions through
grounded negation-as-failure---without requiring the LLM to memorise amendment dates
or exception chains.

% TODO(bib): Zhong et al., "Lambda-Net: Neurosymbolic Reasoning for Legal QA" (2024)
% TODO(bib): Dash et al., "Neurosymbolic Reasoning with Large Language Models" (2024)

---

## Notes

- All `\cite{...}` keys above (`guha2024legalbench`, `agarwal2023linc`,
  `dung1995acceptable`, `sartor2005legal`, `arias2018sasp`, `pan2023logiclm`)
  match existing entries in `paper/iea_aie2027.tex`.
- New references are marked `% TODO(bib): ...` and must be verified against
  real publications before adding to the `.bib` file.
- Terminology (``Concluded'', ``Refuted'', ``Insufficient Basis'',
  ``Quarantined/Out-of-Scope'') matches `VERDICT_LABELS` in
  `utils/baselines/llm_direct.py` and the paper's abstract.
- Venue style: LNCS, two-column; keep paragraphs tight (~12--15 lines each).
