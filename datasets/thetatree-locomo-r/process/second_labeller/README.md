# Second-pass check of score B (sample of 30)

**Status: done, with a limit.** This is a second pass by a different labeller *run* (the same agent, in a later session), not an independent human or second model. It is a self-consistency check. A truly independent second labeller is still recommended before publication.

## Method
- Sample: 30 messages drawn with `random.Random(20261223)` from the six **train** conversations (conv-26, conv-42, conv-43, conv-48, conv-49, conv-50). No test or dev conversation was used.
- The item file (`SAMPLE_ITEMS.md`) holds text only. The key (`_sample_key_ids_only.csv`) holds IDs only. No existing B value was visible while scoring.
- Scored with `research/RUBRIC_R1.md`, judging each message alone.
- Results: `RESULTS_second_labeller.csv`. Comparison done only after results were written.

## Result
- Exact agreement: **24/30 (80.0%)**. Mean absolute difference: **0.367 levels**.
- Disagreements (existing label → second pass):

| item | conv | dia_id | existing | second | note |
|---|---|---|---|---|---|
| 07 | conv-50 | D4:21 | 1 | 4 | general pattern: passion for car work |
| 08 | conv-50 | D18:5 | 1 | 4 | life direction (music) |
| 11 | conv-42 | D3:12 | 3 | 2 | local offer of a cake |
| 13 | conv-48 | D24:8 | 2 | 3 | childhood background |
| 25 | conv-26 | D15:6 | 2 | 1 | question with no content |
| 30 | conv-48 | D21:8 | 2 | 4 | current plan: internships |

- Direction: no consistent bias. Three rows were scored higher by the second pass and three lower.

## What this means
- Score B is consistent with the rubric at about 80% on this sample. The earlier 21/30 calibration (on a different item set) is consistent with this order of agreement.
- The disagreements are mainly at the 1/4 boundary and the 2/3 boundary, where the rubric's tie-break rules matter. The rubric is adequate, but tie-break guidance on "still considering" plans could be clearer.
- No labels were changed as a result of this check. Changing them would need a decision.
