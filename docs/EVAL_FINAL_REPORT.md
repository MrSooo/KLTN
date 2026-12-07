# Labor Nested-Exception Benchmark — `lld2019`

Live `library(scasp)` inference + deterministic symbolic ceiling + `V_legal` static scan.

## Summary
- **Accuracy: 30/47 = 63.8%**
- s(CASP) engine: **live**
- s(CASP) exception blocking: `holds('LLD2019.D35.K2.e')` -> **no model (blocked)** (pipeline exception C_798cfde0)

## Per-verdict breakdown
| verdict | total | correct | accuracy |
|---|---|---|---|
| Concluded | 26 | 18 | 69.2% |
| Refuted | 11 | 3 | 27.3% |
| Insufficient Basis | 5 | 4 | 80.0% |
| Quarantined/Out-of-Scope | 5 | 5 | 100.0% |

## Accuracy by nested exception depth
| depth | total | correct | accuracy |
|---|---|---|---|
| $d=1$ | 21 | 16 | 76.2% |
| $d=2$ | 19 | 9 | 47.4% |
| $d=3$ | 6 | 4 | 66.7% |

## Counterfactual pair consistency
- pairs: 3, consistent: 1

## Symbolic verifier — 5 graph-error families (S_scan)
| family | count |
|---|---|
| dead_rule | 0 |
| duplicate | 0 |
| broken_link | 0 |
| blocking_cycle | 0 |
| contradiction | 0 |

## Per-case results
| id | depth | gold | predicted | scasp(holds anchor) | ok |
|---|---|---|---|---|---|
| lab_d1_001 | 1 | Concluded | Concluded | SAT | ✓ |
| lab_d1_002 | 1 | Concluded | Concluded | SAT | ✓ |
| lab_d2_001 | 2 | Concluded | Concluded | SAT | ✓ |
| lab_d2_002 | 2 | Refuted | Refuted | SAT | ✓ |
| lab_d2_003 | 2 | Refuted | Refuted | SAT | ✓ |
| lab_d3_001 | 3 | Concluded | Concluded | SAT | ✓ |
| lab_d3_002 | 3 | Concluded | Concluded | SAT | ✓ |
| lab_cf_001 | 1 | Concluded | Concluded | SAT | ✓ |
| lab_cf_002 | 1 | Refuted | Refuted | SAT | ✓ |
| lab_ins_001 | 1 | Insufficient Basis | Insufficient Basis | SAT | ✓ |
| lab_ins_002 | 1 | Insufficient Basis | Insufficient Basis | SAT | ✓ |
| lab_quar_001 | None | Quarantined/Out-of-Scope | Quarantined/Out-of-Scope | — | ✓ |
| lab_quar_002 | 1 | Quarantined/Out-of-Scope | Quarantined/Out-of-Scope | — | ✓ |
| lab_quar_003 | 1 | Quarantined/Out-of-Scope | Quarantined/Out-of-Scope | — | ✓ |
| lab_d1_003 | 1 | Concluded | Concluded | SAT | ✓ |
| lab_d1_004 | 1 | Concluded | Concluded | SAT | ✓ |
| lab_d1_005 | 1 | Refuted | Concluded | SAT | ✗ |
| lab_d1_006 | 1 | Concluded | Insufficient Basis | SAT | ✗ |
| lab_d1_007 | 1 | Concluded | Refuted | SAT | ✗ |
| lab_d2_004 | 2 | Concluded | Concluded | SAT | ✓ |
| lab_d2_005 | 2 | Concluded | Concluded | SAT | ✓ |
| lab_d2_006 | 2 | Refuted | Concluded | SAT | ✗ |
| lab_d2_008 | 2 | Concluded | Insufficient Basis | SAT | ✗ |
| lab_d3_003 | 3 | Concluded | Concluded | SAT | ✓ |
| lab_d3_004 | 3 | Concluded | Concluded | SAT | ✓ |
| lab_d3_005 | 3 | Concluded | Insufficient Basis | SAT | ✗ |
| lab_cf_004 | 1 | Refuted | Concluded | SAT | ✗ |
| lab_cf_005 | 2 | Concluded | Insufficient Basis | SAT | ✗ |
| lab_ins_004 | 1 | Insufficient Basis | Insufficient Basis | SAT | ✓ |
| lab_ins_005 | 2 | Insufficient Basis | Insufficient Basis | SAT | ✓ |
| lab_quar_006 | 1 | Quarantined/Out-of-Scope | Quarantined/Out-of-Scope | — | ✓ |
| lab_d2_009 | 2 | Concluded | Insufficient Basis | SAT | ✗ |
| lab_d2_010 | 2 | Concluded | Insufficient Basis | SAT | ✗ |
| lab_quar_007 | 1 | Quarantined/Out-of-Scope | Quarantined/Out-of-Scope | — | ✓ |
| lab_new_d35_001 | 2 | Concluded | Concluded | SAT | ✓ |
| lab_new_d36_001 | 1 | Concluded | Concluded | SAT | ✓ |
| lab_new_d36_002 | 2 | Refuted | Concluded | SAT | ✗ |
| lab_new_d46_001 | 2 | Concluded | Concluded | SAT | ✓ |
| lab_new_d46_002 | 2 | Refuted | Insufficient Basis | SAT | ✗ |
| lab_new_d37_001 | 2 | Refuted | Concluded | SAT | ✗ |
| lab_new_d37_002 | 2 | Refuted | Concluded | SAT | ✗ |
| lab_new_d35_002 | 1 | Concluded | Concluded | SAT | ✓ |
| lab_new_d169_001 | 3 | Concluded | Insufficient Basis | SAT | ✗ |
| lab_new_d36_003 | 1 | Concluded | Concluded | SAT | ✓ |
| lab_gold_b05 | 2 | Refuted | Concluded | SAT | ✗ |
| lab_gold_b13 | 2 | Concluded | Concluded | SAT | ✓ |
| lab_gold_b24 | 1 | Insufficient Basis | Concluded | SAT | ✗ |

Notes: `predict_verdict()` is a hand-encoded deterministic ceiling over
`data/labor/concept_book.json`, so the accuracy above is a symbolic upper bound,
not the output of an LLM arm. The `scasp` column probes `holds(<article anchor>)`
only; it is not the nested-exception blocking check, which is the smoke row below.

## Live s(CASP) model (representative)
#### `holds('LLD2019.D35.K1.a')` — no incoming exception, model exists
```
ANSWER: yes
MODEL:
[not blocked(LLD2019.D35.K1.a),not has_exception(LLD2019.D35.K1.a),holds(LLD2019.D35.K1.a),in_force(LLD2019.D35.K1.a)]
TREE:
query-[goal_origin(holds(LLD2019.D35.K1.a),<clause>(0x1d7ba579ce0))-[goal_origin(in_force(LLD2019.D35.K1.a),<clause>(0x1d7ba559a80))-[],(not blocked(LLD2019.D35.K1.a))-[(not has_exception(LLD2019.D35.K1.a))-[]]]]
```
#### `holds('LLD2019.D35.K2.e')` — blocked by pipeline exception_of
```
ANSWER: no
```
