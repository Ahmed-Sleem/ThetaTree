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
