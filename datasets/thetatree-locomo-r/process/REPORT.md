# R1 label report — LoCoMo, 10 conversations

Rubric: R1 (approved; see `research/RUBRIC_R1.md`), `rubric_version = R1`.
Score A: evidence-based usefulness (`research/AGENT_PROMPT_R1.md` §3b), rule R1-E applied.
Score B: manual 1–5 overview judgment, scored without looking at the questions or evidence.

All ten conversations are complete. Every row was written by hand in batches of 40, checked by
`check.py` after each batch (row count, `msg_index` coverage, field count, dataset match on
speaker/session/dia_id, `B_level` range, `B_score = (B_level-1)/4`, non-empty comma-free reasons,
duplicate `dia_id`, and full A reconciliation against the worksheet), and committed as its own
commit. Per-batch distributions and judgment calls are in `worksheets/<conv>_batch_notes.md`.

## Totals

| Conversation | Rows | Batches | Evidence refs (R1-E) | Messages cited | Σ A_raw | Max A_raw | UNSURE | Checks |
|---|---|---|---|---|---|---|---|---|
| conv-26 | 419 | 11 | 251 | 134 | 57,306 | 2,864 (`D4:3`, idx 60) | 0 | PASS |
| conv-30 | 369 | 10 | 131 | 75 | 29,113 | 1,468 (`D1:2`, idx 1) | 0 | PASS |
| conv-41 | 663 | 16 | 251 | 128 | 82,741 | 3,876 (`D2:1`, idx 16) | 0 | PASS |
| conv-42 | 629 | 16 | 373 | 180 | 117,551 | 3,020 (`D2:3`, idx 24) | 0 | PASS |
| conv-43 | 680 | 17 | 343 | 168 | 129,999 | 3,200 (`D3:1`, idx 39) | 0 | PASS |
| conv-44 | 675 | 17 | 238 | 125 | 79,639 | 4,304 (`D6:4`, idx 136) | 0 | PASS |
| conv-47 | 689 | 17 | 245 (1 drop) | 132 | 75,254 | 5,238 (`D5:1`, idx 106) | 0 | PASS |
| conv-48 | 681 | 18 | 344 | 168 | 124,362 | 5,112 (`D2:24`, idx 41) | 0 | PASS |
| conv-49 | 509 | 13 | 376 (3 tokens split) | 186 | 109,070 | 3,402 (`D2:1`, idx 22) | 0 | PASS |
| conv-50 | 568 | 15 | 269 (1 typo repaired) | 133 | 75,643 | 2,695 (`D2:10`, idx 28) | 0 | PASS |
| **Total** | **5,882** | **150** | **2,821** | **1,429** | **880,678** | — | **0** | **10/10** |

Row counts match the message counts of the ten conversations exactly (5,882), as they must.

## Level distributions (B)

| Conversation | L1 | L2 | L3 | L4 | L5 |
|---|---|---|---|---|---|
| conv-26 | 169 | 75 | 107 | 61 | 7 |
| conv-30 | 217 | 41 | 71 | 38 | 2 |
| conv-41 | 363 | 94 | 93 | 109 | 4 |
| conv-42 | 360 | 154 | 79 | 30 | 6 |
| conv-43 | 434 | 140 | 84 | 20 | 2 |
| conv-44 | 513 | 92 | 61 | 9 | 0 |
| conv-47 | 519 | 109 | 47 | 14 | 0 |
| conv-48 | 507 | 107 | 63 | 4 | 0 |
| conv-49 | 390 | 78 | 29 | 10 | 2 |
| conv-50 | 471 | 47 | 39 | 6 | 5 |
| **Total** | **3,943** | **937** | **673** | **301** | **28** |

So 67% of messages are level 1 and 5.6% are level 4–5: in a two-person catch-up conversation most
turns really are reactions, questions and pleasantries, and the overview-bearing content is
concentrated in a small number of turns.

## Formula and conventions

- `d(i) = N - 1 - msg_index(i)`; `A_raw(i) = Σ_q [dia_id(i) ∈ evidence(q)] · d(i)`; `A_norm(i) = A_raw(i) / max A_raw`
  (4 dp, per conversation). `B_score = (B_level - 1) / 4`.
- A is computed only from the dataset's evidence lists, question by question, with the per-question
  appendix recorded in each worksheet; the arithmetic (citation counts, multiplication, totals,
  division, table layout) was done with a helper script as disclosed in every worksheet, but the
  evidence walk itself is manual.
- B was judged blind to the questions and to A. Where the two disagree, B is not adjusted: see the
  sharp examples below.
- 0 UNSURE rows overall: every message could be scored from its own text. No row was left blank,
  no reason field is a placeholder, and no notes field contains a comma (CSV integrity).

## A vs B: the two scores are genuinely independent

- conv-50 row 28 has the highest A in its conversation (`A_norm = 1.0000`, "my favourite band is
  Aerosmith") and is scored **1**; the same conversation's rows 257 and 306 have `A_norm` 0.1150 and
  0.0968 and are scored **5** (the Frank Ocean collaboration deal, the album release).
- conv-48 row 41 is the max-A row of that conversation and is scored **1** (a bare greeting-style
  turn that happens to answer several questions).
- conv-47 row 106 (adopting Ned, `A_norm = 1.0000`) and conv-49 rows 357/390 (pregnancy, marriage)
  are the cases where the heaviest-cited row is also a level 5 — but that is coincidence of content,
  not a rule.
- Across the corpus, A is dominated by position while B is only mildly so. Mean `A_norm` of the first
  20% of messages vs the last 20%: conv-26 0.1175 → 0.0093, conv-41 0.0566 → 0.0078, conv-43
  0.1388 → 0.0091, conv-49 0.1331 → 0.0095 (A drops by an order of magnitude in every conversation).
  Mean `B_level` over the same windows moves only 0.09–0.23 of a level (e.g. conv-26 2.29 → 2.28,
  conv-43 1.74 → 1.51, conv-44 1.45 → 1.30). That is the intended contrast — A ≈ long-range
  usefulness, which is inherently age-weighted, B ≈ overview content, which is not.

## Issues found and how they were resolved

1. **R1-E token repairs.** conv-26 `"D8:6; D9:17"` split; conv-43 `D:11:26` → `D11:26`; conv-49 three
   space-packed tokens (11 ids) split; conv-50 `D30:05` → `D30:5`. Documented in
   `research/DATASET_ISSUES.md` and in each worksheet's change log.
2. **conv-50 correction to the R1-E record.** `DATASET_ISSUES.md` originally listed `D30:05` as *not in
   the conversation* and prescribed a drop. That premise was factually wrong — `D30:5` is Dave's
   vintage-camera message — so the typo rule was applied instead (repair, not drop). conv-50 therefore
   counts **269** references rather than 268, and the evidence grand total is **2,821**, not the
   previously expected 2,819. The correction is written into `DATASET_ISSUES.md` with its arithmetic.
3. **Unresolvable ids.** conv-42 `"D"` (bare token), conv-42 `D10:19`, conv-47 `D4:36`: dropped and
   logged, never guessed. Total drops across the corpus: 3.
4. **Batch-writing slips.** A handful of rows were first written with a missing trailing field or an
   A-column attached to the neighbouring row (conv-43 b10/b13, conv-44 b03, conv-47 b04/b09,
   conv-48 b03/b11/b17, conv-49 b10, conv-50 b08). Each was found by the checker and fixed before or
   immediately after the batch commit, with a separate correction commit where the batch had already
   landed; every affected batch note records the incident. Standing rule now: build one row per
   printed cited index, copy `A_raw`/`A_norm` from the worksheet print, and read the checker's
   `problems:` line rather than trusting only its exit code (conv-48 b03 exited 0 while printing a
   problem).
5. **Interpretation note (level 4 vs level 3).** R1's wording for level 4 is "a general fact or
   pattern about a person or their life that still matters later", and its tie-break says to choose
   the lower level unless a goal/decision/identity is stated. In practice level 4 was also used for
   standalone high-weight personal events that recur later (a flood, a car accident, a friend's
   death, a job loss) when they were disclosed as multi-clause news rather than as a passing detail.
   This is applied uniformly across all ten conversations and is the one place where the recorded
   labels lean on a consistent reading rather than the rubric's literal example. If the user prefers
   the stricter reading, those rows (301 in total) would mostly move from 4 to 3; no other level is
   affected, and A does not depend on B at all.
6. **Question-level oddities** (a question whose evidence points at the wrong session, questions with
   no evidence) were left as the dataset has them — R1-E fixes ids, not the dataset's question
   semantics. Nothing was silently repaired.

## Files

- `data/derived/r_labels/conv-26.csv` … `conv-50.csv` — 10 label files, header
  `sample_id,msg_index,speaker,session,dia_id,A_raw,A_norm,B_level,B_score,B_reason,notes,batch_id,rubric_version`.
- `data/derived/r_labels/worksheets/<conv>_A.md` — method, R1-E change log, per-session reference
  counts, the full A tally (one row per cited message) and the per-question evidence appendix.
- `data/derived/r_labels/worksheets/<conv>_batch_notes.md` — per-batch level distribution, A columns
  used, UNSURE count, judgment calls, and each conversation's completion-check table.
