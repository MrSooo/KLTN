# Pipeline Refinement Phase Summary

## Branch: `feature/neuro-symbolic-legal-cot` | Commit Base: `db6b8f8f`

## Results: Baseline v1 vs Refined v2

### Config A (Keyword + s(CASP))
| Metric | Baseline v1 | Refined v2 | Delta |
|--------|-------------|------------|-------|
| **Overall (N=56)** | 28/56 = 50.0% | 31/56 = 55.4% | **+5.4%** |
| **In-Scope (n=36)** | 13/36 = 36.1% | 15/36 = 41.7% | **+5.6%** |
| **Out-of-Scope (n=20)** | 15/20 = 75.0% | 16/20 = 80.0% | **+5.0%** |
| E1 failures | 3 | 3 | 0 |
| E2 failures | 12 | 6 | **-6 (50% reduction)** |
| E3 failures | 13 | 16 | +3 |

### Config B (LLM + s(CASP))
| Metric | Baseline v1 | Refined v2 | Delta |
|--------|-------------|------------|-------|
| **Overall (N=56)** | 31/56 = 55.4% | 32/56 = 57.1% | **+1.7%** |
| **In-Scope (n=36)** | 14/36 = 38.9% | 15/36 = 41.7% | **+2.8%** |
| **Out-of-Scope (n=20)** | 17/20 = 85.0% | 17/20 = 85.0% | 0 |
| E1 failures | 0 | 0 | 0 |
| E2 failures | 14 | 9 | **-5 (36% reduction)** |
| E3 failures | 11 | 15 | +4 |

## Key Changes
1. **Route Reordering**: D39 moved to END of QUESTION_TEXT_ROUTES
2. **OOS Pattern Cleanup**: Removed broad `["tien thuong"]`, added specific patterns
3. **Enhanced D36 Routes**: Court sentences, restructuring, maternity scenarios
4. **KB Rule Splitting**: D35.K2.b and D35.K2.c split into independent OR-semantics rules
5. **Baseline Archived**: `results/eval_luatvietnam_e2e_v1_baseline.json`

## Files Modified
- `scripts/eval_luatvietnam_e2e.py` - Route reordering + OOS patterns
- `data/processed/a9_lld2019_labor.pl` - KB rule splitting (D35.K2.b, D35.K2.c)
- `LUATVIETNAM_EVAL_SUMMARY.md` - Updated with v1 vs v2 comparison
- `results/eval_luatvietnam_e2e_v1_baseline.json` - Archived baseline

## Dominant Bottleneck Shifted: E2 (routing) → E3 (KB granularity)