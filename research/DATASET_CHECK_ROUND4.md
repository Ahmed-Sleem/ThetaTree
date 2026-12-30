# Dataset check before the Mamba run (round 4)
Date: 2026-12-23. Plain language. Numbers from results/ALL_NUMBERS.md section 13.1 (round 3, full run).

## Q1. Is the "r" label computed with the model seeing all messages?
- The LABEL is built from the whole conversation, including questions asked later. A2 = how many later questions cite the message. That is correct for a label (it is the answer key).
- The MODEL INPUT must be causal. Round 3 scored each message from its own embedding (ridge, MLP), then applied a causal percentile. The GRU read the sequence but was weak (rho 0.07).
- So the user is right: the new model must see messages one by one, and at each step every old score is recomputed from the messages so far (the shift rule). The label of an old message does not change; only its predicted r does.
- Caution: A2_norm divides by the conversation maximum, which uses future information. That is fine in the label, but it must never be an input.

## Q2. Accuracy, AUC, F1, balanced accuracy (round 3 pooled, 5 folds, cut = top 24.3%)
Prevalence: 24.31% of messages are cited at least once. Always-"no" accuracy = 75.69%.

| Arm | Accuracy | Balanced acc | F1 (= precision = recall at cut) | AUC cited>=1 | AP cited>=1 (chance 0.243) | rho(A2) |
|---|---|---|---|---|---|---|
| length_only | 0.7402 | 0.6471 | 0.4659 | 0.7279 | 0.4595 | 0.3480 |
| ridge_A2 | 0.7698 | 0.6873 | 0.5267 | 0.7809 | 0.5176 | 0.4262 |
| mlp_A2 | 0.7570 | 0.6698 | 0.5001 | 0.7652 | 0.4945 | 0.4015 |
| mlp_A2_wtd | 0.7537 | 0.6654 | 0.4935 | 0.7584 | 0.4890 | 0.3911 |
| mlp_bce_wtd | 0.7591 | 0.6727 | 0.5045 | 0.7690 | 0.4951 | 0.4075 |
| gru_A2_wtd | 0.6526 | 0.5280 | 0.2855 | 0.5473 | 0.2827 | 0.0725 |
| always "no" | 0.7569 | 0.5000 | 0.0000 | 0.5 | 0.2431 | - |

Method for F1: the saved accuracy and balanced accuracy at the cut fix the true-positive rate (script: results/metrics_v3/derive_cut_f1.py, output cut_f1_derived.txt). Verified: the solution reproduces the saved accuracy exactly. Because the cut predicts exactly as many positives as exist, precision = recall = F1. Exact F1 at other thresholds needs per-message scores, which were not saved.

Reading: correlation is not accuracy. Ridge is about 0.53 F1 and 0.69 balanced accuracy; these are far from perfect, and only about 2 points above the length-only control on balanced accuracy.

## Q3. Is the dataset suitable?
Verdict: NOT YET. It becomes suitable after one change. Four blockers:
1. Circular test (main blocker). A2 is the training target AND the label used for the recall test; the probes use the same citations. A model trained on A2 is graded on A2. Fix options:
   (a) question split: build the training label from half the questions in each conversation, and test recall with the other half;
   (b) train on B2 (independent rubric, one labeller), test on A2;
   (c) both (a) and (b), report both.
2. Imbalance: 75.7% of messages are never cited. Class weights hurt the correlation slightly (-0.013 on A2 in round 3); plain binary loss with class weights is the default to test.
3. Length: length alone reaches rho(A2) 0.35. Every result must be reported with partial correlation given length (ridge 0.27).
4. Small: 10 conversations, 5,882 messages, one B2 labeller (same-agent agreement 80%, not independent). The message text is not in the dataset (licence); it must be fetched from the original LoCoMo file.

## Q4. Decision needed
Pick the fix for blocker 1 (option a, b or c) before the Mamba run. This is recorded as a user decision once made.

## Metrics for the new run (every arm)
Ranking: rho(A2), rho(B2), partial rho given length, with paired cluster bootstrap CIs.
Classification: accuracy, balanced accuracy, F1, precision, recall (at cut and best-threshold), AUC, average precision (with chance level).
Overfitting: train vs test gap.
Stability: sd over 5 seeds.
Retrieval (later round): Recall@budget, nDCG@k, MRR.

## Sources used for the metrics
- Round 3 numbers: results/ALL_NUMBERS.md section 13.1.
- Retrieval metrics: AgentMemBench arXiv 2608.00009 (Recall@k, MRR, nDCG@k); IMPRINT arXiv 2612.30095 (Recall@3, QA-F1).
- Mamba: Gu and Dao, arXiv 2312.00752.
