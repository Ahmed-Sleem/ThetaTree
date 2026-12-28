# ThetaTree r-labels for LoCoMo (v1, rubric R1)

Per-message labels for the 10 LoCoMo conversations (`snap-research/locomo`, `data/locomo10.json`).
These are DERIVED labels only. The raw conversations are not included here; fetch them with `scripts/fetch_datasets.sh locomo`.

## Files
- `<sample_id>.csv`: one row per message, in chronological order (5,882 rows total).
- `worksheets/<sample_id>_A.md`: the hand tally for score A, with rule R1-E changes logged.
- `worksheets/<sample_id>_batch_notes.md`: batch log for score B.
- `REPORT.md`: the agent's completion report.

## Columns
| column | meaning |
|---|---|
| `sample_id`, `msg_index`, `speaker`, `session`, `dia_id` | identity of the message (`msg_index` is 0-based, chronological) |
| `A_raw` | sum over questions citing this message of `d`, where `d = N-1-msg_index` and `N` = messages in the conversation |
| `A_norm` | `A_raw` divided by the maximum `A_raw` in the same conversation, 4 decimals |
| `B_level` | overview-ness, 1–5 (rubric R1, see `research/RUBRIC_R1.md`) |
| `B_score` | `(B_level-1)/4` |
| `B_reason` | short reason for the level |
| `notes` | `UNSURE` or `image-only` where relevant |
| `batch_id`, `rubric_version` | batch of 40 messages; rubric version `R1` |

## Score A — definition
Future usefulness, evidence-based. A message is credited with `d` each time a question lists its `dia_id` as evidence. Because every question is asked at the end of the conversation, `d` equals the message's age. So A favours old messages that are cited often. This is intended for the forgetting test, but it is a known bias.

## Evidence rule R1-E (applied to the raw evidence strings)
Split on `;` and spaces; repair `D:11:26` to `D11:26`; repair `D30:05` to `D30:5`; drop the bare token `D`; count each id once per question. Totals: 2,820 references (conv-26 251, conv-30 131, conv-41 251, conv-42 373, conv-43 343, conv-44 238, conv-47 245, conv-48 344, conv-49 376, conv-50 268). Full table: `research/DATASET_ISSUES.md`.

## Score B — definition
Overview-ness, judged by hand from the message alone (never from its questions or evidence), with rubric R1. Level 1 dominates in most conversations, so B is strongly skewed.

## Verify
`python scripts/check_r_labels.py` recomputes A from the raw file and checks the B fields. It exits 0 when everything passes.

## Known limits
- Scores were assigned by hand. Calibration gate R2 scored 21/30 against the auditor's key (limit was 4). The gate was waived by the user; see `research/DECISIONS.md` D9.
- Batch-size deviations: conv-41 has one batch of 63 rows and conv-47 one of 49 rows (instead of 40). conv-48 has a one-row final batch with no reread note. Recorded here; the batch size does not change the per-row judgment.
- Score A was tallied by hand and cross-checked by script. One duplicate in conv-50 was corrected by the auditor (see `worksheets/conv-50_A.md`).
- Licence: LoCoMo's terms must be checked before public release. Attribution to the LoCoMo authors is required.
