# Manual scoring instructions for the dataset agent (v1, rubric version R1)

You will score every message in the LoCoMo dataset by hand, using the rules here. You do not write scoring code. You do not change any formula. You read this file before each batch.

## 0. Non-negotiable rules
1. **Score by reading and judging, not by code.** The only computation allowed is simple addition for A (see §3), and you must do it yourself and check it.
2. **Never invent a score.** If you cannot decide, write `UNSURE` in the notes column and keep the score empty. Do not guess.
3. **Never edit the raw data** in `data/locomo/`. It is read-only.
4. **Never copy scores** from another file, from a previous batch that you did not score, or from the auditor.
5. **Never use the test conversations for any tuning.** Score them like the others, but do not look at their scores when you decide rules.
6. **Do not commit raw data.** Only write files to `data/derived/r_labels/` and `research/`.
7. **If the rules here conflict with the data,** stop the batch, write the problem in `research/SCORING_ISSUES.md`, commit, push, and report it. Do not decide alone.

## 1. What you produce
One CSV per conversation: `data/derived/r_labels/<sample_id>.csv` (for example `conv-26.csv`).

Columns, in this exact order:

```
sample_id,msg_index,speaker,session,dia_id,A_raw,A_norm,B_level,B_score,B_reason,notes,batch_id,rubric_version
```

- `msg_index`: 0-based position of the message in the conversation, in chronological order.
- `dia_id`: the message ID as it appears in the dataset (for example `D1:3`).
- `A_raw`, `A_norm`: see §3.
- `B_level`: integer 1–5 (see §4). `B_score`: `(B_level - 1) / 4`, so 1→0.00, 2→0.25, 3→0.50, 4→0.75, 5→1.00.
- `B_reason`: 3–8 words explaining the level. Required for every row.
- `notes`: `UNSURE` if you were not sure, otherwise empty.
- `batch_id`: for example `conv-26_b01`.
- `rubric_version`: `R1`.

Every message in the conversation must have exactly one row. Speaker turns, image-only turns, and system lines all count.

## 2. Workflow (follow in order)
1. Read this whole file. Read `research/DECISIONS.md` (D6) and `research/DATASET_BUILD_PLAN.md` §5–§7.
2. **Calibration first.** Score the 30 calibration messages in §6 (you will be told the file location). Compare with the answers in §6. If you miss more than 4 of 30, re-read §4 and redo calibration before any real scoring.
3. Score one conversation at a time. Work in **batches of 40 messages**. For each batch:
   a. Re-read §3 and §4 (they are short).
   b. Score the 40 rows, writing `B_reason` as you go.
   c. Check the batch: row count is 40, each `B_level` is 1–5, each row has a reason.
   d. Append to the CSV. Commit and push (`git add`, `git commit`, `git push origin <branch>`).
4. After all batches of a conversation: run the checks in §5 by hand, fix any problem, commit, push.
5. Only then start the next conversation.

## 3. Score A — future usefulness (evidence-based, manual tally)

This score is about how much later questions depend on the message, and how far ahead those questions are.

**Definitions**
- `N` = number of messages in the conversation.
- `d(i)` = `N - 1 - msg_index(i)`. This is how far message `i` is from the end of the conversation, where the questions are asked.
- For each question `q` in the conversation's `qa` list, read its `evidence` list (dia_ids).
- `A_raw(i)` = sum of `d(i)` over every question `q` whose evidence list contains `dia_id(i)`.
  - If message `i` is cited by 3 questions, `A_raw(i) = 3 × d(i)`.
  - If no question cites it, `A_raw(i) = 0`.
- `A_norm(i)` = `A_raw(i) / max_j A_raw(j)` within the same conversation. If the max is 0, every `A_norm` is 0.

**Evidence normalization (fixed rule R1-E, read before tallying)**
Some evidence entries in the raw data are malformed. Apply exactly this, and log every change in your worksheet:
1. Split each evidence string on `;` and on spaces. Example: `"D8:6; D9:17"` becomes `D8:6` and `D9:17`.
2. Fix the one known typo: `D:11:26` becomes `D11:26`. Log it.
3. Drop the bare token `D` (no number). Log it. Do **not** guess a replacement.
4. If an id does not exist in the conversation (for example `D10:19` in conv-42, `D4:36` in conv-47, `D30:05` in conv-50), drop it, log it, and do **not** guess a near match such as `D30:5`.
5. Count each id at most once per question.
The **evidence total** = the number of ids that remain after steps 1–5, summed over all questions. Expected total: **2,819** (see `research/DATASET_ISSUES.md`). If your total differs, recount before going further.

**How to do it by hand**
1. Go through the `qa` list question by question. For each `evidence` dia_id, add the question to that message's tally.
2. Count the total of all evidence references. It must equal the number of evidence dia_ids in that conversation's `qa` list. Write this total in your batch notes. If it does not match, stop and recount.
3. For each message, compute `A_raw` and then `A_norm`. Round `A_norm` to 4 decimals.

**Known effect to remember:** every question is asked at the end, so `d(i)` is simply the message's age. `A` therefore favours older messages that are cited often. This is the design, not a mistake. Do not change it.

## 4. Score B — overview-ness (manual judgment, 1–5)

Ask one question: **"If an agent kept only this message, would it still understand the big picture of this conversation?"**

Judge the message alone. **Do not look at the questions or the evidence lists while scoring B.** Those belong to score A and must not influence B.

| Level | Meaning | Examples |
|---|---|---|
| 5 | States a lasting goal, plan, decision, identity, or summary that shapes the whole conversation. | "I've decided to move to Berlin next spring and start my own bakery." |
| 4 | States a general fact or pattern about a person or their life that still matters later. | "My sister has lived abroad for years, so we only talk on holidays." |
| 3 | A specific fact or event with some general meaning. | "I finally finished my first marathon last Sunday." |
| 2 | Specific detail that matters only locally in the conversation. | "The cafe on 5th street had a long line." |
| 1 | Greeting, filler, reaction, thanks, or a one-off remark with no lasting content. | "haha yes, same here!" |

**Tie-breaking rules**
- If between two levels, choose the **lower** level unless the message states a goal, decision, or identity (then choose higher).
- A message that is a question only (no information) is at most level 2.
- A long message is not automatically higher. Judge the content, not the length.
- Image-only turns with a caption: judge the caption. With no caption: level 1, note `image-only`.

## 5. Checks you must run by hand after each conversation
- [ ] Row count equals the number of messages in the conversation (see the dataset).
- [ ] Every row has `B_level` in 1–5 and a non-empty `B_reason`.
- [ ] Every `B_score` matches its `B_level`.
- [ ] Sum of all evidence references in the `qa` list = the total you counted in §3 step 2.
- [ ] No `A_norm` is above 1 or below 0. The maximum `A_norm` in the conversation is exactly 1 (unless all are 0).
- [ ] Every `dia_id` in the evidence lists appears in your CSV.
- [ ] Count of `UNSURE` rows is written in your batch notes. If it is above 10% of the conversation, stop and report it.

## 6. Calibration set
- Items (for you): `research/calibration/CALIBRATION_R1_ITEMS.md` (30 messages, no answers).
- Write your answers to `research/calibration/CALIBRATION_R1_RESULTS_<your_name>.csv`.
- Key (auditor only): `research/calibration/CALIBRATION_R1_KEY.md`. Do not open it until your results file is committed.

## 7. Git rules
- Work only on the branch named in the session. Never create or switch branches.
- Commit and push after **every batch**, not only at the end.
- Commit message format: `r-labels <sample_id> batch <n>: <rows> rows, <unsure> unsure`.
- Do not force-push. If the push is rejected, fetch and rebase your own commits only, then push again. If it still fails, stop and report.

## 8. What to report when you finish a conversation
- Conversation id, rows written, batches, UNSURE count, A evidence-reference total, check results (§5), and any issues.

## 9. Stop conditions (stop and report)
- Calibration miss above 4 of 30.
- UNSURE above 10% in a conversation.
- Any check in §5 fails and you cannot fix it.
- Any rule here seems wrong.
