# ThetaTree datasets: all versions (kept in the repo, for anyone to use)

Plain language. Each dataset is derived from LoCoMo (Maharana et al., ACL 2024, CC BY-NC 4.0). The message text is NOT in these folders; fetch LoCoMo with `bash scripts/fetch_datasets.sh locomo`.

| Folder | Version | What it is | Status | Used for |
|---|---|---|---|---|
| `thetatree-locomo-r/` | v1.0 | Index only: `messages.csv` (message list, count per conversation), `split.csv` (approved split), `probes.csv` (question list). The v1 labels and worksheets were removed (round 8 cleanup). | Index files kept; used by the live code. | Message index and split for v4. |
| `thetatree-locomo-r-v2/` | v2 | v1 with the age bias fixed in A and B rescaled to a percentile. | REMOVED from the repo (round 8 cleanup). Still in git history before the cleanup commit `f816233`. | None. |
| `thetatree-locomo-r-v3/` | v3 (dynamic, context rule) | Dynamic r(i, t) under the context rule. | REMOVED from the repo (round 8 cleanup). Labels not usable (round 7 decision: start again). Still in git history before `f816233`. | None. |
| `thetatree-locomo-r-v4/` | v4 (usefulness) | Score 0 to 10 for each message at each step: how useful it is for the next message (one message ahead). All old messages re-scored every step. | LABELS WRITTEN, NOT ACCEPTED (round 8 review). The labeller's README describes a fixed topic-and-distance rubric, which does not match the prompt (judge each step by reading message t+1). Do not use for training until the labels are redone or the user decides. | Planned for the new model (VISION_V4_SPEC.md). |

Split of conversations (used by all versions): train conv-26, 42, 43, 48, 49, 50; dev conv-30, 44; test conv-41, 47 (approved by the user).

Rule: a new version is added as a new folder. Old folders are not edited. Old versions that are no longer needed are removed from the working tree (git history keeps them). Each folder has a README (what, how, limits) and a CHANGELOG.
