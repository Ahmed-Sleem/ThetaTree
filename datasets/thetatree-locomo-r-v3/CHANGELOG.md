# Changelog — v3 (dynamic)

## v3.0 — complete dynamic r(i, t) dataset (2026-12-30)

### Added
- Full dynamic labelling of all 10 LoCoMo conversations (5,882 messages) under approved rubric `research/RUBRIC_R1.md` and `research/VISION_V4_SPEC.md`:
  - `labels/CONV_new_r.csv` (arrival score 0–10, topic, reason, notes) for all 10 conversations.
  - `labels/CONV_updates.csv` (1,912 later changes with reasons) for all 10 conversations.
  - `trajectories/CONV_r_by_step.csv.gz` (1,795,513 carry-forward (step, message) values) for all 10 conversations.
- `README.md` (files, columns, rebuild, limits), `research/R_V3_DYNAMIC_REPORT.md` (full labelling report).

### Design (what changed from v1/v2)
- Scores are dynamic: r(i, t) changes as new context arrives (up 1,424, down 224, same 264 across update rows; 1,648 real value changes). v1/v2 assign one fixed score per message.
- Scale is 0–10 and relative within each conversation (v1 score B was 1–5; v2 rescaled the same fixed judgements to a percentile).
- Context for each judgement: last 20 messages plus up to 10 earlier messages kept on the labeller's live-topic list. Only those earlier messages may be updated.
- No citation counts, questions, or evidence lists used anywhere in v3 labels.
- v1 and v2 folders untouched.

### Per-conversation commits (in completion order)
| Commit | Conversation | Split | Steps | Updates | Up / Down / Same | Blind recheck (commit) |
|---|---|---|---:|---:|---|---|
| `d0eda85` | conv-26 | train | 419 | 215 | 181 / 24 / 10 | 17 of 17 |
| `6c814a0` | conv-42 | train | 629 | 283 | 238 / 31 / 14 | 12 of 25 (see note) |
| `3445ea3` | conv-43 | train | 680 | 270 | 197 / 31 / 42 | 28 of 28 |
| `928210b` | conv-48 | train | 681 | 287 | 200 / 42 / 45 | 28 of 28 |
| `728009a` | conv-49 | train | 509 | 193 | 137 / 34 / 22 | 21 of 21 |
| `b303956` | conv-50 | train | 568 | 151 | 95 / 26 / 30 | 23 of 23 |
| `49c9493` | conv-30 | dev | 369 | 79 | 54 / 12 / 13 | 15 of 15 |
| `6b61eb3` | conv-44 | dev | 675 | 107 | 73 / 15 / 19 | 27 of 27 |
| `c83dc75` | conv-41 | test | 663 | 97 | 60 / 7 / 30 | 23 of 27 |
| `e7b6460` | conv-47 | test | 689 | 230 | 189 / 2 / 39 | 28 of 28 |

Corrected blind recheck total: **230 of 240 (95.8%)**. `UNSURE` count: 0 in every conversation. All 10 conversations pass `scripts/check_topic_r.py`.

### Known issues and corrections
- **conv-42 recheck discrepancy:** commit `6c814a0` recorded `12 of 25` from a first recheck pass. A later blind audit produced 26 rows (steps 0–625) with agreement `20 of 26` (mismatches at 50, 125, 175, 225, 325, 350). No arrival labels were changed in either pass; the true agreement is 20 of 26. Include this when quoting recheck numbers.
- **conv-41 recheck fixes:** two clear rubric mistakes were corrected after blind recheck (step 25: 3 → 4; step 175: 4 → 2, boundary rule). Remaining 4 differences are within-band judgement calls; agreement 23 of 27.
- **Invalid updates removed during labelling:** self/future updates were deleted as flagged by `check_topic_r.py` (no label values changed). conv-30 steps 313–319 had a reused topic id and were rewritten.
- **Earlier stop report:** `research/SCORING_ISSUES_V3.md` (commit `b54f3d5`) recorded a setup stop for branch mismatch and missing helper scripts. Resolved by the user's BRANCH OVERRIDE and PR #6 / PR #8 (`eff6b30`); labelling then ran on `arena/3972b9d1-thetatree` as instructed. The report is left untouched as historical record.

### Checks
```bash
for c in conv-26 conv-30 conv-41 conv-42 conv-43 conv-44 conv-47 conv-48 conv-49 conv-50; do
  python3 scripts/check_topic_r.py "$c"
done
```
All 10 print `ALL CHECKS PASSED`.
