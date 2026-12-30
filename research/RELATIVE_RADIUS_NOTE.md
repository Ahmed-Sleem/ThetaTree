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
