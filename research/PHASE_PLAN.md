# ThetaTree — Phase plan (v3)

Status: v3.1 DRAFT for approval. Replaces `BUILD_PLAN_THETATREE.md` (v2), which is superseded. Built from `CONTRACT_V3.md` v3.1.
Format: phase cards per `PLAN_CREATION_PLAYBOOK.md` §9. Each phase has an exit gate. A later phase does not start before the gate of the earlier one.

Standing rules for every phase (reread before each phase, publication law §7 and chunking law §4.1):
- Tests import and call the package. They never re-implement it.
- Functions 40–60 lines, files 300–400 lines (minimal-code playbook). Reuse before writing.
- No charts in code. Output is numbers. Figures come later in LaTeX.
- Evaluation is grouped CV over 10 conversations (CONTRACT_V3 §13, v3.2). Hyperparameters are chosen only inside each outer training pool. No held-out pair is used for selection.
- Each decision goes to `research/DECISIONS.md` the same turn.

Decided before P4: radius = usefulness only (D49), sigmoid mapping (D41), session-end causal rule (D44), session 1 within-session history (D45), neutral 0.5 cold start (D44). Repo and licence decided (D39).

---

### P0 — Repo skeleton, licence, attribution, and CI
**Purpose:** a public, empty but installable `thetatree` repo with licence, attribution, and CI, so every later phase has a home and a legal base.
**Entry gate:** CONTRACT_V3 approved; repo and licence decided (D39).
**Required reread:** CONTRACT_V3 §3, §8, §11; `GITHUB_PROJECT_UPLOAD_LAW.md` (no internal docs, no dates, no session labels in the public tree); `EXPERIMENT_CODE_MASTER_RULES.md`; `ATTRIBUTIONS.md`; the sentence-transformers and all-MiniLM-L6-v2 model cards (licence check).
**Build only:**
- Public repo `thetatree`: `pyproject.toml`, `LICENSE`, `README.md` (how to install, how to run tests, citation placeholders), `ATTRIBUTIONS.md` (LongMemEval MIT, RAPTOR MIT not used, stable-sphere MIT, NavTree method only, LoCoMo CC BY-NC data not stored), `.github/workflows/ci.yml` running pytest on CPU.
- Empty package `thetatree/__init__.py` with `__version__`.
- Recorded licence result for the embedder model.
**Must not build:** any method code, any data file, any experiment, any internal notes.
**Automated proof:** `pip install .` in a clean venv; `python -c "import thetatree"`; CI green on a push.
**Manual proof:** scan the public tree for "2026", session IDs, "Arena", "research/" paths. Expected: none.
**Exit gate and permanent record:** owner reviews the tree; DECISIONS.md entry with repo URL and commit; push to the public repo.

### P1 — Data loader and label join
**Purpose:** load messages and probes from the dataset plus the LoCoMo text at run time, and check the counts match the dataset README. This is the one place that touches raw text.
**Entry gate:** P0 exit.
**Required reread:** CONTRACT_V3 §4, §4.1; `datasets/thetatree-locomo-r-v2/README.md`; `split.csv`; LoCoMo licence (CC BY-NC 4.0).
**Build only:**
- `thetatree/data.py`: read the three CSVs from a path or URL given as a parameter (the CSVs are not copied into the package). Join messages to LoCoMo text by `sample_id` + `dia_id`. Attach split. Drop category-5 adversarial probes from recall sets (kept as a count). Return typed records.
- Age-bin function with the frozen edges of CONTRACT_V3 §4.1.
- `thetatree/paths.py`: where data comes from (URL or local path). Nothing stored in Git.
**Must not build:** any scoring, any model, any writing of text into the repo.
**Automated proof:** tests check: 5,882 messages; 1,986 probes; split counts 3,486/1,044/1,352 messages and 1,029/204/302 answerable probes; age bins give the counts in CONTRACT_V3 §4.1; every evidence ID exists in messages; adversarial probes excluded from recall sets. Negative test: a missing evidence ID raises.
**Manual proof:** run the loader on the sandbox copy; print counts; compare with README by eye.
**Exit gate and permanent record:** all counts match exactly; DECISIONS entry; push.

### P2 — Metrics and statistics
**Purpose:** the numeric metrics of CONTRACT_V3 §6, with uncertainty, tested against hand-computed examples.
**Entry gate:** P1 exit.
**Required reread:** CONTRACT_V3 §6, §7; LongMemEval `src/retrieval/eval_utils.py` (MIT, `recall_any`, `recall_all`, NDCG); stable-sphere `spex/metrics.py` (MIT; PIP, recall@k, class-NN) for the definitions only.
**Build only:**
- `thetatree/metrics.py`: `recall_any_at_budget`, `recall_all_at_budget`, `spearman`, `bootstrap_ci` (percentile, fixed seed, 1,000 resamples).
- Credits in code docstrings and in `ATTRIBUTIONS.md`.
**Must not build:** any ranking method; any plotting.
**Automated proof:** hand-worked examples (e.g. 3 probes with known ranks) give exact values; Spearman matches `scipy` on random data to 1e-12; bootstrap is reproducible with the same seed and differs with another seed. Negative: empty probe set raises; NaN input raises.
**Manual proof:** none beyond the tests.
**Exit gate and permanent record:** tests green in CI; metric definitions written in `thetatree/metrics.py` header; DECISIONS entry.

### P3 — Baselines and the rival (M0–M2) and the M3 scoring rule
**Purpose:** build the three rivals on one shared pool, plus the M3 score rule. Fix the M3 score rule on dev only.
**Entry gate:** P2 exit.
**Required reread:** CONTRACT_V3 §5, §5.2, §6; arXiv:2610.06902 §3 (NavTree: balanced segment tree, Steiner-active mask, hybrid BM25 + dense frontier walk, leaves-only emission, flat top-k tail-fill); `REUSE_AUDIT.md`.
**Build only:**
- `thetatree/baselines.py`: `recency`, `flat_similarity` (frozen MiniLM, cosine). Each returns ordered message IDs.
- `thetatree/navtree.py`: re-implementation of NavTree from the paper (no code is published). Segment tree over messages in session order; routing only; leaves emitted; BM25 via a small pure-Python index (about 30 lines, no new dependency; the formula is standard and cited). Written from the paper, credited.
- `thetatree/pool.py`: builds the candidate pool for a probe (all messages up to the probe's time), hashes it, asserts all methods get the same pool.
- `thetatree/score.py`: M3 score rule `score = cos(θ_q, θ_m) + λ·r_m`. λ chosen from a grid on **dev** only, then frozen.
**Must not build:** any radius training (that is P4); anything that uses evidence labels in ranking.
**Automated proof:** NavTree emits only leaf IDs (test fails if an internal node is returned); budget never exceeded for every method and every B; pool hash identical across methods; flat cosine with a tiny example gives the expected order; NavTree on a 3-message toy tree gives the expected leaves. Negative: a method given a different pool fails the parity test.
**Manual proof:** on dev, print Recall@100 for M0–M2 with CIs (numbers into a log, not a chart).
**Exit gate and permanent record:** λ frozen; dev table saved to `results/dev/p3.md`; DECISIONS entry with the chosen λ.

### P4 — Radius model (direction pairs, length to radius)
**Purpose:** learn the length-to-usefulness map on train only, using the stable-sphere temperature rule, then freeze it.
**Entry gate:** P3 exit (D41 answered: sigmoid mapping confirmed).
**Required reread:** CONTRACT_V3 §2, §5.1, §5.2, §9 (G1); stable-sphere `spex/harmony.py` (`solve_temperature`, `neff`), `spex/select.py` (temperature selector), `spex/metrics.py` (PIP, drift); D24, D27 (rank-percentile recommendation).
**Build only:**
- `thetatree/radius.py`: direction = normalised embedding; length head gives raw score `s`; radius = sigmoid(a·z + b), where z is the within-conversation z-score against earlier sessions (D44), with session 1 using earlier messages of the same session (D45), neutral 0.5 before `min_periods`, stored and refreshed at session end (D44). Length head trained once on train, then frozen (no retraining per conversation). Default target: usefulness only (D49); combinations are dev-sweep reports only (D48). Targets per conversation: R-use (`A2_norm`), R-over (`B_level`/5 normalised per conversation), R-both (mean). Class-balanced sampling by radius bin within each conversation (train only).
- `thetatree/train.py`: fine-tune the MiniLM-L6 embedder on train evidence pairs (contrastive, batch 32, about 150 steps), with the temperature from `solve_temperature`. Reports PIP and drift against the frozen base (stable-sphere metrics) and the replay floor.
- `thetatree/freeze.py`: writes the frozen weights hash and map parameters into a manifest file.
**Must not build:** any use of dev or test labels; any learned step after freeze.
**Automated proof:** a test asserts no dev or test message ID appears in the training index list (leak test); same seed gives the same weights hash (determinism on CPU); the map output is in [0, 1]; PIP and drift are finite. Negative: training with a dev ID in the list raises.
**Manual proof:** Kaggle GPU run of training (one T4, under 30 min); log saved to `results/kaggle/train.json`.
**Exit gate and permanent record:** frozen manifest with hash; training log; DECISIONS entry; push. G1 check on dev (M3 vs M1 at B=100 against the seed margin, dev only).

### P5 — Dev-only checks of M3 and the seed margin
**Purpose:** decide whether M3 is worth the full grouped run (G1), and fix the seed margin from inner dev only.
**Entry gate:** P4 exit.
**Required reread:** CONTRACT_V3 §7 (T4 margin rule), §9 (G1 no-go text).
**Build only:**
- `tests/test_dev_gate.py`: runs M1 and M3 on the inner dev split of fold 1 at B = 50, 100, 200, 400 (nested selection as §13.2); runs M3 twice with seeds 1 and 2 for the margin.
- Output: numbers with CIs in `results/dev/p5.json`.
**Must not build:** any call on an outer held-out pair; any tuning outside the nested inner selection.
**Automated proof:** the test imports the package and asserts the output keys and numeric ranges; it does not re-implement scoring.
**Manual proof:** read the printed numbers; compare with the G1 text in the contract.
**Exit gate and permanent record:** G1 decision (GO or NO-GO/PIVOT) recorded with the numbers. If NO-GO, the claim narrows and the plan stops before P6 (user decides the pivot).

### P6 — Grouped CV run T1–T3
**Purpose:** the main results: recall inside the budget, the radius correlation, and the rival comparison, pooled over the 5 grouped folds of CONTRACT_V3 §13 (v3.2).
**Entry gate:** P5 GO; user yes to run the grouped evaluation.
**Required reread:** CONTRACT_V3 §4–§7, §9 (G2); D29, D35 (pass marks); `RESEARCH_DISCOVERY_VALIDATION_AND_PUBLICATION_LAW.md` §5.2 (failure condition).
**Build only:**
- `tests/test_main.py` (v3.2: run per outer fold, pooled; nested selection per §13.2): T1 Recall@B for M0–M3 and the matched-drift control at B = 50, 100, 200, 400, with CIs and per-age-bin numbers; T2 Spearman ρ(r, A2) for M3 and the three controls (age, length, shuffled), with CIs; T3 rival margin at each B.
- `thetatree/runner.py`: one entry point that runs T0–T4 and prints every number as JSON and Markdown.
**Must not build:** any change to the frozen model, λ, or the budget grid after this point. Any re-run with a different setting is a new test and must be declared in DECISIONS.
**Automated proof:** the test imports `thetatree` and asserts the pass/fail rules of CONTRACT_V3 §7 on the computed numbers; it does not re-implement them.
**Manual proof:** Kaggle run of the one cell (D26 pull from GitHub at the pinned commit). Check the commit hash and internet flag in the saved output.
**Exit gate and permanent record:** results in `results/kaggle/test_main.json` and `.md`; pass or fail per T1–T3 stated with numbers; DECISIONS entry. The claim is limited to what passed.

### P7 — Seed stability (T4)
**Purpose:** show that the pooled result does not depend on the seed.
**Entry gate:** P6 exit.
**Required reread:** CONTRACT_V3 §7 (T4 margin), §9 (G3).
**Build only:**
- `tests/test_seed.py`: retrain M3 with a second seed inside each outer fold (training pool only); run T1 at B = 100 pooled with both seeds; report the difference against the dev margin.
**Must not build:** more seeds than two (unless the user asks); any change to the frozen rule.
**Automated proof:** the test asserts that the two seed runs use the same data split and pool hashes (parity), and that the difference is compared to the margin file.
**Manual proof:** Kaggle GPU run for the second training seed; log saved.
**Exit gate and permanent record:** T4 result with numbers; DECISIONS entry. Reported either way.

### P8 — Kaggle packaging and the one-cell run
**Purpose:** a notebook cell that anyone can run: it installs the pinned commit, runs the test runner, and prints results. Only the parameter block is edited.
**Entry gate:** P7 exit (or P6 exit if seed is out of scope).
**Required reread:** CONTRACT_V3 §8; `KAGGLE_GPU_VIA_GITHUB_ACTIONS_PLAYBOOK.md` (or the general playbook written in D34); D26, D31, D32.
**Build only:**
- `kaggle/` folder in the public repo: the notebook (one code cell) with a parameter block (commit, budget grid, seeds, which tests); `kaggle/README.md` (how to run, internet must be on).
- The GitHub Actions workflow that pushes the kernel (D34), if used.
**Must not build:** logic that is not in the package; any hand-edit of results.
**Automated proof:** the cell runs top to bottom in a clean Kaggle kernel; CI check runs the same cell on CPU with a reduced grid.
**Manual proof:** full run on Kaggle; output saved to `results/kaggle/`; the commit hash in output matches the pinned one.
**Exit gate and permanent record:** one green run with saved output; DECISIONS entry; push.

### P9 — Write-up of numbers and limits
**Purpose:** a results section where every number traces to a saved JSON, plus an honest limits list.
**Entry gate:** P8 exit.
**Required reread:** `RESEARCH_DISCOVERY_VALIDATION_AND_PUBLICATION_LAW.md` §10.1 (claim-evidence matrix), §10.2 (manuscript rules); `FIGURE_MASTER_RULES.md` (for later LaTeX tables and figures; not built now); CONTRACT_V3 §10.
**Build only:**
- `research/RESULTS.md`: claim-evidence matrix (each claim → file → number). Results tables as Markdown, generated from the JSON by a script in `tests/` or `thetatree/report.py`.
- Limits: LoCoMo only (10 conversations, grouped CV; pilot numbers on conv-41/47 are a disclosed first look); NavTree re-implemented from the paper; embedder MiniLM-L6; no LLM reader; no knowledge updates (D21).
**Must not build:** figures in code; any claim above the highest passed gate; any new run.
**Automated proof:** a script checks every number in `RESULTS.md` matches the JSON.
**Manual proof:** read the claims against the matrix; remove any claim without a row.
**Exit gate and permanent record:** owner review; DECISIONS entry with the next scientific gate (for example, BEAM or LongMemEval for scale, D5).

---

## Gate summary

| Gate | Check | GO | NO-GO / PIVOT |
|---|---|---|---|
| G0 | T0 mechanics (P0–P3) | all pass | fix before P4 |
| G1 | dev: M3 vs M1 at B = 100 | M3 beats M1 by more than the seed margin | report flat result; drop the radius claim |
| G2 | grouped CV T1–T3 (v3.2) | pass marks of CONTRACT_V3 §13.4 | narrow the claim to what passed |
| G3 | grouped CV T4 | two seeds within margin | report instability; no stability claim |

## Rereads summary
Every phase rereads CONTRACT_V3 and this plan's card before starting. Each chunk is re-checked before the next one starts (chunking law §4.3–§4.5).
