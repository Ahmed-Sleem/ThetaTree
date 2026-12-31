> **SUPERSEDED (2026-12-30).** Replaced by `research/PROMPT_DATASET_R_V3_TOPIC.md`. Do not follow this file.

# PROMPT FOR THE DATASET AGENT: build ThetaTree r-label dataset v3

You are building a new label dataset from the LoCoMo conversations. Work slowly and carefully. Do the whole job. Do not stop to ask questions unless a stop condition in section 9 applies. Do not come back to the user until everything is done, or a stop condition happens.

---

## 1. What this is, in plain words

- The project is ThetaTree, an agent memory system. It needs a score "r" for each chat message: how much the big picture of the conversation depends on this message.
- Earlier we had a problem. The old test label (called A) counts how many later questions cite a message. The old training label (called B) was judged by an earlier labeller. The old scorer was trained on the citation label and tested on the same citations. That is circular, so the test is not fair.
- Your job: make a NEW copy of the dataset, called **v3**. In v3 the training label **r** is a fresh, blind judgement of each message, made with the approved rubric R1. It must not use citations, questions, or evidence.
- Column A (citation count) stays in v3 **only as the test target**. Never use A to set r.
- You will label all **5,882 messages in 10 conversations**. There are 152 batches of 40 messages in total (see the table in section 6).

## 2. Read these files first, in this order (and only these)

1. `research/RUBRIC_R1.md`. This is the ONLY rubric. Read it completely. It is short. Re-read it before every batch.
2. `research/SCORING_INSTRUCTIONS.md`, sections 0, 4 and 7 only. (Section 4 repeats the rubric. Section 7 is the git rules.) IMPORTANT: that file was written for the OLD v1 dataset. Its section 1 (columns), its output paths (`data/derived/r_labels/`), its section 3 (score A) and its section 5 (old checks) do NOT apply to v3. If anything there conflicts with this prompt, this prompt wins. Do not follow the old column list or old output paths.
3. `research/DECISIONS.md`, entries D6, D9, D12, D13. (Background only.)
4. This file. Re-read section 5 before each conversation.

**Do NOT open** these (they hold old judgements, and reading them would bias your labels):
- `datasets/thetatree-locomo-r/labels/` (old v1 labels)
- `datasets/thetatree-locomo-r/messages.csv` except through the helper scripts (it has old B values)
- `datasets/thetatree-locomo-r/process/` (old worksheets and keys)
- `research/calibration/` keys
- any file named "KEY" or "answer"
- `datasets/thetatree-locomo-r-v2/` (old labels)

Also do NOT look at the `qa` list of the raw LoCoMo file. The helper scripts keep it out of your worksheets. Do not open the raw file yourself to read questions.

## 3. Setup (once)

Run these from the repository root `/home/user/ThetaTree`:

```bash
cd /home/user/ThetaTree
git fetch origin
git checkout arena/2d59beb7-thetatree || git checkout -b arena/2d59beb7-thetatree origin/arena/2d59beb7-thetatree
git pull --ff-only origin arena/2d59beb7-thetatree
git branch --show-current          # must print: arena/2d59beb7-thetatree
ls research/PROMPT_DATASET_R_V3.md scripts/make_r_v3_worksheet.py scripts/merge_r_v3.py scripts/check_r_v3.py scripts/recheck_r_v3.py
bash scripts/fetch_datasets.sh locomo
```

Setup must show all five files listed by `ls`. If any is missing after `git pull`, stop and report (section 9). Do NOT create the scripts yourself.

If `git checkout` fails with "pathspec did not match", the fetch did not work: check the network to GitHub, run `git fetch origin` again, and retry once. If it still fails, stop and report.

The folder `datasets/thetatree-locomo-r-v3/` does NOT exist yet. That is expected. The helper scripts create it when needed. Do not treat its absence as a problem.

Do NOT run `make_r_v3_worksheet.py` yet. It creates files that must be created exactly once, in step 5.1 of each conversation.

If `git branch --show-current` shows any other branch, stop (section 9). Never create, switch, or push to any other branch. Never force-push.

The raw data goes to `data/locomo/` (git-ignored). Never commit it. The worksheets go to `data/derived/r_v3_worksheets/` (git-ignored). Never commit them either. Only commit the final label files and the notes listed in section 7.

Note: `git status` will show some modified files that are not yours (for example `research/DECISIONS.md`, `.gitignore`). Do not add them. When you commit, add ONLY the paths you name in section 5 and 7.

## 4. The rubric, in short (the file in section 2 is the full authority)

Ask one question for each message: **"If an agent kept only this message, would it still understand the big picture of this conversation?"**

Judge the MESSAGE ALONE. Do not look at other messages to decide. Do not look at questions or evidence. Do not use the message's position, session number, or the citation count.

| Level | Meaning | Example |
|---|---|---|
| 5 | Lasting goal, plan, decision, identity, or big life change that shapes the whole conversation. | "I've decided to move to Berlin next spring and start my own bakery." |
| 4 | General fact or pattern about a person or their life that still matters later. | "My sister has lived abroad for years, so we only talk on holidays." |
| 3 | A specific fact or event with some general meaning. | "I finally finished my first marathon last Sunday." |
| 2 | A specific detail that matters only locally in this conversation. | "The cafe on 5th street had a long line." |
| 1 | Greeting, sign-off, thanks, reaction, filler, a question with no content, or a one-off remark. | "haha yes, same here!" |

Tie-break rules (apply in this order):
1. If the message is between two levels, choose the LOWER level. Exception: if it states a goal, decision, or identity, choose the HIGHER level.
2. A question with no information: at most level 2.
3. Judge content, not length. A long message is not automatically higher.
4. Image-only turn: judge the caption shown in brackets `[image caption: ...]`. If there is no caption, use level 1, write `image-only` as the reason, and write `UNSURE` in notes only if you really cannot tell.
5. Generic platitude about life in general, with no personal fact, event, or plan (for example "Music really brings people together"): level 1 if it is only a reaction or pleasantry; level 2 if it states the speaker's own personal view or value (for example "Music is my way of staying sane"). Never level 3 or higher unless it also states a personal fact, event, or plan.

Rules for your reason: 3 to 8 words, plain English, why you chose the level. Example: "states plan to move abroad".

## 5. Procedure for ONE conversation (repeat for each conversation in section 6)

Let `CONV` be the conversation id, for example `conv-26`.

**Step 5.1. Make the worksheet (once per conversation).**
```bash
python3 scripts/make_r_v3_worksheet.py CONV
```
This writes two local files:
- `data/derived/r_v3_worksheets/CONV.md`: the messages only, one per line, numbered `[0]`, `[1]`, ... Use this to judge.
- `data/derived/r_v3_worksheets/CONV_skeleton.csv`: the row list that the merge script needs. Do not edit it.

If the script says REFUSED, the conversation is already started or done. Do not delete anything. Read section 8 and continue from where you stopped, or report it.

**Step 5.2. Judge in batches of 40 messages.**
- Batch 1 is messages `[0]` to `[39]`. Batch 2 is `[40]` to `[79]`. The last batch can be smaller.
- Before EACH batch: re-read `research/RUBRIC_R1.md` (section 4 of this file is a summary, the rubric file is the authority).
- Read the 40 lines of the batch. Judge each one ALONE.
- Write the batch file: `data/derived/r_v3_worksheets/CONV_bNN.csv`, where NN is the batch number with two digits (`b01`, `b02`, ..., `b11`).

The batch file has exactly this header and one row per message:
```
msg_index,r_level,r_reason,notes
0,1,greeting and empty question,
1,1,greeting and passing status,
2,3,went to support group event,
```
Rules for the rows:
- `msg_index`: the number inside the brackets `[n]` on the worksheet line.
- `r_level`: the integer 1, 2, 3, 4 or 5.
- `r_reason`: 3 to 8 words. Never empty. Do not put commas inside the reason (the file is comma-separated). Write "and" instead.
- `notes`: `UNSURE` if you are really not sure, otherwise leave it empty. For an image-only message with no caption, write `image-only`.
- Every `msg_index` of the batch appears exactly once, in order.

After writing each batch file, check it:
- Count the rows. It must be 40 (or fewer for the last batch).
- The first `msg_index` must be the next number after the last batch. Example: batch 2 starts at 40.
- Every `r_level` is 1–5. Every reason is non-empty.

Do not start the next batch until the current one passes these checks.

**Step 5.3. Second pass (a blind recheck of some messages).** After all batches are written, and BEFORE you merge:
- Pick every message whose `msg_index` is a multiple of 25 (0, 25, 50, ...). Do NOT open the batch files for this step. Judge each picked message again from the worksheet, alone, with the rubric.
- Re-read those messages from the worksheet and write `data/derived/r_v3_worksheets/CONV_recheck.csv` with the header `msg_index,r_level_recheck` and one row per picked message.
- Only then run this command, which compares the two and prints "agreement X of Y" and every disagreement:
  ```bash
  python3 scripts/recheck_r_v3.py CONV
  ```
- Write the X and Y down for the commit message and the report.
- Do not change the batch files because of the recheck unless you find a clear mistake. If you change a row, write that change in the report (section 7). Do not change any level just to match the recheck.

**Step 5.4. Merge and check.**
```bash
python3 scripts/merge_r_v3.py CONV
python3 scripts/check_r_v3.py CONV
```
- The merge writes `datasets/thetatree-locomo-r-v3/labels/CONV.csv`. It refuses to write if any check fails, and prints what is wrong.
- If the merge fails, fix the batch file it names, then run the merge again.
- The check must print `ALL CHECKS PASSED`. It also prints the UNSURE share.
- If the UNSURE share is above 10%, stop this conversation and report it (section 9). Do not commit it.

**Step 5.5. Commit and push this conversation.**
```bash
git add datasets/thetatree-locomo-r-v3/labels/CONV.csv
git commit -m "r-v3 CONV: ROWS rows, UNSURE N, recheck agreement X of Y"
git push origin arena/2d59beb7-thetatree
```
Replace CONV, ROWS, N, X, Y with the numbers you have. If the push is rejected, run `git pull --rebase origin arena/2d59beb7-thetatree` (this only moves your own commits), then push again. If it still fails, stop and report (section 9).

## 6. Conversations and order

Work in this order. The split is approved by the user. Do not change it.

| Conversation | Split | Messages | Batches |
|---|---|---|---|
| conv-26 | train | 419 | 11 |
| conv-42 | train | 629 | 16 |
| conv-43 | train | 680 | 17 |
| conv-48 | train | 681 | 18 |
| conv-49 | train | 509 | 13 |
| conv-50 | train | 568 | 15 |
| conv-30 | dev | 369 | 10 |
| conv-44 | dev | 675 | 17 |
| conv-41 | test | 663 | 17 |
| conv-47 | test | 689 | 18 |

Total: 5,882 messages. Test conversations (conv-41, conv-47) are labelled exactly like the others. Do not look at any test results, and do not tune any rule on them.

The message count you get from the worksheet must match the table. If it does not match, stop and report (section 9).

## 7. Final files (after all 10 conversations)

When all 10 are merged, checked and pushed, do these and commit them in one commit:

1. `python3 scripts/check_r_v3.py` (no argument checks all 10). It must print `ALL CHECKS PASSED` and a total of 5,882 rows.
2. Write `datasets/thetatree-locomo-r-v3/README.md` in plain language with these headings:
   - What v3 is (new blind r labels, rubric R1, A kept only as test target)
   - Files (`labels/CONV.csv`, one per conversation; columns listed)
   - Columns: `sample_id, msg_index, session, dia_id, speaker, split, A_raw, A_norm, r_level, r_score, r_reason, notes, batch_id, rubric_version`
   - How to use: r is the training label; A is the test label; B is not in v3
   - Level counts (from the check output)
   - UNSURE count per conversation
   - Second-pass agreement per conversation (X of Y) and the total
   - Known limits: one labeller (the agent), rubric-bound judgement, LoCoMo is simulated, A has age bias, the split is approved by the user
   - Licence: CC BY-NC 4.0 (same as LoCoMo). Credit LoCoMo (Maharana et al., ACL 2024).
3. Write `datasets/thetatree-locomo-r-v3/CHANGELOG.md` with one entry: date, what was built, which rubric, how many rows.
4. Write `research/R_V3_REPORT.md` with: each conversation's rows, batches, UNSURE count, recheck agreement, any issues, any rule you were unsure about, and the final check output.
5. Commit and push: `git add datasets/thetatree-locomo-r-v3/README.md datasets/thetatree-locomo-r-v3/CHANGELOG.md research/R_V3_REPORT.md` then commit with the message `r-v3: README, changelog, report (5882 rows)` and push to `arena/2d59beb7-thetatree`.

Do not edit the v1 or v2 folders. They stay as they are.

## 8. Recovering after a stop or a restart

- Each finished batch file stays on disk in `data/derived/r_v3_worksheets/`. Look there first.
- Find the last batch with `ls data/derived/r_v3_worksheets/CONV_b*.csv`. Continue with the next batch number.
- Never rewrite a batch file that already passed its checks, unless the merge names a problem in it.
- If a skeleton or label file already exists and you are unsure whether it is right, do not delete it. Report it (section 9).

## 9. Stop conditions (stop, write the problem, and report)

Not stop conditions (do not stop for these): the folder `datasets/thetatree-locomo-r-v3/` not existing yet; finishing one conversation (go straight on to the next); reaching the end of a batch (go straight on to the next batch). Keep working until all 10 conversations are done and the final files are pushed.


Stop and report if any of these happens:
- The worksheet message count differs from section 6.
- A batch cannot be written with valid rows after two tries.
- The UNSURE share for a conversation is above 10%.
- The merge or check fails and you cannot fix it.
- A rule in this file or in the rubric seems wrong or contradicts the data.
- You are on any branch other than `arena/2d59beb7-thetatree` after the setup in section 3, or a push fails twice. Do not commit or push to any other branch. If you already committed a report to another branch, leave it there and mention it in your report.
- You are tempted to use citation counts, questions, or the old v1 labels to set r. Do not. Stop.

To report a problem, write it in `research/SCORING_ISSUES_V3.md` (section, conversation, batch, what happened, what you did), commit it, and push it. Then report in your final message.

## 10. Final report to the user (your last message)

Plain words, short. Give:
- The number of messages labelled (must be 5,882) and conversations done (must be 10).
- Level counts (from the check output).
- UNSURE count total.
- Second-pass agreement total (X of Y).
- Any stop condition that happened, and what you did.
- The paths: `datasets/thetatree-locomo-r-v3/labels/`, `datasets/thetatree-locomo-r-v3/README.md`, `research/R_V3_REPORT.md`.
