# ThetaTree datasets: all versions (kept in the repo, for anyone to use)

Plain language. Each dataset is derived from LoCoMo (Maharana et al., ACL 2024, CC BY-NC 4.0). The message text is NOT in these folders; fetch LoCoMo with `bash scripts/fetch_datasets.sh locomo`.

| Folder | Version | What it is | Status | Used for |
|---|---|---|---|---|
| `thetatree-locomo-r/` | v1.0 | One fixed label per message: citation-based score A (citation count, age-adjusted) and a hand-judged overview score B (rubric R1, levels 1 to 5). | Kept unchanged. Historical. | Round 3 scorer tests. Not used for the new model. |
| `thetatree-locomo-r-v2/` | v2 | v1 with the age bias fixed in A and B rescaled to a percentile. | Kept unchanged. Historical. | Round 3 tests. Not used for the new model. |
| `thetatree-locomo-r-v3/` | v3 (dynamic, context rule) | SUPERSEDED (round 7): history only. The context rule is removed. Dynamic r(i, t) from a labelling agent: a score 0 to 10 per message at arrival, then changes at later steps, with reasons. Full history as compressed files in `trajectories/`. Complete under the old context rule, 10 conversations, 5,882 steps, 1,795,513 history values. | SUPERSEDED (round 7, history only): complete, kept for the record; the new model does not use the context rule. | Historical. Not used for the new model. |
| `thetatree-locomo-r-v4/` | v4 (usefulness) | Score 0 to 10 for each message at each step: how useful it is for the next message (one message ahead). All old messages re-scored every step. Labels are the ground truth. | **Complete** (2026-12-30): all 10 conversations labelled, final PASS, trajectories written; see `thetatree-locomo-r-v4/README.md` and `CHANGELOG.md`. | The new model (round 7). |

Split of conversations (used by all versions): train conv-26, 42, 43, 48, 49, 50; dev conv-30, 44; test conv-41, 47 (approved by the user).

Rule: a new version is added as a new folder. Old folders are never edited. Each folder has a README (what, how, limits) and a CHANGELOG.

| `thetatree-locomo-r-v4/` | v4 (usefulness) | Score 0 to 10 for each message at each step: how useful it is for the next message (one message ahead). All old messages re-scored every step. Labels are the ground truth. | In progress (labelling restarts with PROMPT_DATASET_V4_USEFULNESS.md). | The new model (round 7). |
