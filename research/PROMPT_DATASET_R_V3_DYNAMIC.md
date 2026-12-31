# PROMPT FOR THE DATASET AGENT: dataset v3, dynamic r labels (change log)
SUPERSEDED (2026-12-30) by `research/PROMPT_DATASET_V4_DYNAMIC.md` (scale 0-10, current context, trajectories). Do not follow this file.
Replaces: `research/PROMPT_DATASET_R_V3_TOPIC.md` (superseded: it used a fixed +1 rule) and the addendum "one value per message" (superseded: it removed the per-step values).

## 0. Setup (once)
Your branch is your own session branch: `arena/3972b9d1-thetatree`. Use only that branch. Never push to another branch. Never force-push.
From `/home/user/ThetaTree`:
```bash
git fetch origin
git branch --show-current            # must print arena/3972b9d1-thetatree
git merge --no-edit origin/main
ls research/RUBRIC_R1.md scripts/make_topic_worksheet.py scripts/check_topic_r.py scripts/build_r_trajectories.py
bash scripts/fetch_datasets.sh locomo
```
All four files must exist. If not, stop and report (section 8).

## 1. What you are doing, in plain words
Each conversation is a chat, with messages in order: step 0 is the first message, step 1 the second, and so on. You read ONE message at a time, in order, and you never look ahead. The conversations are separate. Nothing you decide in one conversation affects another.

At every step t you do two things. You decide everything yourself, with your own judgement, like a careful reader who remembers the conversation so far. There is no fixed formula, no fixed step size, and no fixed waiting time.

**Part A: score the new message.** Read only message t. Ask: "How likely is this message to be needed or reused later in this conversation?" Use the rubric `research/RUBRIC_R1.md` as your guide (it asks whether an agent keeping only this message would still understand the big picture). Give a whole number from 1 (not needed later) to 5 (very likely needed later). Examples: "hi" is 1, even as the first message. A lasting plan or an important fact is 4 or 5. Write one row in `new_r.csv`: step, dia_id, r_level, topic, reason, notes.
- `topic`: 2 to 4 lowercase words for what the message is about. Reuse the same words for the same topic.

**Part B: decide which EARLIER messages change now.** Because of message t, does the value of an earlier message need to change? Look back at the messages that still matter to the conversation. Decide yourself:
- **Up:** the message brings back an earlier topic that is likely to matter again, for example after a break.
- **Down:** the message shows that an earlier topic is no longer the focus, or that an earlier message is no longer likely to be needed.
- **No change:** do nothing. Most steps have no change, and that is normal.
For each change, write one row in `updates.csv`: step = t, changed_index = the earlier message's index, new_r_level = its new value (1 to 5), reason = a few words. There is no limit on how many you write per step. Write only when the new message gives you a real reason.

**The current value of a message** = its arrival value in `new_r.csv`, or its last value in `updates.csv` if it has been changed. Values hold until the next change. A message's value can go up, go down, and go up again.

Example (plain): Step 3: "my sister's wedding is in June", value 4. Steps 4 to 39: other topics; step 3's value stays 4. Step 40: "still thinking about my sister's wedding". Part A: step 40 gets 3. Part B: step 3 goes up, to 5 (its topic is back). Step 41: "the wedding is cancelled, let's talk about my new job". Part B: step 3 goes down, to 2 (no longer the focus). Each change is a judgement with a reason.

## 2. Rules (must follow)
1. Use only the message text and the image caption (shown in brackets). Use nothing else.
2. Never open the questions, the evidence lists, citation counts, or any old label file (`datasets/thetatree-locomo-r/`, `datasets/thetatree-locomo-r-v2/`, skeleton files). Do not read the raw file's `qa` section.
3. Look only backwards. At step t you may use messages 0 to t only. Never use a later message.
4. Every step gets exactly one `new_r.csv` row. Steps are 0, 1, 2 ... with no gaps.
5. In `updates.csv`, changed_index must be an EARLIER message: changed_index < step. Never change the message that arrives at this step in Part B.
6. Each message can be changed at most once per step. Two different messages can change in the same step.
7. Values are whole numbers 1 to 5 only. Never 0, never 6, never a decimal.
8. Judge each change on its own. Do not copy a change from another message or another conversation.
9. If you are unsure about a step's arrival value, write `UNSURE` in its notes. If you are unsure about a change, do not make it, and say so in your chunk notes.

## 3. Working method (chunks of 40 steps)
1. Make the worksheet: `python3 scripts/make_topic_worksheet.py CONV` (writes `data/derived/topic_worksheets/CONV.md`, local, git-ignored).
2. Create the two label files, if they do not exist yet, with these headers (do not recreate them if they exist; they hold your work):
   - `datasets/thetatree-locomo-r-v3/labels/CONV_new_r.csv`: `step,dia_id,r_level,topic,reason,notes`
   - `datasets/thetatree-locomo-r-v3/labels/CONV_updates.csv`: `step,changed_index,new_r_level,reason`
   Create the folder with `mkdir -p` if needed.
3. Keep a local live-topic list: `data/derived/topic_work/CONV_topics.md` (git-ignored). One line per topic: `topic words | message indices | last step seen | current values`. Update it every chunk. This is how you find earlier messages for Part B.
4. For each chunk of 40 steps (steps 0 to 39, then 40 to 79, and so on):
   a. Re-read `research/RUBRIC_R1.md` and sections 1 and 2 of this file.
   b. Read the 40 worksheet lines. For each step: write its Part A row, then its Part B changes.
   c. Append the rows to the two label files. Update the live-topic list.
   d. Run the partial check: `python3 scripts/check_topic_r.py CONV --partial`. It must print ALL CHECKS PASSED. If not, fix the rows and check again.
5. Keep count per chunk: number of up, down and no-change steps, and UNSURE steps. Put these in your chunk notes for the report.

## 4. Quality checks
- **Blind recheck every 25th message.** For each step where step % 25 == 0 (0, 25, 50, ...), judge the ARRIVAL value again from the worksheet, without looking at the value you wrote. Write `data/derived/topic_work/CONV_recheck.csv` with the header `step,r_level_recheck`. Count how many match the value in `new_r.csv`. Write "agreement X of Y" in your notes. Do not change the old values to match the recheck unless you see a clear mistake, and if you do, report it.
- **UNSURE:** if more than 10% of a conversation's steps are UNSURE, stop and report (section 8).

## 5. Finish one conversation
1. Run the full check: `python3 scripts/check_topic_r.py CONV`. It must print ALL CHECKS PASSED.
2. Build the full history locally to be sure it works: `python3 scripts/build_r_trajectories.py CONV`. It must finish without error. (The output stays local; do not commit it.)
3. Commit only the two label files:
   ```bash
   git add datasets/thetatree-locomo-r-v3/labels/CONV_new_r.csv datasets/thetatree-locomo-r-v3/labels/CONV_updates.csv
   git commit -m "dynamic-r v3 CONV: N steps, up U, down D, same-step changes C, UNSURE S, recheck X of Y"
   git push origin arena/3972b9d1-thetatree
   ```
   If the push is rejected, run `git pull --rebase origin arena/3972b9d1-thetatree`, then push again. If it still fails, stop and report.
4. Never commit anything in `data/`.

## 6. Order of conversations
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
Total: 5,882 steps. Test conversations are labelled exactly like the others. Do not look at any test result. If a worksheet count does not match this table, stop and report.

## 7. Final files (after all 10 conversations)
1. `datasets/thetatree-locomo-r-v3/README.md` in plain words: what the labels are (a value per message when it arrives, then changes at later steps, up or down, chosen by the labeller), the two file formats, how to rebuild the full history, counts per conversation, UNSURE per conversation, recheck agreement, known limits (one labeller; LoCoMo is simulated; the labels are judgements).
2. `research/R_V3_DYNAMIC_REPORT.md`: per conversation, steps, up / down / same-step counts, UNSURE, recheck agreement, problems, and the final check output.
3. Commit both files and push to `arena/3972b9d1-thetatree`.

## 8. Stop conditions (stop, write the problem, and report)
- The check fails twice on the same chunk and you cannot fix it.
- More than 10% UNSURE in a conversation.
- A worksheet count does not match section 6.
- The branch is not `arena/3972b9d1-thetatree`, or a push fails twice.
- You are tempted to use citations, questions or old labels. Do not. Stop and report.
- A rule here seems wrong or contradicts the data. Write it in `research/SCORING_ISSUES_V3.md`, push it to your branch, and report.
Not stop conditions: finishing a chunk, finishing a conversation.

## 9. Final report (plain words, short)
- Steps labelled (must be 5,882) and conversations done (must be 10).
- Totals: up, down, no-change steps, changes per conversation.
- UNSURE total. Recheck agreement total (X of Y).
- Anything you could not do, and why.
