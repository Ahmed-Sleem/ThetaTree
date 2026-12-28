# ThetaTree — build plan (step by step)

Status: **PROPOSAL, awaiting user decisions** (see §6). Written 2026-12-28 so the plan is not lost.
Companion files: `CONTRACT_DRAFT.md` (what the code must do), `REUSE_AUDIT.md` (what we take from others), `EVAL_PROTOCOLS.md` (how similar work is tested).

## 1. What we are building (the user's words, kept)
1. The **memory system** as a code package, published on GitHub so others can use it.
2. The package must be **available on Kaggle** (installable from GitHub inside a Kaggle notebook).
3. A **test code** that does **not** contain the system. It **imports or calls** the package and checks it.
4. From Kaggle: load the test code, run it, get the results.
5. The repository stays public on GitHub for other people.

## 2. The question the work must answer
> When an agent starts a task much later, does its memory still find old important facts, using the same amount of text as the simple alternatives?

"Simple alternatives" = recency-only window, similarity-only search, RAPTOR-style collapsed tree, and full-history truncation (see `EVAL_PROTOCOLS.md`). The answer is decided by the tests in `CONTRACT_DRAFT.md` §4, in the order of §5 below.

## 3. Principles we follow (from the repo rules, not new ones)
- **Reuse before writing** (`workspace/prompts/00_core/MINIMAL_CODE_AND_REUSE_PLAYBOOK.md`): search, study, adapt. Write only the true gaps. Reuse code only if its licence allows it (see `REUSE_AUDIT.md`).
- **Contract first, tests before code** (`AGENT_FAILURE_AVOIDANCE_PLAYBOOK.md` §2.3): write the contract by hand; write the test; watch it fail; then write the code; then break the code on purpose to check the test catches it.
- **Tests never reimplement the system.** They import `thetatree` and use only its public API. A check in CI will fail if a test imports a private module.
- **No self-grading.** The model that answers a question is not the model that judges the answer.
- **Test split is untouched until the method is frozen** (`DATASET_BUILD_PLAN.md` §5). conv-41 and conv-47 are test; conv-30 and conv-44 are dev.
- **Evidence over claims.** Every result in the output file names the code commit, the dataset version, the config and the seed.

## 4. Repository layout (proposed, not built yet)
```
thetatree/                 the memory package (importable)
  __init__.py              public API only: MemorySphere, Item, Embedder protocol
  ...                      internals (private, prefixed _ where possible)
tests/                     the test code (imports thetatree only)
  test_contract.py         contract checks (unit level)
  test_retrieval.py        recall and angle checks (M1)
  test_radius.py           radius vs future usefulness (M3, M4)
  test_forget_curve.py     forget-distance curve (M5–M8), needs reader + judge
  conftest.py              loads LoCoMo (fetched at run time, not stored)
kaggle/
  run_tests.py             ONE-cell runner: installs the package from GitHub, runs tests/, writes results
results/                   written by the runner (JSON + CSV), not hand-edited
datasets/thetatree-locomo-r-v2/   the labels (already in repo)
research/                  plan, contract, decisions
```
Open: whether `tests/` lives in this repo (proposed) or in a second repo (see decision D15).

## 5. Steps (one at a time; each step ends with a check, a commit and a note here)
| Step | What | Done when | Uses |
|---|---|---|---|
| 0 | Dataset v1 and v2 | merged to `main` (PR #4, #5) | done |
| 1 | This plan, contract draft, reuse audit, protocol survey | committed; user has read it | done when user approves |
| 2 | Skeleton: `thetatree/` (empty API), `tests/` (contract tests that fail), check script (run by hand now, in CI later) that fails if a test imports a private name | tests run and fail for the right reason | none yet |
| 3 | Implement the contract (archive, θ, r, build_window G2/G4 baselines first, then G3) | contract tests pass; mutants are caught | MiniLM embedder (off the shelf) |
| 4 | Dataset-level tests that need no LLM: M3, M4 with recency, shuffled and length controls | results file written on dev, then test | LoCoMo labels in repo |
| 5 | Retrieval tests: M1 (recall of evidence) against an off-the-shelf embedder | results on dev | MiniLM, LongMemEval-style recall |
| 6 | Embedder: fine-tune on train pairs with the stable-sphere temperature rule; M2 seed stability | M2 result on dev | stable-sphere method (repo not found yet, see REUSE_AUDIT) |
| 7 | Forget-distance curve M5–M8 on Kaggle T4×2: reader + judge + fixed budget | results on dev; then test once, frozen | a local reader and judge (decision D17) |
| 8 | Kaggle one-cell runner, README (generic, per GitHub upload law), LICENSE and attribution | a fresh Kaggle session reproduces the numbers | — |

Each step is documented as it is done: a line in §7 below and a decision in `DECISIONS.md` if a choice was made.

## 6. Decisions needed from the user (open)
- **D15 — where the tests live:** same repo (`tests/` imports `thetatree`) or a second repo (`thetatree-tests` installs `thetatree` from GitHub)? Proposal: same repo, with the import check in step 2.
- **D16 — the one-cell rule:** the experiment rules say one self-contained cell with no imports of user modules. The request is that Kaggle imports the package from GitHub. Proposal: the one cell only runs `pip install` from GitHub and then runs `tests/`. Is that allowed?
- **D17 — reader and judge for the forget curve:** which local model answers, and which different model judges? (Options depend on the T4×2 budget; see `EVAL_PROTOCOLS.md` §4.) Judge agreement with humans must be measured first.
- **D18 — thresholds:** what margin counts as "wins" for each claim (e.g. "beats recency by X points on dev"). They must be written before the test split is run.
- **D19 — attribution file:** reused MIT code (LongMemEval, RAPTOR) needs credits. The reuse rules say to ask first.
- **D20 — stable-sphere repo:** `github.com/Ahmed-Sleem/stable-sphere-embeddings` is not reachable under that name (404). Please send the correct URL or confirm it is private.
- **D21 — scope vs. the literature:** without LongMemEval or BEAM there is no knowledge-update data, so the stale-memory test (FAMA, conflict resolution) cannot be run on LoCoMo. Accept that limit, or revisit?

## 7. Log of steps done
- 2026-12-28 · step 1 · plan, contract draft, reuse audit, protocol survey written (this commit). Nothing built yet.
