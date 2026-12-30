# Readiness audit: round 4 (dataset v3 + shifting scorer + Mamba + two training runs)
Date: 2026-12-30. Verdict: NOT READY. Plain language. Each item says what is missing and who must act.

## A. Decisions the user must make (blocking)
A1. **Which radius update rule governs the new model?**
   - Decided earlier (DECISIONS D44, D45): radius refreshed at session end; session 1 uses earlier messages of the same session.
   - Round-4 instruction (user): every new message updates ALL earlier r values (per message, causal).
   - Conflict. Recommendation: per-message shift for the new model (latest instruction); keep the session-end rule as a comparator arm. Needs user yes.
A2. **Which label does the new model train on?**
   - D49 (decided): default target = usefulness A (citation count). A is also the test label, so training on it is circular.
   - Round-4 plan: train on the new blind r labels (dataset v3); A stays only as the test target.
   - Needs user yes; D49 must be superseded in writing.
A3. **Layer question (not yet asked).** The round-4 design removes MiniLM's top transformer layer (layer 6) and fine-tunes "the top layer" in run 2. Both cannot hold: if layer 6 is removed, there is no top layer to fine-tune. The round-3 instruction ("remove the MiniLM output layer") meant the masked-word output head, which the code already removes. Options: (a) remove only the output head, keep all 6 layers; fine-tune layer 6 in run 2. (b) remove layer 6 and fine-tune layer 5. Needs user choice.
A4. **Pass margin.** Contract uses 0.05 over the best control (D35). The independent label only reaches about 0.55 correlation with ridge. Still unanswered from earlier. Needs user yes or a new number, set before the run.
A5. **Stale open items** in DECISIONS.md: D15, D16, D17, D19 (attribution for reused MIT code, needed before publish), D21, D27 (length-to-radius mapping; D41/D46 imply it is settled, confirm). Mark each decided or dropped.

## B. Dataset v3 (labels)
- Prompt: `research/PROMPT_DATASET_R_V3.md` on main (PR #6). Helper scripts on main.
- Labels: 0 of 5,882 done. Agent stopped at setup because his clone was on another branch. Fix: he merges origin/main on `arena/3972b9d1-thetatree` (snippet given to user).
- Not yet done: agreement check between v3 labels and v1 B labels (report it as label reliability); the second pass result per conversation.
- Known limit: one labeller (the agent) under one rubric. Labels are fixed per message, so the training target does not change over time.

## C. Code not built yet
C1. Causal shifting scorer (per message, updates all earlier r). Not built. Existing `thetatree/m3.py` `zsig` uses the WHOLE conversation (non-causal). It is only used for controls and test helpers. The new model must not use it. `thetatree/radius.py` has the session-end rule. `thetatree/scorer.py` has `causal_percentile` (prefix-based) only.
C2. Mamba-style selective state-space block (pure PyTorch, state 16, width 64). Not built. GRU baseline exists (`scorer.py build_gru`).
C3. Single merged model: MiniLM layers (per A3) + new block, trained end to end. Not built.
C4. Run 1: encoder frozen. Run 2: top layer fine-tuned with a small learning rate (about 10 times smaller than the head). Not built. Needs GPU (allowed by the user).
C5. Metrics: F1 is NOT computed by the code. Only derived by hand (results/metrics_v3). Add F1 at the cut and best-threshold F1, plus the rest of the list (AUC, average precision, accuracy, balanced accuracy, precision, recall, correlations with A2 and B2, partial correlation given length, train/test gap, seed SD).
C6. Retrieval metrics (Recall@budget, nDCG@k, MRR) are a separate round. Not part of this round.

## D. Tests not written
- Causality: the output at step T equals the output of a run that stops at T (no future input changes it).
- No label leak: the label columns (A, r) never enter the model inputs.
- Shift rule: each step recomputes all earlier scores from the messages so far (exact check on a short example).
- Mamba block: shapes, causal (future input does not change earlier output), deterministic with a fixed seed.
- F1 and best-threshold F1: known small examples.

## E. Kaggle
- Round-3 workflows exist (`kaggle-scorer.yml`, `kaggle/scorer_arch/`). No kernel or workflow yet for the round-4 model (two arms, SMOKE then FULL).
- Cell rules (user): one cell, imports the package and tests, parameters only at the top, SMOKE first, check SMOKE output, then FULL.
- Leftover Kaggle kernel from cancelled run 52851728496: not verified (step 1 of the earlier plan).

## F. Records (must be kept current)
- `research/USER_STYLE_AND_DECISIONS.md`: round-4 user statements are NOT yet added (accuracy meaning, per-message shift, layer removal, time order, Mamba, two runs, GPU allowed, metrics from top papers, plain language, save every decision).
- `results/ALL_NUMBERS.md`: no round-4 numbers yet. The round-4 SMOKE scorer numbers are only in the notes; add them. The cut F1 derivation is in `results/metrics_v3/`.
- Papers and searches: recorded in `research/SCORER_V2_DESIGN.md` §5 and `research/DATASET_CHECK_ROUND4.md`. Keep them there.

## G. Training cycle, in order (nothing may be skipped)
1. User decides A1–A5.
2. Agent merges origin/main and labels all 10 conversations (dataset v3). Checks, agreement with v1 B, PR and merge.
3. Build the code: causal shift scorer, Mamba block, GRU baseline, ridge and length controls, F1 metric, models saved to models/.
4. Write tests (section D). Run locally on CPU. All must pass.
5. Kaggle SMOKE: run 1 (frozen) and run 2 (fine-tune top layer). Check output.
6. Kaggle FULL: five grouped folds (contract §13.2), five seeds for neural arms, paired bootstrap over conversations, nested selection inside each training pool.
7. Save heads and results to repo (`models/`, `results/`), update ALL_NUMBERS and USER_STYLE.
8. Pass or fail against the agreed rules (A4), stated plainly with the numbers and the accuracy meaning.
9. Final report to the user.

## H. What is already done (checked)
- Gbm, transformer, gnn scorers were already tested in the round-3 bake-off (`research/ARCH_BAKEOFF_RESULTS.md`). Step 6 of the old plan is covered; the bake-off's transformer size was picked after one look at held-out F1 (disclose).
- Cut F1 derived for round 3 (`results/metrics_v3/`).
- Design, dataset check, decision on step targets (`research/DECISION_STEP_TARGETS_V3.md`).
- Dataset v3 prompt, helper scripts, merge via PR #6.
