# ThetaTree vision v4: the single spec (2026-12-30, revised in round 7). Supersedes all earlier label and test designs for the new model.
Plain language. If an older file disagrees with this one, this file wins.

**Round 8 status (D64 labels, D65 R framing LOCKED 2027-01-01): dependency rows are annotated; R is computed from them with W = 20 and the quadratic 20-step discount.**
- A label row = at step t, the next message t+1 depends on earlier message i, score 1 to 10. No row = 0.
- Every step is judged. No carry-forward. The last message has no rows.
- Labels are written by hand, with two exact quotes per row (checked by scripts/check_r_v4.py).
- The dense trajectory r(i, t) used by the model is produced by the checker (--write-gz): every pair i <= t, 0 where there is no row.
- Prompt: research/PROMPT_DATASET_V4_SPARSE.md. Older labels and the older method are superseded.

**Round 7 status (user decisions, see DECISIONS D60):**
- The context rule (last 20 messages plus 10 open-topic messages) is REMOVED. It was proposed by the assistant in round 6, not given by the user. It is not in force.
- Each step, ALL old messages get a new r. Retrieval later has every message with every r to choose from.
- The labeller sees ONE future message (decided round 7), so its labels are ground truth for usefulness. The model never sees future messages.
- Labeller output: one score per old message per step, with a reason for each change (decided round 7). Carry-forward gives the value at every step. Format detail: see ARCH_OPTIONS_V5 §6 (open: the agent writes changes only, not every value).
- Labeller input: it sees the current scores of all old messages (decided round 7).
- No graph model (decided round 7).
- The old labelling run (v3, context rule) is superseded. A new labelling run with the new rules is needed.
- Test pass margin is 0.10 (approved).
- The model architecture is LOCKED (causal re-run attention, D63, spec §5). Only the code and smoke tests are done in round 7; the real run waits for the labels.
- Only one model is tested (causal re-run attention). GRU and the Mamba-style block were removed in round 7.

## 1. The idea in one paragraph
A chat grows one message at a time. At every moment, each message has a score r from 0 to 10 saying how likely it is to be reused later, given the current context. When new messages arrive, the scores of old messages can go up, go down, or stay the same, because the context changed (for example, an old topic comes back, or fades). The model learns to predict these scores one message at a time, and the scores are tested on held-out conversations. Our labels, made by our labelling agent, are the ground truth for this project.

## 2. Definitions (LOCKED, D65)
- **Dependency row (the annotation)**: at step j-1, message j depends on earlier message i. Score 1 to 10 (how much j needs i), two exact quotes, a code (REFERS_BACK, NAMES_FACT, ANSWERS, CONTINUES). Written by the labeller, checked by scripts/check_r_v4.py. No row = 0.
- **r(i, t) = R(i, t), the retention value (D65)**: the highest weighted use of message i by any later message j > t, counting only uses where j - i > W (W = 20 messages: i is outside the window when j needs it). Weight of a use = grade(i, j) x discount(d), with d = j - t, grade = the dependency score, discount(d) = (1 - d/20)^2 for 1 <= d <= 20, else 0. Integer 0 to 10 after rounding. Query-free: it uses only messages.
- **Relative**: inside one conversation. Nothing is normalised across conversations.
- **Every step is a new value.** R(i, t) changes as t moves toward a future use (it rises as the use gets closer). The trajectory over all t is the multi-label history of each message.
- **Computed, not typed**: R is produced from the dependency rows by one fixed script (not yet written). Nobody types R directly.

## 3. Labels (dataset v3, dynamic)
- PENDING (round 7): the labelling run must be redone with the new definition (future-aware, all old messages scored each step). The old v3 labels (context rule) are NOT the new definition. The labelling prompt will be rewritten after the user decides the lookahead length and the output format.
- Old scheme (superseded, kept for history only): arrival score in `new_r.csv`, changes in `updates.csv` with a reason, limited to the context rule.
- The full history r(i, t) for every pair is computed from the dependency rows by the R script (D65, not yet written; the old carry-forward builder is superseded). The full history is stored compressed (gzip) under `datasets/thetatree-locomo-r-v3/trajectories/`, so anyone can use it. It is about 1.8 million (step, message) values in total across the 10 conversations.
- No citation counts, no questions, no evidence, no old labels are used anywhere in the new labels.

## 4. Training and testing protocol (prefix protocol)
- Conversations are processed one at a time, in order. Inside a conversation, the input is one message at a time: message 1, then messages 1 and 2, then 1 to 3, and so on. After each new message t, the model outputs a score for EVERY message i <= t: r_hat(i, t).
- The target at step t is the computed R(i, t) for each i <= t (D65).
- The model never sees a later message when it outputs at step t.
- Then the next conversation starts. Training and testing use the same protocol. Nothing is shared across conversations, except the model's weights (training) and the fixed rules.
- Evaluated pairs: all (i, t) with i <= t. Primary test value: R(i, t) at each step.

## 5. The model (LOCKED in round 7, decision D63)
Causal re-run attention. The user chose this design (round 7). Code: `thetatree/dyn_model.py`.
- Input at step t, for every message j <= t: MiniLM-L6-v2 sentence embedding (frozen in run 1, 384 numbers), log(1 + words)/5, and the AGE BUCKET of (t - j) (11 buckets, edges 1, 2, 3, 5, 9, 17, 33, 65, 129, 257; a learned embedding). The age is relative to the current step, so it changes at every step.
- Each step is a full re-run: a small Transformer encoder (2 layers, width 32, 2 heads, feed-forward width 64, dropout 0.2, pre-norm) runs over messages 0..t. Inside 0..t, attention is full (everything there is past at step t). Messages after t are masked out.
- Output: for every message i <= t, r_hat(i, t) = 10 * sigmoid(linear(h_i)), always 0 to 10. Step t outputs t+1 numbers; the output grows with the conversation.
- No previous score is fed back into the model (decided round 7).
- Parallel paths: each message's score is its own output row, all computed in one pass; the causal mask decides what each row can see.
- Size: about 30k trainable parameters (limit 50k). The MiniLM encoder is frozen in run 1.
- Run 2 (MiniLM top layer unfrozen, D56): not wired yet; code exists and is tested (`build_top_encoder`).
- Training: one conversation per optimizer step, in stream order. Steps are computed in chunks of 32 and backpropagated chunk by chunk (memory). The result is the same gradient as one full backward (tested).
- Earlier candidates (GRU, Mamba-style block, single state) are removed. See research/ARCH_OPTIONS_V5.md.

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
