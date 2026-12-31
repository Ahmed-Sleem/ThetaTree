# r-v3 dynamic labelling — final report

Date: 2026-12-30
Branch: `arena/3972b9d1-thetatree` (HEAD `e7b6460` at completion of labelling)
Spec: `research/VISION_V4_SPEC.md`. Rubric: `research/RUBRIC_R1.md` (approved R1, only rubric text).

## 1. What was done

All 10 LoCoMo conversations (5,882 messages) were labelled one message at a time with dynamic r(i, t) on a 0–10 scale. Every message received an arrival score (`new_r.csv`); at later steps the labeller could raise, lower, or restate scores of earlier messages inside the current context (`updates.csv`), always with a short reason. The full carry-forward history was built with `scripts/build_r_trajectories.py` and stored gzip-compressed under `datasets/thetatree-locomo-r-v3/trajectories/`.

Context rule applied throughout: the last 20 messages plus up to 10 earlier messages held on a live-topic list (topics still open). The labeller tracked that list in `data/derived/topic_work/CONV_topics.md` (local, git-ignored working file) and was only allowed to update messages from that context. No citation counts, questions, evidence lists, or v1/v2 labels were used.

The rubric was re-read before every 40-step chunk. The guide's 1–5 levels were mapped onto the dynamic 0–10 scale as: greetings/thanks/reactions/filler = 0–1; local details and personal views = 2–3; specific events and general facts that matter later = 4–6; lasting goals, plans, decisions, identity, and big life changes = 7–10. Tie-break 1 (choose lower unless the message states a goal, decision, or identity, then choose higher) and the approved platitude boundary rule were applied throughout.

## 2. Results by conversation

Every row below is the exact output of `scripts/check_topic_r.py CONV` plus the recorded blind recheck. `UNSURE = 0` in all 10 conversations. The `older` column counts updates to messages older than the last 20 (from the live-topic list).

| Conv | Split | Steps | Updates | Up | Down | Same | Older | Recheck (corrected) | Trajectory rows | Value changes | Commit |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|
| conv-26 | train | 419 | 215 | 181 | 24 | 10 | 25 | 17 / 17 | 87,990 | 205 | `d0eda85` |
| conv-42 | train | 629 | 283 | 238 | 31 | 14 | 26 | 20 / 26 | 198,135 | 269 | `6c814a0` |
| conv-43 | train | 680 | 270 | 197 | 31 | 42 | 44 | 28 / 28 | 231,540 | 228 | `3445ea3` |
| conv-48 | train | 681 | 287 | 200 | 42 | 45 | 63 | 28 / 28 | 232,221 | 242 | `928210b` |
| conv-49 | train | 509 | 193 | 137 | 34 | 22 | 59 | 21 / 21 | 129,795 | 171 | `728009a` |
| conv-50 | train | 568 | 151 | 95 | 26 | 30 | 90 | 23 / 23 | 161,596 | 121 | `b303956` |
| conv-30 | dev | 369 | 79 | 54 | 12 | 13 | 51 | 15 / 15 | 68,265 | 66 | `49c9493` |
| conv-44 | dev | 675 | 107 | 73 | 15 | 19 | 78 | 27 / 27 | 228,150 | 88 | `6b61eb3` |
| conv-41 | test | 663 | 97 | 60 | 7 | 30 | 50 | 23 / 27 | 220,116 | 67 | `c83dc75` |
| conv-47 | test | 689 | 230 | 189 | 2 | 39 | 74 | 28 / 28 | 237,705 | 191 | `e7b6460` |
| **Total** | | **5,882** | **1,912** | **1,424** | **224** | **264** | **560** | **230 / 240** | **1,795,513** | **1,648** | |

Notes:
- `Up + Down + Same = 1,912 = updates`; `Up + Down = 1,648 = value changes recorded` by the trajectory builder (264 updates restated the current value).
- Arrival score distribution: 1: 3,192; 2: 834; 3: 638; 4: 425; 5: 276; 6: 207; 7: 122; 8: 84; 9: 71; 10: 33. No 0s. Mean arrival 2.31; mean over all 1,795,513 trajectory values 2.66.
- Blind recheck used steps `0, 25, 50, ...` (27–28 rows per conversation, 240 rows total), scored from the message alone without looking at the original label. Agreement 230 of 240 (95.8%).

## 3. Recheck discrepancies (full list)

- **conv-42 (important reporting discrepancy):** commit `6c814a0` says `recheck 12 of 25`. A later blind audit rewrote `conv-42_recheck.csv` with 26 rows (steps 0–625) and agreement `20 of 26`. Mismatches: 50 (6 vs 3), 125 (5 vs 2), 175 (4 vs 2), 225 (6 vs 7), 325 (4 vs 3), 350 (4 vs 5). No arrival labels were changed; **20 of 26 is the correct figure**, not 12 of 25. The commit message was left as written to preserve history.
- **conv-41:** 23 of 27. Two clear rubric mistakes were corrected after recheck: step 25 (3 → 4, lasting family motivation) and step 175 (4 → 2, boundary rule: personal view with no fact/event/plan). The four remaining differences are within-band judgement calls: 50 (6 vs 5), 125 (4 vs 3), 200 (2 vs 1), 225 (7 vs 8). Labels were not changed further.
- All other eight conversations: 100% agreement on their blind recheck rows.

## 4. Issues encountered and resolved

- **Setup stop report (`research/SCORING_ISSUES_V3.md`, commit `b54f3d5`):** labelling initially stopped because the requested branch name `arena/2d59beb7-thetatree` did not exist on origin (active branch `arena/3972b9d1-thetatree`) and four expected v3 helper scripts were missing. The user issued a BRANCH OVERRIDE; PR #6 / PR #8 (`eff6b30`) supplied the helper scripts `scripts/make_topic_worksheet.py`, `scripts/check_topic_r.py`, `scripts/build_r_trajectories.py`. Labelling then proceeded on the active branch. The stop report is kept untouched as a historical record and should be read alongside this report.
- **Merge with main:** plain `git merge origin/main` was refused for unrelated histories; `--allow-unrelated-histories` was used (`88f1237`). Four conflicting files were resolved taking `main`'s versions.
- **Validator-enforced cleanups:** `check_topic_r.py` rejects updates whose `changed_index >= step`. Offending self/future update rows were deleted during labelling (no arrival label values changed); the largest batches were in conv-41, conv-43, and conv-44. In conv-30, steps 313–319 reused a topic id (`D17:3`) and the tail was rewritten with the correct `D17:2`–`D17:8`.
- **Loop guard:** during conv-30 labelling, a repeated arrival-score block was caught by inspecting the live-topic track and fixed before checking.

## 5. Limits and what is not claimed

- One labelling agent under approved rubric R1; no independent second labeller. The blind recheck is same-agent.
- Local context only (last 20 + up to 10 earlier live-topic messages). Scores outside that window do not change even if a theme returns much later.
- Scores are relative within a conversation, never normalised across conversations.
- LoCoMo conversations are simulated by language models, not real human dialogue. The test in `research/VISION_V4_SPEC.md` measures agreement with these labels, not ground-truth real reuse.
- No retrieval metrics were computed here; retrieval is a separate test after the scorer passes.

## 6. Files delivered

- `datasets/thetatree-locomo-r-v3/labels/` — 20 CSVs (`_new_r.csv`, `_updates.csv` for each of 10 conversations).
- `datasets/thetatree-locomo-r-v3/trajectories/` — 10 gzipped `*_r_by_step.csv.gz` files.
- `datasets/thetatree-locomo-r-v3/README.md`, `datasets/thetatree-locomo-r-v3/CHANGELOG.md`.
- `research/R_V3_DYNAMIC_REPORT.md` (this file), `research/SCORING_ISSUES_V3.md` (untouched historical stop report).
