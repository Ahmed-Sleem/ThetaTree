> SUPERSEDED on 2026-12-30 by `research/PHASE_PLAN.md` and `research/CONTRACT_V3.md`. Kept for history.

# ThetaTree — build plan (v2, step by step)

Status: **plan, decisions D15–D28 in `DECISIONS.md`**. Written 2026-12-28. Nothing built yet.
Companion files: `CONTRACT_DRAFT.md` (rules the code must meet), `REUSE_AUDIT.md`, `EVAL_PROTOCOLS.md`, `../ATTRIBUTIONS.md`.

## 1. What we are building
1. **A memory package** on GitHub (`thetatree/`). It embeds each message, splits the vector into a **direction** (topic) and a **length** (radius = importance), stores the messages, and builds the memory window for a new task.
2. **The radius from the origin (D24):** the embedder's output vector has a length. That length is the radius. Training makes the length match how useful a message is later, using the LoCoMo labels (train split only).
3. **Fine-tuning:** the embedder is trained on the dataset for this task (direction and length), then frozen before any test.
4. **Tests** (`tests/`) that **import** `thetatree` and check it with numbers only (D17). They never contain the system.
5. **One Kaggle cell** (D16) imports the package and the tests from Kaggle or GitHub (D26), runs them, and writes the results. Only parameters are edited at the top.
6. The repo stays **public on GitHub**, with `ATTRIBUTIONS.md` (D19).

## 2. The question the work must answer
> When an agent starts a task much later, does its memory still find old important facts, using the same amount of text as the simple alternatives?

"Find" is measured as **retrieval**: is the old evidence message inside the window? "Same amount of text" = the same word budget for every method (D28).

## 3. How we test, and why numbers only (D17)

### 3.1 The choice
| Approach | Used by | Needs a model? | Measures | Reproducible? | Our choice |
|---|---|---|---|---|---|
| A. LLM answers, LLM judges the answer | LongMemEval, ByteRover, Memora | yes (reader + judge) | did the final answer come out right | no, judge and reader vary | **no** (D17) |
| B. Answers compared to gold with F1 or exact match | LoCoMo | yes (reader) | answer quality | partly | **later, optional** |
| C. Retrieval recall: is the evidence message in the returned set? | LongMemEval (recall_any/all), MemoryAgentBench | **no** | does the memory find the right message | **yes** | **yes, main test** |
| D. Correlation on the labels (Spearman, partial correlation) | — (our own) | **no** | does the length predict future use, beyond age | **yes** | **yes** |

**What we pick:** C and D. Both are numbers only, with fixed formulas and no model. What they do not show: whether an LLM would *use* the retrieved text correctly. That is a limit, and we state it in every result.

### 3.2 The numeric tests (plain)
- **Forget curve (retrieval):** for each question, the evidence message has an age (how many messages before the end). At a fixed word budget, check whether the evidence message is inside the returned window. Plot "found %" against age. The **forget distance** is the age where "found %" drops below half of its value at near ages.
- **Radius vs usefulness (D):** Spearman correlation between the radius and the usefulness score A2, on the dev split. Also a partial correlation, keeping age fixed, to see if the radius knows something age does not.
- **Direction stability (M2):** train twice with different seeds. Compare the two sets of directions with the disagreement number (PIP) from the stable-sphere paper, plus its replay floor. A number near the floor means the direction is seed-stable.
- **Rivals, same budget:** recency window, flat similarity search over all messages, and (if D25 allows) a RAPTOR-style clustering tree without an LLM.
- **Optional later:** a simple classification task (for example, nearest centroid on the direction) with accuracy as the number. Not in the first version.

### 3.3 What "how they test now" looks like, in one line each
- LoCoMo: F1 on answers, per category; adversarial reported apart.
- LongMemEval: recall of the right session in the top k, plus GPT-4o judged accuracy.
- RAPTOR: accuracy at the same token budget for every method.
- MemoryAgentBench: messages fed in order, then question; several competency scores.
- Lost in the Middle: move the answer through the context; plot accuracy against position.
Details and sources: `EVAL_PROTOCOLS.md`.

### 3.4 Relevant parts of the stable-sphere paper (D20)
Only these, taken from `SOURCE_PAPER_NOTES.md` §3, §5, §6:
1. **Disagreement PIP and the replay floor** (§3): the seed-stability number, with its floor. Used for M2.
2. **Matched-drift control** (§3): compare temperatures only at the same drift. Used when we fine-tune and compare settings.
3. **Temperature as an exchange rate, selected from a stated rate** (§6): picks the contrastive temperature for the direction training. Use only the selector idea, not the whole pipeline.
4. **Effective negatives `neff` as a pre-training price** (§5): optional, to pick the temperature without a full sweep.

Not used: batch-order control, averaging methods, annealing, adaptive controller, `PIP ∝ 1/√neff`, the T≈0.10 anomaly (§4, §7 of the notes). They are not relevant to ThetaTree's tests.

## 4. Pass marks, explained (D18 — still to confirm)
A **pass mark** is a number we write down before running a test on the test split, so we cannot move the finish line after seeing the result.

- **M3 (radius vs usefulness):** the radius must predict usefulness better than the simple controls on the dev split by **at least 0.05** in Spearman correlation. Controls: age alone, message length alone, shuffled radius. Example: if the radius scores 0.40 and the best control scores 0.36, the gap is 0.04, and the test fails.
- **M7 (rival comparison):** at the same word budget, our window must find **at least 3 percentage points more** evidence than the tree rival, on the dev split. Example: 62% vs 59% passes; 61% vs 59% fails. RAPTOR's own ablation gap was 0.8 points, so 3 is a deliberate, stricter bar.
- **M2 (seed stability):** the disagreement must be within **a set multiple of the replay floor** (value to set after measuring the floor on the first run).

Why these numbers: they are our proposals, not from the literature. You may change them. Once they are written in `DECISIONS.md` and the test split is run, they stay.

## 5. Repository layout (D15: one repo, organized)
```
thetatree/                 the memory package (public API only is used by tests)
  __init__.py              MemorySphere, Item, Embedder protocol
  ...                      internals
tests/                     tests that import thetatree only
  test_contract.py         contract checks (I1–I9)
  test_retrieval.py        retrieval recall by age; rivals; budget
  test_radius.py           radius vs usefulness; controls
  test_stability.py        seed stability (PIP + replay floor)
kaggle/
  run_cell.py              the ONE cell: imports thetatree and tests, runs them, prints and saves results
results/                   run output (JSON + CSV), written by the runner
datasets/                  labels (already in repo)
research/                  plan, contract, decisions, notes
ATTRIBUTIONS.md            credits (D19)
```

## 6. Steps (one at a time; each ends with a check, a commit, and a line in §8)
| Step | What | Done when | Needs |
|---|---|---|---|
| 1 | Plan, contract, decisions (this step) | committed; user has read | done when approved |
| 2 | Skeleton: `thetatree/` API, `tests/` that fail first, the import check | tests fail for the right reason | user answers D26, D27 |
| 3 | Implement the contract: archive, direction, length, budget window; baselines (recency, flat search) first | contract tests pass; mutants are caught | MiniLM (off the shelf) |
| 4 | Radius and retrieval tests (M3, M4, forget curve) on **dev**, rivals included | results file written | D18 confirmed |
| 5 | Fine-tune the embedder on train pairs (direction) and train length; then freeze | frozen weights and a training log | stable-sphere temperature rule (D20) |
| 6 | Stability test (M2) with two seeds, PIP and replay floor | M2 number on dev | D20 source |
| 7 | Test split, once, after freeze | results file, marked final | all above |
| 8 | Kaggle one cell, README, attribution check | a fresh Kaggle run reproduces the numbers | D26 |

## 7. Decisions still open
- **D18** pass marks (§4): confirm or change.
- **D20** stable-sphere source: the correct repo link, or the PDF again, so the numbers can be re-checked and the code reused.
- **D25** RAPTOR rival without an LLM: drop it, or use a clustering tree with extractive summaries, or leaves only.
- **D26** how the code reaches Kaggle: pull from GitHub at run time (recommended), or a Kaggle dataset attached by hand.
- **D27** how vector length becomes the radius in [0, 1]: min-max on train, a fixed squash, or rank.

## 8. Log of steps
- 2026-12-28 · step 1 · plan v2, decisions D15–D28, attribution file, rule amendment (`workspace/prompts/03_research/EXPERIMENT_CODE_MASTER_RULES.md`, marked AMENDED). Nothing built.
