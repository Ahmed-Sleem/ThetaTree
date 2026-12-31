# PROMPT FOR THE DATASET AGENT: dataset v3, topic-reopen labels
SUPERSEDED (2026-12-30) by `research/PROMPT_DATASET_R_V3_DYNAMIC.md`: it used a fixed +1 rule, which the user rejected. Do not follow this file.
Date: 2026-12-30. Read every section once before you start. Re-read sections 2 and 3 before every chunk of 40 steps.

## 0. Setup (once)
Your branch is your own session branch: `arena/3972b9d1-thetatree`. Use only that branch. Never push to any other branch. Never force-push.
From `/home/user/ThetaTree`:
```bash
git fetch origin
git branch --show-current            # must print arena/3972b9d1-thetatree
git merge --no-edit origin/main
ls research/RUBRIC_R1.md scripts/make_topic_worksheet.py scripts/check_topic_r.py
bash scripts/fetch_datasets.sh locomo
```
All three `ls` files must exist. If one is missing, stop and report (section 8). The folder `datasets/thetatree-locomo-r-v3/labels/` may not exist yet; create it with `mkdir -p` when you first write there.

## 1. What you are doing, in plain words
Each chat has messages in order: step 0 is the first message, step 1 the second, and so on. Go through them ONE AT A TIME, in order. Do not skip ahead.

At each step t you do TWO things:

**Part A. Score the new message.** Read only message t. Judge it with the rubric R1 (`research/RUBRIC_R1.md`), asking: "If an agent kept only this message, would it still understand the big picture?" Give it a level from 1 to 5.
- A "hi" or a thank-you is level 1. An important life fact is level 3 to 5.
- Judge it alone. Do not decide its level from later messages. Later messages can only change it through Part B.
- Write one row in `new_r.csv`: step, dia_id, r_level, topic, reason, notes.
- `topic`: 2 to 4 words naming what the message is about, for example `sister wedding` or `dog adoption`. Reuse the SAME words for the same topic every time. Lowercase.

**Part B. Check for reopened topics.** Look at the EARLIER messages (0 to t-10). Does message t bring back a topic that was discussed earlier, after a break in which that topic was not mentioned for at least 10 messages? If yes, for EACH such earlier message j, write one row in `reopen.csv`:
- step = t; reopened_index = j; new_r_level = (j's current level) + 1; reason = a few words.
- A message can be reopened several times over a chat. Each time it goes up by exactly 1, to at most 5.
- Most steps have NO reopen rows. That is normal.

**Current level of a message** = its level in `new_r.csv`, plus 1 for each earlier reopen row that named it (the latest value wins). Levels never go down.

Example (dump simple):
- Step 3: "I'm really nervous, my sister's wedding is in June." Part A: level 4, topic `sister wedding`.
- Steps 4 to 30: other topics.
- Step 40: "Still thinking about my sister's wedding." Part A: level 2, topic `sister wedding`. Part B: the topic was quiet from step 4 to 39 (more than 10 messages), so step 3 is reopened: row step=40, reopened_index=3, new_r_level=5, reason `wedding topic returns`. Level 4 becomes 5 (it was 4, plus 1).

Why this matters: a message on an old topic that comes back is more likely to be needed now. The labels record that.

## 2. Rules (must follow)
1. Judge with the message text and the image caption (shown in brackets) only.
2. Never open the questions, the evidence lists, citation counts, or any old label file (`datasets/thetatree-locomo-r/`, `datasets/thetatree-locomo-r-v2/`, any skeleton file). Do not look at the raw file's `qa` section.
3. Every step gets EXACTLY ONE `new_r.csv` row. Steps are 0, 1, 2 ... with no gaps.
4. A reopen needs: the earlier message index j is at most t-10, AND the topic was not mentioned between j and t for at least 10 messages. If you are not sure, do NOT reopen. Put a note in your chunk notes (section 4).
5. A reopen is always +1. Never +2. Never above 5. Never lower a level.
6. Part A never uses a later message. Part B uses only messages up to t.
7. Keep the topic words consistent. If you are unsure whether two topics are the same, use the same words only when the content is clearly the same.
8. Text in the worksheet is the only source. Do not invent content.

## 3. Working method (chunks of 40 steps)
1. Make the worksheet for the conversation (messages only):
   `python3 scripts/make_topic_worksheet.py CONV`
   It writes `data/derived/topic_worksheets/CONV.md` (local, git-ignored). Use it to read the messages.
2. Create the two label files with headers, if they do not exist yet:
   - `datasets/thetatree-locomo-r-v3/labels/CONV_new_r.csv` with the header `step,dia_id,r_level,topic,reason,notes`
   - `datasets/thetatree-locomo-r-v3/labels/CONV_reopen.csv` with the header `step,reopened_index,new_r_level,reason`
   Do NOT recreate them if they exist; they hold your work. Continue from the last step.
3. Keep a local topic list: `data/derived/topic_work/CONV_topics.md` (git-ignored). One line per topic: `topic words | message indices | last step`. Update it every chunk. Use it to find earlier messages for the Part B check. Create the folder with `mkdir -p`.
4. For each chunk of 40 steps (for example steps 0 to 39):
   a. Re-read `research/RUBRIC_R1.md` and sections 1 and 2 of this file.
   b. Read the 40 worksheet lines. For each step: write its Part A row, then do its Part B check, then write the reopen rows.
   c. Append the rows to the two label files. Update the topic list.
   d. Run the partial check: `python3 scripts/check_topic_r.py CONV --partial`. It must print ALL CHECKS PASSED. If not, fix the rows and check again.
   e. Commit is NOT needed after each chunk. Continue to the next chunk.
5. Notes for the report: for each chunk, count the reopen rows you wrote, the steps you were unsure about (set `notes` to `UNSURE` in new_r.csv for that step), and anything strange.

## 4. Quality checks
- **UNSURE:** if more than 10% of a conversation's steps are marked UNSURE, stop and report (section 8).
- **Second pass (blind recheck):** for steps where step % 50 == 0 (0, 50, 100, ...), judge the new message again with the rubric, WITHOUT looking at your earlier value. Write `data/derived/topic_work/CONV_recheck.csv` with header `step,r_level_recheck`. Then count how many match the value in `new_r.csv`. Write it down: "agreement X of Y". Do not change the first values to match the recheck unless you see a clear mistake; if you change one, write it in the report.

## 5. Finish one conversation
1. Run the full check: `python3 scripts/check_topic_r.py CONV`. It must print ALL CHECKS PASSED. The check requires one row for every step.
2. Commit only the two label files:
   ```bash
   git add datasets/thetatree-locomo-r-v3/labels/CONV_new_r.csv datasets/thetatree-locomo-r-v3/labels/CONV_reopen.csv
   git commit -m "topic-r v3 CONV: N steps, E reopen events, UNSURE U, recheck X of Y"
   git push origin arena/3972b9d1-thetatree
   ```
   Replace the placeholders with your numbers. If the push is rejected, run `git pull --rebase origin arena/3972b9d1-thetatree`, then push again. If it still fails, stop and report.
3. Do not commit anything in `data/`.

## 6. Order of conversations (message counts from the approved split)
| Conversation | Split | Steps |
|---|---|---|
| conv-26 | train | 419 |
| conv-42 | train | 629 |
| conv-43 | train | 680 |
| conv-48 | train | 681 |
| conv-49 | train | 509 |
| conv-50 | train | 568 |
| conv-30 | dev | 369 |
| conv-44 | dev | 675 |
| conv-41 | test | 663 |
| conv-47 | test | 689 |
Total: 5,882 steps. Test conversations (conv-41, conv-47) are labelled exactly like the others. Do not look at any test result.
If the worksheet count does not match the table, stop and report.

## 7. Final files (after all 10 conversations)
1. Write `datasets/thetatree-locomo-r-v3/README.md` in plain language: what the labels are (level per message at arrival; reopen steps that raise an old message by 1), the two file formats, how to read them, the rule, counts per conversation, UNSURE per conversation, recheck agreement, known limits (one labeller; LoCoMo is simulated; the labels are judgements, not facts).
2. Write `research/R_V3_TOPIC_REPORT.md`: per conversation, steps, reopen events, UNSURE count, recheck agreement, problems, and the final check output.
3. Commit those two files and push to `arena/3972b9d1-thetatree`.

## 8. Stop conditions (stop, write the problem, and report)
- The check fails twice on the same chunk and you cannot fix it.
- More than 10% UNSURE in a conversation.
- The worksheet count does not match section 6.
- The branch is not `arena/3972b9d1-thetatree`, or a push fails twice.
- You are tempted to use citations, questions, or old labels. Do not. Stop and report.
- A rule here seems wrong or contradicts the data. Write it in `research/SCORING_ISSUES_V3.md`, push it to your branch, and report.

NOT stop conditions: finishing a chunk, finishing a conversation, or the end of a day. Keep working until all 10 are done.

## 9. Final report (your last message, plain words, short)
- Steps labelled (must be 5,882) and conversations done (must be 10).
- Total reopen events, and how many per conversation.
- Level counts (from the checks).
- UNSURE total.
- Recheck agreement total (X of Y).
- Anything you could not do, and why.
