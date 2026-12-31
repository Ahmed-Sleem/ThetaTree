# Label check: is the usefulness label just message length?

Data: `datasets/thetatree-locomo-r-v2/` (origin `800c759`), LoCoMo `locomo10.json`.
Messages: 5,882 across 10 conversations. Script: `label_check.py` (this folder).
Words = whitespace word count of the message text. log words = log(1 + words).

## Words about the labels

- **A2_norm**: how many questions cite this message, divided by the largest count in its conversation.
- **B2_pct**: a second usefulness label (percentile-style). 66.9% of messages sit at its lowest value.
- **cited**: raw number of questions that cite the message.

## Numbers

### Label shape
| Item | Value |
|---|---|
| Messages | 5,882 |
| Messages cited by at least one question (cited > 0) | 24.3% |
| A2 = 0 share | 75.7% |
| B2 at lowest value share | 66.9% |
| Messages cited ≥ 2 times, share of all messages | 12.8% |

### Relation to length
| Measure | Value |
|---|---|
| Spearman(A2, log words) | 0.348 |
| Spearman(B2, log words) | 0.521 |
| Spearman(cited, log words) | 0.346 |
| R² of A2 on log words (linear) | 0.096 |
| R² of B2 on log words (linear) | 0.257 |
| Spearman(A2, B2) | 0.569 |
| Spearman(A2 residual, B2 residual), both after removing log words | 0.486 |

### Can length alone tell the labels apart? (AUC for cited ≥ 1)
| Score | AUC |
|---|---|
| log words | 0.728 |
| B2 | 0.809 |
| A2 | 1.000 (A2 > 0 exactly when cited ≥ 1) |

### Within length bins (quintiles by words)
| Words range | n | cited | AUC A2 | AUC B2 |
|---|---|---|---|---|
| 1–12 | 1,220 | 93 | 1.000 | 0.661 |
| 12–17 | 1,426 | 187 | 1.000 | 0.783 |
| 17–23 | 1,398 | 281 | 1.000 | 0.766 |
| 23–32 | 1,323 | 404 | 1.000 | 0.764 |
| 32–87 | 1,258 | 606 | 1.000 | 0.739 |

### Logistic log-loss for predicting cited ≥ 1 (lower is better)
| Inputs | Log-loss |
|---|---|
| log words only | 0.4932 |
| log words + B2 | 0.4063 |
| log words + A2 | 0.0803 |

## Verdicts

1. **Length check: PASS.** A2 and B2 are only partly explained by length (R² 0.10 and 0.26). After removing length, A2 and B2 still agree (0.486).
2. **Label as an independent signal: FAIL.** A2 is the citation indicator itself, so it is the same fact as the evidence used in the recall tests. Any test that uses A2 checks whether the scorer matches the citations, not whether it finds useful messages in general.
3. **Class balance: FAIL.** Only 24.3% of messages are positive for A2 and 75.7% are zero, so models can score well by predicting "not useful".

## Open decisions (not yet made)

- Which label is the training target and which is the test target.
- How to handle the 75.7% negatives in training (for example class weights or balanced sampling). This does not change the test set.
- Whether the citations used to build the label should be split by question fold, so the label used in a test fold does not come from that fold's own questions.

## Added: normalization check

See `norm_check.py` and `norm_check_output.txt` (this folder). Dividing by the conversation maximum keeps the order inside each conversation. Pooled Spearman with log words: A2 0.348, raw count 0.346, cited/questions 0.347, binary 0.339.

## Added: decisions

See `research/LABEL_DECISIONS.md` for the circle fix, imbalance plan (class-weighted loss, no data dropped), length rule, and the architecture proposal. All numbers in one place: `results/ALL_NUMBERS.md`.
