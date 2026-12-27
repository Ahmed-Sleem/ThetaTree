# conv-26 — batch notes

## conv-26_b01 — msg_index 0–39 (40 rows)

rubric reread: yes — 2026-12-27T16:04Z (approved research/RUBRIC_R1.md, read in full immediately before scoring this batch)

- Rows written: 40 (msg_index 0–39, exactly once each)
- Level distribution: L1 14, L2 9, L3 6, L4 9, L5 2
- UNSURE count: 0 (0.0% of batch, limit 10%)
- Evidence problems in this batch: none — R1-E changes are conversation-level and logged in `worksheets/conv-26_A.md`
- Checks run by hand, all pass:
  - [x] Row count = 40
  - [x] Every B_level is an integer 1–5
  - [x] Every B_score = (B_level − 1) / 4
  - [x] Every row has a non-empty B_reason
  - [x] dia_id / speaker / session match the dataset for all 40 rows (verified against `locomo10.json`)
  - [x] A_norm in [0, 1]; 18 rows carry evidence, 22 are 0
  - [x] No duplicate dia_id
- Judgment calls recorded (no UNSURE needed, but noted for the auditor):
  - platitude boundary applied as approved: a bare value statement with no personal fact → 2 (rows 14, 21, 23); praise/thanks only → 1 (rows 26, 32, 34)
  - a question that is the whole message and carries no information → 2 (row 9)
  - row 35 kept at 3 (specific event, identity as context) rather than 4

## conv-26_b02 — msg_index 40–79 (40 rows)

rubric reread: yes — 2026-12-27T16:04:26Z (approved research/RUBRIC_R1.md: levels, tie-breaks, platitude boundary, read immediately before scoring)

- Rows written: 40 (msg_index 40–79)
- Level distribution: L1 19, L2 5, L3 6, L4 10, L5 0
- UNSURE count: 0 (0.0% of batch)
- Evidence problems in this batch: none new; R1-E log in `worksheets/conv-26_A.md`
- Checks run by hand, all pass:
  - [x] Row count = 40 (CSV now 80 rows, msg_index 0–79)
  - [x] Every B_level integer 1–5; every B_score = (B_level − 1) / 4
  - [x] Every row has a non-empty B_reason
  - [x] dia_id / speaker / session match the dataset for all 80 rows
  - [x] No duplicate dia_id; A_norm in [0, 1] (31 of 80 rows carry evidence)
- Judgment calls recorded:
  - boundary rule applied strictly: bare personal value with no personal fact → 2 (rows 40, 56, 57); thanks/congratulation-dominant → 1 (rows 42, 43, 52, 67)
  - row 41 kept at 4 (aim, not a firm decision, per the level-4 example)
  - rows 70 and 72 kept at 4: they state a plan/pattern about her own life, not just a sentiment

## conv-26_b03 — msg_index 80–119 (40 rows)

rubric reread: yes — 2026-12-27T16:04:53Z (approved research/RUBRIC_R1.md)

- Rows written: 40 (msg_index 80–119)
- Level distribution: L1 17, L2 1, L3 12, L4 10, L5 0
- UNSURE count: 0 (0.0% of batch)
- Evidence problems: none new
- Checks run by hand, all pass:
  - [x] Row count = 40 (CSV 120 rows, msg_index 0–119)
  - [x] Levels 1–5, B_score matches, B_reason non-empty
  - [x] dia_id / speaker / session match the dataset for all 120 rows
  - [x] No duplicate dia_id; A_norm in [0, 1]
- Judgment calls recorded:
  - rows 81 and 85 split deliberately: 81 = a comment about liking pottery (3), 85 = "pottery is a huge part of my life" (4, durable pattern)
  - rows 102, 104, 106 all 4: repeated statements that her support network enabled her transition — durable pattern, not local detail
  - row 110 kept at 4 (stated personal aim), row 115 at 3 (book + a dream remark inside praise)

## conv-26_b04 — msg_index 120–159 (40 rows)

rubric reread: yes — 2026-12-27T16:05:31Z (approved research/RUBRIC_R1.md)

- Rows written: 40 (msg_index 120–159)
- Level distribution: L1 17, L2 6, L3 11, L4 6, L5 0
- UNSURE count: 0 (0.0% of batch)
- Evidence problems: none new
- Checks run by hand, all pass:
  - [x] Row count = 40 (CSV 160 rows, msg_index 0–159)
  - [x] Levels 1–5, B_score matches, B_reason non-empty
  - [x] dia_id / speaker / session match the dataset for all 160 rows
  - [x] No duplicate dia_id; A_norm in [0, 1]
- Judgment calls recorded:
  - rows 127, 129, 131 all 4: ongoing running habit described as a durable practice, not a one-off
  - row 143 kept at 4 (adoption determination restated inside an event report), not 5
  - rows 145 and 157 at 2: personal preference / personal feeling with no fact, event, or plan (boundary rule)

## conv-26_b05 — msg_index 160–199 (40 rows)

rubric reread: yes — 2026-12-27T16:07:47Z (approved research/RUBRIC_R1.md)

- Rows written: 40 (msg_index 160–199). CSV now 200 rows.
- Level distribution: L1 19, L2 6, L3 10, L4 5, L5 0
- UNSURE count: 0 (0.0% of batch)
- Evidence problems: none new
- Checks: row count 40 ✓, levels 1–5 ✓, B_score matches ✓, reasons non-empty ✓, dia_id/speaker/session match dataset for all 200 rows ✓, no duplicate dia_id ✓, A_norm in [0,1] ✓
- Judgment calls: row 179 (4) is a durable role — she mentors a specific teen; row 181 (2) is feeling about an event only; row 198 (2) is a low-detail local outing

## conv-26_b06 — msg_index 200–239 (40 rows)

rubric reread: yes — 2026-12-27T16:08:05Z (approved research/RUBRIC_R1.md)

- Rows written: 40. CSV now 240 rows.
- Level distribution: L1 16, L2 8, L3 11, L4 5, L5 0
- UNSURE count: 0
- Checks: 40 rows ✓, levels ✓, B_score ✓, reasons ✓, dataset match (all 240) ✓, unique dia_id ✓, A in [0,1] ✓
- Judgment calls: 202 and 168 both 3 (family activity/tradition described, not a life fact); 214 at 3 (thanks + generic family sentiment) vs 48 at 4 (explicit husband and kids composition); 222/224/228/237/239 all 4 — art as a standing part of her life

## conv-26_b07 — msg_index 240–279 (40 rows)

rubric reread: yes — 2026-12-27T16:08:24Z (approved research/RUBRIC_R1.md)

- Rows written: 40. CSV now 280 rows.
- Level distribution: L1 17, L2 10, L3 9, L4 3, L5 1
- UNSURE count: 0
- Checks: 40 rows ✓, levels ✓, B_score ✓, reasons ✓, dataset match (all 280) ✓, unique dia_id ✓, A in [0,1] ✓
- Judgment calls: row 253 = 5 (first concrete step in a stated life decision: applied to agencies — level 5 wording "decision"); row 258 at 2 (pet anecdote); rows 259/265/267 at 4 (durable personal history, practice, values)

## conv-26_b08 — msg_index 280–319 (40 rows)

rubric reread: yes — 2026-12-27T16:08:40Z (approved research/RUBRIC_R1.md)

- Rows written: 40. CSV now 320 rows.
- Level distribution: L1 14, L2 10, L3 14, L4 2, L5 0
- UNSURE count: 0
- Checks: 40 rows ✓, levels ✓, B_score ✓, reasons ✓, dataset match (all 320) ✓, unique dia_id ✓, A in [0,1] ✓
- Judgment calls: row 297 at 2 (art-as-joy value with no personal fact, boundary rule) although earlier art messages were 4 — those carried specifics (trans experience, each stroke); row 314 at 4 (standing commitment to volunteering); 316/303/305 at 3 (specific upcoming events)

## conv-26_b09 — msg_index 320–359 (40 rows)

rubric reread: yes — 2026-12-27T16:08:57Z (approved research/RUBRIC_R1.md)

- Rows written: 40. CSV now 360 rows.
- Level distribution: L1 14, L2 7, L3 10, L4 7, L5 2
- UNSURE count: 0
- Checks: 40 rows ✓, levels ✓, B_score ✓, reasons ✓, dataset match (all 360) ✓, unique dia_id ✓, A in [0,1] ✓
- Judgment calls: rows 354 and 356 = 5 (adoption decision restated as the message's own content); 324/326 at 3 (specific guitar facts, not a life-shaping fact); 346/348 at 4 (identity and durable relationship changes)

## conv-26_b10 — msg_index 360–399 (40 rows)

rubric reread: yes — 2026-12-27T16:09:14Z (approved research/RUBRIC_R1.md)

- Rows written: 40. CSV now 400 rows.
- Level distribution: L1 13, L2 10, L3 15, L4 2, L5 0
- UNSURE count: 0
- Checks: 40 rows ✓, levels ✓, B_score ✓, reasons ✓, dataset match (all 400) ✓, unique dia_id ✓, A in [0,1] ✓
- Judgment calls: row 360 at 3 (substantive practical advice, no personal fact); row 384 at 4 ("family means the world", explicit durable pattern) while 398 stays 3 (activity preference); row 376 at 4 (identity meaning of her drawing)
