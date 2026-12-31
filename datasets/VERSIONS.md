# ThetaTree datasets: all versions (kept in the repo, for anyone to use)

Plain language. Each dataset is derived from LoCoMo (Maharana et al., ACL 2024, CC BY-NC 4.0). The message text is NOT in these folders; fetch LoCoMo with `bash scripts/fetch_datasets.sh locomo`.

| Folder | Version | What it is | Status | Used for |
|---|---|---|---|---|
| `thetatree-locomo-r/` | v1.0 | Index only: `messages.csv` (message list, count per conversation), `split.csv` (approved split), `probes.csv` (question list). The v1 labels and worksheets were removed (round 8 cleanup). | Index files kept; used by the live code. | Message index and split for v4. |
| `thetatree-locomo-r-v2/` | v2 | v1 with the age bias fixed in A and B rescaled to a percentile. | REMOVED from the repo (round 8 cleanup). Old. Still in git history before the cleanup commit. | None. |
| `thetatree-locomo-r-v3/` | v3 (dynamic, context rule) | Dynamic r(i, t) from a labelling agent under the context rule. | REMOVED from the repo (round 8 cleanup): labels not usable (round 7 decision: start again). Still in git history before the cleanup commit. | None. |

Split of conversations (used by all versions): train conv-26, 42, 43, 48, 49, 50; dev conv-30, 44; test conv-41, 47 (approved by the user).

Rule: a new version is added as a new folder. Old folders are not edited; old versions that are no longer needed are removed from the working tree (git history keeps them).
| `thetatree-locomo-r-v4/` | v4 (usefulness) | Score 0 to 10 for each message at each step: how useful it is for the next message (one message ahead). All old messages re-scored every step. Labels are the ground truth. | In progress (labelling restarts with PROMPT_DATASET_V4_USEFULNESS.md). | The new model (round 7). |
