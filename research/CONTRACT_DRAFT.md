> SUPERSEDED on 2026-12-30 by `research/CONTRACT_V3.md`. Kept for history.

# ThetaTree — contract (v2, DRAFT for user review)

Status: **draft**. Nothing built. Decisions behind it: D15–D17, D24, D26–D28 in `DECISIONS.md`. Pass marks (D18) are in `BUILD_PLAN_THETATREE.md` §4 and not yet confirmed.

## 1. Public API of `thetatree` (the only thing tests may import)
```python
from thetatree import MemorySphere, Item, Embedder

sphere = MemorySphere(embedder, radius_map=None)
sphere.add(text, speaker=None, t=None) -> int           # embeds, splits into direction and length, appends; never deletes
sphere.recall(query, k) -> list[Item]                   # nearest by direction θ (cosine to the query's direction)
sphere.build_window(query, budget_words, strategy) -> list[Item]   # strategies: "recency", "flat", "sphere"
```
`Item`: `id: int`, `text: str`, `theta: ndarray` (unit length), `length: float` (|v|, raw), `r: float in [0,1]` (mapped radius), `t: int` (position in the stream), `speaker: str | None`.

`Embedder` protocol: `encode(texts: list[str]) -> ndarray[n, d]` returns **un-normalised** vectors. The package computes `theta = v/|v|` and `length = |v|`. The package never calls a remote API.

`radius_map`: the function from length to `r` (D27). Default: none, so `r` is undefined until D27 is decided. No default guess.

## 2. Invariants (each has a test in §3)
- **I1 Lossless archive.** `len(sphere)` never decreases; `text` is never changed.
- **I2 Unit direction.** `|theta| = 1` within 1e-6.
- **I3 Radius range.** `r` is in [0, 1] (after `radius_map`).
- **I4 Time order.** the window is sorted by `t`, not by score.
- **I5 Budget.** total words in the window ≤ `budget_words` (words = whitespace split, D28).
- **I6 Anchors.** in the `sphere` strategy, the top items by `r` are kept while they fit.
- **I7 Determinism.** same inputs and seed → same window.
- **I8 Recall.** `recall(q, k)` returns `k` items (or fewer if the archive is smaller), sorted by cosine.
- **I9 No network.** the package makes no call outside the embedder.

## 3. Test list (numbers only; D17)
| id | file | checks | fails when |
|---|---|---|---|
| T-I1 | test_contract.py | archive only grows, text unchanged | `add` drops or edits an item |
| T-I2 | test_contract.py | direction has unit length | direction not normalised |
| T-I3 | test_contract.py | r in [0,1] | `radius_map` not clipped |
| T-I4 | test_contract.py | window in time order | window sorted by score |
| T-I5 | test_contract.py | budget respected | budget ignored |
| T-I6 | test_contract.py | anchors kept | top-r items dropped |
| T-I7 | test_contract.py | two runs equal | unseeded randomness |
| T-I8 | test_contract.py | recall returns k, sorted | wrong order or count |
| T-I9 | test_contract.py | no network | any socket opened (blocked in test) |
| T-API | test_contract.py | tests use public names only | a test imports `_private` |
| T-RET | test_retrieval.py | forget curve: "found %" by evidence age, at a fixed budget | — (reported, pass mark in §4) |
| T-RIV | test_retrieval.py | same budget for every rival (recency, flat, optionally tree) | a method uses more words |
| T-M3 | test_radius.py | Spearman(r, A2) on dev, vs age, length and shuffled controls | margin below the pass mark |
| T-M4 | test_radius.py | partial correlation of r with A2, age fixed | r adds nothing beyond age |
| T-M2 | test_stability.py | PIP between two seeds, with replay floor | above the pass mark |

Every test must be run once against a deliberately broken package (a mutant). It must fail for the stated reason. A test that never fails is not accepted.

## 4. Metrics (numbers only)
- **Found %** (retrieval): share of questions whose evidence message is inside the window. Also reported as recall_any at message level, using the LongMemEval definition (MIT, reused).
- **Forget distance:** the largest age where "found %" stays at or above half of its value at ages 0–49 (the nearest bucket). Fixed before the run. Note: the dataset has few near ages (207 citations in ages 0–49), so near-age values are noisy; report the count beside each bucket.
- **Spearman and partial correlation:** on the dev split first, the test split only after freeze.
- **PIP (disagreement) and replay floor:** from the stable-sphere paper (its formula and floor, `SOURCE_PAPER_NOTES.md` §3).

## 5. Run inputs and outputs
- Input (parameters at the top of the Kaggle cell): dataset version (`thetatree-locomo-r-v2`), split (`dev` or `test`), budgets, seeds, the rivals to run, the commit SHA of `thetatree`.
- Output: a JSON file in `results/` per run: test id, metric, value, pass mark, pass or fail, config, commit SHA, dataset hash, seeds, skipped items with reasons. A CSV of per-question rows.
- The runner refuses to run `test` unless `results/freeze.json` exists (written when dev is final).

## 6. Out of scope
- Answer quality and LLM judging (D17).
- Knowledge updates, stale memory and conflict resolution (D21, accepted limit).
