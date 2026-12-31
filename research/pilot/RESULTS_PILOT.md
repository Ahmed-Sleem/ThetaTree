# Pilot results: radius design on real data (research only, 2026-12-30)

Scope: a PILOT, not the planned test. Text model = TF-IDF + ridge (MiniLM weights cannot be downloaded from this sandbox). Fit on TRAIN; settings chosen on DEV; TEST (conv-41, conv-47; 302 answerable probes) read once for the table below. Scripts: `pilot.py`, `pilot2.py`; outputs `results_pilot.json`, `results_pilot2.json`. LoCoMo text is fetched at run time (CC BY-NC), not stored.

## 1. Label facts (from the dataset, no model)
| Split | A2_norm = 0 | B_level = 1 | mean A2_norm |
|---|---|---|---|
| train | 72.2% | 66.9% | 0.079 |
| dev | 80.8% | 69.9% | 0.054 |
| test | 80.8% | 64.6% | 0.051 |
- A (usefulness) is very sparse: 4 in 5 messages have no citation. B (overview) is 2/3 level 1.
- Spearman(A, B) over all messages = 0.569.

## 2. Can the model predict the labels? (TF-IDF ridge, train-fitted)
- Dev Spearman of predictions: A = 0.377, B = 0.463.
- Length confound: messages' word count alone gives ρ = 0.353 (dev, A), 0.546 (dev, B), 0.312 (test, A), 0.464 (test, B).
- Partial ρ given log(words) (residualised; diagnostic): test A = 0.243 (combined) and 0.238 (A head); test B = 0.463 (combined), 0.471 (B head). So the model keeps signal beyond length, mostly for B.

## 3. Relative radius rules (ρ with the target, pooled and per-conversation median)
Test, target A: causal session-end 0.364 (median 0.364); causal so-far 0.365; CDF so-far 0.366; global percentile 0.366 (0.368). Age control 0.016.
Test, target B: causal session-end 0.573 (0.593); causal so-far 0.573 (0.593); CDF so-far 0.571 (0.590); global percentile 0.540 (0.544). Age control -0.039. Length control 0.464.
- Finding: on usefulness (A) the relative rules and the global percentile are the same. On overview (B) the causal rule is about 0.03 higher pooled and 0.05 higher per conversation. The relativity advantage is real only for B, and small.
- Oracle check: the full-conversation-normalised target equals itself (ρ = 1). This checks the code, not the method.

## 4. Cold-start sensitivity (min history M0, dev chooses)
Dev, pooled ρ with target B, combined score: M0=5 0.483, M0=10 0.482, M0=30 0.457. Test M0=5 0.570, M0=10 0.570, M0=30 0.557.
- Finding: M0 = 5 and 10 are equal within noise; 30 is worse. Keep 10 (set before this table as default; dev does not separate 5 and 10).

## 5. Retrieval, probe pool = whole conversation, budget in words (Recall@B, test)
| Method | B=50 | B=100 | B=200 | B=400 |
|---|---|---|---|---|
| M0 recency | 0.003 | 0.003 | 0.010 | 0.010 |
| M1 flat TF-IDF cosine | 0.152 | 0.252 | 0.328 | 0.414 |
| M3 radius A (usefulness), λ=0.2 | 0.166 | 0.305 | 0.411 | 0.467 |
| M3 radius B (overview), λ=0.3 | 0.189 | 0.298 | 0.414 | 0.460 |
| M3 radius C (combined, equal weights), λ=0.3 | 0.199 | 0.301 | 0.404 | 0.467 |
| M3 length only (control), λ=0.05 | 0.152 | 0.258 | 0.348 | 0.427 |

Paired bootstrap at B=100 (1000 resamples, 95% CI):
- radius C minus flat cosine: +0.050 [0.017, 0.086].
- radius C minus length-only control: +0.043 [0.010, 0.080].
- length-only minus flat cosine: +0.007 [0.000, 0.017].
- Finding: the radius adds about 4 points over the length control at B=100. That is the strongest evidence so far, and it passes the "beats the controls" logic. The length control alone is close to nothing.

## 6. Combined target (loss-level)
- Standardised equal-weight combination (C) vs single heads on dev: ρ with target A: C 0.371 > A 0.361 > B 0.350. ρ with target B: C 0.482 > B 0.464 > A 0.350.
- Dev Recall@100: A 0.314 (λ 0.2), C 0.304 (λ 0.3), B 0.299 (λ 0.3).
- Decision rule (fixed in D46: combined only if it beats both single heads on dev Recall@100): C does not beat A. So the rule selects **A (usefulness) alone** as the default radius. C's ρ advantage on the labels does not carry to retrieval.
- UW-SO weights (softmax of inverse train loss, T 0.5 to 5): wA ≈ 0.00–0.04, wB ≈ 0.96–1.00. Inverse-loss weighting gives all the weight to the easier, weaker overview target B (its train MSE is lower: 0.0145 vs 0.0189). So the principled rule collapses onto B here. Recorded as a finding: UW-SO is not suitable with a sparse usefulness label; equal standardised weights were used instead.

## 7. What this does and does not show
- Shows: the radius carries information beyond message length and beyond age (age control ρ ≈ 0); it lifts recall at a fixed word budget by ~4–5 points over flat cosine and ~4 points over a length control, on the test split, with TF-IDF text.
- Does not show: any advantage of the relative (causal) rule over the global percentile on usefulness (A). The relativity gain is only on overview (B), and small.
- Limits: TF-IDF instead of MiniLM; 2 test conversations; 302 probes; only one rival (flat cosine). NavTree-style rival (M2) and recency-plus-flat are not yet run in this pilot; M0 recency is run and is near zero. λ chosen on dev.
- Next: implement the NavTree-style rival (M2) and the MiniLM embedder on Kaggle before any claim; keep the usefulness radius as default; rerun the length control with the real embedder.
