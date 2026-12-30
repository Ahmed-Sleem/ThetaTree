# Architecture bake-off and 'why' follow-up: results (MiniLM, Kaggle GPU)

Sources (printed logs, committed by the workflows):
- Bake-off: `results/kaggle-bakeoff/latest.md` (Kaggle run 52797413711, commit 50315e9; RUN_OK).
- Why follow-up: `results/kaggle-why/latest.md` (Kaggle run 52808570911; RUN_OK).
Test size for every number below: 10 conversations in 5 grouped folds, 5,882 held-out messages, 1,535 answerable probes. Intervals are 95% percentile bootstraps over probes.

## 1. Bake-off (contract v1.1, Spearman(r, A2) on held-out messages)

| arch | rho mean | seed SD | diff vs ridge | folds >= ridge | train-held gap | verdict | chosen config (folds) |
|---|---|---|---|---|---|---|---|
| ridge | 0.360 | (1 run) | baseline | - | 0.079 | BASELINE | alpha 10, unbalanced |
| **mlp** | **0.399** | 0.003 | **+0.039** | **5/5** | **0.028** | **BEATS_RIDGE** | hidden 128, 100 ep (F2: 30 ep; F4: hidden 32); wd 0.01 |
| gbm | 0.393 | (1 run) | +0.032 | 4/5 | 0.134 | NO (gap > 0.10) | lr 0.05, 100 or 300 iters |
| gnn | 0.374 | 0.012 | +0.013 | 3/5 | 0.203 | NO (gap, folds) | k 15, 30 ep |
| transformer | 0.276 | 0.016 | -0.085 | 0/5 | 0.417 | NO | 1 layer, 100 ep (reference) |

Length control in the same folds: rho(length, A2) = 0.353. Margin over length: MLP +0.046, ridge +0.008.

Device: the cell timed one fit per neural model. Transformer 29.6 s on CPU, 3.0 s on the T4 (about 10x). GNN 1.6 s vs 0.8 s. MLP 1.1 s on both (too small to gain). The cell picked cuda (total 5.0 s vs 32.3 s). The whole bake-off took 17.7 min of cell time on GPU; queue time added about 30 min. A full CPU run was not measured.

## 2. Retrieval test (the task metric): Recall any at the same word budget, lambda chosen on inner data

Pooled over 1,535 probes. Points are percentage points; brackets are the 95% paired bootstrap interval.

| candidate | B=50 | B=100 | B=200 | B=400 |
|---|---|---|---|---|
| M1 flat similarity | 12.51 | 21.89 | 31.86 | 43.65 |
| M2 NavTree | 8.99 | 20.39 | **39.09** | **54.14** |
| M3 ridge (the method) | 14.14 | 24.56 | 35.57 | 48.86 |
| MLP (bake-off winner) | 14.01 | **25.67** | 35.77 | 47.10 |
| length-only radius (control) | 14.27 | 24.63 | 35.64 | 44.82 |
| residual head (length removed) | 13.49 | 21.82 | 34.33 | 45.93 |

Paired differences (points, CI):
- MLP minus M3: B=100 +1.11 [-0.20, 2.54]; B=200 +0.20 [-1.24, 1.50]; B=400 -1.76 [-3.06, -0.39].
- Length control minus M3: B=100 +0.07 [-1.63, 1.63]; B=400 -4.04 [-5.73, -2.28].
- Residual minus M3: B=100 -2.74 [-3.91, -1.50]; B=400 -2.93 [-4.24, -1.56].
- NavTree minus M3: B=100 -4.17 [-6.51, -1.69]; B=200 +3.52 [1.37, 5.73]; B=400 +5.28 [3.19, 7.49].
- M3 minus flat: B=100 +2.67 [1.04, 4.23] (main run, same numbers reproduced here).

Per fold at B=100 (MLP minus M3): F1 +4.3, F2 +0.3, F3 +2.3, F4 -0.3, F5 0.0. The MLP's gain at 100 words is mostly one fold.

## 3. Answers to the 'why' questions

**Q1. Why is the M3 margin over flat and NavTree small at B=100, and why does NavTree win at 200 and 400?**

- At 100 words the radius adds almost nothing beyond length. The length-only control reaches 24.63 against M3's 24.56 (difference +0.07, CI includes zero). So most of M3's advantage over flat at 100 words is a length prior. Evidence messages are long: their word count sits at the 71st percentile of their own conversation on average, and 54% are in the top quartile.
- At 200 and 400 words NavTree wins, and the cause is not length. The residual head, with length removed, still trails NavTree by 4.8 points at 200 and 8.2 at 400.
- The mechanism that the diagnostics support: M3 packs its budget into fewer sessions. At 200 words M3 covers 6.7 sessions on average against NavTree's 8.1, and it contains an evidence session in 75% of probes against 83%. At 400 words it covers 11.2 against 12.9 sessions, and 88% against 93%. At 400 words NavTree alone hits 189 probes that M3 misses, and M3 alone hits 108. This points to session diversity. It is a supported mechanism, not yet a tested one. The test would be a diversity-aware M3 (for example a cap per session, or tree-style coverage combined with the radius).

**Q2. Why does the radius track usefulness about as well as length, and is the partial signal beyond length real?**

- The label itself is length-linked. Mean A2 rises from 0.017 in the shortest length quintile to 0.151 in the longest (nine-fold). rho(A2, length) = 0.348. So any scorer trained on A2 learns length. The length control's rho with A2 is 0.353, and M3's is 0.358.
- The beyond-length signal is real but small: partial rho(radius, A2 given length) = 0.239 (pooled). The residual head reaches 0.267, the MLP 0.224.

**Q3. Do the scores change over length in held-out data, or is it overfit?**

- Both happen, and they are different parts of the score.
- The length dependence transfers. Training rho(score, length) is 0.47 to 0.52 across folds, held-out is 0.42 to 0.51, average gap 0.04. This is not overfit.
- The beyond-length part overfits. Training partial rho is 0.30 to 0.38, held-out 0.19 to 0.34, average gap 0.10 (four of five folds).
- Pooled, the radius's rho with length is 0.46; the MLP's is 0.76 (its rho gain over ridge is mostly length). The length-only score is 0.96.

**Q4. How to fix it?**

- The residual head (length removed from the target) does what it claims: rho(score, length) falls to -0.06 and the partial signal rises to 0.267. But it does not fix retrieval (recall -2.7 points at 100 words, significant) and it still overfits the beyond-length part (gap 0.12).
- The MLP has the smallest total-rho overfit gap (0.028) and the best rho, but on retrieval it is only +1.1 points at 100 words (not significant) and -1.8 at 400 (significant worse). The rho win does not carry over to retrieval.
- Recommendation: keep the ridge M3 as the method. Its retrieval is as good as the MLP's, it is simpler, and it has the same beyond-length signal. Do not claim that a neural scorer improves retrieval. Test a diversity-aware variant next to address the NavTree gap.

## 4. Seeds (decision and basis)

The master rules ask for 3+ seeds; the T4 seed-stability test was removed. Search results: Bouthillier et al. (2021, arXiv 2103.03098) find that data split is the largest source of variance, then hyperparameter choice, then weight initialisation (below half of the split variance). Colas et al. (2018, arXiv 1806.08295) use 5 seeds as the common minimum and warn that small-sample variance estimates are unreliable. Decision (contract §5b): stochastic models run 5 seeds; deterministic models run once; the five grouped folds already randomise the data split; the verdict uses the paired fold differences. The MLP's seed SD is 0.003 on rho and its recall per seed spans about 0.5 points at fixed lambda (0.256 to 0.261).

## 5. Caveats

- The embedder was MiniLM on Kaggle. Local checks used a hashing stand-in and were only used to prune configs (contract §4b). Pruning used the outer F1 training pool only; the F1 inner pairs are held-out pairs of other folds (disclosed).
- The transformer size was tuned after a look at one fold (disclosed, contract §3b).
- The neural models take log word count as an input; the ridge does not. Their advantage on rho therefore includes a length effect (Q2, Q3). The margin-over-length and partial correlations are the fair comparisons.
- The rule for "best" is the contract's rho rule. On the task metric the answer is: no candidate beats M3 significantly at any budget.
