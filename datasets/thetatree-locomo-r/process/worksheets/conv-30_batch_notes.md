# conv-30 — batch notes

## conv-30_b01 — msg_index 0–39 (40 rows)

rubric reread: yes — 2026-12-27T23:22:13Z (approved research/RUBRIC_R1.md, read in full before scoring)

- Rows written: 40. Level distribution: L1 16, L2 9, L3 9, L4 4, L5 2
- UNSURE count: 0 (0.0%)
- Evidence problems: none — R1-E changes for conv-30: none (0 dropped, 0 repaired, 0 duplicates)
- Checks: 40 rows ✓, levels 1–5 ✓, B_score = (level−1)/4 ✓, reasons non-empty ✓, dia_id/speaker/session match dataset ✓, no duplicate dia_id ✓, A in [0,1] ✓
- Judgment calls: row 1 and 3 = 5 (job loss with the decision to start a business; the studio decision); row 2 = 4 (job loss stated without a decision, matching the level-4 treatment of a life change on its own); row 5 = 4 (durable passion, goal as motive rather than a new decision)

## conv-30_b02 — msg_index 40–79 (40 rows)

rubric reread: yes — 2026-12-27T23:22:30Z (approved research/RUBRIC_R1.md)

- Rows written: 40. CSV now 80 rows. Level distribution: L1 27, L2 2, L3 11, L4 0, L5 0
- UNSURE count: 0 (0.0%)
- Evidence problems: none
- Checks: 40 rows ✓, levels ✓, B_score ✓, reasons ✓, dataset match (all 80) ✓, unique dia_id ✓, A in [0,1] ✓
- Judgment calls: this batch is dominated by mutual encouragement, which the boundary rule sends to 1; row 62 at 2 (motivational self-statement, no fact); rows 44/60/66/68 at 3 (ongoing project status with content)

## conv-30_b03 — msg_index 80–119 (40 rows)

rubric reread: yes — 2026-12-27T23:22:46Z (approved research/RUBRIC_R1.md)

- Rows written: 40. CSV now 120 rows. Level distribution: L1 23, L2 5, L3 8, L4 4, L5 0
- UNSURE count: 0 (0.0%); evidence problems: none
- Checks: 40 rows ✓, levels ✓, B_score ✓, reasons ✓, dataset match (all 120) ✓, unique dia_id ✓, A in [0,1] ✓
- Judgment calls: rows 80/86/105/107 at 4 (durable life facts — running his studio, leaving his banking job, the store opening, her stated passions); 110 at 3 (restated job loss plus resolve, no new fact); 101 at 2 (vague disclosure with no content)

## conv-30_b04 — msg_index 120–159 (40 rows)

rubric reread: yes — 2026-12-27T23:23:06Z (approved research/RUBRIC_R1.md)

- Rows written: 40. CSV now 160 rows. Level distribution: L1 24, L2 4, L3 7, L4 5, L5 0
- UNSURE count: 0 (0.0%); evidence problems: none
- Checks: 40 rows ✓, levels ✓, B_score ✓, reasons ✓, dataset match (all 160) ✓, unique dia_id ✓, A in [0,1] ✓
- Judgment calls: 136 at 4 (closed his bank account for the business — specific life event); 141 at 4 (stress relief and creativity plus her own photo); 147/148 at 4 (concrete near-term plans — influencers and ads; workshops and a competition); 150 at 3 (event invitation); 123/124 at 2–3 (generic advice vs. an stated ongoing practice)

## conv-30_b05 — msg_index 160–199 (40 rows)

rubric reread: yes — 2026-12-27T23:23:21Z (approved research/RUBRIC_R1.md)

- Rows written: 40. CSV now 200 rows. Level distribution: L1 19, L2 4, L3 13, L4 4, L5 0
- UNSURE count: 0 (0.0%); evidence problems: none
- Checks: 40 rows ✓, levels ✓, B_score ✓, reasons ✓, dataset match (all 200) ✓, unique dia_id ✓, A in [0,1] ✓
- Judgment calls: 162/168/171/176 at 4 (durable facts about the studio and students, his past fear of judgement, her competition trophy, the trade fair with leads); 177 at 3 (praise plus a restated fact); 195–197 at 2 (personal views on dance with no new fact); 199 at 1 despite citation (praise only)

## Correction log — A column transcription in b04 and b05

While preparing b06 I compared the A columns of rows 120–199 against the verified tally table in `conv-30_A.md` instead of relying on recall, and found **23 mismatched rows**: 13 cited messages had been given wrong `A_raw`/`A_norm` values, and 10 uncited messages had inherited a non-zero value from a neighbouring id. Cause: the A columns for b04–b05 were transcribed from memory rather than read off the worksheet.

Fix: every A cell for msg_index < 200 was reset from the worksheet tally (rows 123, 125, 136, 139, 141, 143, 147, 148, 149, 150, 162, 165, 166, 168, 169, 171, 176, 180, 182, 183, 194, 196, 199). No B level changed. After the fix: rows with `A_raw > 0` = 43 = cited messages with msg_index < 200; max `A_raw` 1468; `A_norm` = `A_raw`/1468 for every row.

Procedure change from b06 onward: each batch's cited rows are printed straight from `conv-30_A.md` alongside the messages, and the A columns are copied from that print — never from recall. The same reconciliation is re-run after every batch, not only at the end of the conversation.

## conv-30_b06 — msg_index 200–239 (40 rows)

rubric reread: yes — 2026-12-27T23:23:59Z (approved research/RUBRIC_R1.md)

- Rows written: 40. CSV now 240 rows. Level distribution: L1 23, L2 3, L3 8, L4 6, L5 0
- A columns: copied from the worksheet citation print for this range (203 165/0.1124, 212 468/0.3188, 214 462/0.3147, 217 453/0.3086, 234 268/0.1826, 237 262/0.1785); all other rows 0. Full A reconciliation re-run: no discrepancies.
- UNSURE count: 0 (0.0%); evidence problems: none
- Checks: 40 rows ✓, levels ✓, B_score ✓, reasons ✓, dataset match (all 240) ✓, unique dia_id ✓, A in [0,1] ✓
- Judgment calls: 203/212/214 at 4 (specific events and durable details — internship interview, acceptance, part-time role in an international company); 223/235/237 at 4 (business plan and investors, working with young dancers and the studio's purpose, mentoring offer); 234 at 3 (her own video presentation, business activity like the promotions at 139); 238 at 3 (she had a mentor as a learner); 204/216/233 at 2 (own view, own mixed feelings, continuity)

## conv-30_b07 — msg_index 240–279 (40 rows)

rubric reread: yes — 2026-12-27T23:24:09Z (approved research/RUBRIC_R1.md)

- Rows written: 40. CSV now 280 rows. Level distribution: L1 24, L2 5, L3 7, L4 4, L5 0
- A columns: copied from the worksheet citation print for this range (241 254/0.1730, 254 114/0.0777, 267 101/0.0688, 270 98/0.0668, 274 470/0.3202, 276 92/0.0627, 278 90/0.0613, 279 89/0.0606). Full A reconciliation re-run: no discrepancies.
- UNSURE count: 0 (0.0%); evidence problems: none
- Checks: 40 rows ✓, levels ✓, B_score ✓, reasons ✓, dataset match (all 280) ✓, unique dia_id ✓, A in [0,1] ✓
- Judgment calls: 254/267/274/278 at 4 (mentoring session yesterday, her own dancing photo and past, the Rome trip, tomorrow's official opening); 255/256/258 at 3 (store growth, promotion and marketing question, videos posted); 257/263 at 2 (generic advice); 247/268/276 at 2 (his own view of the system, his love of performing, studio continuity); 270 at 1 despite citation (thanks only)

## conv-30_b08 — msg_index 280–319 (40 rows)

rubric reread: yes — 2026-12-27T23:24:22Z (approved research/RUBRIC_R1.md)

- Rows written: 40. CSV now 320 rows. Level distribution: L1 24, L2 7, L3 4, L4 5, L5 0
- A columns: copied from the worksheet citation print for this range. One transcription slip caught by the post-batch reconciliation and fixed immediately: row 286 `D15:9` was entered as `82` and corrected to `86` (worksheet 86 × 1 citation, d=86, 0.0586); no B level changed.
- UNSURE count: 0 (0.0%); evidence problems: none
- Checks: 40 rows ✓, levels ✓, B_score ✓, reasons ✓, dataset match (all 320) ✓, unique dia_id ✓, A in [0,1] ✓
- Judgment calls: 298/301/312/313/315 at 4 (limited-edition line last week, networking events yesterday, fashion editors noticing her, the decision to go full-time, learning marketing and analytics tools today); 296/303/305/317 at 3 (new pieces, restated job loss plus commitment, writing plans down, mentoring ambition); 280/282/289/300/307/309/319 at 2 (feelings, his own views); 286 at 1 despite citation (anticipation only)

Correction (same batch, follow-up commit): row 286 `D15:13` had `A_norm` copied from the neighbouring `D15:9` row (`0.0586` instead of `0.0559`; `A_raw` 82 was already right). Fixed; the reconciliation now compares `dia_id`, `A_raw` and `A_norm` together and reports no discrepancies.

## conv-30_b09 — msg_index 320–359 (40 rows)

rubric reread: yes — 2026-12-27T23:24:45Z (approved research/RUBRIC_R1.md)

- Rows written: 40. CSV now 360 rows. Level distribution: L1 29, L2 2, L3 3, L4 6, L5 0
- A columns: copied from the worksheet citation print for this range (334 68/0.0463, 342 52/0.0354, 345 23/0.0157, 350 18/0.0123, 358 10/0.0068). Reconciliation clean.
- UNSURE count: 0 (0.0%); evidence problems: none
- Checks: 40 rows ✓, levels ✓, B_score ✓, reasons ✓, dataset match (all 360) ✓, unique dia_id ✓, A in [0,1] ✓
- Judgment calls: 333/334/337/338/340/342 at 4 (the store website she built last week, his temp job and shaky studio, her sourcing hurdle, the networking-event photo, meeting investors, the pitch and platform plans); 345/346/355 at 3 (her offer to manage his social media, his acceptance, his rehearsal and planning routine); 336/347 at 2; 350/358 at 1 despite citations (enthusiasm only; a trivia answer with no personal fact)

## conv-30_b10 — msg_index 360–368 (9 rows, final batch)

rubric reread: yes — 2026-12-27T23:25:00Z (approved research/RUBRIC_R1.md)

- Rows written: 9 (369 = 9 × 40 + 9). CSV now 369 rows, msg_index 0–368. Level distribution: L1 8, L2 0, L3 1, L4 0, L5 0
- A columns: 360 `D19:6` 8/0.0054 (the conversation minimum); all other rows 0. Reconciliation clean.
- UNSURE count: 0 (0.0%)
- Judgment calls: 360 at 3 (a general opinion anchored in a named recent occasion — last Friday's dance class)

## conv-30 — conversation-level checks (all rows)

| Check | Result |
|---|---|
| rows = 369, msg_index 0–368 | PASS |
| unique dia_id | PASS |
| dataset match (dia_id / speaker / session vs locomo10.json) | PASS (369/369) |
| B_level in 1–5, B_score = (level−1)/4, reasons non-empty | PASS |
| rubric_version = R1, sample_id = conv-30 | PASS |
| no commas in B_reason / notes | PASS |
| rows with A_raw > 0 == worksheet cited messages | PASS (75 = 75) |
| worksheet citation count total | PASS (131 = expected 131) |
| A_norm == A_raw / 1468 (max = D1:2) for every row | PASS |
| A_norm in [0, 1] | PASS |
| UNSURE rows | 0 |

Final level distribution: L1 217, L2 41, L3 71, L4 38, L5 2 (total 369).
A-column corrections made during the conversation: 23 rows (b04–b05 reconciliation) plus row 286's `A_norm`; no B level was changed by any correction.
