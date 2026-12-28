# Changelog — v2

## v2.0 — second version of the LoCoMo r-label dataset

### Changed
- **Score A (A2):** age multiplier removed. A2 = distinct citing questions ÷ max in conversation. Correlation with age 0.21 → 0.02.
- **Score B (B2):** percentile rank of the v1 `B_level` across all messages. Spacing change only. No labels were changed.
- **Decision D6 approved** (user), recorded in `research/DECISIONS.md`.

- **D30:05 repair dropped** (decision D13): conv-50 question index 69 now has no evidence. `probes.csv` changed for that one row. Totals: 2,819 references, 5 with no evidence.

### Kept from v1
- `split.csv` (unchanged), `B_level`, `B_reason`, the other evidence rules R1-E.

### Not done
- No new B judgements. The 67% level-1 share is unchanged; re-judging would need a rubric change and is a separate decision.
- No LongMemEval or BEAM. Only this dataset is used.

### Build
- `scripts/build_locomo_r_v2.py` reads v1 outputs and writes v2. v1 is not modified.
