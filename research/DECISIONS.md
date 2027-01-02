# Decisions Log (append-only; newest at bottom)

Each entry: date · decision · why · status.

## D1 · 2026-12-23 · ThetaTree = agent-context memory in a sphere, NOT RAG
- Stores the agent's own messages (embedded, similarity-searchable), not external documents.
- Status: active.

## D2 · 2026-12-23 · Embedder trained for this task only
- Use the stable-sphere temperature exchange-rate method for seed-stable θ.
- Status: active. Not yet trained.

## D3 · 2026-12-23 · Radius r is continuous (no hierarchy/levels)
- r = overview/importance score in [0, 1].
- Status: active.

## D4 · 2026-12-27 · Retrieval is a pipeline of swappable stages
Stages, each a separate function so variants can be tried and compared:
1. **Embed task** → θ_q.
2. **Anchors:** always load the top-r items (overview is never lost).
3. **Angular fill:** with the remaining token budget, load items whose θ is nearest θ_q (cosine).
4. **Distance floor (foveated):** for older turns, keep only items whose r ≥ floor(age); the floor rises with age. Near turns keep detail, far turns keep overviews.
5. **Order + pack:** sort chosen items back into time order and pack into the token budget.
- Variants (G1–G7 in IDEA_DOCUMENT §4) = different settings or stage choices. Pick by forget-distance numbers.
- Status: active. Not implemented.

## D5 · 2026-12-27 · Datasets: LoCoMo first, LongMemEval main, BEAM for scale
- Only GitHub/PyPI/npm are reachable here. HuggingFace is blocked.
- Details in `research/DATASETS.md`.
- Status: active. LoCoMo download tested OK.

## D6 · 2026-12-27 · r label = evidence-based usefulness across distance
- `r_i = mean_q [i ∈ evidence(q)] · w(distance)`, normalized to [0, 1]. No LLM labelling.
- Must beat a pure recency score on the same probes, or r is just recency.
- Status: APPROVED by the user (see D12).

## D7 · 2026-12-27 · Data stays out of Git
- `data/`, `outputs/`, `runs/` are gitignored. Fetch via `scripts/fetch_datasets.sh`.
- Status: active.

## D8 · 2026-12-27 · Scores A and B are scored MANUALLY by the dataset agent
- A: manual tally from evidence lists using the fixed formula (sum of d for citing questions, normalized per conversation).
- B: manual 1–5 judgment with a fixed rubric (`research/SCORING_INSTRUCTIONS.md`, rubric R1), judged without looking at questions or evidence.
- Why: user request to avoid hidden automation; scores are auditable row by row.
- Known issue: A favours old messages because every question is at the end. Recorded as design, to be discussed.
- Status: active. Calibration set (`research/calibration/CALIBRATION_R1.md`) is still to be written.

## D9 · 2026-12-27 · Rubric R1 approved; R2 gate waived (per user instruction)
- Rubric `research/RUBRIC_R1.md` is a DRAFT. Not in force. The boundary rule for platitudes is PROPOSED.
- R2 gate FAILED (21/30 agree, 9 misses; limit 4). No waiver has been given.
- Scoring stays stopped until the user records an explicit decision here: rubric approved (yes/no, boundary rule yes/no/changed), and R2 waived or discrepancy review first.
- The agent's stop report: `research/SCORING_ISSUES.md` (sections I5–I6) on arena/b37e16bf-thetatree.

### D9 resolution
- User instruction: "I want him to start work." Read as: rubric R1 approved as drafted (including the platitude rule), and R2 gate waived.
- Recorded in `research/RUBRIC_R1.md` (STATUS: APPROVED). R2 result stays on record: 21/30 agree, 9 misses.
- The user may reverse this in a later entry.

## D10 · 2026-12-28 · Dataset v1.0 packaging and licence
- Dataset moved to `datasets/thetatree-locomo-r/` (labels, worksheets, reports, calibration items, card, changelog).
- Licence: CC BY-NC 4.0, inherited from LoCoMo (`LICENSE.txt` in `snap-research/locomo`). Code: MIT.
- Public calibration key (R1) removed from the repo. Calibration R2 key was never committed.
- D30:05 repair kept (see CHANGELOG v1.0).
- Split (test conv-41, conv-47; dev conv-30, conv-44) was PROPOSED here; APPROVED by the user later (see D11).
- `scripts/build_locomo_r_dataset.py` replaces `scripts/check_r_labels.py`.

## D11 · 2026-12-28 · Split approved; batch re-score; second-pass check; licence open
- Split approved by the user (6/2/2): test conv-41, conv-47; dev conv-30, conv-44; train conv-26, 42, 43, 48, 49, 50. `split.csv` status set to APPROVED.
- Batch-size deviations (conv-41 b16 63 msgs; conv-47 b17 49 msgs; conv-48 b18 1 msg) were re-scored under the normal procedure by user instruction. 113 B rows replaced; originals in `process/rescore/originals/`. Agreement 80/113 exact.
- Calibration: the R1 calibration run on `main` is VOID (answer key read before scoring). The R2 gate stays waived (21/30) per D9.
- Second-pass check of score B on 30 train messages: 24/30 (80%). Same agent in a separate run, so this is a self-check, not an independent labeller. No labels changed. See `datasets/thetatree-locomo-r/process/second_labeller/README.md`.
- Licence: CC BY-NC 4.0, chosen by the user (matches upstream `data/locomo/LICENSE.txt`). The arXiv abstract page lists CC BY-NC-SA 4.0; not used.
- Status: active.

## D12 · 2026-12-28 · D6 approved; v2 of the dataset; no further datasets for now
- User approved D6 (evidence-based usefulness). The condition in D6 (must beat a pure recency score on the same probes) stays in force.
- Built v2 of the LoCoMo r-label dataset in `datasets/thetatree-locomo-r-v2/` (`scripts/build_locomo_r_v2.py`). v1 is unchanged and still in the repo.
  - A2: age multiplier removed (age correlation 0.21 → 0.02).
  - B2: percentile rank of B_level (spacing only; 67% level 1 remains).
- Next dataset (LongMemEval, BEAM): not started. User decision: use only the current LoCoMo dataset.
- Open for the user: keep the R2 waiver (21/30); whether the D30:05 repair is permanent; whether to commission an independent second labeller.
- Status: active.

## D13 · 2026-12-28 · User decisions on open items (v2)
- Calibration waiver (R2, 21/30): KEEP the waiver.
- D30:05 repair: DROP it in v2. conv-50 question index 69 (raw ID "D30:05", "When did Dave buy a vintage camera?") has no evidence. Refs 2,820 → 2,819; no-evidence questions 4 → 5. v1 is unchanged and still has the repair. The two other questions that cite D30:5 directly (index 152, 200) are unchanged.
- Independent second labeller: NOT now. The user's reply was "keet it", read as "keep it" (keep the same-agent check only).
- Status: active.

## D14 · 2026-12-28 · Build the memory package + separate tests (plan adopted, awaiting user approval)
- Goal (user): a memory package on GitHub, installable on Kaggle; a test code that imports the package (does not contain it); run from Kaggle; repo stays public.
- Plan, contract draft, reuse audit and protocol survey: `research/BUILD_PLAN_THETATREE.md`, `CONTRACT_DRAFT.md`, `REUSE_AUDIT.md`, `EVAL_PROTOCOLS.md`.
- Order: plan → contract tests (fail first) → implementation → dataset-level tests (no LLM) → retrieval → embedder → forget curve on Kaggle → publish.
- Status: proposed. No code built yet.

## D15 · 2026-12-28 · Where the tests live (OPEN)
- Options: same repo (`tests/` imports `thetatree`, proposed) or a second repo that installs `thetatree` from GitHub.
- Status: open, user to decide.

## D16 · 2026-12-28 · One-cell rule vs importing from GitHub (OPEN)
- `EXPERIMENT_CODE_MASTER_RULES.md` §1 asks for one self-contained Kaggle cell with no imports of user modules. The request is that Kaggle imports the package from GitHub.
- Proposal: the one cell runs `pip install` from GitHub, then runs `tests/`. No hand-copied modules.
- Status: open, user to decide.

## D17 · 2026-12-28 · Reader and judge for the forget curve (OPEN)
- Reader answers; a different model judges (no self-grading). Both must fit Kaggle T4×2.
- The judge's agreement with human checks must be measured before its scores are used.
- Status: open, user to choose the models.

## D18 · 2026-12-28 · Pre-registered thresholds (OPEN)
- Proposed: M3 Spearman margin ≥ 0.05 over controls on dev; M7 G3 beats the RAPTOR-style tree by ≥ 3 accuracy points at equal budget.
- Must be fixed before the test split is run. Status: open, user to confirm.

## D19 · 2026-12-28 · Attribution file for reused MIT code (OPEN)
- LongMemEval (MIT) metric code and RAPTOR (MIT) baseline would be reused. The reuse rules say to ask before writing an attribution file.
- Status: open.

## D20 · 2026-12-28 · Stable-sphere repo not found (OPEN)
- `github.com/Ahmed-Sleem/stable-sphere-embeddings` returns 404 (via gh and codeload). Need the correct URL or confirmation that it is private.
- Status: open, blocks step 6 only.

## D21 · 2026-12-28 · Scope: no knowledge-update data on LoCoMo (OPEN)
- FAMA and conflict-resolution tests need knowledge updates, which LoCoMo does not have. With "only this dataset" (D12), these tests cannot be run.
- Status: open, user to accept the limit or revisit.

## D22 · 2026-12-28 · Platform facts (recorded)
- Kaggle: only GPU T4 × 2 (P100 retired 2026-09-15); ~30 GPU h/week; 12 h session cap; phone verification needed for GPU and internet; quota resets Saturday 00:00 UTC.
- `EXPERIMENT_CODE_MASTER_RULES.md` §2.2 is out of date (still lists P100). Not edited here; to be fixed when the rules file is next changed.
- Status: active.

## D23 · 2026-12-28 · Resolutions of D15–D21 (user answers)
- **D15 (tests location): DECIDED.** Same repo, organized: `thetatree/` (package), `tests/` (tests that import `thetatree` only), `kaggle/` (the one-cell runner), `results/` (run output).
- **D16 (one-cell rule): DECIDED, rule changed.** All experiment code lives with Kaggle. The one cell imports the package and the tests and runs them; only parameters are edited at the top of the cell. `EXPERIMENT_CODE_MASTER_RULES.md` §1 is amended to match. Open detail: see D26 (how the code reaches Kaggle).
- **D17 (reader and judge): DECIDED, no models.** Tests are numeric only. No LLM answers, no LLM judge. Approach chosen: retrieval recall of the evidence message inside a fixed budget window, measured against evidence age, plus correlations on the dataset labels. Reasons and alternatives: `BUILD_PLAN_THETATREE.md` §3.
- **D18 (pass marks): OPEN.** The user asked for a plain explanation first (given in the chat, and in `BUILD_PLAN_THETATREE.md` §4). Concrete numbers still need confirmation.
- **D19 (credits file): DECIDED.** `ATTRIBUTIONS.md` at repo root lists every reused item. Policy: reuse anything useful from GitHub, with credit, as much as needed.
- **D20 (stable-sphere): PARTLY DECIDED.** Use only the relevant parts of the user's own paper (listed in `BUILD_PLAN_THETATREE.md` §3 and `SOURCE_PAPER_NOTES.md` §3, §5, §6). Source for those parts is the notes file, because the PDF was deleted after extraction and the repo link returns 404. Still needed: the correct repo link or the PDF, to re-check numbers and reuse code.
- **D21 (accept the limit): DECIDED.** No knowledge-update, stale-memory or conflict tests on LoCoMo. Accepted.

## D24 · 2026-12-28 · New idea: the radius is the distance from the origin (PROPOSED)
- Each message becomes a vector `v` in R^d (the embedder output, before normalising).
- Direction `θ = v / |v|` = topic (on the sphere).
- Radius `r = f(|v|)` = how important/useful the message is later. `f` maps the length into [0, 1].
- Training (train split only): direction pairs from shared evidence, with the temperature rule of the stable-sphere paper; the length is trained to predict usefulness (target A2, the age-free score of v2).
- Open: the mapping `f` (decision D27) and which target to train on (A2 is age-free; A keeps age).
- Status: proposed. Nothing built.

## D25 · 2026-12-28 · Rival without an LLM (OPEN)
- RAPTOR builds its summaries with an LLM. Numeric-only tests cannot use an LLM. Options: (a) drop RAPTOR and compare with recency and flat similarity search only; (b) RAPTOR's clustering tree with an extractive summary (no model); (c) RAPTOR's clustering tree with the leaves only.
- Status: open, user to choose.

## D26 · 2026-12-28 · How the code gets onto Kaggle (OPEN)
- The sandbox cannot reach kaggle.com (allowed hosts: GitHub, npm, PyPI). So the code cannot be uploaded to Kaggle from here.
- Option A: the Kaggle cell pulls the package from GitHub at run time (one source, public). Needs internet on in Kaggle.
- Option B: the user attaches a Kaggle Dataset holding the code (manual upload).
- Recommendation: A. Status: open, user to choose.

## D27 · 2026-12-28 · Mapping from vector length to radius (OPEN)
- Options: min-max over the train split (simple, fixed after training); a fixed squash such as `1 - exp(-|v|)`; or the rank of |v| among train messages.
- Status: open, user to choose.

## D28 · 2026-12-28 · Word budget instead of a tokenizer (PROPOSED)
- Budgets are counted in words (whitespace split), so no tokenizer model is needed. Tokens can be added later if needed.
- Status: proposed.

## D29 · 2026-12-23 · User picks for test methods and pass marks
- **Main tests the user likes: DECIDED.** (1) Retrieval recall of the evidence message inside the word budget. (2) Correlation with the dataset labels.
- **D18 pass marks, scope: PARTLY DECIDED.** The user wants pass marks for the **rival test** and, maybe, the **seed-stability** test. Numbers still to confirm (proposals in D18 chat text and `BUILD_PLAN_THETATREE.md` §4).
- **D25 (rival without an LLM): OPEN.** Candidate evidence: NavTree (arXiv 2610.06902) is a leaves-only, zero-LLM tree retriever that beats an extractive RAPTOR re-implementation at matched cost. It is a candidate for option (c) or as an extra rival.
- Status: recorded. Nothing built.
## D30 · 2026-12-23 · Stable-sphere source found (corrects D20)
- The repo is `Ahmed-Sleem/stable-sphere-embeddings-` (note the trailing hyphen). It is reachable and public. Earlier 404s were from the name without the hyphen.
- The paper PDF was attached by the user (`stable_sphere.pdf`, 18 pages, "Pricing the temperature"). The earlier note "PDF deleted" is now stale.
- Licence: MIT (repo LICENSE). Package `spex` (numpy only). Relevant parts for us, as the user asked: PIP metric and replay floor (`spex/metrics.py`, floor about 1.5e-6); matched-drift comparison (`spex/recipe.py`, `matched`); temperature selector (`spex/select.py`); optional effective-negatives price (`spex/harmony.py`, `neff`).
- Embedder used by the paper: `all-MiniLM-L6-v2`, the same model our plan uses.
- Not yet done: no code copied, no numbers re-run. Tests of the repo (48) not run here.
- Kaggle connector: not available (`list_connector_tools` says unsupported). Tokens: not requested and not stored. Plan: the user keeps any Kaggle token in Kaggle's own secrets store.
- Status: recorded. Open D25, D26, D27 unchanged.
## D31 · 2026-12-23 · Running tests without the user (PROPOSED, needs user yes)
- Idea: user stores tokens as GitHub repo secrets; I write a GitHub Actions workflow that runs the numeric tests and reads the run logs and artifacts with `gh`.
- Checked: repo is public; `gh` is logged in; no `.github/` folder yet; no workflows exist. Reading Actions settings returns 403 (token scope limited). Pushing a workflow file may need the `workflow` scope. Not yet tested.
- Limits: free GitHub runners are CPU only. GPU fine-tuning still needs Kaggle, Modal or another GPU host.
- Secrets: the user sets them. I never see or store values.
- Status: proposed, waiting for user yes. Nothing pushed.
## D32 · 2026-12-23 · Kaggle GPU from GitHub Actions (researched, NOT tested)
- Auth: Kaggle CLI 1.8+ reads a `KGAT_` token from env `KAGGLE_API_TOKEN` (no file needed in CI). Kaggle's current docs say this is the way; legacy kaggle.json still works.
- Run: `kaggle kernels push -p <folder> --accelerator NvidiaTeslaT4 -t <secs>`; status: `kaggle kernels status <user/slug>`; results: `kaggle kernels output <user/slug> -p <dir>`. Output is more reliable than status (community reports of status 500s).
- Conflicts found: one community note says API push ignores accelerator/machine_shape; official docs list `--accelerator`. One note says API pushes ignore `enable_internet`. Treat both as unverified until a run shows them.
- Internet: the Kaggle cell cannot rely on internet. Plan: the Action copies the repo into a Kaggle dataset (`kaggle datasets create`) and the kernel attaches it via `dataset_sources`. No internet needed.
- Phone verification: needed for GPU per Kaggle staff reports. Verification status cannot be read from here. The first real run is the test.
- Kaggle MCP server (https://www.kaggle.com/mcp, KGAT bearer) exists: an alternative to the CLI. Not chosen yet.
- My sandbox cannot reach kaggle.com (allowed hosts: GitHub, npm, PyPI). Only the Action runner could test this.
- Quota: about 30 GPU h/week (Kaggle says "sometimes higher"). One T4x2 hour costs one hour of quota.
- Status: researched; waiting for user to add secret `KAGGLE_API_TOKEN` and give Kaggle username. Nothing built.
## D33 · 2026-12-23 · Kaggle GPU smoke test: PASSED
- Workflow `.github/workflows/kaggle-smoke.yml` (runs on push to this branch, or manually) pushed `kaggle/smoke/` to kernel `a7medsleem/thetatree-gpu-smoke` with `--accelerator NvidiaTeslaT4` and a 900 s cap.
- Result (`results/kaggle-smoke/latest.md`): 2× Tesla T4, CUDA available, torch 2.11 (cu130), a 256×256 matmul on GPU, prints SMOKE_OK. Status went QUEUED → RUNNING → COMPLETE in about one minute.
- The kernel is a script run, so it ends on its own. No interactive session is left open.
- Access facts: the sandbox cannot read Action logs or artifacts (storage host blocked). Results are written back to `results/kaggle-smoke/` by the workflow instead.
- Not verified: the user's account quota drop (GPU 30h of 30h shown by the user before the run). Secret value was never read by me.
- Status: smoke test passed. Next: the numeric test workflow (D31) and the package.
## D34 · 2026-12-23 · General playbook for Kaggle GPU runs through GitHub Actions (written)
- File: `workspace/prompts/01_engineering/KAGGLE_GPU_VIA_GITHUB_ACTIONS_PLAYBOOK.md`. General, no account names. Covers setup (secrets, variables), rules, kernel folder, workflow template, agent loop, data options, cost control, failure table, done checklist.
- Tested: the single-file GPU run (D33). UNTESTED as written: the variable-driven workflow template, multi-file packages, Kaggle dataset attach.
- Public-repo note: the existing smoke files (`.github/workflows/kaggle-smoke.yml`, `kaggle/smoke/`, `results/kaggle-smoke/`) still contain the Kaggle username. Options: move it to a repo variable (needs the user to set it), or accept it. Not changed yet.
- Status: written; not yet committed at time of writing (see commit).
## D35 · 2026-12-23 · User answers to the open decisions
- **D18 pass marks: DECIDED (accepted as proposed).** Rival test: our method beats the best rival by at least 3 points at the same word budget. Seed stability: two seeds agree within a margin set after measuring the noise on the first run. Radius correlation: beats the best simple control (age, length, shuffled) by at least 0.05.
- **D25 rival without an LLM: DECIDED: NavTree** (arXiv 2610.06902). Leaves-only tree navigation, no summaries, no LLM. Compared against flat search and recency at the same word budget.
- **D26 how code reaches Kaggle: DECIDED: pull from GitHub at run time.** The Kaggle run downloads the public repo. Note: needs internet on for the run, which must be verified (see D32: API pushes may ignore the internet flag). If it fails, fall back to bundling the code (D26 option 2).
- **D27 length to radius: OPEN, recommendation below.** The user does not know which option is better, and asked for tests and model sizes that are legit but not slow on Kaggle.
  - Recommendation: **rank among train messages** (each message's radius = its percentile of length on the train split). Reasons: no tuning, no outlier problem, cheap to compute on CPU, easy to explain ("more important than X% of messages"), and it cannot leave [0, 1].
  - Cost of this choice: it loses how much bigger one length is than another.
  - Alternatives: min-max on train (outliers stretch the scale); fixed squash (needs a scale we would have to guess).
  - Size constraints: keep the embedder at MiniLM-L6 (22.7M parameters, as in the stable-sphere paper). Training runs of about 150 steps at batch 32 take minutes on a T4. Numeric tests run on CPU in Actions. Set run caps (`-t`) to keep each Kaggle job under about 30 minutes.
- Status: D18, D25, D26 decided. D27 recommended, awaiting the user's yes.

## D36 · 2026-12-30 · Age bins, seed margin, and budget grid fixed before test (PROPOSED)
- Age bins: edges [0, 100, 200, 300, 400, 600, inf) on oldest-evidence age. Chosen from train + dev quantiles only; test counts all at least 40 probes.
- Seed margin: 2 x |seed1 - seed2| of flat-similarity Recall@100 on dev, floor 0.01. Measured once before test.
- Budget grid: 50, 100, 200, 400 words. Set in CONTRACT_V3 §5.
- Status: proposed in CONTRACT_V3 (v3). Awaiting user yes with the plan.

## D37 · 2026-12-30 · NavTree rival re-implemented from the paper (D25 follow-through)
- GitHub search for NavTree code (`gh search repos`) returned no repositories. arXiv:2610.06902 describes the method fully enough to re-implement (balanced segment tree, routing-only internal nodes, hybrid frontier walk, leaves-only emission, flat tail-fill).
- The code will be written from the paper and credited. No code is copied.
- Status: recorded. Implementation in P3.

## D38 · 2026-12-30 · Planning artifacts: contract v3 and phase plan (written)
- `research/CONTRACT_V3.md` (contract, pass marks from D35, metrics, tests, gates) and `research/PHASE_PLAN.md` (phases P0–P9 in the §9 card format, gates G0–G3) are the current plan. v2 files are marked superseded.
- The publication law's rules are applied: fixed metrics before test, one test-split run, claims limited to passed gates, claim-evidence matrix in P9.
- Still OPEN: D27 (length to radius; recommendation rank among train messages), public repo name, and licence for our code (MIT proposed).
- Status: written. Not yet approved by the user.

## D39 · 2026-12-30 · User answers: repo and licence; radius meaning re-asked (D27 reopened)
- **Repo and licence: DECIDED: option A.** Public repo `thetatree` under the user's account, MIT licence.
- **D27 reopened.** The user's reading: radius = how overview vs detailed a message is (big = overview, small = detailed). The model is fine-tuned on dataset labels to predict it. This matches the earlier Phase 2 design and `B_level` (overview 1–5, rubric R1). D24 currently says radius = later usefulness (`A2_norm`). The two targets differ and must be chosen explicitly.
- Caution: `B_level` is weak. 67% of messages are level 1 (README, known issue; B2 only changes the spacing).
- Options put to the user: (A) usefulness `A2_norm` (D24, recommended for the research question); (B) overview `B2_pct` (user's reading); (C) combined.
- Mapping question (rank percentile among train messages, D27 option A) asked again alongside.
- Status: awaiting user answer. Nothing built.

## D40 · 2026-12-30 · Radius is per conversation; target variants (PROPOSED, user reviewed the idea)
- Radius = overview (B) or usefulness later (A), or both, normalised within each conversation. Not message length.
- Three variants (R-use, R-over, R-both) compared on dev; the chosen one is frozen; test runs once; others reported as a table.
- Training is class-balanced by radius bin within each conversation (train only) to counter the majority of detail messages.
- Per-conversation normalisation at run time uses only messages before the probe (pool), never labels.
- Status: proposed. Default variant to be confirmed by the user.

## D41 · 2026-12-30 · Output mapping: sigmoid, no percentile (PROPOSED, awaiting user yes)
- The length head is trained to predict the target; output through sigmoid to (0, 1). Percentile mapping (old D27 option A) withdrawn: it forces a flat spread.
- Status: awaiting user yes.

## D42 · 2026-12-30 · Relative radius: research done; recommended causal z-score (PROPOSED, not approved)
- Radius is computed within each conversation from messages written so far, stored at write time, never recomputed. Percentile/CDF rejected as a radius because it forces a flat spread; kept as a dev comparator.
- Recommended: z-score of the raw length-head score against the conversation's own past (shrunk to a train prior for the first n0 messages), then sigmoid(a z + b).
- Imbalance: DenseWeight per conversation (alpha on dev); LDS as fallback.
- New tests proposed: T2b relativity (per-conversation Spearman), T2c causality (exact equality), T2d prior sensitivity, T2e balance.
- Sources and reasoning: `research/RELATIVE_RADIUS_NOTE.md` §9–§12.
- Status: awaiting user decision on two questions in RELATIVE_RADIUS_NOTE §12. Nothing built.

## D43 · 2026-12-30 · Radius storage and training: options researched (PROPOSED)
- Q1: main design stored at write time (S-write). Batch refresh at session end (B-batch) as dev comparator. Per-probe recomputation rejected for the main claim (scores not comparable across probes).
- Q2: confirmed: train the length head once on train conversations, freeze, apply to new messages with no retraining. Only the within-conversation z-score is applied per message (a fixed formula).
- Cold start: every message gets a radius (no-skip rule from the user). Early messages use a train-only prior with weight n0/(n0+t); z-score is 0 with no scaling until min_periods (fix from masters_thesis #1056).
- Precedents: LRE (arXiv 2606.20954), GATE (arXiv 2612.43628), SWN (sliding-window z-score), DenseWeight.
- Status: researched; awaiting user yes on §15 in RELATIVE_RADIUS_NOTE.md. Nothing built.

## D44 · 2026-12-30 · Radius rule: session-end refresh (B) and neutral 0.5 cold start (B) (DECIDED by user)
- Main radius rule: refreshed at session end. Messages in session k use statistics from sessions 1..k-1 only. Stored until the next refresh. Per-probe recomputation not used.
- Cold start: messages with too little history get neutral radius 0.5. Every message gets a radius (no-skip rule).
- Measured consequence: session 1 = 224 messages (3.8%) but 131 of 2,359 evidence items in answerable probes (5.6%). Under this rule all of session 1 gets 0.5.
- Status: decided. Contract §2.0 updated. Cost raised for a user decision (D45).

## D45 · 2026-12-30 · Session 1 under the session-end rule (OPEN, user to choose)
- Option X: keep as D44 (session 1 neutral; 5.6% of evidence has no radius signal).
- Option Y: within session 1 only, use the messages earlier in the same session (still causal) once min_periods is reached; other sessions as D44.
- Status: asked; awaiting answer.
- **D45 DECIDED (user answer Y):** session 1 uses earlier messages of the same session once `min_periods` exists; all other sessions use the session-end rule. Contract §2.0 and PHASE_PLAN P4 updated.

## D46 · 2026-12-30 · Output mapping confirmed; combined target via loss-level weighting (PROPOSED, awaiting yes)
- **Mapping: DECIDED (user answer A):** radius = sigmoid(a·z + b), z = within-conversation z-score (D44, D45).
- **Combination: user asked for a new complex combination, not an average.** Research (RELATIVE_RADIUS_NOTE §16): combine losses, not labels. Label aggregation may not be Pareto optimal (arXiv 2504.11284). Weights from UW-SO (arXiv 2408.07985): softmax of inverse losses with one temperature T, set on dev. Kendall UW overfits (IJCV 2025). Label-model weak supervision needs ≥3 sources, so not usable with 2 labels.
- Rule: use the learned combined head only if it beats both single-target heads on dev; else use the best single target. Fixed now.
- Status: proposed; user to confirm.

## D47 · 2026-12-30 · Pilot numbers on real data (research only; not the planned test)
- Data: LoCoMo text via GitHub API (CC BY-NC, not stored). TF-IDF + ridge (fit on train; dev chooses; test once). Full table: `research/pilot/RESULTS_PILOT.md`.
- Key numbers (test, 302 probes): Recall@100: flat cosine 0.252; radius A 0.305; radius C 0.301; length-only control 0.258. Radius C minus length control: +0.043 [0.010, 0.080] (paired bootstrap).
- Labels are sparse: 81% of messages have usefulness 0 on test; 65% overview level 1.
- Relativity advantage only for overview (B: causal 0.573 vs global 0.540, test pooled); none for usefulness (A: 0.364 vs 0.366).
- Combined target C does not beat A on dev Recall@100 (0.304 vs 0.314); by the D46 rule, default = usefulness (A) alone. UW-SO inverse-loss weights collapse onto B (wB ≈ 0.96–1.00); not used.
- Cold start M0: 5 and 10 equal on dev; 10 kept.
- Status: pilot done. Planned test still needs the NavTree rival and MiniLM. Nothing in the public repo changed.

## D48 · 2026-12-30 · Combination sweep: 15 combinations, pre-registered rule (research pilot)
- Full table and method: `research/pilot/RESULTS_PILOT_SWEEP.md`; script `research/pilot/pilot3_sweep.py`; numbers `results_pilot3_sweep.json`.
- Rule (fixed before results): choose on DEV (Recall@100, lambda on dev, tie-break partial rho_A given log words); test once for winner and baselines.
- DEV: top 0.3186; five combinations within 0.005 (about two probes). Winner by rule: PROD_sigmoid (sigmoid(zA) x sigmoid(zB)), lambda 0.3.
- TEST (302 probes, Recall@100): PROD 0.3013; usefulness A 0.3046; length-only 0.2583; flat cosine 0.2517. PROD minus A: -0.0033 [-0.027, +0.020].
- Conclusion: no combination is distinguishable from usefulness alone. The combined radius is not supported by this pilot. Usefulness alone is the simplest default; PROD is the rule's winner. User decides.
- Status: sweep done; test used once for the winner. No further test looks for this sweep.

## D49 · 2026-12-30 · Default radius target: usefulness only (DECIDED by user)
- Chosen over the rule winner of the combination sweep (D48, PROD_sigmoid). Reason: equal on test (-0.003, CI -0.027 to +0.020), simplest, answers the research question directly.
- Contract §2.1 and PHASE_PLAN P4 updated. Combinations stay in the dev sweep as reported tables, not as the claim.
- Status: decided. Planning items decided: repo/licence (D39), mapping (D41), session rule (D44), session 1 (D45), target (D49).

## D50 · 2026-12-30 · Contract v3.1: consolidation; test contamination flagged (NEEDS USER DECISION)
- Contract v3.1 consolidates D36–D49: sigmoid a=1, b=0 (pilot-consistent); pool = whole conversation; seed margin corrected to M3 (not M1); T2b–T2f added; T2 gets a partial-correlation requirement.
- Test split already read in pilot and sweep. P6 is not a first look. Options: (a) keep test as main claim with disclosure; (b) grouped cross-validation over 10 conversations as main evidence (recommended).
- M2 rival spec must be fixed before P3 (CONTRACT §12.4).
- Status: contract v3.1 written; awaiting user approval and the D50 choice.

## D51 · 2026-12-30 · Evaluation: grouped cross-validation over 10 conversations (DECIDED by user, D50 option A)
- Five fixed pairs of conversations; nested selection of lambda, alpha, balancing inside each outer training pool (leave-one-pair-out). Pooled metrics with probe-level bootstrap; pass marks in CONTRACT_V3 §13.4.
- Pilot numbers on conv-41/47 are a disclosed first look, not evidence.
- M2 rival spec fixed (CONTRACT §13.6).
- Status: decided. Contract v3.2 written; plan P5/P6 updated.

## D52 · 2026-12-30 · Main method code (core package) written and tested; ANTI_DRIFT_PLAYBOOK adopted
- User supplied `ANTI_DRIFT_PLAYBOOK.md`: filed as `workspace/prompts/00_core/ANTI_DRIFT_PLAYBOOK.md`, added to `PROMPT_MAP.md` (mandatory-read item 4, routing row, 00_core table). From now on: MCQ-only decisions with recommendations, no mid-task reports, one final report.
- Core package `thetatree/` (repo root, for later copy to the public repo): `radius.py` (causal session-end rule, M0=10, neutral 0.5, sigmoid(z), SD floor 1e-3), `retrieve.py` (cosine + lam * radius, greedy word budget, stops at first misfit), `memory.py` (`ThetaTreeMemory`: radius computed and stored at add time, order and duplicate checks), `metrics.py` (recall any at budget, Spearman with average ties; numbers only).
- Tests `tests/` (question-oriented, 19 tests): causality, cold start, session-1 rule, later-session rule, unit interval and monotonicity, memory fixed radii, budget, lam=0 equals flat cosine, cosine and budget hand cases, recall hand case, Spearman (scipy only in one test). All 19 pass (`python -m pytest -q tests`).
- Not yet: data loader (P1), NavTree rival (M2), MiniLM embedder, Kaggle run, public repo, README/pyproject, CI.
- Status: core written and green locally. Next decisions via MCQ.

## D53 · 2026-12-30 · NavTree rival (M2) and baselines M0/M1 built; D37 corrected
- **Correction to D37.** The arXiv listing for 2610.06902 lists ancillary code files (e.g. `code/asrmb/core/segtree.py`, `retrieval/navigated_fill.py`). D37 said no code exists; that was wrong. Per CONTRACT_V3 §13.6 the rival is still written from the paper's method text, and no code was read into the module. The user should decide whether to allow reading the paper's code for checking. Licence of the ancillary code is not yet verified.
- Built: `thetatree/navtree.py` (`NavTreeIndex`, `navtree_retrieve`) following Sec. 3 and Algorithm 1: balanced binary segment tree over messages in session order (2n−1 nodes, depth ⌈log2 n⌉ tested); Steiner-active mask (union of root-to-anchor paths); hybrid frontier walk with min–max normalised (1−α)·cos + α·BM25 over the frontier; leaves-only emission; flat tail-fill ranked by percentile fused score. Paper defaults K_leaves=10, α=0.35. Zero LLM calls.
- Choices the paper leaves open (documented in the module): BM25 standard (k1=1.5, b=0.75) on span text with leaf IDF; internal dense vector = normalised mean of descendant leaf vectors; percentile rank = share of leaves ≤ this score; no auto-scaling of K at tight budgets; a leaf that does not fit is skipped and filling continues (paper's rule), unlike the greedy stop used for M0, M1, M3.
- `thetatree/baselines.py`: `recency` (M0) and `flat_similarity` (M1), both on the same greedy budget as M3.
- Tests: `tests/test_navtree.py` (tree shape, budget, determinism, full budget returns all, oversize skip, rare exact term found with zero query vector — checked to fail with α=0, invalid inputs) and `tests/test_baselines.py`. All 33 tests pass locally (`results/tests/latest.txt`).
- Not done yet: `pool.py` (shared-pool hash), `score.py` λ grid on dev (the score rule already lives in `retrieve.py`), MiniLM embedder, data loader, the LoCoMo runs. No comparison numbers exist yet; none are claimed.

## D54 · 2026-12-30 · First baseline run on LoCoMo (M0, M1, M2), grouped folds, MiniLM
- **What ran.** Kaggle run 52669696120 (kernel `a7medsleem/thetatree-baselines`, CPU, internet on). Embedder: `sentence-transformers/all-MiniLM-L6-v2`. Pool = whole conversation; budgets 50/100/200/400 words; 1,535 answerable probes (adversarial and no-evidence excluded). All five grouped folds (F1–F5) were run, not only conv-30/44. Reason: the baselines have no fitted parameters, so the folds introduce no selection. The pair F2 and F4 still contains conv-41 and conv-47 (the disclosed test pair, D50); this is a disclosure, not a selection.
- **Code.** `thetatree/locomo.py` (loader, dia_id alignment check that stops the run on any mismatch), `thetatree/evaluate.py` (recall any/all, percentile bootstrap, paired bootstrap), `thetatree/embed.py` (MiniLM; hashing embedder for smoke tests only), `kaggle/baselines_dev/`. Tests: 44 passing (`results/tests/latest.txt`; Kaggle report `results/kaggle-baselines/latest.md`).
- **Results (Recall@B, any evidence, pooled, %, 95% CI).**

| Budget | M0 recency | M1 flat (MiniLM) | M2 NavTree | M2 − M1 (points, CI) | M2 − M0 |
|---|---|---|---|---|---|
| 50 | 0.1 | 12.5 [10.9, 14.2] | 9.0 [7.6, 10.4] | −3.5 [−5.3, −1.6] | +8.9 |
| 100 | 0.2 | 21.9 [19.9, 24.2] | 20.4 [18.5, 22.5] | −1.5 [−3.8, +0.8] | +20.2 |
| 200 | 0.6 | 31.9 [29.5, 34.3] | 39.1 [36.6, 41.4] | +7.2 [+5.0, +9.6] | +38.5 |
| 400 | 2.4 | 43.6 [41.2, 46.2] | 54.1 [51.7, 56.7] | +10.5 [+8.2, +12.8] | +51.7 |

- **Reading.** Recency is near zero: at these budgets only the last few messages fit. NavTree is the strongest baseline at 200 and 400 words, and flat similarity is stronger at 50 words. The best rival therefore changes with budget. The contract's pass mark (M3 beats the best of M0–M2 by ≥3 points) must be checked per budget against this table. At 200 and 400 words the bar is NavTree's result.
- **Per fold.** NavTree beats flat at 200 words in four of five folds. The exception is F3 (flat 49.5, NavTree 47.5). At 400 words NavTree wins in all five folds.
- **Caveats.** (1) NavTree uses the paper's defaults (K_leaves=10, α=0.35) with no tuning here. The paper's tight-budget auto-scaling is not implemented. (2) Our leaves are whole messages, not 100-token chunks, so NavTree's behaviour differs from the paper's setting. (3) The MiniLM licence has not been checked on the model card. (4) These are baseline numbers only. The radius model (M3) is not built yet, so no claim about ThetaTree is made.
- Not done: M3 (radius head, training, frozen map), the shared-pool hash in `pool.py`, the λ selection on inner folds, and the grouped-CV M3 comparison.

## D34 · 2026-12-30 · First real Kaggle run of the contract tests (MiniLM, frozen): results
- **Run:** workflow `kaggle-main` (run 52772208440, branch commit `d44cb25`), kernel `a7medsleem/thetatree-main`, CPU, internet on, 11.3 min. Result file: `results/kaggle-main/latest.md` (committed by the bot). Status: `RUN_OK`, `ALL JOBS COMPLETE`.
- **Embedder:** `sentence-transformers/all-MiniLM-L6-v2`, frozen (no fine-tuning). Reason: the contract freezes the embedder; fine-tuning on LoCoMo would change the method after seeing data and needs its own pre-registration (see the open item below).
- **Tests:** 60 passed on Kaggle (includes the new length-head and M3-rule tests and the SciPy cross-check).
- **Test size:** 1,535 answerable probes (F1 231, F2 351, F3 301, F4 341, F5 311), 5,882 messages in 10 conversations, each held out once.
- **Results (pooled Recall@100, any evidence, %):** M0 0.20, M1 flat 21.89, M2 NavTree-style 20.39, M3 24.56. M3 minus M1 = +2.67 points, CI [+1.04, +4.23].
- **T1/T3 (rival, pass mark 3 points, in ≥3 of 5 folds): FAIL.** Pooled gain 2.67 (below 3); 0 of 5 folds reach 3. CI is above 0, so the gain is real but below the pass mark. Per fold vs best rival: F1 0.00, F2 +0.28 (vs NavTree), F3 +1.99, F4 +2.05, F5 +0.32 (vs NavTree).
- **T2 (radius vs usefulness, margin ≥ 0.05 over best control): FAIL.** ρ = 0.358 [0.336, 0.379]. Best control = length (0.348). Margin 0.010, CI [−0.016, +0.033]. Partial ρ given log(words) = 0.239 [0.215, 0.261], which passes its own sub-condition.
- **T2b (per-conversation median > 0): PASS.** Median 0.35, range 0.26–0.45.
- **G1 (dev gate, M3 vs M1 at B=100, inner dev): PASS.** Mean gap +3.11 points, all five folds positive.
- **T4 (seed stability): NOT RUN.** The length head is closed-form ridge and MiniLM inference is deterministic, so there is no seed variation to measure. The master rules ask for 3+ seeds; this is an open gap (see below).
- **Other rows, B=100:** M3 minus length control +0.59 [−0.91, +2.21] (not significant); M3 minus age control +2.80; M3 minus shuffled control +2.87. At B=200 and B=400 NavTree-style M2 beats M3 (−3.52 and −5.28).
- **Cross-check:** M0, M1 and M2 pooled numbers match the earlier Kaggle baselines run (`results/kaggle-baselines/latest.md`) to rounding.
- **Stand-in:** `results/local-hashing-full/latest.md` is the same pipeline with the hashing embedder (not the contract result). Hashing gave M3 16.2 vs M1 13.6 at B=100; MiniLM gives 24.6 vs 21.9. The real embedder changes the picture; the hashing numbers should not be quoted as results.
- **Open items (need user decision):**
  1. T4 has no seed source. Options: (a) accept "not applicable" and record it in the contract; (b) add a seeded stochastic step (for example a seeded head initialisation, or a seeded random-projection embedder) and pre-register the margin.
  2. Fine-tuning the embedder was not done. If wanted, it is a new method and needs its own pre-registered test with a separate held-out split.
  3. Kaggle workflow race fixed: the result push now rebases first (the first real run lost its result commit because the branch moved during the run).
- Status: recorded. Pass marks T1/T3 and T2 failed on real data; the claim in `research/CONTRACT_V3.md` §13.4 is not supported by this run.

## D35 · 2026-12-30 · Seed-stability test (T4) removed (user decision)
- The user chose to remove the seed-stability test because it does not apply to this method (the length head is deterministic, so there was nothing to vary).
- Removed from: `thetatree/main_run.py` (summary), `kaggle/thetatree_main/thetatree_main.py` (output section), `CONTRACT_V3.md` (§7, §12, §13.4, G3), `PHASE_PLAN.md` (P7, G3). Pass marks T1/T3, T2, T2b and G1 unchanged.
- G1 (dev gate) keeps its threshold of 1.0 point; the label changed from "seed margin" to "fixed margin". Result unchanged.
- The earlier results in D34 are unchanged. T4 was never measured.
- Status: decided.

## D55 · 2026-12-30 · Topic-reopen labels for dataset v3 (DECIDED by user intent; format PROPOSED, awaiting one yes)
- Supersedes D44, D45 (for the new model) and D49 (default target). D44/D45 remain as the comparison arm.
- Target = accumulated r. Each message gets an r when it arrives (rubric R1 level, judged alone, content only). When a later message reopens an earlier topic after a gap of at least 10 messages, the earlier message's r goes up by 1 level (max 5). Levels never go down.
- Agent writes only the new values (new_r.csv for arrivals, reopen.csv for each raised message). The full per-step table (about 1.8 million values) is built from these files by a script. The agent never writes the full table.
- Prompt: `research/PROMPT_DATASET_R_V3_TOPIC.md` (replaces the older v3 prompt). Checker: `scripts/check_topic_r.py`. Worksheet: `scripts/make_topic_worksheet.py`.
- Test target stays the citation count (A), which is independent of these labels. This keeps the test fair.
- Retrieval: suitable. The r answers "which messages matter now" for every message at every step, which is what a retrieval step needs. But r does not know the question. Retrieval must combine r with the question (for example, r and query similarity) and be tested with its own metrics (Recall at word budget, nDCG, MRR). Test the r alone on the correlation and classification metrics, and retrieval separately.
- Status: format awaiting user yes. Alternative (full per-step table by hand) rejected: about 1.8 million judgements.

## D56 · 2026-12-30 · Which MiniLM layer is removed (DECIDED by the assistant, user said "do the best")
- Remove only the masked-word output head (done since round 3). Keep all 6 transformer layers.
- Run 1: all 6 layers frozen; the new block sits on top.
- Run 2: layer 6 (the top layer) unfrozen with a small learning rate; layers 1 to 5 frozen.
- Reason: the user's wording "fine-tune the top layer" only works if the top layer exists. This matches the round-3 instruction.
- Status: decided; the user can overwrite.

## D57 · 2026-12-30 · Per-message shift for the new model (DECIDED by user)
- Each new message updates all earlier r values. The score is causal: at step t it uses messages 0..t only. Earlier values can change only through the growing window.
- Status: decided. The model code is not yet built.

## D58 · 2026-12-30 · Dynamic r labels, change-log format (PROPOSED; user to confirm four choices before sending)
- Supersedes D55's fixed +1 rule and the "one value per message" addendum.
- Each message gets an r when it arrives (agent's judgement, whole number 1–5). At later steps the agent may change earlier messages' r, up or down, with a reason. No fixed step size, no fixed gap. The value holds until its next change. Each message's full history is the sequence of its values over time.
- Storage: the full history is 1.8 million (step, message) values across the 10 conversations, about 18 MB as text. Storage is not the problem. Writing every value by hand is the problem, so the agent writes only the arrival values and the changes. The full history is rebuilt by `scripts/build_r_trajectories.py` (carry-forward rule).
- r is relative to each conversation only. Nothing is normalised across conversations.
- Choices awaiting the user:
  1. Basis of the arrival score: "how likely to be reused later" (user's words), with rubric R1 as a guide. Proposed: yes.
  2. Scale: whole numbers 1–5 (matches R1). Alternative: finer scale (for example 0–10), more detail, harder to judge.
  3. Format: change log (proposed) versus the agent writing a full table per step (not feasible by hand).
  4. Start value: absolute content judgement at arrival, relative changes inside the conversation (proposed). Alternative: every value relative to the conversation so far from the start.
- Files: `scripts/check_topic_r.py` (v2 rules), `scripts/build_r_trajectories.py`, prompt `research/PROMPT_DATASET_R_V3_DYNAMIC.md` (draft, not sent).
- Test target stays the citation count (A), independent of these labels.

## D59 · 2026-12-30 · VISION V4 (DECIDED by user): the single spec
- Full spec: `research/VISION_V4_SPEC.md`. Prompt for the labelling agent: `research/PROMPT_DATASET_V4_DYNAMIC.md`.
- r(i, t) = how likely message i is to be reused later, given the CURRENT CONTEXT at step t. Whole numbers 0 to 10. Relative inside each conversation only.
- Current context = last 20 messages plus up to 10 open-topic messages kept by the agent. Only messages in the context may be changed by the agent.
- Labels = the agent's arrival scores plus its changes (up or down, with reasons). Carry-forward gives the value at every step. Full history stored compressed in the repo.
- NO citation counts and NO ground truth from outside. Our dataset is the ground truth. Stated limit: the test measures agreement with our labels, not real-world reuse.
- Training and testing use the prefix protocol: one message at a time; after each message, the model scores every earlier message. Then the next conversation.
- Model: small causal sequence layer (GRU baseline, small Mamba-style block), MiniLM embedding, length and age inputs; output 10*sigmoid. Under about 50k parameters. Run 1 frozen; run 2 top layer unfrozen (D56).
- Imbalance: class weights by target bin, computed on training pool only; bias reported per bin. Small model, dropout, weight decay, early stopping.
- Metrics: Spearman, Pearson, MAE, RMSE, exact and within-1 accuracy (with majority baseline), balanced accuracy, AUC and AP for r >= 7, bias, overfit gap, seed SD, length control and partial correlation.
- Controls: recency, length, constant. Must be beaten.
- Supersedes: D44, D45 (session-end rule, for the new model), D49 (target = usefulness A), D55 (+1 rule), D57 (per-message shift wording, kept as the principle), D58 (1–5 scale and choices, now answered by D59), and the citation-based test of D51 for the new model. D51 grouped CV stays as the evaluation design.
- Retrieval: out of scope this round.
- Pass rule: proposed in VISION_V4_SPEC §10; the margin (0.05) still awaits the user's yes.

## D60 · 2026-12-30 · VISION V4 round 7 (DECIDED by user, partly open)
- Supersedes parts of D59. The CONTEXT RULE (last 20 messages plus up to 10 open-topic messages, only those may change) is REMOVED. The assistant proposed it in round 6 on its own design; it was not the user's instruction.
- Each step: ALL old messages get a new r. Nothing is frozen by topic or position. Retrieval later uses every message with every r.
- Labeller: sees one or more FUTURE messages, then gives a usefulness score (0 to 10) to every old message, for the future message(s). Scores accumulate; each message has many scores over time (one per step). Labeller only; the model never sees the future. OPEN: how many future messages (1, or more).
- Labeller prompt and dataset format must be rewritten for this definition. The current labelling run uses the OLD rule and must be stopped or treated as reference only (user decision pending).
- Model: only one model is tested; GRU removed (code updated, 117 tests pass). OPEN: architecture for the growing output (options in research/ARCH_OPTIONS_V5.md). The provisional block stays in code until decided.
- Pass margin: 0.10 Spearman (approved; my choice of value, see spec §10).
- Small technical choices (GRU 32 removed, Mamba block state 16 width 32, age buckets with edges 1,2,3,5,9,17,33,65,129,257) are recorded in the spec.

## D61 · 2026-12-30 · VISION V4 round 7 (decisions by user, part 2)
- Labeller lookahead: ONE future message.
- Labeller output: one score per old message per step, with a reason for each change (format detail still to confirm, see ARCH_OPTIONS_V5 §6).
- Labeller input: current scores of all old messages (so it can change them).
- No graph model (option B dropped).
- The old labelling run (v3, context rule) is superseded and is kept as history only. A new labelling run with new rules is required. Prompt to be written after the output format is confirmed.
- Model input "previous score": open (asked for the labeller and the model separately).

## D62 · 2026-12-30 · VISION V4 round 7 (decisions for the new labelling run; technical choices by assistant where marked)
- New dataset version v4 (usefulness): folder `datasets/thetatree-locomo-r-v4/`. v3 (context rule) is superseded and kept as history only. Labelling restarts from zero with the new prompt `research/PROMPT_DATASET_V4_USEFULNESS.md`.
- Labeller: one future message (t+1) per step. Every message seen so far gets a score at every step (full line per step). Scores 0 to 10, relative to the conversation.
- Output format (assistant's technical choice, approved by the user as "write them all"): `<sample>_scores.txt` (one line per step, all scores) and `<sample>_changes.csv` (arrival rows and change rows only, with codes).
- Reasons: fixed code list (8 codes) plus an optional note of at most 10 words; OTHER needs a note (assistant's choice, user offered classes or 10 words).
- Last message (no next message): assistant's choice: earlier messages keep their score; the last message gets an arrival score judged as usefulness for a natural follow-up on its own topic. Flagged in the README limits.
- Labeller input: current scores of all old messages (decided round 7). Model input "previous score": NO for now (decided round 7).
- Evaluation split and the labelling of the split: open (see the research note on split practice in the round-7 reply, not yet decided).

## D63 · 2026-12-30 · VISION V4 round 7: MODEL ARCHITECTURE LOCKED (user decision)
- Causal re-run attention: at each step t, a small Transformer encoder (2 layers, width 32, 2 heads) runs over messages 0..t and outputs one score per message (0 to 10). Inputs per message: MiniLM embedding, log length, age bucket relative to t. No previous score fed back. About 30k parameters.
- Why (user reasons): output and input both grow with the conversation; each old message keeps its own identity (nothing is compressed into one state); parallel paths, one per message; causal, so nothing after step t is seen.
- Rejected: GRU (single state, user rejected), Mamba-style block (single state), bidirectional (sees the future), graph (user: no graph), Perceiver/set models (compress old messages).
- Technical choices (assistant, recorded): chunked training with per-chunk backward (memory on GPU); chunk size 32; pre-norm layers; age bucket edges as in D62 notes.
- Code: `thetatree/dyn_model.py`. Tests: `tests/test_dyn_model.py` (causality, prefix equivalence, chunking, age buckets, size, gradients), `tests/test_dyn_train.py` (chunked gradient equals full gradient), `tests/test_dyn_gpu.py` (GPU, runs only with CUDA).
- Smoke: dummy data, on Kaggle GPU via the workflow `kaggle-dyn-v4.yml` with input smoke=true. Numbers from dummy data are NOT results.

## D64 · 2026-01-01 · v4 labels: SPARSE DEPENDENCY LABELS (user approved the recommendation: "great, do it")
- A label row means: at step t, the next message t+1 DEPENDS on earlier message i, with score 1 to 10. No row = score 0.
- Every step is judged (no thinning). Sparse output: only real dependencies are written, with two exact quotes (one from t+1, one from message i). The checker refuses quotes that are not exact parts of the cited messages.
- NO carry-forward: a score is the value at step t, not inherited. Older messages return to score > 0 only when a later t+1 depends on them again.
- Last message has no next message: no rows for step N-1. The round-7 "last message arrival score" rule is removed.
- Block coarse-to-fine (labeller option 1) and step thinning (options 2 and 3) were NOT chosen.
- Why: the full-line format made the labels impossible to judge by reading (about 1.8 million values). Dependency rows are what the model needs, and the quote check is the guard against formula labels.
- The training data is unchanged in shape: scripts/check_r_v4.py --write-gz writes the dense trajectory (every pair i <= t, zeros where there is no row), so dyn_data and the model code need no change.
- Supersedes: the round-7 carry-forward rule (D60, D62 output format), and the round-8 manual method (PROMPT_DATASET_V4_MANUAL.md). Prompt: research/PROMPT_DATASET_V4_SPARSE.md.
- Previous v4 labels (rule table in PR #11, and the round-8 sets from PR #13) are rejected and must not be used.

## D65 · 2027-01-01 · R FRAMING: LOCKED (user decisions on all parameters)
- Locked form: R(i,t) = max over later messages j > t that depend on i (D64 row at step j-1), counting only j where j - i > W, of grade(i,j) x discount(j-t). Query-free. Computed from the D64 rows; no new labelling pass needed for the form.
- The user's "probability that it becomes important at t+1" is the one-step special case, kept as a term, not the target (it is mostly inside the window).
- Not chosen: surprise (input feature only), MMR (selection step under budget K, not R), query similarity (oracle leakage, arXiv 2606.12945).
- Full write-up: `research/R_FRAMING_LOCKED.md`. Sources: `research/R_FRAMING_RESEARCH_2027-01-01.md`.
- DECIDED by user (2027-01-01): W = 20 messages. Grade scale = graded 0 to 10. Labeller PAUSED; when labelling restarts, he must redo conv-26 with the long-range instruction (no carry-forward, all dependencies).
- DECIDED by user (2027-01-01): discount(d) = (1 - d/20)^2 for 1 <= d <= 20, else 0, where d = j - t (steps from now until the use). The weight rises as the use gets closer: little at 10 steps ahead, much more at 9.
- Status: FRAMING COMPLETE (form, W, grade, discount all decided). D65 is LOCKED. Next: implement the R script from D64 rows, then redo conv-26 with the labeller when the user restarts him.
- Known risk: the current conv-26 rows are 413/421 one-step links, so they cannot test forgetting yet. Evidence ages in probes.csv are from the conversation end, not question time.

## D66 · 2027-01-01 · ANNOTATION METHOD for R (OPEN, user proposed a 20-step lookahead rescoring)
- User proposal: at each step t the agent reads the next 20 messages and rescores every message i <= t for its usefulness in that future context.
- Assessment: the 20-step horizon is consistent with D65 (discount is zero beyond 20 steps). But rescoring every i <= t at every step is about 1.79 million judgments for the 10 conversations (sum of N(N-1)/2), the same full-line load rejected for D62 and replaced by D64. Scores would also be unverifiable by quotes.
- Also: a per-source window (for each i, look only at the next 20 messages) would miss long-range uses, which are the forgetting cases R must capture. Uses must be found from the use side (each message j, find the earlier i it needs), as in D64.
- Candidate options: (1) D64 rows per use, labeller reads j with context; R computed; (2) full rescoring each step with the 20-step lookahead (user proposal, about 1.79 million judgments); (3) option 1 plus a 20-step rescoring sample for agreement checking.
- UPDATE (user, 2027-01-01): annotation = FULL RESCORING every step with the 20-step lookahead (user's proposal), on a SMALLER set of the best two conversations.
- Selection rule (assistant, data-based, from probes.csv): rank by distinct evidence messages, then by answerable questions. Chosen: conv-49 (509 messages, 186 distinct evidence, 156 answerable, evidence share 0.365) and conv-42 (629 messages, 180 distinct evidence, 199 answerable, evidence share 0.286). Alternatives not chosen: conv-43 and conv-48 (168 each), conv-26 (133, share 0.317, already partly labelled).
- Cost: about 327,000 judgments (509^2 + 629^2)/2, about 18% of the full 1.79 million.
- CONFLICT, needs user decision: the approved split (spec §9) uses all ten conversations (train 26, 42, 43, 48, 49, 50; dev 30, 44; test 41, 47) and the 5-fold CV over ten conversations (D51). Two conversations cannot support that split or the pass rule in spec §10. Options to decide: new split for two conversations, or a reduced pass rule with the limit stated.
- DECIDED by user (2027-01-01): three conversations, two for training and one for testing. Full rescoring every step with the 20-step lookahead.
- Third conversation, same rule: conv-48 (681 messages, 168 distinct evidence, 191 answerable). It ties conv-43 on evidence and has more answerable questions, so it is chosen.
- Split (assistant's choice, user can change): TRAIN conv-49, conv-42. TEST conv-48. Held out, not used for any choice.
- Cost: about 558,000 judgments ((509^2 + 629^2 + 681^2)/2).
- Limits to state in every report: one test conversation gives noisy results; the spec §10 pass rule (five folds, 0.10 margin) does not apply and must be rewritten before any pass is claimed. No claim of real-world reuse (spec §11).
- Not done yet: the spec §9 split and §10 pass rule still describe ten conversations. Must be updated before labelling starts.

## D67 · 2027-01-01 · USER DECISIONS after the audit (supersede D65 formula and D64 rule for R)
- D65 FORMULA WITHDRAWN: R is NOT computed from dependency rows. The target is the labeller's typed score r(i,t), 0 to 10, for every earlier message i at every step t. The labeller reads the next 20 messages (the future window) and rescores every earlier message (full rescoring, D66).
- Consequence: W = 20 and the quadratic discount are no longer applied by any script. They are not part of the target. The 20-step future window is the labeller's view. Any window or discount effect is judged by the labeller, and must be stated as such in reports.
- Dependency rows (D64) are superseded for R. They may still be kept as an extra check, but not as the target.
- NO DEV SET: training uses a fixed number of passes, set in advance and recorded in the config before training. No early stopping on the test conversation.
- Still OPEN before any labelling restart or any pass claim: (a) the labeller prompt must be rewritten for full rescoring with the 20-step window (the current prompt is t+1 only); (b) the pass rule for one test conversation; (c) spec §9 split; (d) the fixed pass count value; (e) the feasibility of about 558,000 judgments, which the labeller must confirm on a first conversation before the rest.
- Test conversation: conv-48 only, touched once at the end. Train: conv-49, conv-42.

## D68 · 2027-01-01 · LABELLER PROMPT round 9 ISSUED (start over)
- Prompt: `research/PROMPT_DATASET_V4_ROUND9.md`. Labeller must restart on `arena/8b390d53-thetatree` from origin/main, with the old v4 labels removed in one commit (no force-push).
- Method: at each step t, score every earlier message 0 to 10 for the next 20 messages (D67). Anchors given in the prompt. One scores line per step.
- Assistant's choice, for the user to confirm: a quote guard. Every score of 7 or higher needs one `why` row with an exact quote (<= 15 words) from the future window. Without it, scores could be formula output.
- Order: conv-49, then conv-42 (train), then conv-48 (test). Stop after conv-49 and report, so feasibility is checked before the rest.
- Not yet written (must be before any pass claim): the checker for the typed format (`scripts/check_r_v4.py` covers the old dependency rows only), the fixed pass count, and the pass rule for one test conversation.

## D69 · 2027-01-01 · USER DECISIONS before labelling restart (checker first, quote guard, passes, pass rule)
- Checker first: `scripts/check_r_round9.py` written and tested (tests/test_check_r_round9.py, 12 tests), before the labeller starts.
- Quote guard kept: every score of 7 or higher needs one exact quote (15 words or fewer) from the future window.
- Fixed number of training passes: 100, set before training on conv-49 and conv-42, recorded in the config before training.
- Pass rule for conv-48 (test): the model must beat the best control (recency, length, or constant) on test Spearman by at least 0.10, and the 95% bootstrap interval over steps must be above 0. Replaces spec §10 for three conversations.
- Checker choices (assistant, to confirm): copy guard counts repeats only on nonzero previous scores, threshold 0.95; single-value degeneracy threshold 0.90.
- Still open: forgetting distance (evidence ages are measured from the end of each conversation, not from question time). Stated as a limit; not blocking labelling.

## D70 · 2027-01-01 · ITEM SERVER for round 10 (user decision: build it; archive and revert the labeller's branch)
- Why: the round 9 run (conv-49) was produced by scripts and copied quotes (research/REJECTED_LABELLER_RUN_2027-01-01.md). Large manual batches cannot be read honestly. The user chose a system that gives one small item at a time, in random order, with each answer checked.
- Item = one later message j of one conversation, with candidate earlier messages (lexical candidates from the search tool, plus random earlier messages). The labeller decides the references; the server only chooses what is shown.
- Answer = `datasets/thetatree-locomo-r-v4/answers/<item_id>.json`: refs with i, score 1-10, and two exact quotes (<= 15 words each). Checked by `scripts/item_server.py check`. Bad answers are refused.
- Canaries: items with answers the assistant reads by hand, kept in `data/private/canary_keys.json` (never committed, never shown). Status reports mean recall and precision on them.
- Item texts live in `data/items/` (git-ignored). Message text is not stored in the repo.
- Cleanup done 2027-01-01: the labeller's branch `arena/8b390d53-thetatree` has the v4 folder restored to the main version in a new commit. History is kept (the rejected run is in commit a4aeb1e).
- Tests: tests/test_item_server.py (12). Full suite: 72 passed, 6 skipped, 1 known failure (test_locomo_data probe counts, pre-existing).
- OPEN, before the labeller starts: (1) canary keys, written by the assistant by reading; (2) the reference-row answer format and the R formula (W=20, quadratic discount), which needs the user's approval again (D65 was withdrawn in D67); (3) the user starts the new labeller agent.

## D71 · 2027-01-01 · LABELLER BRANCH and START GATE (user decision: his branch is the session branch)
- The labeller's branch is `arena/bdeec5c5-thetatree` (his session branch). `arena/8b390d53-thetatree` is archived (D70 cleanup) and is not used. Prompt `PROMPT_ITEMS_ROUND10.md` updated to this branch.
- The labeller does setup only (merge origin/main, fetch the dump, build the queue with seed 10: 1816 items). He writes no answer until the user sends the go-ahead.
- Start gate: canary keys must exist (`data/private/canary_keys.json`, written by the assistant by reading, never committed) before the go-ahead. Status then scores answers against them.
