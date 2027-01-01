# R framing: research notes and open question (2027-01-01)

Status: OPEN. The definition of R is not chosen. D64 (sparse dependency labels) is approved for the labelling method only. It does not fix what R means for the model. This note records the search so the choice can be made later.

## Problem (user's words, condensed)
The model is asked for something. It needs an older message that has left the context window. The retriever fetches the wrong set. We want R so that, at each turn, messages with high R are the ones most likely to be needed now or later. The goal is to reduce forgetting.

## What the literature says (sources read 2027-01-01)

1. **Query-conditioned scoring inflates results.** A 2026 agent-memory study (arXiv 2606.12945, "Learning What to Remember"). Scoring against the held-out question gives 0.979 retention on LongMemEval-S, and 0.902 on LoCoMo. Scoring with no question (session topic only) gives 0.286, near the 0.30 chance floor. The authors call the oracle number a measure of retrieval, not forgetting. Conclusion for us: any R that uses the future query is not valid for forgetting decisions. It is made before the query exists.
   - https://arxiv.org/abs/2606.12945

2. **Multi-factor value, learned.** Same paper. Seven cognitive factors (emotional intensity, goal relevance, value alignment, self/user relevance, task utility, reliability, usage history). Learned weights with a gradient-free optimiser. Retention 0.770 vs 0.658 uniform, 0.518 best single factor, 0.350 turn recency (LongMemEval-S, 30% keep). On LoCoMo, zero-shot transfer does not beat recency or uniform QA. Conclusion: a learned write-time value beats simple rules, but it does not transfer across datasets without retraining.

3. **Learned relevance eviction, query-blind.** arXiv 2606.20954 ("Learning What Not to Forget"). A small CPU scorer, write-time, no query. Labels come from later use. Supervised macro-AUC 0.829 on LoCoMo and 0.708 on LongMemEval-S. At a 20% budget on LoCoMo, token-F1 0.177 vs recency 0.100 (full context 0.233). Stated limit: it can evict information that later becomes important when the trajectory does not show the dependency. Conclusion: the closest existing framing to ours. It uses "later use" as the label, and it admits that missing dependencies are the main error.
   - https://www.alphaxiv.org/abs/2606.20954 and https://arxiv.org/html/2606.20954v1

4. **Generative Agents (Park et al., 2023).** Memory score = recency + importance + relevance, each min-max scaled, equal weights. Importance is a 1–10 rating given once, at write time. Relevance uses the query, so it is not write-time. Conclusion: the write-time importance rating is a precedent for a query-blind R.
   - https://ai.noblerworks.com/papers/techniques/58-generative-agents/summary/

5. **Bayesian surprise.** KL divergence between the predicted and the observed distribution. Used as a gate for memory formation in a 2026 robot memory paper (arXiv 2606.03787, surprise-gated episodic memory, about +12% QA). Conclusion: a good cheap input feature. It measures unexpectedness, not need, so it is not a target.
   - https://www.alphaxiv.org/abs/2606.03787

6. **Maximal Marginal Relevance (Carbonell & Goldstein, 1998).** Pick items that are relevant and not redundant with what is already selected. MMR = λ·relevance − (1−λ)·max similarity to selected. Conclusion: this is the "novelty" part, and it belongs at selection time under a budget K, not in the per-message score.
   - https://www.cs.cmu.edu/~jgc/publication/The_Use_MMR_Diversity_Based_LTMIR_1998.pdf

7. **Memory eviction as a budget problem.** Learned eviction under fixed budgets reports that a frozen model loses little when low-value memory is removed. Negative-value raw history exists. Conclusion: selection with a budget, plus a value estimate, is the right shape.
   - https://arxiv.org/html/2606.25115v1

## Analysis of the candidate framings

A. **R = P(message i becomes important at t+1).** Simple and labellable: read t+1, judge importance, score 0–10.
   - Weakness 1: a message needed at t+1 is usually still inside the context window. Learning it does not fix forgetting. The value is in messages that have left the window.
   - Weakness 2: the horizon is too short. LoCoMo probes point back up to about 400 messages (the evidence ages in `datasets/thetatree-locomo-r/probes.csv`).
   - Weakness 3: almost all messages score 0 at t+1, which is the same zero-inflation problem we saw.
   - Keep as a component, not the target.

B. **R = P(message i is needed for a query after it has left the window).** This is the forgetting target itself. Label: for each message, look forward to the queries and messages that use it, until its last use. Grade the importance (0–10) at each use. Window-aware: only uses that fall outside the window count.
   - Weakness: ground truth needs the future, so labels are expensive and sparse. Queries are scarce (about 200 per conversation in LoCoMo).

C. **R = graded, time-discounted future usefulness.** R(i,t) = sum over future uses u of importance(i,u) × discount(u − t), limited to uses outside the window. Query-blind at write time. Graded (0–10), not binary. Time-to-use is part of the label.
   - Weakness: the discount is a free parameter; it must be reported, not tuned on the test set.

D. **Surprise as a target.** Not recommended (see item 5).

E. **MMR selection at budget K.** Applied after R, not inside it: keep the top-R items that are not redundant with what is already kept.

## Recommendation (for discussion, not decided)

R(i,t) = graded, window-aware, time-discounted future usefulness (C), with the component "becomes important at t+1" (A) as one term of it. Use MMR (E) at selection time under budget K. Use surprise (D) as an input feature, not the target.

Why: it matches the goal (forgetting under a budget), it is query-blind at write time (no oracle leakage), and the label is read off the future, as the user proposed. I have not found a published paper that combines all three: write-time, window-aware, time-discounted, graded by a labeller. That combination is the most novel part, but novelty is not verified until a search is done for it specifically.

## Open questions for the user
1. Horizon: until the last use of a message, or a fixed number of messages after t?
2. Discount: how fast does a future use lose value with distance?
3. Window: what context size defines "has left the window" (the budget K)?
4. Ground truth: use LoCoMo evidence only, or add labeller-judged chain links per query?

## Labeller status
The labeller branch `arena/8b390d53-thetatree` has conv-26 (418 steps) under D64, with about 2 in 3 rows linking to the message just before. That pattern is not sparse and should be rechecked under the final R. Do not continue conv-42 onward until R is decided.
