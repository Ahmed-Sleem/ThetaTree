# Options for the r (overview / importance) criterion

Status: options only. The user picks one or more. Then we write the full agent prompt.

r ∈ [0, 1] per stored message. Each option below says what it measures, how to compute it from our datasets (LoCoMo, LongMemEval, BEAM), and its main risk.

## A. Future usefulness (evidence-based) — label from dataset
- **Measures:** how often and how far ahead this message is needed to answer later probes.
- **Formula:** `r_i = Σ_q [i ∈ evidence(q)] · w(d_iq) / Σ_q w(d_iq)`, where d_iq = turns between i and probe q.
- **Pros:** real ground truth; matches the forget-distance thesis directly.
- **Risk:** very sparse. Most messages get r = 0. Needs a fallback signal (see C) or it learns only a few items.

## B. Generality / overview-ness — no labels
- **Measures:** how much a message summarizes or covers others.
- **Variants:** (B1) mean cosine to its k nearest neighbours in the conversation (centrality); (B2) session-level summary messages get high r; (B3) fact density = distinct entities or facts per token.
- **Pros:** works on any conversation, no labels needed.
- **Risk:** centrality tracks how often a topic appears, not how important it is.

## C. Later reference count — no labels, dense
- **Measures:** how many later turns re-use this message's content (entities, numbers, names, dates, or high embedding similarity).
- **Pros:** dense signal, so almost every message gets a value. Close to A without needing evidence labels.
- **Risk:** repetition ≠ importance (chit-chat gets repeated too).

## D. Persistence / validity — uses knowledge-update labels
- **Measures:** whether the fact is still true at the end. Superseded facts get low r; facts that stand get high r.
- **Data:** LongMemEval knowledge-update subset; BEAM contradiction-resolution probes.
- **Pros:** ties r to forgetting directly (a stale fact should not be an anchor).
- **Risk:** only covers some question types; needs a clear "superseded by" link.

## E. Role / speech-act rules — rule-based baseline
- **Measures:** user goals, constraints, preferences, and definitions are high. Greetings and acknowledgements are low.
- **Pros:** cheap, transparent, a strong baseline.
- **Risk:** brittle across domains and languages.

## F. LLM-judged importance — validation only
- **Measures:** a 1–5 rubric score from a judge model, mapped to [0, 1].
- **Pros:** flexible, human-like.
- **Risk:** costly, noisy, and it can disagree with the metric. Use it on about 200 samples as a sanity check, not as the training target.

## G. Learned combination — final step
- **Measures:** `r = w1·A + w2·B + w3·C + w4·D + w5·E`, with weights fit by ranking regression on held-out probes.
- **Pros:** uses everything we have.
- **Risk:** the weights can absorb recency. Must be checked against the recency control.

## Options for the distance weight w(d) in A
- **w1 · uniform:** all distances count equally.
- **w2 · increasing with d:** far probes count more. Matches forget distance best. **Recommended.**
- **w3 · decaying with d:** near probes count more. Acts like recency; use only as a control.

## Controls (required whatever we pick)
1. **Recency-only r** (r = age rank). If our r does not beat it, r is just recency.
2. **Shuffled r** (same values, random assignment). Confirms the signal is real.
3. **Length-only r**. Catches the case where long messages look important only because they are long.

## Recommendation (my proposal, not decided)
- **Target:** A with w2 (increasing with d), because it is the ground truth.
- **Dense backup:** C, so sparse messages still get signal.
- **Baselines to beat:** B1, E, and recency.
- **Validation:** F on 200 samples.
- **Final:** G, only if A + C alone are not enough.

## Decisions needed from the user
1. Which of A–G are in scope for the first version?
2. Which w(d) for A?
3. Is the target A (evidence-based) acceptable, or do you want a label-free option (B or C) first?
