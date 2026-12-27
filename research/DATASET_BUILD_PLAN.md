# Plan: r-labelled dataset (v1) — proposal, not yet approved

Status: proposal. Written after the user's request on the two-agent workflow.

## 1. Goal
Publish a dataset where every message in a conversation has:
- **A. Future usefulness** (evidence-based, from probe evidence labels, distance-weighted with w(d) increasing in d).
- **B. Overview-ness** (label-free, a fixed formula).
Plus the split, schema, datacard, and a reproducible build script.

## 2. What changes from the user's proposal (and why)

| Proposal | Change | Reason |
|---|---|---|
| Agent reads the prompt before each score | Agent reads the spec **once per batch**; the scoring code is the source of truth | Re-reading per message is slow and causes drift. Two scores by hand for thousands of messages will not be consistent. |
| Agent gives scores by hand | **A and B are computed by a script.** The agent writes it, runs it, and audits a sample | A is a deterministic function of the evidence labels. B is a fixed formula. Both are reproducible. |
| Dataset "online for people" | Publish **derived labels + build script**, not raw data | Raw data stays under its own licence. Derived labels + code are the contribution. |
| One LLM agent does everything | Split roles: **builder** (script + run) and **auditor** (checks sample, writes datacard) | The auditor catches the builder's mistakes. |

## 3. Scope for v1
- **Dataset: LoCoMo only** (10 conversations, 1,986 questions, ~7 MB, evidence labels per turn). Already downloaded and tested.
- **Not in v1:** LongMemEval (HuggingFace, blocked here; needs a Kaggle run) and BEAM (692 MB; too big for git). Add them in v2, using the same script.

## 4. Score definitions (to be fixed in the spec before the build)
- **A:** `A_i = Σ_q [i ∈ evidence(q)] · w(d_iq) / Σ_q w(d_iq)`, with `w(d) = d` (increasing in distance), normalized to [0, 1].
- **B:** one variant, chosen before the build. Candidate: B1 (mean cosine to k nearest neighbours in the same conversation, with a fixed embedder and k). Also add B2 (session-summary flag) as a tie-breaker. The formula must be frozen and its version written in every row.

## 5. Splits (to avoid leakage)
- Split **by conversation**, not by question: 6 train / 2 dev / 2 test.
- Test conversations are not touched until the method is frozen.
- r is only fit on train. Dev is for tuning. Test is for the final number.

## 6. Controls to ship with the dataset
- Recency-only score (age rank).
- Shuffled A and B (same values, random assignment).
- Length-only score.

## 7. Validation (the auditor runs these; the build fails if any fail)
- Row count = total messages in all conversations.
- A and B are in [0, 1]; no NaN.
- A = 0 for messages not in any evidence set.
- Every evidence dia_id resolves to an existing message.
- Re-running the build gives an identical file (hash match).
- Audit sample: 200 random rows, checked by hand against the formula and the evidence.

## 8. Git and publishing rules
- Branch: the **same** branch for both agents unless we agree otherwise. Two agents pushing to one branch will conflict, so assign file ownership: builder owns `scripts/build_r_labels.py` and `data/derived/`; auditor owns `research/DATASET_CARD.md`.
- Commit and push after each stage: schema done, script done, build done, audit done.
- Raw data stays in `data/` (gitignored). Derived labels are committed only if they are small (LoCoMo labels are small).
- Datacard: source, licence (check LoCoMo's terms), schema, version, build script hash, known limits.

## 9. Prompt structure (what the builder's prompt will contain)
0. Role, goal, and what "done" means.
1. Read first: `DECISIONS.md`, `DATASETS.md`, `R_CRITERIA_OPTIONS.md`, this plan. Stop and ask if the spec is ambiguous.
2. Inputs: exact file paths, the dataset version, and the branch.
3. Output schema: exact column names, types, and ranges.
4. Score A: formula, w(d), normalization, edge cases (no probes, probes before the message).
5. Score B: exact formula, embedder name and version, k, and the rule for ties.
6. Edge cases: empty turns, system or greeting lines, abstention questions (no evidence), messages with no embedding.
7. Steps with checkpoints: download → parse → build messages → compute A → compute B → validate → write → commit → push.
8. Validation checks (section 7) and the report format.
9. Forbidden actions: do not change the formula during the run; do not use the test split for tuning; do not commit raw data; do not score by hand.
10. Git rules (section 8).

## 10. Decisions needed
1. Approve LoCoMo-only v1?
2. Approve the split (6/2/2 by conversation)?
3. Pick B's variant (B1, B2, or both)?
4. Two agents on one branch, or one branch each?
