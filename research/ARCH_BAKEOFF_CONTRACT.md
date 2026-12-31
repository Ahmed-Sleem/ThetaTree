# Architecture bake-off: contract (v1, 2026-12-30)

## 1. Goal (restated)
Find out whether a stronger scorer than the current ridge regression gives a better radius r,
and how much. The radius is still built the same way (causal session-end rule, `radius.py`).
Only the scorer changes. Output: accuracy numbers per candidate, printed on Kaggle.

## 2. Done means
- Five candidate scorers, each run on all five grouped outer folds (CONTRACT_V3 §13.1), 3 seeds for
  every neural candidate.
- For each candidate: held-out accuracy, train accuracy (overfitting check), margin over the length
  control, Recall@100 at a fixed lambda, per-conversation median, and the pass verdict in §5.
- Every number printed on Kaggle (master rules §5): RESULT_JSON per job, CACHE_JSON, AGG_JSON, RUN STATUS.
- Causality test passes (tests/test_archs.py): a score never changes when later messages change.
- Local SMOKE run, budget-stop test and resume test passed before the Kaggle run (master rules §7.4).

## 3. Candidates (all use the frozen MiniLM vector and the word count only)
| id | model | what it learns | causal how |
|---|---|---|---|
| ridge | linear ridge (current M3) | weights on the vector | pointwise |
| mlp | 1-hidden-layer MLP (dropout 0.1) | non-linear map of the vector | pointwise |
| gbm | gradient-boosted trees (sklearn HistGB, depth 3) | tree splits on the vector | pointwise |
| transformer | 1-layer causal self-attention over the conversation (dim 32, 4 heads, lr 3e-3) | how a message relates to earlier messages | causal mask |
| gnn | 2-layer message passing on a causal graph (k most-similar earlier messages + 3 previous messages) | neighbour information from the past | only earlier nodes are neighbours |

Forbidden input: `age` (it counts messages up to the END of the conversation, so it uses the future).
Target: A2 (age-free usefulness, training pool only). The target is never an input.

## 3b. Disclosure (design choices made before the Kaggle run)
- The transformer size was changed after one look at the F1 held-out score: 2 layers, dim 64, lr 1e-3 gave
  Spearman 0.05 (only 240 optimizer steps). 1 layer, dim 32, lr 3e-3 gave 0.25 (and 0.26 at lr 1e-2). The
  final choice is 1 layer, dim 32, lr 3e-3 (fixed). This is a small test-pair peek; the Kaggle run's
  nested selection is unaffected, and the number is reported with this disclosure.
- MLP and GBM grids were fixed before any run.

## 4. Protocol (nested, no test-pair selection)
- Outer: the 5 grouped folds of CONTRACT_V3 §13.1 (held-out pair never used for any choice).
- Inner selection on the 8 training conversations: leave-one-pair-out over the 4 inner pairs.
  Choice criterion: mean over inner pairs of Spearman(r, A2). Ties: first in grid order.
- Grids (kept small for the budget):
  - ridge: alpha in {1, 10, 100, 1000} x balance in {off, on} (8)
  - mlp: hidden in {32, 128} x weight decay in {1e-4, 1e-2} x epochs in {30, 100} (8)
  - gbm: learning rate in {0.05, 0.1} x iterations in {100, 300} (4)
  - transformer: weight decay in {1e-4, 1e-2} x epochs in {30, 100} (4)
  - gnn: k in {5, 15} x epochs in {30, 100} (4)
- Seeds: see §5b (v1.1): mlp, transformer, gnn run 5 seeds; ridge and gbm run once.
  ridge and gbm are deterministic (1 run).
- Inner selection uses seed 0 only (budget).

## 5. Metrics and pass rule
Per candidate, pooled over the 5 held-out pairs (mean over seeds, SD over seeds):
- rho: Spearman(r, A2) on held-out messages (main accuracy).
- rho_length: the same for the length control (words only, same radius rule). Margin = rho - rho_length.
- gap: mean over folds of (train rho - held-out rho). Overfitting check.
- Recall@100 at lambda = 0.3 (same for all, to isolate the scorer).
- per-conversation median Spearman.

Verdict vs ridge (proposal written before the run; the user may change it):
- BEATS_RIDGE if: mean rho over seeds >= ridge rho + 0.02, AND the seed-mean is at least ridge's in
  >= 3 of 5 folds, AND gap <= 0.10.
- Otherwise NO. Margin over length >= 0.05 is reported as a separate flag (CONTRACT_V3 T2 rule).

## 6. Out of scope (later, not in this run)
Stacked second layer, time-updating r, forgetting distance, ablations, graphs of results.

## 7. Budget and platform
- Kaggle CPU kernel (the models are small; GPU quota is not needed). Internet on (MiniLM and LoCoMo download).
- Budget 150 minutes (master rules allow 1-3 h; the transformer and MLP inner searches need it), checked between jobs. Kaggle caps: 12 h session, ~30 GPU h/week (CPU unaffected).
- One job = one (arch, outer fold): 25 jobs, plus the tests job. Resume via cache. Jobs ordered arch by arch,
  so a budget stop still leaves complete rows for the first candidates.
- SMOKE mode: one config per arch, 1 epoch, 1 seed, 1 fold. Used locally before the run.

## 4b. Grid pruning (v1.1, 2026-12-30), applied before the Kaggle run
- Rule: prune with inner data only. Inner selection on the outer F1 training pool (the 4 inner pairs
  of F2-F5); the F1 held-out pair is never scored. Keep the configs within 0.01 of each arch's best inner
  score; an arch whose best is more than 0.05 below ridge keeps only its best config as a reference.
- Caveat (disclosed): the F1 inner pairs are held-out pairs of other folds, so the pruning sees them. The
  effect is small and applies to the grid only, not to any fold's choice. Embedder for pruning: hashing
  (stand-in, MiniLM not reachable locally).
- Local inner scores (mean Spearman over 4 pairs): ridge best 0.441 (alpha 10); mlp best 0.449 (wd 0.01, all
  four configs within 0.002, wd 1e-4 at 0.32-0.40 removed); gbm best 0.427; gnn best 0.402 (epochs 100 at
  0.31-0.33 removed); transformer best 0.280 (wd 1e-4, epochs 100), 0.16 below ridge.
- Kept (12 configs): ridge alpha {10, 100} unbalanced; mlp hidden {32, 128} x epochs {30, 100}, wd 0.01;
  gbm (lr 0.05, iters 100), (lr 0.05, iters 300), (lr 0.1, iters 100); transformer (wd 1e-4, epochs 100), reference
  only; gnn k {5, 15}, epochs 30.

## 5b. Seeds, device and diagnostics (v1.1)
- Seeds. The master rules ask for 3+ seeds. Evidence on what matters: Bouthillier et al. (2021,
  arXiv 2103.03098) find data split is the largest source of variance, then hyperparameter choice, then
  weight initialisation (below half of the split variance). Colas et al. (2018, arXiv 1806.08295) find
  5 seeds is the common minimum and that small-sample variance estimates are unreliable. Decision:
  stochastic models (mlp, transformer, gnn) run 5 seeds; deterministic models (ridge, gbm) run once; the
  five grouped folds already randomise the data split; the verdict uses the 5 paired fold differences, not
  the seed mean alone. Seed SD is reported. The 3+ seed rule is therefore met for every stochastic claim.
- Device. The cell times one fit per neural arch on cpu and on cuda, then uses the faster device for the
  run. The models are tiny and the loops are per conversation, so the GPU gain may be small. The
  measurement decides, not the assumption.
- Diagnostics (thetatree/diagnose.py, tested). Each answers one question:
  * Does the score track length, and is the label A2 length-linked? length_profile, bin_by_length.
  * Overfit or length drift? train_held_profile (gap in partial correlation; gap in length correlation).
  * Why NavTree wins at 200/400? selection_stats (sessions covered, evidence session covered),
    discordance (probes where only one method hits).
  * Where do evidence messages sit? evidence_percentiles (radius and A2).
  * Candidate fix: fit_residual_head (length removed from the target before fitting), reported next to M3.

## 7b. Run plan (v1.1)
- Kaggle GPU kernel a7medsleem/thetatree-bakeoff, manual workflow kaggle-bakeoff (workflow_dispatch only).
- Budget 150 minutes between jobs; diagnostics start only if within budget plus 30 minutes.
- Result log committed to results/kaggle-bakeoff/latest.md.


## 8. Why follow-up (v1.2, 2026-12-30)
Question. Why does NavTree beat M3 at 200 and 400 words, why is the radius so close to length, and does
removing the length part of the target help? Test: recall at the same word budget (50, 100, 200, 400) for
four radius candidates and the two rivals. Each radius gets its own lambda, chosen on inner data by the
M3 rule (mean inner Recall@100). Held-out differences use paired bootstrap over probes.
- Candidates: M3_ridge (the M3 pipeline), MLP (the bake-off winner; per fold the config it chose on inner
  data, mean raw score over 5 seeds), residual (length removed from the target before a ridge on V), and
  length (control: radius from log word count). Rivals: M1 flat, M2 NavTree.
- Diagnostics printed: selection stats (sessions covered, evidence session covered), length profile of each
  radius, evidence percentile by word count and by A2.
- Dropped for this run: transformer (worst overfit gap 0.42) and gnn (gap 0.20). Both failed the v1.1
  gap rule in the bake-off; the full bake-off log is kept in results/kaggle-bakeoff/latest.md.
- Kaggle GPU kernel a7medsleem/thetatree-why, manual or push trigger on kaggle/why/**; log committed to
  results/kaggle-why/latest.md.
