# ThetaTree vision v4: the single spec (2026-12-30). Supersedes all earlier label and test designs for the new model.
Plain language. If an older file disagrees with this one, this file wins.

## 1. The idea in one paragraph
A chat grows one message at a time. At every moment, each message has a score r from 0 to 10 saying how likely it is to be reused later, given the current context. When new messages arrive, the scores of old messages can go up, go down, or stay the same, because the context changed (for example, an old topic comes back, or fades). The model learns to predict these scores one message at a time, and the scores are tested on held-out conversations. Our labels, made by our labelling agent, are the ground truth for this project.

## 2. Definitions
- **r(i, t)**: the score of message i after message t has arrived (t >= i). Integer 0 to 10. This is "the current r" at step t.
- **Relative**: r is relative to the conversation. Inside one conversation, 10 means the most reusable message in that conversation so far, 0 the least. Conversations do not affect each other. Nothing is normalised across conversations.
- **Current context** (for the labeller and the model's update rule): the last 20 messages (t-19 to t), plus up to 10 earlier messages that the labeller keeps on its live-topic list (topics still open). The labeller may only CHANGE messages in the current context. The context is not the whole conversation.
- **Carry-forward**: r(i, t) equals the last value written for message i at or before step t. A message's value does not change unless a later step changes it.

## 3. Labels (dataset v3, dynamic)
- At arrival (step t): the labeller writes r(t, t) in `new_r.csv`. Basis: how likely this message is to be reused later, given the current context. Whole numbers 0 to 10.
- At later steps: the labeller may write changes for earlier messages in the current context, in `updates.csv`: step, changed_index, new_r_level (0 to 10), reason. Any number per step, up, down or same. Only with a reason.
- The full history r(i, t) for every pair is built by `scripts/build_r_trajectories.py` (carry-forward). The full history is stored compressed (gzip) under `datasets/thetatree-locomo-r-v3/trajectories/`, so anyone can use it. It is about 1.8 million (step, message) values in total across the 10 conversations.
- No citation counts, no questions, no evidence, no old labels are used anywhere in the new labels.

## 4. Training and testing protocol (prefix protocol)
- Conversations are processed one at a time, in order. Inside a conversation, the input is one message at a time: message 1, then messages 1 and 2, then 1 to 3, and so on. After each new message t, the model outputs a score for EVERY message i <= t: r_hat(i, t).
- The target at step t is the carry-forward label r(i, t) for each i <= t.
- The model never sees a later message when it outputs at step t.
- Then the next conversation starts. Training and testing use the same protocol. Nothing is shared across conversations, except the model's weights (training) and the fixed rules.
- Evaluated pairs: all (i, t) with i <= t. Primary test value: the carry-forward label at each step.

## 5. The model (small, to avoid overfitting)
- Input per message: MiniLM-L6-v2 sentence embedding (frozen in run 1), log(1 + words)/5, and the age bucket (t - i). Age buckets (round 6 choice): 0, 1, 2, 3-4, 5-8, 9-16, 32-63, 64-128, 129-256, 257+ (edges 1, 2, 3, 5, 9, 17, 33, 65, 129, 257; 11 buckets), learned embedding.
- A small causal sequence layer over the message embeddings gives a state s_t after each message. Candidate layers: a small GRU (hidden 32) as the baseline and a small Mamba-style selective state-space block (state 16, width 32; simplified sequential version, round 6 choice). Both are trained and compared in every fold; the choice is made on the inner dev conversations (mean over 5 seeds), not on test. The chosen arch is the one reported as the model.
- Head for every pair (i, t): input [embedding of i, s_t, age bucket, log length]. Output r_hat(i, t) = 10 * sigmoid(z), so the output is always 0 to 10.
- Run 1: MiniLM all frozen. Run 2: MiniLM layer 6 unfrozen with a small learning rate (layers 1 to 5 frozen). Decision D56.
- Size target: under about 50,000 trainable parameters for the head plus sequence layer.

## 6. Imbalance and bias (techniques)
- Bins of the target: 0 to 3, 4 to 6, 7 to 8, 9 to 10. Class weights per bin are computed on the TRAINING pool only (inverse frequency), and applied to the loss.
- Dropout 0.2, weight decay, early stopping on dev conversations.
- Bias check (every result): mean of r_hat minus mean of r, per bin and per conversation. Report it.
- Sampling: all pairs are used; weights handle imbalance. No test data is used to set weights.

## 7. Metrics (reported for every arm, on test and in grouped cross-validation)
- Correlation: Spearman and Pearson between r_hat and r, over all pairs; paired conversation bootstrap CI.
- Error: MAE (mean absolute error, in points), RMSE.
- Accuracy (share of right answers): exact accuracy (r_hat rounded equals r), and within-1 accuracy (rounded r_hat within 1 point of r). Always shown next to the majority-class accuracy (the share of the most common value bin).
- Balanced accuracy over the four bins.
- AUC for "high r" (r >= 7 versus r < 7), and average precision for it, with its chance level.
- Per-bin bias and per-bin balanced accuracy.
- Overfit gap: training Spearman minus held-out Spearman.
- Stability: standard deviation over 5 seeds for neural arms.
- Length control: Spearman of log length with r, and partial correlation of r_hat with r given log length. Always shown.

## 8. Controls (must be beaten)
- Recency: r_rec(i, t) = 10 * (i + 1) / (t + 1) (newer gets higher).
- Length: r_len(i, t) = 10 * rank of log length of message i among messages <= t.
- Constant: predict the training mean. Shows the floor.

## 9. Splits and CV
- Approved split (CONTRACT_V3 §13.2 and `datasets/thetatree-locomo-r/split.csv`): train conv-26, 42, 43, 48, 49, 50; dev conv-30, 44; test conv-41, 47.
- Main evidence: grouped 5-fold cross-validation over the 10 conversations in the five fixed pairs (D51), with nested selection of hyperparameters inside each training pool. Test conversations are reported separately as the fixed holdout.

## 10. Pass rule (APPROVED in round 6; margin raised from 0.05 to 0.10 by choice, see note)
- The model beats the best control on pooled Spearman by at least 0.10 (round 6: raised from 0.05 for a research-grade gap, because the length control alone reaches about 0.56 on early data, so a small gap is not reliable evidence), the paired bootstrap CI is above 0, and it does so in at least 3 of the 5 folds.
- Bias per bin within 1 point.
- Overfit gap below 0.10.
- Length partial correlation above 0 with the CI excluding 0.

## 11. Out of scope in this round
- Retrieval (Recall at a word budget, nDCG, MRR) is a separate test after the scorer passes. The scorer alone is tested now.
- No citation counts, no ground-truth claims about real reuse. The test measures agreement with our labels. This limit is stated in every report.

## 12. Dataset versions (all kept in the repo)
See `datasets/VERSIONS.md`. v1 and v2 stay unchanged. v3 (dynamic) is the new labels. Every version has its own README, changelog, and checks.
