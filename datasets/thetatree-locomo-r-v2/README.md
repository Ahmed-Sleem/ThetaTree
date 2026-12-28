# ThetaTree LoCoMo r-label dataset — v2

v2 is a second version of the same dataset. **v1 is still in the repo** at `datasets/thetatree-locomo-r/` and is not changed.

## What v2 changes (and what it does not)

| Issue | v1 | v2 |
|---|---|---|
| Age bias in score A | A multiplies each citation by the message's age, so old messages win | **Fixed.** A2 counts citing questions only (no age multiplier). Correlation of A with age: 0.21 (v1) → 0.02 (v2). |
| Skewed score B | 67% of messages are level 1 | **Only partly fixed.** B2 is a percentile rank of the same B_level. It changes spacing, not the ranking, and adds no new judgement. 67% of messages still share the lowest value (0.33). A real fix needs re-judging messages under a different rubric. |
| Rubric D6 | proposed | **Approved** by the user (see `research/DECISIONS.md`, D6 and D12). |
| Next dataset | LongMemEval/BEAM planned | **Dropped.** Only this LoCoMo dataset is used. |
| D30:05 repair | kept in v1 | **Dropped in v2** (your decision, D13). Question index 69 of conv-50 now has no evidence. Refs 2,820 → 2,819; no-evidence questions 4 → 5. |

## Files

| file | what it is |
|---|---|
| `messages.csv` | one row per message, 5,882 rows |
| `probes.csv` | one row per question, 1,986 rows (from v1, with the D30:05 repair dropped for one question; includes `evidence_ages` for the forgetting curve) |
| `split.csv` | train / dev / test (unchanged; test = conv-41, conv-47) |

## Columns of `messages.csv`

| column | meaning |
|---|---|
| `sample_id`, `msg_index`, `session`, `dia_id`, `speaker`, `split` | identity, as in v1 |
| `age` | messages between this message and the end of its conversation (the old "d") |
| `cited_by_questions` | number of distinct questions whose evidence includes this message |
| `A2_norm` | `cited_by_questions` divided by the largest value in the same conversation (0–1, 4 decimals) |
| `B_level` | the original 1–5 overview level from v1 (rubric R1) |
| `B2_pct` | percentile rank of `B_level` across all 5,882 messages (0–1; ties share the average rank) |
| `B_reason` | the labeller's short reason, from v1 |
| `rubric_version` | `R1` |

## How to read the scores
- Use `A2_norm` when you want "how useful is this message later", without the age effect.
- Use `age` with `probes.csv` when you want the forgetting curve. Age is separate from the score in v2.
- Use `B2_pct` for ranking. Use `B_level` when you want the original 1–5 level.

## Rebuild and check
```bash
python scripts/build_locomo_r_dataset.py --check   # v1 checks
python scripts/build_locomo_r_v2.py --check        # v2 checks; reads v1 outputs
python scripts/build_locomo_r_v2.py                # writes v2
```
v2 is built from v1's `messages.csv` and `probes.csv`, so v1 must pass its check first.

## Known limits (carried from v1)
- Score B is from one labeller. You chose not to commission an independent second labeller for now. A same-agent check agreed on 24/30 (80%). See `datasets/thetatree-locomo-r/process/second_labeller/README.md`.
- The calibration gate R2 was waived (21/30), and you chose to keep the waiver. The first R1 calibration run is void.
- Adversarial probes (446, category 5) should not be mixed into the forgetting curve.
- Five questions have no evidence (four from v1, plus conv-50 question index 69 after the D30:05 repair was dropped).
- LoCoMo conversations are simulated by language models, not recorded from people.
- The message text is not included. Use the original LoCoMo file.

Licence: CC BY-NC 4.0 (the same as v1). Attribution: LoCoMo (Maharana et al., ACL 2024).
