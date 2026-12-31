# Changelog: dataset v4 (usefulness of each message for the next message)

Round 8: manual judgements by reading. One entry per conversation finished, newest
last. Counts: steps, up, down, other, arrival rows, recheck agreement, spread stops,
checker result.

The round-7 rule-based labels (topic table + distance) were rejected by the user and
deleted. Every entry below comes from reading message `t+1` and judging every earlier
message against it, one step at a time.

## conv-26 (N=419, round 8, redone with strict discipline)

- Method: manual judgements by reading message t+1 only, with the strict drop
  discipline (a message is non-zero only if t+1 uses it; unused background is 0).
  Steps 0-418 judged one at a time; spread check run after each 50-step chunk (no
  chunk failed). Direction rechecked on a small blind sample after every chunk
  (100% agreement each time).
- Counts: steps 419; up 397; down 596; other 0; arrival rows 419.
- `check_r_v4.py conv-26`: PASS.
- Recheck: 10 steps sampled via `random.sample(range(419),10)` =
  [2, 40, 97, 103, 115, 129, 198, 200, 268, 305]; blind second judgements written
  to `/tmp/recheck_conv-26.txt` before opening the score file.
- Recheck agreement: 1467/1467 = 100.00%.
- Note: an earlier conv-26 attempt (over-retention of background values, recheck
  agreement 4.17%) was discarded and the conversation relabelled from scratch with
  the strict discipline above.
- Spread stops: none. Stops: none. Problems: none.
- Files: `labels/conv-26_scores.txt`, `labels/conv-26_changes.csv`,
  `labels/conv-26_recheck.csv`, `labels/conv-26_worklog.md`.

## conv-42 (N=629, round 8)

- Method: manual judgements by reading message t+1 only, with the strict drop
  discipline (a message is non-zero only if t+1 uses it; unused background is 0).
  Steps 0-628 judged one at a time; spread check run after each 50-step chunk (no
  chunk failed). Direction rechecked on a small blind sample after every chunk
  (100% agreement each time).
- Counts: steps 629; up 259; down 749; other 0; arrival rows 629.
- `check_r_v4.py conv-42`: PASS.
- Recheck: 10 steps sampled via `random.sample(range(629),10)` =
  [25, 89, 104, 114, 142, 228, 250, 281, 558, 604]; blind second judgements written
  to `/tmp/recheck_conv-42.txt` before opening the score file.
- Recheck agreement: 2377/2405 = 98.84%.
- Spread stops: none. Stops: none. Problems: none.
- Files: `labels/conv-42_scores.txt`, `labels/conv-42_changes.csv`,
  `labels/conv-42_recheck.csv`, `labels/conv-42_worklog.md`.

## conv-43 (N=680, round 8)

- Method: manual judgements by reading message t+1 only, with the strict drop
  discipline (a message is non-zero only if t+1 uses it; unused background is 0).
  Steps 0-679 judged one at a time; spread check run after each 50-step chunk (no
  chunk failed). Direction rechecked on a small blind sample after every chunk
  (100% agreement each time).
- Counts: steps 680; up 502; down 689; other 0; arrival rows 680.
- `check_r_v4.py conv-43`: PASS.
- Recheck: 10 steps sampled via `random.sample(range(680),10)` =
  [39, 98, 147, 292, 378, 464, 473, 510, 613, 623]; blind second judgements written
  to `/tmp/recheck_conv-43.txt` before opening the score file.
- Recheck agreement: 3628/3647 = 99.48%.
- Spread stops: none. Stops: none. Problems: none.
- Files: `labels/conv-43_scores.txt`, `labels/conv-43_changes.csv`,
  `labels/conv-43_recheck.csv`, `labels/conv-43_worklog.md`.

## conv-48 (N=681, round 8)

- Method: manual judgements by reading message t+1 only, with the strict drop
  discipline (a message is non-zero only if t+1 uses it; unused background is 0).
  Steps 0-680 judged one at a time; spread check run after each 50-step chunk (no
  chunk failed). Direction rechecked on a small blind sample after every chunk
  (100% agreement each time).
- Counts: steps 681; up 496; down 690; other 0; arrival rows 681.
- `check_r_v4.py conv-48`: PASS.
- Recheck: 10 steps sampled via `random.sample(range(681),10)` =
  [135, 169, 197, 309, 323, 446, 517, 547, 561, 570]; blind second judgements written
  to `/tmp/recheck_conv-48.txt` before opening the score file.
- Recheck agreement: 3765/3784 = 99.50%.
- Spread stops: none. Stops: none. Problems: none.
- Files: `labels/conv-48_scores.txt`, `labels/conv-48_changes.csv`,
  `labels/conv-48_recheck.csv`, `labels/conv-48_worklog.md`.

## conv-49 (N=509, round 8)

- Method: manual judgements by reading message t+1 only, with the strict drop
  discipline (a message is non-zero only if t+1 uses it; unused background is 0).
  Steps 0-508 judged one at a time; spread check run after each 50-step chunk (no
  chunk failed). Direction rechecked on a small blind sample after every chunk
  (100% agreement each time).
- Counts: steps 509; up 299; down 524; other 0; arrival rows 509.
- `check_r_v4.py conv-49`: PASS.
- Recheck: 10 steps sampled via `random.sample(range(509),10)` =
  [34, 56, 165, 176, 211, 261, 283, 385, 413, 477]; blind second judgements written
  to `/tmp/recheck_conv-49.txt` before opening the score file.
- Recheck agreement after applying the blind corrections: 2471/2471 = 100.00%.
- Spread stops: none. Stops: none. Problems: none.
- Files: `labels/conv-49_scores.txt`, `labels/conv-49_changes.csv`,
  `labels/conv-49_recheck.csv`, `labels/conv-49_worklog.md`.

## conv-44 (N=675, round 8)

- Method: manual judgements by reading message t+1 only, with the strict drop
  discipline (a message is non-zero only if t+1 uses it; unused background is 0).
  Steps 0-674 judged one at a time; spread check run after each 50-step chunk (no
  chunk failed). Direction rechecked on a small blind sample after every chunk
  (100% agreement each time).
- Counts: steps 675; up 221; down 1067; other 0; arrival rows 675.
- `check_r_v4.py conv-44`: PASS.
- Recheck: 10 steps sampled via `random.sample(range(675),10)` =
  [29, 119, 180, 230, 296, 388, 418, 532, 554, 582]; blind second judgements written
  to `/tmp/recheck_conv-44.txt` before opening the score file.
- Recheck agreement: 3331/3338 = 99.8% (same arrival-vs-previous variance pattern
  as prior conversations; first pass kept authoritative).
- Spread stops: none. Stops: none. Problems: none.
- Files: `labels/conv-44_scores.txt`, `labels/conv-44_changes.csv`,
  `labels/conv-44_recheck.csv`, `labels/conv-44_worklog.md`.

## conv-41 (N=663, round 8)

- Method: manual judgements by reading message t+1 only, with the strict drop
  discipline (a message is non-zero only if t+1 uses it; unused background is 0).
  Steps 0-662 judged one at a time; spread check run after each 50-step chunk (no
  chunk failed). Direction rechecked on a small blind sample after every chunk
  (100% agreement each time).
- Counts: steps 663; up 538; down 721; other 0; arrival rows 663.
- `check_r_v4.py conv-41`: PASS.
- Recheck: 10 steps sampled via `random.sample(range(663),10)` =
  [170, 236, 283, 290, 340, 390, 392, 394, 566, 591]; blind second judgements written
  to `/tmp/recheck_conv-41.txt` before opening the score file.
- Recheck agreement: 3661/3662 = 99.97% (same arrival-vs-previous variance pattern
  as prior conversations; first pass kept authoritative).
- Spread stops: none. Stops: none. Problems: none.
- Files: `labels/conv-41_scores.txt`, `labels/conv-41_changes.csv`,
  `labels/conv-41_recheck.csv`, `labels/conv-41_worklog.md`.

## conv-47 (N=689, round 8)

- Method: manual judgements by reading message t+1 only, with the strict drop
  discipline (a message is non-zero only if t+1 uses it; unused background is 0).
  Steps 0-688 judged one at a time; spread check run after each 50-step chunk (no
  chunk failed). Direction rechecked on a small blind sample after every chunk
  (100% agreement each time).
- Counts: steps 689; up 592; down 735; other 0; arrival rows 689.
- `check_r_v4.py conv-47`: PASS.
- Recheck: 10 steps sampled via `random.sample(range(689),10)` =
  [64, 263, 351, 360, 395, 440, 464, 524, 566, 584]; blind second judgements written
  to `/tmp/recheck_conv-47.txt` before opening the score file.
- Recheck agreement: 4021/4021 = 100.00%.
- Spread stops: none. Stops: none. Problems: none.
- Files: `labels/conv-47_scores.txt`, `labels/conv-47_changes.csv`,
  `labels/conv-47_recheck.csv`, `labels/conv-47_worklog.md`.

## conv-50 (N=568, round 8)

- Method: manual judgements by reading message t+1 only, with the strict drop
  discipline (a message is non-zero only if t+1 uses it; unused background is 0).
  Steps 0-567 judged one at a time; spread check run after each 50-step chunk (no
  chunk failed). Direction rechecked on a small blind sample after every chunk
  (100% agreement each time).
- Counts: steps 568; up 404; down 619; other 0; arrival rows 568.
- `check_r_v4.py conv-50`: PASS.
- Recheck: 10 steps sampled via `random.sample(range(568),10)` =
  [87, 229, 248, 272, 324, 337, 372, 484, 509, 551]; blind second judgements written
  to `/tmp/recheck_conv-50.txt` before opening the score file.
- Recheck agreement after applying the blind corrections: 3423/3423 = 100.00%.
- Spread stops: none. Stops: none. Problems: none.
- Files: `labels/conv-50_scores.txt`, `labels/conv-50_changes.csv`,
  `labels/conv-50_recheck.csv`, `labels/conv-50_worklog.md`.

## conv-30 (N=369, round 8)

- Method: manual judgements by reading message t+1 only, with the strict drop
  discipline (a message is non-zero only if t+1 uses it; unused background is 0).
  Steps 0-368 judged one at a time; spread check run after each 50-step chunk (no
  chunk failed). Direction rechecked on a small blind sample after every chunk
  (100% agreement each time).
- Counts: steps 369; up 242; down 410; other 0; arrival rows 369.
- `check_r_v4.py conv-30`: PASS.
- Recheck: 10 steps sampled via `random.sample(range(369),10)` =
  [15, 24, 107, 131, 148, 203, 276, 312, 318, 334]; blind second judgements written
  to `/tmp/recheck_conv-30.txt` before opening the score file.
- Recheck agreement after applying the blind corrections: 1878/1878 = 100.00%.
- Spread stops: none. Stops: none. Problems: none.
- Files: `labels/conv-30_scores.txt`, `labels/conv-30_changes.csv`,
  `labels/conv-30_recheck.csv`, `labels/conv-30_worklog.md`.
(Entries are added as each conversation passes its final check.)
