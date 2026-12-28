# ThetaTree — contract (DRAFT for user review)

Status: **DRAFT**. Nothing here is built yet. Each item is a rule the code must meet and a test that checks it. Numbers in §4 are **proposals** that the user must confirm before any test is run on the test split (decision D18 in `BUILD_PLAN_THETATREE.md`).

## 1. Public API of `thetatree` (the only thing tests may import)
```python
from thetatree import MemorySphere, Item, Embedder

sphere = MemorySphere(embedder=Embedder, radius=...)   # embedder: any object with encode(list[str]) -> ndarray
sphere.add(text, speaker=None, t=None) -> int           # returns item id; appends; never deletes
sphere.recall(query, k) -> list[Item]                   # nearest by angle θ (cosine)
sphere.build_window(task, budget_tokens, strategy="G3", count_tokens=None) -> list[Item]
```
`Item` fields: `id: int`, `text: str`, `theta: ndarray (unit norm)`, `r: float in [0,1]`, `t: int` (position in the stream), `speaker: str | None`.

`Embedder` protocol: `encode(texts: list[str]) -> ndarray[n, d]`, rows unit-normed by the caller or by the package. The package never calls a remote API.

## 2. Invariants (each one has a test in §3)
- **I1 Lossless archive.** `len(sphere)` never decreases; `add` never removes or rewrites `text`.
- **I2 Unit angle.** every `theta` has norm 1 (±1e-6).
- **I3 Radius range.** every `r` is in [0, 1].
- **I4 Order.** `build_window` returns items sorted by `t` (time order), not by score.
- **I5 Budget.** the sum of `count_tokens(item.text)` over the returned window is ≤ `budget_tokens`.
- **I6 Anchors.** with `strategy="G3"`, the top-`a` items by `r` are in the window whenever they fit the budget.
- **I7 Determinism.** same inputs, same seed → same window (no hidden randomness).
- **I8 Recall.** `recall(q, k)` returns `k` items (or fewer if the archive is smaller), sorted by cosine of θ to the query angle.
- **I9 No network.** the package makes no call outside the given `Embedder` and `count_tokens`.

## 3. Test list (what each test checks, and how it can fail)
| id | test file | checks | must fail when |
|---|---|---|---|
| T-I1 | test_contract.py | archive grows, text unchanged | `add` drops or edits an item |
| T-I2 | test_contract.py | θ norm 1 | θ not normalised |
| T-I3 | test_contract.py | r in [0,1] | r unclipped |
| T-I4 | test_contract.py | window in time order | window sorted by score |
| T-I5 | test_contract.py | budget respected | budget ignored |
| T-I6 | test_contract.py | anchors kept | top-r items dropped |
| T-I7 | test_contract.py | two runs equal | random tie-break without seed |
| T-I8 | test_contract.py | recall returns k, sorted | wrong order or wrong k |
| T-I9 | test_contract.py | no network call | any socket open (monkeypatch) |
| T-API | test_contract.py | tests import only public names | a test imports a `_private` name |
| T-M1 | test_retrieval.py | recall of evidence messages by θ | θ no better than the off-the-shelf embedder |
| T-M2 | test_retrieval.py | angle agreement across seeds | seeds disagree |
| T-M3 | test_radius.py | r vs future usefulness (A) on test | r no better than recency/length/shuffled controls |
| T-M4 | test_radius.py | partial correlation of r with A, controlling for age | r adds nothing beyond age |
| T-M5 | test_forget_curve.py | accuracy vs evidence age at fixed budget | window keeps no old evidence |
| T-M6 | test_forget_curve.py | G3 beats G1, G2, G4, G5, G7 on dev | G3 not best on dev |
| T-M7 | test_forget_curve.py | G3 beats a RAPTOR-style collapsed tree at equal budget | margin below the threshold in §4 |
| T-M8 | test_forget_curve.py | budget equal for all methods (measured, not assumed) | any method uses more tokens |

Each test must be run once against a deliberately broken version of the package (a mutant). The test must fail for the stated reason. A test that never fails is not accepted.

## 4. Metrics and pre-registered thresholds (PROPOSALS, not yet decided)
- **Recall of evidence (M1, M5):** recall_any@k and recall_all@k at message level, and at session level (LongMemEval definitions, re-implemented, MIT reuse allowed; see `REUSE_AUDIT.md`).
- **Answer accuracy (M5–M8):** LoCoMo-style F1 for categories 1–4 (category 1 uses sub-answer F1, as in LoCoMo), judged by a local judge. Adversarial (category 5) is reported separately and is **not** in the headline number (same as ByteRover and LoCoMo practice).
- **Forget distance:** the largest evidence age at which accuracy stays at or above 50% of the accuracy at the nearest ages. Threshold fixed before running. Proposed.
- **Age sweep control:** optionally insert the evidence at chosen ages into a fixed haystack, following the "Lost in the Middle" protocol, so age is not confounded with the data (LoCoMo puts every question at the end).
- **Thresholds (proposed, D18):** M3: r beats recency, length and shuffled controls by a Spearman margin ≥ 0.05 on dev (value to confirm). M7: G3 beats the RAPTOR-style tree by ≥ 3 accuracy points at equal budget (RAPTOR's own ablation gap was 0.8 points, so 3 is a deliberate bar). All values must be agreed before the test split runs.

## 5. Inputs and outputs of a run
- Input: dataset version (`thetatree-locomo-r-v2`), split (`dev` or `test`), config (budget, k, strategy list, seeds, reader and judge names), the `thetatree` commit SHA.
- Output: one JSON file per run in `results/`: test id, metric, value, threshold, pass/fail, config hash, commit SHA, dataset hash, seed, and the list of skipped items with reasons. A CSV of per-probe results for re-analysis.
- The runner refuses to run the `test` split unless `freeze.json` exists in `results/` (written when dev is final).

## 6. Things the contract does not cover (on purpose)
- The radius model's training (the `r` source). The contract only needs `r` in [0,1]. How `r` is produced is step 4–6 of the plan.
- Conflict resolution and stale-memory tests (FAMA, MemoryAgentBench CR). LoCoMo has no knowledge updates, so these cannot be measured here (decision D21).
