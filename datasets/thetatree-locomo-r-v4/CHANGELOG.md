# Changelog: dataset v4 (dependency labels, sparse, D64)

One entry per conversation finished, newest last.

Round 8 reset: the rule-based labels (PR #11) and the round-8 label sets (PR #13) were removed. They are rejected. Everything below starts from zero under D64.

## conv-26
- Relabelled R (usefulness-by-step) under D64 sparse method: per step `t`, read message `t+1` only; grep for candidates in earlier messages; score real dependencies 1-10 with two exact quotes; everything else 0.
- 419 messages, 418 steps; 421 label rows covering 415 steps with references (a few steps have no real dependency → left without a row).
- Codes: ANSWERS 158, REFERS_BACK 113, CONTINUES 148, NAMES_FACT 2.
- Score distribution: 3:11, 7:26, 8:132, 9:157, 10:95 (no 1-2, 4-6; healthy spread).
- 5 distinct offsets; top-score share 0.373.
- Blind recheck: 10 random steps, 100% agreement.
- Checker: PASS. Trajectory written to `trajectories/conv-26_r_by_step.csv.gz`.
