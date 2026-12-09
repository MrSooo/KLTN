# Inheritance Law (BLDS2015) Pipeline Fix — Leak-Free Atomic s(CASP)

## Root cause

The first incarnation scored the nested-exception dev set by cheating:

1. **Gold-anchor leakage.** `eval_inheritance_atomic.py` read the gold `anchor`
   and passed it into `predict_verdict`, which branched on the article string
   (`D621`/`D644`/`D651`/`D652`/`D623`) using accent-normalized question
   keywords. The only s(CASP) interaction was `holds(anchor)` against the
   CLASSIC program — never against `atomic_rules_blds2015_p4.pl`, so the 12
   nested-exception predicates never fired.
2. **Brittle grounding.** `query_grounder.py` matched verbatim gloss substrings,
   so a natural paraphrase ("đánh chết người thừa kế khác ... người chết biết
   chuyện nhưng vẫn để lại tài sản") landed on the wrong article (D615).
3. **Self-satisfying program.** `atomic_rules.py` auto-asserted every rule body
   as a fact, so nothing could ever be unproven; some nested-exception
   predicates were also mapped back onto their own target rule, forming
   negation-as-failure self-cycles (D620.K1, D615, D627, D632, D662).

## Fix

- **`src/atomic_rules.py`** — premise-gated program generation. Rule bodies are
  emitted as *input* predicates (`:- dynamic <atom>/1`) and are never
  auto-asserted, so an ungrounded premise genuinely fails under NAF. Each
  nested-exception predicate is defined from the head of the rule at the
  exception's *implementing* unit (e.g. `D621.K2.EX1 -> D621.K2`); a source that
  maps back onto its own target unit degrades to `false` (the "trừ..." clause is
  already a premise of that base rule).
- **`src/query_grounder.py`** — structured, paraphrase-resilient grounding. A
  curated Vietnamese concept lexicon maps surface paraphrases to a canonical
  inheritance concept (role + head atom + premise facts + nested-exception
  predicate). Two orthogonal gates are kept separate: **scope/topic routing**
  (labor or Civil-Code articles outside 609–662 -> `khong_tra_loi`) and
  **premise-sufficiency gating** (in-scope but a required premise is absent ->
  `chua_du_can_cu`). No gold article id / verdict / rationale field is ever read.
- **`scripts/eval_inheritance_atomic.py`** — asserts only the grounded instance
  facts alongside `atomic_rules_blds2015_p4.pl` and runs two real s(CASP)
  queries per row (the conclusion predicate, and its nested exception).
  `predict_verdict(grounding, pos_proven, exc_proven)` is generic over the
  grounded *role* (`entitlement` / `disqualification` /
  `negative_entitlement`); it has no `anchor` parameter and no article keyword
  branch.
- **`scripts/audit_inheritance_falsifiability.py`** / **`scripts/verify_release_readiness.py`** /
  **`tests/test_inheritance_atomic.py`** — enforce the anti-leakage contract and
  prove the exceptions genuinely fire.

## Honest results (leak-free)

Run the identical pipeline on both files:

| split | accuracy |
|---|---|
| `civil_eval_nested_exceptions.jsonl` (original 15) | **13/15 = 86.7%** |
| `civil_eval_paraphrase.jsonl` (unseen 15) | **14/15 = 93.3%** |

### Error breakdown

| id | gold | predicted | cause |
|---|---|---|---|
| `civ_d1_002` | Refuted | chua_du_can_cu | rule-coverage gap: `BLDS2015.D621.K1.a` (kết án cố ý xâm phạm tính mạng **người để lại di sản**) is absent from `atomic_rules_blds2015_p4.pl` |
| `civ_d2_001` | Concluded | chua_du_can_cu | same D621.K1.a gap (deceased-knew + still-willed rescue cannot be modelled without the K1.a base) |
| `civp_d1_002` (paraphrase) | Refuted | chua_du_can_cu | same D621.K1.a gap |

The flagged paraphrase (`civp_d2_001`, "Ông A đánh chết người thừa kế khác ...
biết chuyện nhưng vẫn để lại tài sản") now routes to **D621** and is correctly
concluded via the real `exception_blds2015_d621_k2_ex1` rescue.

## Reproduce

```bash
# 1. regenerate the premise-gated atomic program
python3 -I src/atomic_rules.py data/processed/a8_rules_blds2015_p4.jsonl --out data/processed

# 2. leak-free eval (original + paraphrase)
python3 -I scripts/eval_inheritance_atomic.py
python3 -I scripts/eval_inheritance_atomic.py --dev data/civil_eval_paraphrase.jsonl --out results/eval_inheritance_atomic_paraphrase.json

# 3. falsifiability audit + unit tests + release gate
python3 -I scripts/audit_inheritance_falsifiability.py
python3 -I -m unittest discover -s tests -p 'test_inheritance_atomic.py' -v
python3 -I scripts/verify_release_readiness.py
```
