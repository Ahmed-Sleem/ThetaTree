# Relative radius: the idea, written down (2026-12-30)

Status: idea record. Not a decision yet. Open question for search and for the user (see §6).

## 1. What the user asked for (plain)

- The radius `r` of a message says how overview it is (or how useful it will be later). It is **not** the message's length.
- The radius is **relative to the conversation**, not global. "Overview" means overview *for this conversation*, so a message that is high-level in one conversation can be detail in another.
- Most messages are detail. A low radius is normal. Training must stop the majority of detail messages from swamping the rare overview ones.
- One number per message, and possibly a combination of two signals (overview `B` and usefulness `A2`).

## 2. The "message and the ones before it" rule

At the time message `m` is written at time `t`, only messages `1..t` of that conversation exist. So the radius of `m` must be computed from `1..t` only:

- `r_t(m)` may use the conversation's history up to `t`.
- It may not use messages after `t`, nor any label (A2, B) at inference.
- A probe asked at time `T` sees only messages with time ≤ `T` (the pool). Nothing is recomputed from the future.

Consequence: the radius of an old message depends on the history that existed when it was written. If we recompute radii later, old messages move. The Phase 2 design flagged this as a bug: "Radius normalization changes when a new outer band appears, so r̂ shifts. Use percentiles or absolute log-count with a fixed reference. Test stability." (`/tmp/theta2.txt`, lines 98 and 470).

## 3. The danger: global scale

If the scale is fixed by the whole dataset (for example, percentile over all 5,882 messages, or min-max over train), a message in a quiet conversation and one in a busy conversation are compared on the same yardstick. That is the global behaviour the user does not want. The earlier `B2_pct` column in the dataset is exactly this: a percentile over all messages.

## 4. The subtle trap: train-time vs run-time normalisation

- Training targets can be normalised per conversation using the full conversation's labels. That is legitimate on train conversations, because the labels are train-only and the target is defined once.
- But at run time the model sees only content. If the model output is passed through a fixed sigmoid, it learns an *absolute* score from content, and the conversation-relative part is lost. The idea then becomes global in disguise.
- So relativity has to be present at run time too, computed causally from predictions (not labels) over the messages `1..t`.

## 5. Candidate solutions (to be researched)

- **S1. Causal empirical CDF per conversation.** Score each message with the model's raw output `s`. Radius = fraction of earlier messages in the same conversation with a lower `s`, including itself. Computed once at write time and stored (append-only). Matches "relative to the conversation, causal, label-free".
  - Problem: the first messages have too few predecessors. Fix: shrink towards a prior (a CDF from train messages) with a weight that grows with the count.
- **S2. Causal running normalisation** (for example, running mean and spread of `s` in the conversation, then a sigmoid). Simpler, but the scale drifts; needs a fixed warm-up.
- **S3. Fixed reference.** A scale set from the first K messages of each conversation. Simple; K is a parameter that needs dev tuning.
- **S4. Two-channel model.** Keep raw `s` as the feature and let retrieval combine it with a conversation context vector. Heavier; not clearly needed.
- **S5. Within-conversation ranking at the time of the probe.** Rank over the pool. Most relative, but changes with each probe; costly to explain and to store.

## 6. Questions this creates (for the user, after search)

- Is a causal stored radius (S1 or S2) acceptable, or should the radius be recomputed at each probe (S5)?
- Is "relative to the conversation so far" the right reading for the early messages?

## 7. Tests this needs (to add to the contract after search)

- **Relativity test (T2b):** within each conversation, does the radius rank match the label rank? Report per-conversation Spearman, not only pooled. A global scale would pass the pooled test and fail this one.
- **Causality test:** the radius of a message computed with only `1..t` equals the one stored at write time; adding later messages does not change it.
- **Stability test:** how much stored radii move under alternative warm-up sizes K (report the numbers).
- **Balance test:** the share of high-radius messages in the training sample matches the design (class-balanced by radius bin, within conversation, train only).

## 8. Things that stay unchanged

- Direction = topic on the sphere (D24). Temperature rule and PIP/drift from stable-sphere for direction training.
- Test split used once; variants chosen on dev.
- Word budget, recall metric, rivals (recency, flat cosine, NavTree-style tree).

## 9. Search findings (2026-12-30)

Sources, with the takeaway for this design:

1. Park et al. 2023, Generative Agents (memory stream). Importance is rated **once, at write time**, and stored; recency and relevance are computed at read time. Each term is min-max scaled over the candidates. Takeaway: a stored importance is causal and does not move. Min-max over candidates makes the oldest candidate always score 0, which is the kind of unstable scale to avoid. Sources: `https://github.com/curiositech/port-daddy/blob/main/skills/park-2023-generative-agents/_raw_response.md` and `https://fdeinterviews.com/papers/generative-agents` (secondary summaries; the original paper is arXiv:2304.03442).
2. Streaming percentiles with cold start (DEV community post, 2026): "early on you don't have a population"; blend a reference distribution with the empirical one as data grows, and hide the percentile below a minimum count. Takeaway: causal rank with a prior for the first messages, weight shifting to the conversation's own data over time. Source: `https://dev.to/daniel_pertu/turning-a-raw-score-into-youre-in-the-68th-percentile-5ij`.
3. Within-document salience (arXiv 2302.12490; arXiv 1909.02776). Sentence rank is "highly relative to the context and document": the same sentence can rank high in one document and low in another. Softmax over the document's own sentences with a temperature gives a within-document normalised score. Takeaway: relativity should be computed inside the document (here: inside the conversation). Sources: `https://arxiv.org/pdf/2302.12490`, `https://arxiv.org/pdf/1909.02776v1`.
4. Robertson 2007, "On score distributions and relevance" (ECIR). Any monotonic transform of a score leaves the ranking unchanged. Takeaway: the sigmoid versus percentile choice matters only where the radius is added to another score (λ·r). It does not change the order inside one conversation. Source: `https://www.staff.city.ac.uk/~sbrp622/papers/robertson_ecir_2007.pdf`.
5. DenseWeight (Steininger et al., Machine Learning 2021). Density-based sample weights for imbalanced regression: rarer target values get larger weights, weights have mean 1, and α = 0 switches weighting off. Takeaway: a principled way to counter the majority of detail messages, without duplicating data. Source: `https://link.springer.com/article/10.1007/s10994-021-06023-5`.
6. LDS / FDS (Yang et al., "Delving into Deep Imbalanced Regression", arXiv 2102.09554). Kernel-smoothed label density for continuous targets. Takeaway: the alternative to DenseWeight if the label density is too spiky (67% of `B_level` are level 1). Source: `https://arxiv.org/pdf/2102.09554`.

Internal evidence: `/tmp/theta2.txt` line 98 (r̂ = r / r_max, or percentile, where r_max is the current outer radius) and line 470 ("Radius normalization changes when a new outer band appears, so r̂ shifts. Use percentiles or absolute log-count with a fixed reference. Test stability.").

## 10. Recommended design (proposed; not yet approved)

Name: **causal within-conversation z-score, sigmoid output, stored at write time.**

For message `m` written at time `t` in conversation `c`:

1. `s_m` = raw score of the length head on the embedding (no labels, no future messages).
2. `z_t(m)` = (s_m − μ_t) / σ_t, where μ_t, σ_t are the mean and standard deviation of raw scores of messages `1..t` in the same conversation, shrunk toward a train-only prior (μ0, σ0) with weight n0 / (n0 + t). n0 is chosen on dev.
3. `r_t(m)` = sigmoid(a · z_t(m) + b), with a, b fitted on train and then frozen.
4. `r_t(m)` is computed once and stored (append-only). Later messages never change it.

Why this one:
- It is relative to the conversation (z is inside the conversation's own past), and it is causal.
- It keeps the natural spread: a z-score does not force a flat distribution, so "most messages are detail" stays true. A percentile or CDF would force it flat.
- No labels at run time. The only global input is the train prior, used for the first n0 messages. The share of messages under the prior is reported.

Training targets (train conversations only, full-conversation labels are allowed for targets):
- R-use = `A2_norm`; R-over = `B_level`/5 normalised within the conversation; R-both = their mean. Variants compared on dev.
- Imbalance: DenseWeight computed per conversation (so each conversation has equal total weight), α chosen on dev. LDS is the fallback.

Comparators kept on dev (so the choice is visible): CDF within conversation (the percentile idea), and the global percentile (`B2_pct`) which the user rejected. Report all.

## 11. New tests this design needs (add to contract)

- **T2b Relativity:** per-conversation Spearman between stored `r` and the conversation's target rank. Report the median and range over conversations. A global scale would pass a pooled test and fail this one.
- **T2c Causality:** recompute `r` for a message using only messages `1..t`; it must equal the stored value. Adding messages after `t` must not change it. Pass = exact equality.
- **T2d Prior sensitivity:** vary n0 on dev; report how far stored radii move and how the recall changes.
- **T2e Balance:** share of high-radius messages in the training sample under DenseWeight versus unweighted.

## 12. Open questions for the user

1. Is a stored radius (set at write time, never changed) what "relative to the conversation" should mean? The alternative is to recompute radii at each probe from messages up to that probe. It is more exact, but the same message gets a different radius at different times, and it costs more to explain.
2. Accept the causal z-score with a train prior for the first messages, or require zero global input (then the first messages get no radius until n0 messages exist)?

## 13. Second search (2026-12-30): stored vs recomputed, and "train once, use directly"

Sources and takeaways:
- **LRE, "Learning What Not to Forget"** (arXiv 2606.20954). A kilobyte-scale, CPU-only, LM-free scorer, trained once and applied directly. Features: position, recency, length, digit count, question markers, TF-IDF. It does not use the future question. On LoCoMo: supervised macro-AUC 0.829, self-supervised 0.769; at a 20% budget, token-F1 0.177 against 0.100 for recency. Caveat in the paper: label rules must fit the domain (agent identifier-reuse labels did not transfer). This is the closest precedent for "train once, use directly". https://www.alphaxiv.org/abs/2606.20954
- **GATE** (arXiv 2612.43628). Importance prior assigned at write time and stored; the memory is then gated by persistence and benefit. Training-free at inference. Supports stored (write-time) radii. https://arxiv.org/html/2612.43628
- **Sliding-window z-score** (SWN; Tanaka et al., 2022, summarised at emergentmind). Mean and variance over the last W samples, updated in O(1) with running sums. Adapts to drift, but its values depend on the window, so a value changes as the window moves. https://www.emergentmind.com/topics/sliding-window-z-score-normalization-swn
- **Running z-score at the first tick** (masters_thesis issue #1056, Dec 2026). With one observation the variance is zero, so the output blows up (about 50 times the difference). The fix: output 0 and no scaling until a minimum number of observations (min_periods). Directly relevant to the first messages of a conversation. https://github.com/kwojdalski/masters_thesis/issues/1056
- **Batch-norm running statistics** (DEV, Nov 2026). Frozen running statistics are correct only while the data distribution stays close to training; if it drifts, every prediction shifts silently. Practice: freeze in evaluation mode, monitor drift. https://dev.to/umeshtharukaofficial/batch-normalization-why-normalising-activations-stabilises-training-and-what-it-actually-does-54oh
- **Test-time adaptation for time series** (arXiv 2602.00073). Refreshing statistics as a batch is a safe default; adapting parameters on a live stream can overfit short windows. https://arxiv.org/html/2602.00073
- **GATE / Mem0 / LoCoMo**: importance is an input prior; the LoCoMo protocol uses 1,986 questions including 446 adversarial; recall@k is judge-free. Supports keeping recall as the primary metric.

## 14. Options for the user's three questions (2026-12-30)

Q1 Stored at write time vs recomputed:
- Stored (current recommendation): simplest, reproducible, matches GATE and Park et al. Each message's radius uses only the conversation up to that message.
- Recomputed at each probe: most accurate about "the history known at recall time", but a message's radius changes between probes, so scores are not comparable across probes, and tests become harder to reproduce.
- **Batch refresh (the middle option you suggested):** the radius is recomputed at fixed boundaries (for example, at the end of each session), stored for the whole batch, and frozen until the next boundary. Relative to the history up to that boundary; stable within a session; cost is one pass per session. Recommended as a dev-comparator variant (B-batch) alongside stored (S-write).

Q2 "Train once, then use directly, no retrain": yes, this is the design. The model is trained on train conversations once, frozen, then applied to new messages with no retraining. The only per-conversation step is the z-score against the conversation's own past (a fixed formula, not a learned step). LRE shows this works for a learned scorer.

Q3 Other mechanisms (cutting edge, and what each gives):
- LRE-style amortised scorer (direct use, LM-free). Strong on LoCoMo; its labels need the domain fit.
- GATE-style write-time prior plus utility gate. Keeps importance separate from query relevance.
- Sliding-window z-score. Adapts to drift, but values move with the window, so it fits recomputed-batch variants only.
- Running z-score with min_periods. Fixes the first-message blow-up.
- Density-based sample weights (DenseWeight) for balance.

Cold start (the user's instruction: no message may be skipped): every message gets a radius. The first messages use the train-only prior (weight n0 / (n0 + t)). A strictly local option (no radius for early messages) is excluded by that instruction.

## 15. Proposed defaults (for the user's yes or no)

- D-radius: learned raw score (the frozen length head, trained once) → within-conversation z-score with a train prior for the first messages, min_periods rule → sigmoid with frozen (a, b).
- Stored at write time (S-write) as the main design. Batch refresh at session end (B-batch) as a dev comparator. Recompute per probe is rejected for the main claim (not reproducible across probes).
- Balance: DenseWeight per conversation; LDS as fallback.
- Tests: T2b relativity, T2c causality, T2d prior sensitivity, T2e balance, plus a new T2f: S-write vs B-batch on dev.

## 16. Combining the two signals (search 2026-12-30)

Question: combine overview (B) and usefulness (A2) into one radius with a suitable, not averaged, combination.

Sources and takeaways:
- **Multi-task uncertainty weighting** (Kendall, Gal, Cipolla, CVPR 2018). Learns one weight per task from homoscedastic noise: L = Σ (1/(2σ_k²)) L_k + log σ_k. Noisy tasks get less weight automatically. https://openaccess.thecvf.com/content_cvpr_2018/papers/Kendall_Multi-Task_Learning_Using_CVPR_2018_paper.pdf
- **UW-SO** (arXiv 2408.07985). Kendall weighting overfits and is sensitive to initialisation. The analytic optimum is weights proportional to inverse task losses, normalised by a tempered softmax with one temperature T. https://arxiv.org/html/2408.07985v1 ; critique of UW overfitting: https://link.springer.com/article/10.1007/s11263-025-02625-x
- **Loss aggregation vs label aggregation** (arXiv 2504.11284, bipartite ranking from multiple labels). Combining losses (weighted sum) gives Pareto-optimal scorers. Combining labels into one target (sum or product) "may not always produce Pareto optimal solutions". This is the key result for our question: combine at the loss, not into a new label. https://arxiv.org/html/2504.11284v2
- **Multi-label LTR as multi-objective optimisation** (arXiv 2207.03060). Linear scalarisation and Weighted Chebyshev give a family of trade-offs; choose one point by preference. https://arxiv.org/pdf/2207.03060
- **Snorkel / weak-supervision label models** (Ratner et al.; uws library, ICLR 2022). Learn each source's accuracy from agreement without ground truth. Caveat for us: agreement estimation needs at least three independent sources. We have two labels, so accuracies are not identifiable from agreement. Not usable as the main method here. https://github.com/SprocketLab/universalizing-weak-supervision

Conclusion: the best combination is at the loss level. One head, one radius output, trained on both targets with learned weights (UW-SO with one tempered softmax temperature T set on dev). The combined "target" then exists only as the trained behaviour, which keeps the radius a single number. The label-level average and product are rejected for the main claim.

Proposed radius-training design (to be confirmed):
- Targets per conversation (train only): t_use = A2_norm; t_over = B_level/5 normalised within conversation.
- Loss: L = w_use · L_use + w_over · L_over, where w = UW-SO weights (softmax of inverse losses, temperature T on dev). No manual weights.
- Output: raw score s → z-score against earlier sessions (D44, D45) → sigmoid(a z + b) (D41, confirmed).
- Dev comparison: learned combined vs use-only vs over-only. The combined model is used only if it beats both on dev Recall@100 and on ρ with the usefulness label. Otherwise the best single target is used (decision rule fixed now).
- Imbalance: DenseWeight per conversation (α on dev).
- Tests: T2b relativity, T2c causality, T2d prior sensitivity, T2e balance, T2f combined-vs-single on dev.
