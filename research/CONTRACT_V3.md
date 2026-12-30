# ThetaTree — Contract v3 (pre-registered)

Status: v3.1, DRAFT for approval (not yet approved by the user). Supersedes `CONTRACT_DRAFT.md` (v2). Pilot numbers exist (research/pilot); no planned test has been run. See §12 for the test-contamination issue.
Date: 2026-12-30. Owner decisions are in `DECISIONS.md` (D18, D24–D29, D35, D36–D49). Items still needing a decision are in §12.

## 1. Research question

When an agent starts a task long after a fact was said, does its memory still find the old, important fact, using the same word budget as simple alternatives?

## 2. Idea under test (D24, revised 2026-12-30 after user review)

Each message gets an embedding `v` in R^d.
- Direction `θ = v/|v|` = topic (on the sphere).
- Radius `r` in [0, 1] = how overview the message is, or how useful it will be later. `r` is **not** message length. `|v|` is only the model's output that is trained to match the radius target.
### 2.0 Radius rule (decided 2026-12-30, D44)

- Refreshed at **session end** (B-batch). A message in session k is scored with statistics from the earlier sessions only (sessions 1..k-1), never its own session. Radius is stored and fixed until the next refresh.
- Score: `z = (s - mu) / sd` of the raw length-head score `s` against that history. `sd` is floored at 1e-3 so that a near-empty history gives no blow-up. The history size threshold M0 = 10 (dev sensitivity in pilot2: M0 = 5 and 10 equal; 30 worse).
- Messages with too little history (fewer than M0 = 10 earlier messages in the rule) get the **neutral radius 0.5** (cold start, D44). Every message still gets a radius; none is skipped.
- Session 1 (D45, decided Y): session 1 has 224 messages (3.8%) but holds 5.6% of answerable evidence items. Inside session 1 only, a message uses the earlier messages of the same session once `min_periods` exists (still causal). Sessions 2 onward follow the session-end rule. Messages before `min_periods` in session 1 get 0.5.

- Radius is **relative to the conversation**, not global. Each conversation's radius targets are normalised within that conversation, so a conversation's most overview message is near 1 and its most detailed is near 0.
- Less radius is the normal case: most messages in a task are detail. Training must not let the majority detail messages dominate: class-balanced sampling by radius bin, within each conversation, on train only.

### 2.1 Radius targets (DEFAULT decided by the user, D49)

Default radius = usefulness only (`A2_norm`, R-use; D49), with the session-end causal rule (D44, D45), the neutral 0.5 cold start (M0 = 10), and the sigmoid mapping (D41).

**Sigmoid parameters (v3.1, proposed):** `radius = sigmoid(z)`, i.e. a = 1 and b = 0. No fitted parameters beyond the length head. The pilot used exactly this. (Alternative a, b fitted on train is not used: it adds a fit with no clear target.)
Combinations (R-over, R-both, and the 15 combinations of D48) stay in the dev sweep and are reported as a table; they are not the claim.

### 2.1a Radius targets (variants, compared on dev)

| Variant | Target (train labels, per conversation) | Source column |
|---|---|---|
| R-use | usefulness later | `A2_norm` (already per conversation) |
| R-over | overview | `B_level` normalised within the conversation (`B2_pct` is global, not used). Dev-sweep only (D48) |
| R-loss (default candidate) | one head trained on both targets with UW-SO weights (loss-level combination, not a label average; note §16) | both |

- All variants use the same embedder, training budget, and seeds.
- The variant is chosen on **dev** only (Recall@100 and ρ on dev). It is then frozen. Test is run once with the chosen variant. The other variants are reported on test as a table (not as a claim), so the choice is visible.
- `B_level` is weak (67% of messages are level 1). Its results are reported with that caveat.

### 2.2 From training output to radius (no percentile)

- The length head predicts the target directly. Its output goes through a sigmoid, so it is always in (0, 1).
- No percentile or rank mapping is used. (Percentiles force a flat spread, which contradicts "most messages are detail".)
- At run time, the radius of a message is computed from its own output. It is **not** rescaled by any label. If a per-conversation rescale is used at inference, it uses only the messages before the probe time (the pool), never labels.

### 2.3 Scoring

- Retrieval score = direction match to the query + λ × radius, with λ chosen on dev (P3), then frozen.

- Stable-sphere parts (§5.1) are used for direction training only.

## 3. Definition of done (for the whole project)

All of these hold:
1. A public GitHub repo `thetatree` (package `thetatree/`, tests in `tests/`, no research notes) installs with `pip install .` and imports cleanly.
2. Every number in the paper comes from one Kaggle run of the pinned commit, saved under `results/`.
3. The rival test (T3) and the main tests (T1, T2) are run once on the held-out test split, with pass marks from §7.
4. Seed stability (T4) is run, with its margin measured on dev only.
5. Claims are limited to the highest gate that passed (publication law §5.1, §10.1).

## 4. Data (fixed)

Source: `datasets/thetatree-locomo-r-v2/` on `main` (v2).

| Item | Count / rule |
|---|---|
| Messages | 5,882 (train 3,486; dev 1,044; test 1,352) |
| Probes | 1,986: answerable 1,535, adversarial 446, no_evidence 5 |
| Answerable probes per split | train 1,029; dev 204; test 302 |
| Test conversations | conv-41, conv-47 (test). Dev: conv-30, conv-44. Train: conv-26, 42, 43, 48, 49, 50 |
| Labels used | `A2_norm` (age-free usefulness target, for training and for T2), `cited_by_questions`, `evidence_ids`, `evidence_ages` |
| Excluded | adversarial probes (category 5) from every recall number; they are counted and reported separately |
| Message text | NOT in the dataset. Fetched at run time from the original LoCoMo file (CC BY-NC 4.0). Not stored in Git |

Leakage rules:
- Radius training pairs and length targets come from train conversations only.
- Dev is used for every choice (budgets, score rule, seed margin). Test is run once per test.
- No label, gold flag, or evidence ID enters any model input or candidate pool (publication law §5.4).

### 4.1 Age bins (fixed now, from train + dev)

Oldest-evidence age, in messages. Edges: `[0, 100, 200, 300, 400, 600, inf)`.
Counts on train + dev answerable probes: 183, 169, 183, 253, 323, 122.
Counts on test answerable probes: 43, 51, 40, 42, 84, 42. Every bin has at least 40 probes.

These edges are chosen from train + dev quantiles only (decision D36, proposed). They are not changed after test is seen.

## 5. Methods compared (same pool, same word budget, D25, D29)

Each method returns an ordered list of message IDs from the same candidate pool. **Pool (v3.1, proposed):** the whole conversation, because LoCoMo probes are asked after the conversation ends; no probe-time slicing is done in this build. The pool is cut at the word budget `B` (greedy, in ranked order, stop at the first message that does not fit). Probe-time evaluation at intermediate times is out of scope and listed in §10.

| ID | Method | What it is | Uses LLM? |
|---|---|---|---|
| M0 | Recency | Newest messages first | no |
| M1 | Flat similarity | Frozen MiniLM-L6 cosine, top-k | no |
| M2 | Rival: NavTree-style leaves-only tree (D25) | Re-implemented from arXiv:2610.06902. Balanced segment tree over messages, deterministic. Internal nodes = routing only. Hybrid BM25 + dense frontier walk from top anchors. Only leaves emitted. Flat top-k tail fills the budget | no |
| M3 | ThetaTree (ours) | Direction from cosine on the sphere, radius from the frozen length map | no |
| M4 | Controls for T2 and T1 | age only, message length only, shuffled radius | no |

Budgets: `B` in words (whitespace split, D28). Grid: 50, 100, 200, 400 words. The grid is fixed in P2 and not extended after test.

Fair-baseline rules (publication law §5.3): same messages, same probes, same budget, same embedder for M1–M3, same metric code, same seeds where relevant. Any method with extra training says so.

### 5.1 Stable-sphere parts used (credit: Sleem et al., MIT repo `Ahmed-Sleem/stable-sphere-embeddings-`)

Only these, as decided by the user:
- PIP (pairwise inner-product disagreement) and the replay floor as a stability check on the trained embedder (P4).
- Matched-drift control: a frozen-encoder run whose drift from the base matches the trained encoder's drift (P6, extra control for T1).
- Temperature selector (`solve_temperature`, `select.py`) for the direction-pair training.
- Optional: `neff` as a price measure, only if time allows (P6).

Other parts of the stable-sphere work are not used.

### 5.2 Embedder and model sizes (D35, legit and fast)

- Embedder: `sentence-transformers/all-MiniLM-L6-v2` (22.7M parameters). Licence to be checked on the model card in P0 (expected Apache-2.0).
- Training: about 150 steps, batch 32, on one Kaggle T4 (minutes). Pairs from the 1,544 train pairs (train answerable probes with at least 2 evidence messages).
- Numeric tests (M0–M2, T1–T4) run on CPU with cached embeddings. Each Kaggle job capped below 30 minutes (`-t` flag).

## 6. Metrics (fixed before test, publication law §5.6)

- **Recall@B** (primary, T1): fraction of answerable probes where at least one evidence message is in the top-B words. Also report recall-all (all evidence inside the budget). Definitions follow LongMemEval's `recall_any` / `recall_all` (MIT, credit in ATTRIBUTIONS).
- **Spearman ρ(r, A2_norm)** (primary, T2): radius against the usefulness label on test messages.
- **Seed noise** (T4): spread of the Recall@B difference between two seeds.
- **Uncertainty**: percentile bootstrap, 1,000 resamples over probes, fixed seed, 95% CI. No p-values unless a valid paired test is documented.
- Adversarial probes: excluded from Recall and ρ. Reported as a count.
- Ties: stable sort by message index. Missing values: none allowed (the run fails).

## 7. Tests and pass marks

| Test | Question | Data | Pass mark | Status |
|---|---|---|---|---|
| T0 Mechanics (pytest, Actions) | Does the code keep its invariants? (budget never exceeded, leaves-only emission, pool parity, no label leak, determinism) | synthetic + dev | all pass | proposed |
| T1 Main 1: Recall@B | Does M3 find old evidence inside the budget? | test | reported with CI for all methods and B; main claim needs M3 > best of M0–M2 at the reported B | proposed |
| T2 Main 2: radius correlation | Does r track usefulness, beyond simple controls? | test | ρ(r, A2) beats best control (age, length, shuffled) by at least **0.05** (D35) | decided (D35) + v3.1 addition: partial ρ given log(words) must be > 0 with 95% CI excluding 0 |
| T2b Relativity | Within each conversation, does the radius rank match the label rank? Per-conversation Spearman, median and range | test | median > 0 for all conversations; a global scale is expected to fail on this | proposed (v3.1) |
| T2c Causality | Is the stored radius reproducible from messages written so far? | synthetic + dev | exact equality; adding later messages changes nothing stored | proposed (v3.1) |
| T2d Prior/threshold sensitivity | How much do results move with M0 in {5, 10, 30}? | dev | reported; M0 = 10 is fixed here | proposed (v3.1) |
| T2e Balance | Share of high-radius messages in the training sample | train | reported with and without class-balanced weights | proposed (v3.1) |
| T2f Combination sweep | Which combination wins on dev? | dev | reported (D48); the chosen default is usefulness only (D49) | done in pilot (D48), to be redone with real embedder |
| T3 Rival | Does M3 beat the best rival at the same budget? | test | M3 beats the best of M0–M2 by at least **3 points** of Recall@B at the same B (D35) | decided (D35) |
| T4 Seed stability | Do two seeds agree? | dev for margin, test for the run | two seeds' Recall@B differ by no more than the margin | margin rule decided (D35); value set on dev |

Seed margin rule (v3.1, replaces D36 wording): the radius model is trained twice on train with seeds 1 and 2. margin = 2 × |Recall@100 (M3, seed 1) − Recall@100 (M3, seed 2)| on **dev**, floor 0.01. Measured once before test; frozen then. (D36 used M1, which has no seed; this is corrected here.)

Pass/fail is reported as a number with its CI. No test is "passed" by eye.

## 8. Code and Kaggle (D26, D31, D32, D33, D34)

- Public repo `thetatree` under the user's account, MIT (D39). Package `thetatree/`, tests in `tests/`, no internal docs, no dates or session labels (GitHub upload law).
- Kaggle: one notebook cell does `pip install git+https://github.com/<owner>/thetatree@<commit>`, then imports `thetatree` and runs the test runner, which prints every number. Only the parameter block at the top is edited (budget grid, seeds, which tests).
- Internet on for the run is required. Verify on the first run. Fallback: bundle the code as a Kaggle dataset (D26 option B).
- Results: saved to `results/kaggle/<test>.json` and `results/kaggle/<test>.md` with commit hash, package version, seeds, GPU, and runtime.
- Kaggle smoke test already passed (D33): 2× T4, CUDA, torch works.

## 9. Gates (publication law §5.7)

- **G0 Mechanics**: T0 passes. GO to P1.
- **G1 Dev**: M3 beats M1 on dev Recall@100 by more than the seed margin, or the result is a no-go for the claim. NO-GO/PIVOT: report the flat-similarity result and drop the radius claim. NEXT: test run.
- **G2 Test**: T1–T3 run once. The claim is limited to what passes.
- **G3 Seed**: T4 run once. Reported either way.

## 10. Not in scope

- LLM readers or judges (D17: numeric recall only).
- RAPTOR with LLM summaries (needs an LLM, so out).
- Knowledge-update data (D21).
- BEAM or LongMemEval runs (D5 said later; not in this build).
- Any claim on general retrieval quality beyond LoCoMo.

## 11. Open items

- (closed) D40: radius target variant (R-use, R-over, R-both): choose on dev in P5; the user is asked to confirm the default (R-use recommended).
- **OPEN D41**: output mapping. Recommended: sigmoid of the length head (no percentile). Awaiting user yes.
- Repo: public `thetatree`, MIT (D39, decided).
- Score rule M3: `score = cos(query, message) + λ · radius`, λ on dev (P3), then frozen (D35 pass marks apply to this rule).

## 12. Items still needing a decision before the build (v3.1)

1. **Test contamination (D50, needs user decision).** The held-out test split (conv-41, conv-47; 302 answerable probes) was read in the pilot, and again for the sweep (D48) and the winner check. The planned P6 test is therefore no longer a first look. Options:
   - (a) Keep the test as the main claim, and state the second look in the paper (weaker).
   - (b) Use grouped cross-validation over all 10 conversations (leave-two-conversations-out, 5 folds) as the main evidence, with the rule fixed here; the old test stays as a reported second look. Stronger, a few more runs.
   - Recommendation: (b).
2. **Pass mark for T2 with the length confound (proposed in §7).** Pilot: partial ρ given log length on test = 0.24 (usefulness head) — positive; CI to be measured in P6.
3. **Pool and probe time (proposed in §5).** Whole conversation, probes after the end. Intermediate probe times are not tested.
4. **M2 rival (NavTree-style) spec.** Must be fixed before P3: leaves = messages in session order; balanced binary tree; anchors = top-K leaves by dense+BM25; Steiner mask of root-to-anchor paths; hybrid frontier walk; emit leaves only; fill the rest with a flat top-k tail. K and mixing weight set on dev.

Everything else in v3.1 is decided (see D36–D49).

