# ThetaTree vision v4: the single spec (2026-12-30, revised in round 7). Supersedes all earlier label and test designs for the new model.
Plain language. If an older file disagrees with this one, this file wins.

**Round 7 status (user decisions, see DECISIONS D60):**
- The context rule (last 20 messages plus 10 open-topic messages) is REMOVED. It was proposed by the assistant in round 6, not given by the user. It is not in force.
- Each step, ALL old messages get a new r. Retrieval later has every message with every r to choose from.
- The labeller sees ONE future message (decided round 7), so its labels are ground truth for usefulness. The model never sees future messages.
- Labeller output: one score per old message per step, with a reason for each change (decided round 7). Carry-forward gives the value at every step. Format detail: see ARCH_OPTIONS_V5 §6 (open: the agent writes changes only, not every value).
- Labeller input: it sees the current scores of all old messages (decided round 7).
- No graph model (decided round 7).
- The old labelling run (v3, context rule) is superseded. A new labelling run with the new rules is needed.
- Test pass margin is 0.10 (approved).
- The model architecture is UNDER DISCUSSION (research/ARCH_OPTIONS_V5.md). Sections 5 and the labeller prompt are pending the user's decision.
- Only one model is tested. GRU was removed in round 7.

## 1. The idea in one paragraph
A chat grows one message at a time. At every moment, each message has a score r from 0 to 10 saying how likely it is to be reused later, given the current context. When new messages arrive, the scores of old messages can go up, go down, or stay the same, because the context changed (for example, an old topic comes back, or fades). The model learns to predict these scores one message at a time, and the scores are tested on held-out conversations. Our labels, made by our labelling agent, are the ground truth for this project.

## 2. Definitions
- **r(i, t)**: the score of message i after message t has arrived (t >= i). Integer 0 to 10. This is "the current r" at step t.
- **Relative**: r is relative to the conversation. Inside one conversation, 10 means the most reusable message in that conversation so far, 0 the least. Conversations do not affect each other. Nothing is normalised across conversations.
- **Usefulness at step t (round 7, replaces the context rule)**: r(i, t) = how useful message i is for the future message(s) that come after step t, as judged by the labeller who SEES those future message(s). Whole numbers 0 to 10. Relative inside the conversation. The number of future messages the labeller sees (one, or more) is an OPEN decision (see ARCH_OPTIONS_V5 / D60).
- **All old messages are re-scored at each step.** Nothing is frozen by topic or by position. The retrieval step later uses all messages with all their r values.
- **Carry-forward**: r(i, t) equals the last value written for message i at or before step t. A message's value does not change unless a later step changes it.

## 3. Labels (dataset v3, dynamic)
- PENDING (round 7): the labelling run must be redone with the new definition (future-aware, all old messages scored each step). The old v3 labels (context rule) are NOT the new definition. The labelling prompt will be rewritten after the user decides the lookahead length and the output format.
- Old scheme (superseded, kept for history only): arrival score in `new_r.csv`, changes in `updates.csv` with a reason, limited to the context rule.
- The full history r(i, t) for every pair is built by `scripts/build_r_trajectories.py` (carry-forward). The full history is stored compressed (gzip) under `datasets/thetatree-locomo-r-v3/trajectories/`, so anyone can use it. It is about 1.8 million (step, message) values in total across the 10 conversations.
- No citation counts, no questions, no evidence, no old labels are used anywhere in the new labels.

## 4. Training and testing protocol (prefix protocol)
- Conversations are processed one at a time, in order. Inside a conversation, the input is one message at a time: message 1, then messages 1 and 2, then 1 to 3, and so on. After each new message t, the model outputs a score for EVERY message i <= t: r_hat(i, t).
- The target at step t is the carry-forward label r(i, t) for each i <= t.
- The model never sees a later message when it outputs at step t.
- Then the next conversation starts. Training and testing use the same protocol. Nothing is shared across conversations, except the model's weights (training) and the fixed rules.
- Evaluated pairs: all (i, t) with i <= t. Primary test value: the carry-forward label at each step.

## 5. The model (small, to avoid overfitting) — PENDING DECISION (round 7)
The user's requirement: the output grows with each turn (step 1: one number; step 2: two numbers; step t: t numbers) and the input grows too. The architecture must be chosen from the options in `research/ARCH_OPTIONS_V5.md`. Until then the code keeps one provisional block (Mamba-style, state 16, width 32), and nothing in this section is final.
Round 6 details that still apply: MiniLM frozen (run 1), log(1+words)/5, age bucket (11 buckets, edges 1,2,3,5,9,17,33,65,129,257), output 10*sigmoid, under 50k parameters, class-weighted loss.
Superseded in round 7: the GRU candidate (removed), and the single-state assumption.
Old round-6 text (for history): 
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
