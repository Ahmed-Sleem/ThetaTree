# Label and architecture decisions (2026-12-23)

Plain-language notes on what we found, what we decided, and what still needs your yes/no. Numbers are in `results/ALL_NUMBERS.md`.

## 1. What the usefulness label is

We built the label from annotations. For each message, A2 counts how many questions cite it. Then we train the scorer on that label and test on it.

Plain meaning: a message is "useful" if a future question points back to it.

## 2. The circle problem

The label and the test both come from the same citations. A scorer that learns "which messages get cited" will look good on a test that asks "which messages get cited", even if it would not help a real agent.

Your idea, restated: build a scorer that predicts which messages a future question will need. If it works, then retrieval can find the messages that will be needed, and we can learn which kinds of talk tend to be needed later.

That idea is sound. The fix is to keep the test questions out of the label:

- For each of the 5 outer folds, build the label only from questions in the training folds.
- Score the test fold's messages with a scorer trained on that label.
- Measure recall using only the test fold's questions.

The label for a test message then never comes from the questions we test with. This costs some label coverage, because each fold uses 80% of questions. It removes the self-check.

Status: recommended. This changes the label definition and every number that depends on it, so it needs your yes/no (see section 6).

## 3. Is A2 normalization the problem?

A2 = cited / conversation maximum. Your concern is reasonable, so I checked it.

Findings (`results/label-check/norm_check_output.txt`):
- Dividing by the conversation maximum does not change the order of messages inside a conversation.
- It changes the scale across conversations. The maxima are 5 to 9, so the scale differs by about 1.8×.
- Pooled ranking barely changes: Spearman with length is 0.348 for A2 and 0.346 for raw counts.
- Binary "cited or not" has almost the same ranking (0.339), and the label is effectively binary.

Decision (technical, made by me):
- Keep A2 for continuity with the earlier results.
- Add two sensitivity labels to the Kaggle run: raw cited count, and binary cited ≥ 1.
- Use binary cited ≥ 1 as the main training target for the new scorer, because it matches the data shape and works with class weights (section 4). Report the others as sensitivity checks.

Why not change to rank percentile: it removes the zeros, so every message gets a value, which hides the fact that 75.7% were never cited. Rejected as the main label.

## 4. Class imbalance (75.7% zeros)

Problem: a model that predicts 0 for everything gets 75.7% accuracy. That number is not evidence of skill.

Options compared:

| Option | What it does | Pros | Cons | Decision |
|---|---|---|---|---|
| Class-weighted loss | Gives positive examples more weight in the training loss | Keeps all data; simple; standard | Probabilities are no longer calibrated (we only need ranking) | **Chosen** |
| Balanced sampling (oversampling) | Draws positives more often | Dominant in Buda et al. (2018) on CNNs; does not overfit CNNs in their study | Repeats positives; may memorize them on small heads | Backup, if weights do not work |
| Undersampling | Drops negatives until balanced | Fast | Throws away about 75% of messages; loses information (Buda et al.; common practice notes) | Rejected |
| Focal loss | Down-weights easy examples | Targets hard examples | Adds gamma; "hard" can mean noisy label, not useful message | Deferred; test later if needed |
| Threshold moving | Adjusts the output cut-off | No retraining | Does not help ranking metrics | Later, for any cut-off choice |

Sources consulted:
- Buda, Maki, Mazurowski (2018), "A systematic study of the class imbalance problem in convolutional neural networks", arXiv 1710.05381 (Neural Networks 106:249–259). Oversampling dominated; undersampling loses data; threshold moving for prior probabilities.
- Practice notes (less formal): Guerra, "Class Imbalance & Weighted Sampling" (blog.vguerra.net); datarekha interview notes; edukatesg note. Used only for: validate on natural distribution, do not duplicate minority rows in test data, do not stack weights and oversampling.

Chosen plan:
- Class weight for positives = (number of negatives) / (number of positives), computed on the training folds only.
- Keep all messages.
- Evaluate on the natural mix (75.7% / 24.3%), never on rebalanced data.
- Report AUC and PR-AUC (average precision). Do not report accuracy as a success measure.
- Random-ranking baseline for PR-AUC is about 0.243 (the positive share). Report this next to every PR-AUC.

## 5. Length

Problem: a scorer that only learns length would look good on the label, because length alone gives AUC 0.73 for cited ≥ 1.

Checks:
- Length explains only 10% of A2 (R² 0.096). Length does not drive the label.
- Length still explains some of the label, and neural scorers take length as an input (Section 5 of `ALL_NUMBERS.md`).

Decision:
- Length is not an input to the new scorer. The scorer reads the words through MiniLM, so length may still show up implicitly.
- Every result is reported with two numbers: the scorer's correlation, and the partial correlation after removing length (log words).
- A length-only control is always included in the comparison table.
- If the scorer's partial correlation is about zero, the scorer is just length, and it fails.

## 6. Architecture proposal (not built yet)

Design:

1. Encoder: `all-MiniLM-L6-v2` with its output layer removed. Use the 384-dimensional mean-pooled sentence vector as the message representation.
2. Trainable head: small MLP, 384 → 64 → 1, ReLU, dropout 0.1, sigmoid output. Trained with class-weighted binary cross-entropy on the binary label.
3. Start frozen. Unfreezing the last MiniLM layer is a later step, only if the frozen head shows signal. Reason: 5,882 messages from 10 conversations risks overfitting.

Per-conversation adaptation (no labels at inference, causal):
- Option A (recommended, simplest): causal normalization. Convert each message's raw score into a percentile, using only messages earlier in the same conversation (running rank). No future messages used.
- Option B: add a causal conversation summary (mean embedding of earlier messages) as an extra input to the head.
- Option C: test-time self-training on an unlabelled objective. Most adaptive, least reliable. Not recommended to start.

Recommendation: Option A first, then Option B as an ablation.

Evaluation:
- 5 grouped folds over the 10 conversations, fixed pairs (as in D51).
- Nested selection of the head size, learning rate, and weight decay, only inside each outer training pool.
- 5 seeds for the neural head, one run for deterministic baselines (ridge, length), paired comparison across the 5 folds.
- Report recall (Recall@100 and others), ρ with the label, partial ρ given length, AUC, PR-AUC, and the length-only control.
- Include the bake-off MLP (ρ 0.3990) and ridge (ρ 0.3603) as the reference points.

## 7. Open numbers (not yet run)

- Scorer trained on the binary label with class weights (vs. A2 and raw count).
- Circle fix: labels built per fold from training-fold questions only.
- Normalization sensitivity (A2 vs raw count vs binary).
- Frozen-MiniLM head vs MLP bake-off baseline.
- Causal per-conversation normalization vs no normalization.

## 8. Decisions needed from you (project-wide)

1. **Circle fix:** Do we build the label from training-fold questions only, so test labels never come from test questions? Recommended: yes.
2. **Main target:** Use binary cited ≥ 1 as the main label (A2 becomes a sensitivity check)? Recommended: yes.
3. **Architecture:** Frozen MiniLM + small trainable head, with causal per-conversation normalization (Option A), and the unfrozen-layer step later? Recommended: yes.

Once you confirm, I will update the contract and phase plan, then build and test the scorer, then run it on Kaggle with SMOKE mode first.

---

# Round 2 (2026-12-23): results and recommendations

Numbers: `results/ALL_NUMBERS.md` section 10–12. Output: `results/label-check/fix_tests_output.txt`.
Caveat: all round-2 numbers use a TF-IDF text encoder as a proxy, because MiniLM cannot be downloaded here. The real check runs on Kaggle with MiniLM.

## A. Imbalance fix: is it good or not?
Verdict: **good as a safety measure, not the fix for a real problem.**
- At the best setting (C = 1.0), class weighting changes AUC by +0.002 (0.830 → 0.832) and AP by +0.002.
- At strong regularization (C = 0.01), it helps a lot: AUC 0.754 → 0.790, AP 0.482 → 0.538. So it protects against a model that ignores positives when it is held back.
- The 75.7% accuracy problem is a metric problem. We stop using accuracy and use AUC and AP (random AP = 0.243).
Decision: keep class-weighted loss, weight = negatives / positives, computed on training conversations only. Keep all messages.

## B. Circle: is it a problem, and how to fix it?
What the experiments show:
- Citation counts recount exactly from the evidence list (0 mismatches). The labels are consistent.
- Our folds are grouped by conversation. The scorer is trained only on the 8 training conversations. Test conversations' citations never enter training. So the **training** side is already free of the circle.
- The remaining circle is **evaluation only**: the test measures citations (A2 or binary), and the probes use the same citations. A2 and binary are the same fact (A2 > 0 exactly when cited ≥ 1). That is why A2 AUC = 1.000.
- B2 is the one label not made from questions. It is a human rubric from one labeller, so it is the only truly independent check, but it is weak (66.9% at the lowest value).

Recommended fix (to confirm, see question 1):
- Keep grouped folds (training already clean).
- Report every correlation against both A2 (question-based) and B2 (rubric). Mark A2 numbers as "same-source" and B2 numbers as "independent".
- Build retrieval recall from probe questions, separate from the label. That is the T1 test, already in place.

## C. Length: what it is and how the scorer uses it
- Length = number of words in the message. log(1 + words) is used so a 5-word and a 50-word message are not treated as 10× apart.
- Your concern is valid: if length is not an input, the scorer may lose useful information. The results show length is not the whole signal: the text model's partial correlation given length is 0.341 (C = 1), while the length-only control's partial is −0.065.
- Decision: **length IS an input** to the head (log words, scaled). Every result is reported with two numbers: the full score, and the partial correlation given length. The length-only control stays in every table. If the partial correlation is near zero, the scorer is just length and it fails.

## D. Does the scorer need per-conversation adaptation?
- The problem is real only if scores drift between conversations. In the proxy, the per-conversation mean spread is small (standard deviation 0.02–0.09 depending on C; at C = 1.0 the conversation means run from −0.77 to −0.45).
- Causal percentile (use only earlier messages in the same conversation) changes ρ by at most 0.005. So it is not needed yet, but it is cheap and safe.
- Accumulated history mixing (EMA, cumulative state) over MiniLM-type encoders does not help in the published result ("Remembering the Flow"). So I do not recommend adding a history vector to the head as the first step. It can be an ablation.
- Decision: causal percentile is the default per-conversation step, applied to the scorer's output, and measured on every run against the global score.

## E. Architecture (researched, recommended)
Based on the SetFit approach and the frozen-backbone results above:

1. **Encoder (frozen):** `all-MiniLM-L6-v2`. Remove the sentence-level output (it has none beyond mean pooling); keep the 384-d mean-pooled vector. Freeze all weights.
2. **Trainable head:** input = [384-d message vector, log(1+words)/5] → Linear 385→64 → ReLU → Dropout 0.2 → Linear 64→1 → sigmoid. About 25k parameters.
3. **Loss:** binary cross-entropy with class weight (negatives / positives), training pool only. Weight decay chosen by inner folds.
4. **Causal context (per conversation):** each message's raw score is converted to a percentile among earlier messages of the same conversation. When a new message arrives, scores of the earlier messages do not change, because percentiles only use messages up to their own time. (Note: this means old r values are fixed once their message's time passes; the user's "update all r" is satisfied only if we re-rank with a running window. Decision needed, see question 3.)
5. **Only if the frozen head shows signal and is limited:** unfreeze the top MiniLM layer with a small learning rate (SetFit-style contrastive stage as the alternative). Measured as an ablation, not a default.

Why this shape: the dataset is small (5,882 messages, 1,430 positives in the binary label), so the encoder stays frozen and only a small head is trained. SetFit works when the encoder already separates the classes; the first test is whether it does for "usefulness". That is why the frozen head comes first.

## F. Saving the trained head (no retraining each task)
- The MiniLM weights (~90 MB) are downloaded by Kaggle at run time, so they are NOT committed to the repo (keep generated artifacts out of git).
- The trained head is tiny (~25k parameters, ~100 KB). It is saved as a file in `models/`, committed back through the existing workflow (the workflow already downloads Kaggle output and commits results). Each saved head records: the encoder name and revision, training conversations, seed, input features, label, and a SHA-256 checksum.
- Later tasks load the head from the repo; they only re-run retrieval, not training.
- Not yet built. Needs a small change to the Kaggle cell and workflow.

## G. Retrieval is a separate test
The score r and the retrieval algorithm are different things. Measured separately:
- Recall@B (evidence message inside the word budget), per retrieval method, per budget (50, 100, 200, 400).
- Precision of the retrieved set: share of retrieved messages that are evidence.
- Evidence yield: evidence words retrieved per budget word.
- Redundancy: share of retrieved messages from the same session.
- Old-evidence recall by age (bins of message age).
- Same retrieval algorithm with each scorer, so differences come from the score and not the retriever.

## H. Questions for you
Question 1 (circle): keep grouped folds plus report both A2 (same-source) and B2 (independent)? Or also build labels from a separate question split inside each test conversation?
Question 2 (main target): binary cited ≥ 1 (proposed), A2 continuous, or B2 rubric as the main training target? All three were measured in section 10.2.

---

## Decisions made (answers from the user, 2026-12-23)

1. **Circle (question 1):** keep grouped folds (training never sees test conversations) and report both A2 (same-source, question-based) and B2 (independent human rubric). Every correlation table shows both, with A2 marked "same-source" and B2 marked "independent".
2. **Main target (question 2):** A2 continuous (cited / conversation max). Binary cited ≥ 1 stays as a sensitivity check. Reason from the user: continuity with earlier results. Proxy numbers for this choice are in `results/ALL_NUMBERS.md` section 10.2 (A2 ridge AUC 0.812 vs binary 0.832), so the cost is recorded.
3. **Imbalance:** class-weighted loss, weight = negatives / positives on the training pool only, all messages kept, metrics AUC and AP on the natural mix.
4. **Length:** an input to the head (log(1+words)/5), with the partial correlation given length and the length-only control reported every time.
5. **Per-conversation step:** causal percentile among earlier messages of the same conversation, measured against the global score on every run.
6. **Architecture:** frozen MiniLM (mean-pooled 384-d) + small trainable head (385 → 64 → 1). Unfreezing the top layer is an ablation, only if the frozen head shows signal.
7. **Saved head:** committed to `models/` through the Kaggle workflow (about 100 KB). MiniLM weights are not committed. Each saved head records encoder name and revision, training conversations, seed, features, label, and SHA-256.

Open, not decided: whether old r values should be re-ranked as new messages arrive (the user's "update all r" rule). Causal percentile fixes old values; a running re-rank changes them. Needs a decision before the build.

Not yet built: the head, the Kaggle SMOKE run, and the model save step.

---

## I. Overfitting and imbalance: options (round 3)

### What overfitting looks like here (evidence so far)
- Local proxy (TF-IDF, not MiniLM), binary label: train AUC 0.946 vs test 0.830 at normal regularization. At strong regularization the gap shrinks (0.813 vs 0.754), but test scores fall too. (`results/label-check/fix_tests_output.txt`)
- Kaggle SMOKE (3 epochs): gaps are not meaningful. The full run will show the real gaps, reported as "OVERFIT" lines.

### Options, best first
1. **Early stopping on an inner dev split (built).** Training stops when a held-out set of conversations stops improving; best weights are restored. Cheapest and most effective. Chosen.
2. **Weight decay and hidden size chosen by inner folds (built).** Grid: hidden 32 or 64, weight decay 1e-3 or 1e-2. Chosen on inner conversation pairs only, never on the test pair.
3. **Dropout 0.2 on the hidden layer (built).**
4. **Average over 5 seeds (built, reported).** Reduces variance; the seed spread is reported as sd.
5. **Fewer input dimensions (PCA to about 64), not built.** Use only if the full run still shows a large gap (over 0.10) with no gain on test.
6. **Stronger regularization fixed in advance (not chosen).** Shown in the proxy to close the gap but lower test scores. Only if inner folds pick it.
7. **Fine-tuning MiniLM (ablation, not default).** Adds many more parameters; the risk of overfitting is larger.

Proposed rule (to confirm): the overfit gap (train ρ minus test ρ with A2) should be below 0.10 on average. This is my proposal, not in the contract; it is printed but not applied as a pass rule in the cell.

### Does imbalance still matter? (evidence so far)
- Local proxy, binary label: at normal regularization, class weighting changes AUC by +0.002. At strong regularization it helps: AUC +0.036 and AP +0.056. So its effect depends on how regularized the model is.
- Kaggle SMOKE (not a result): weighted vs unweighted differences are noise at 3 epochs.
- The full run compares `mlp_A2_wtd` against `mlp_A2` with a paired cluster bootstrap over conversations, and reports AP and ρ(A2) differences with CIs. That answer decides whether weighting stays.

### Options for the imbalance on the continuous A2 target
- (a) Weighted squared error on A2, positives weighted by negatives/positives (built as `mlp_A2_wtd`).
- (b) Binary cross-entropy with class weights on cited ≥ 1, scored against A2 (built as `mlp_bce_wtd`; sensitivity arm).
- (c) Two-part "hurdle" model: probability of being cited times expected A2 if cited. Not built; consider only if (a) and (b) disagree.
- (d) Oversampling positives: not built. Buda et al. (2018) found oversampling dominant for CNNs, but repeating 1,430 positives risks memorizing them on a small head. Revisit only if weighting fails.

## J. Architecture as built (round 3)
Layers, in order, for the MLP arms (`thetatree/scorer.py`, `build_mlp`):
1. Input: 384 MiniLM mean-pooled numbers + 1 log-length number = 385 inputs. Frozen encoder, output layer removed.
2. Linear 385 → hidden (32 or 64), chosen by inner folds.
3. ReLU.
4. Dropout 0.2.
5. Linear hidden → 1.
Output: one score per message. Trained with AdamW (learning rate 1e-3), weight decay from the inner grid, batch 256, up to 60 epochs, early stopping with patience 5.

For the causal GRU arm: input 385 → GRU (hidden 32, one layer) → dropout 0.2 → Linear → 1. The GRU reads each conversation in message order; its output at message t depends only on messages up to t. Trained in padded batches of 2 conversations.

Per-conversation step (applied to any arm's output): causal percentile, the share of earlier-or-same messages in the same conversation with a score at or below this message's score.

## K. Results of the architecture run (full, Kaggle run 52853789511) and what they mean

Pass or fail, stated before any architecture change: **FAIL for every learned arm.** Under the proposed T2 rule (margin ≥ 0.05 over the best control, paired CI above 0, at least 3 of 5 folds, partial correlation given length above 0), none of the MLP or GRU arms passes. The best control is ridge with length as input (ρ(A2) 0.426). All MLP arms are slightly below it (margin −0.016 to −0.029), and the GRU is far below (ρ 0.07, unstable across seeds, sd 0.12).

Plain-language meaning:
- The MiniLM-based scorer does carry real signal. Its correlation stays positive after length is removed (0.26–0.29). So it is not just length.
- But a simple ridge on the same inputs does at least as well. The extra layers add no gain, and they overfit more: the MLP's train-minus-test gap is 0.14, above the 0.10 I proposed. Ridge's gap is 0.065.
- Class weighting makes the A2 result slightly worse (−0.013). So the imbalance weighting does not help on this target. Accuracy looks fine (0.757) only because the majority guess also gets 0.757. The balanced accuracy (0.67 for the MLP, 0.69 for ridge) is the honest measure.
- The causal percentile helps a little (+0.004 to +0.009). It is cheap and I keep it, but it is not the fix.
- The earlier "MLP beats ridge" from the bake-off was most likely the length input. Ridge now has length too, and it wins.
- Frozen MiniLM is not better than simple word features on this label: the local TF-IDF ridge reached ρ(A2) 0.473, against 0.426 for MiniLM ridge (section 13.7 caveats apply).

### Options (best first), for the next round
1. **Reduce overfitting in the head (cheap, my recommendation for the next test):** PCA of the 384 MiniLM numbers to 32 or 64 dimensions, then ridge and a small MLP. Tests whether the head is simply too flexible for 10 conversations.
2. **Stronger weight decay in the MLP grid (cheap):** add 0.1 to the grid. The grid chose 1e-3 or 1e-2 and the gap stayed large.
3. **Drop class weighting for the A2 target (decided by evidence):** keep the unweighted MLP as the MLP baseline. Keep the binary weighted arm only as a sensitivity check.
4. **Change the encoder (project-wide, needs your yes/no):** use word features (TF-IDF) instead of frozen MiniLM. Better on this label in the local check. This departs from your MiniLM choice, so I will not do it without your decision.
5. **Unfreeze the top MiniLM layer (ablation, heavier):** only if options 1 and 4 still leave the scorer behind ridge. Costly, and the overfitting already seen argues against it on 10 conversations.
6. **Stop tuning and keep ridge as the scorer for now (project-wide):** ridge is simple, has the smallest gap, and is the strongest measured arm. Move to retrieval tests while the scorer question stays open.

Saved heads (models/scorer/) are for reuse only. They are not validated as better than ridge. Do not use them as the scorer until the next decision.

Retrieval is not tested in this round, as you asked. Its metrics (recall at budget, precision of the retrieved set, evidence yield, redundancy, old-evidence recall by age) are planned for a separate round.
