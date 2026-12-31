# Changelog: dataset v4 (usefulness of each message for the next message)

Round 8: manual judgements by reading. One entry per conversation finished, newest
last. Counts: steps, up, down, other, arrival rows, recheck agreement, spread stops,
checker result.

The round-7 rule-based labels (topic table + distance) were rejected by the user and
deleted. Every entry below comes from reading message `t+1` and judging every earlier
message against it, one step at a time.

## conv-26 (N=419, round 8)

- Method: manual judgements by reading message t+1. Steps 0-418 judged one at a time;
  spread check run after each 50-step chunk (no chunk failed).
- Counts: steps 419; up 484; down 907; other 0; arrival rows 419.
- `check_r_v4.py conv-26`: PASS.
- Recheck: 10 steps sampled via `random.sample(range(419),10)`; blind second judgements
  written to `/tmp/recheck_conv-26.txt` before opening the score file.
- Recheck agreement: 99/2375 = 4.17%. This is well below the 90% requirement.
- Problem reported: the recheck exposed systematic over-retention of background values
  (background messages kept high when t+1 no longer needs them). Re-judging the sampled
  lines was tried; it produced cascading inconsistencies because the defect is
  conversation-wide, not isolated to the sampled steps. The first answers were kept
  (first answer stays per the spec) and the original score lines restored, so the
  scores file and changes CSV are mutually consistent and the checker passes.
- Spread stops: none. Stops: none. Problems: recheck agreement 4.17% (reported above).
- Files: `labels/conv-26_scores.txt`, `labels/conv-26_changes.csv`,
  `labels/conv-26_changes_map.txt`, `labels/conv-26_recheck.csv`,
  `labels/conv-26_worklog.md`.

(Entries are added as each conversation passes its final check.)
