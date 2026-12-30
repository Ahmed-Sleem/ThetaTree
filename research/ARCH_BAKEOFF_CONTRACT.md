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
- Seeds: mlp, transformer, gnn run seeds {0, 1, 2} for the outer refit (master rules §6.7).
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
