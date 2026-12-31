> **SUPERSEDED (round 7).** This prompt used a context rule that was wrong (see DECISIONS D59 and the round 7 notes). Use `research/PROMPT_DATASET_V4_USEFULNESS.md` (one step ahead, all scores each step). Kept as history only.

# PROMPT FOR THE LABELLING AGENT: ThetaTree dataset v3 (dynamic scores, vision v4)
Status: CURRENT. Replaces every earlier labelling prompt (the one-score-per-message prompt, the +1 topic prompt, and the draft dynamic prompt). Do not follow those.

## 0. Read first: what changed, and an apology
We stopped you in the middle of your work. We are sorry for the interruption. The design changed, so here is everything you need.

What changed:
1. **Score scale is now 0 to 10** (whole numbers), not 1 to 5.
2. **The meaning of a score**: how likely this message is to be reused later, given the CURRENT CONTEXT (the messages around it now, see section 2). It is not a general "overview" rating.
3. **Scores are relative to the conversation.** Inside one conversation: 10 = the most reusable message in this conversation so far, 0 = the least. Other conversations do not matter.
4. **Current context is not the whole conversation.** You only look at the last 20 messages, plus up to 10 earlier messages on topics that are still open (your own list). You may only change messages in this context.
5. **Scores can go up, go down, or stay the same**, decided by you, with a reason. There is no fixed rule, no fixed step size and no fixed waiting time. Use your own judgement, like a careful person who remembers the conversation.
6. **Each message keeps every score it takes over time.** You write only the arrival score and the changes. A script builds the full history.
7. **No citation counts, no questions, no evidence, no old labels.** Our labels are the ground truth for this project. The old files are kept in the repo for history only.
8. **No need to reproduce anything exactly.** The labels are yours. Be consistent with your own earlier choices (use the live-topic list and the recheck, section 6).

If any old instruction you have conflicts with this section, this section wins.

## 1. Setup (once)
Your branch is your own session branch: `arena/3972b9d1-thetatree`. Use only that branch. Never push to any other branch. Never force-push.
From `/home/user/ThetaTree`:
```bash
git fetch origin
git branch --show-current                  # must print arena/3972b9d1-thetatree
git merge --no-edit origin/main
ls research/VISION_V4_SPEC.md research/RUBRIC_R1.md scripts/make_topic_worksheet.py scripts/check_topic_r.py scripts/build_r_trajectories.py
bash scripts/fetch_datasets.sh locomo
```
If the merge reports a conflict in a file you already wrote (for example a stop report), keep BOTH versions and tell us in your report. Do not delete your own files. All five `ls` files must exist. If one is missing after the merge, stop and report (section 10).

## 2. The job, in plain words
A chat is a list of messages in order: step 0 is the first message, step 1 the second, and so on. Each conversation is separate.

You read ONE message at a time, in order. Never look ahead. At each step t you do two things.

**Definition: current context at step t** = the messages t-19 to t (the last 20 messages, including the message that just arrived) PLUS up to 10 earlier messages that you keep on your live-topic list (section 5). Nothing else.

**Definition: the score r** = a whole number from 0 to 10, meaning: how likely this message is to be reused later in the conversation, given the current context. 0 = very unlikely to be needed again, 10 = very likely. It is RELATIVE to the conversation so far: use the whole range across the conversation, and keep it consistent.

**Part A. Score the arriving message.** Read only message t. Give it its score r(t, t) (the score it has when it arrives), judged against the current context. Use the rubric `research/RUBRIC_R1.md` as a guide: it asks whether an agent keeping only this message would still understand the big picture. Examples:
- "hi" or "thanks" at the start: 0 or 1.
- A passing remark with no later use: 2 to 3.
- A plan, decision, or fact that will matter later: 7 to 10.
Write one row in `new_r.csv` (section 5).

**Part B. Change earlier messages in the current context.** Decide, yourself, whether any EARLIER message in the current context should now have a different score, because of the new message. Each change is one row in `updates.csv`.
- **Up**: the new message brings back an earlier topic that is likely to be needed again.
- **Down**: the new message shows an earlier message is no longer likely to be needed (for example, the topic was dropped or resolved).
- **Same**: write nothing. Most steps have no change, and that is normal.
Each change: changed_index (the earlier message's index), new_r_level (0 to 10, the NEW score), reason (a few words). You may write any number of changes at a step. Write a change only when the new message gives you a real reason.

**The current score of a message** = its arrival score, or its last changed score. It stays until the next change. A score can go up, down, and up again.

Example (plain):
- Step 3: "my sister's wedding is in June." Arrival score 6 (an important plan).
- Steps 4 to 39: other topics. Message 3 stays at 6.
- Step 40: "still thinking about my sister's wedding." Arrival score 4. Part B: message 3 is back in the topic, so it goes UP to 9. Reason: "wedding topic returns".
- Step 41: "the wedding is cancelled, let's talk about my new job." Part B: message 3 goes DOWN to 3. Reason: "wedding cancelled, topic dropped".

## 3. Rules (must follow)
1. Use only the text of messages and the image caption (shown in brackets). Nothing else.
2. Never open questions, evidence lists, citation counts, or old label files (`datasets/thetatree-locomo-r/`, `datasets/thetatree-locomo-r-v2/`, any skeleton or old worksheet). Do not read the `qa` section of the raw file.
3. Look backwards only. At step t use messages 0 to t. Never use a later message.
4. Every step gets exactly one `new_r.csv` row. Steps are 0, 1, 2 ... with no gaps.
5. In `updates.csv`: changed_index must be an EARLIER message (changed_index < step). The arriving message is never changed in Part B.
6. A message can be changed at most once per step. Several different messages can change in one step.
7. Scores are whole numbers 0 to 10. Never decimals, never 11, never negative.
8. Only change messages in the current context (last 20, or on your live-topic list). The checker counts changes to older messages; these must come from your live-topic list.
9. Judge each score on its own reasoning. Do not copy values between messages or conversations.
10. If unsure about an arrival score, write `UNSURE` in notes. If unsure about a change, do not make it, and note it in your chunk notes.

## 4. Files you write
In `datasets/thetatree-locomo-r-v3/labels/` (create the folder with `mkdir -p` if needed; do NOT recreate a file that exists, it holds your work):
- `CONV_new_r.csv` with header `step,dia_id,r_level,topic,reason,notes`
  - r_level: the arrival score, 0 to 10.
  - topic: 2 to 4 lowercase words. Reuse the same words for the same topic.
  - notes: `UNSURE` or empty.
- `CONV_updates.csv` with header `step,changed_index,new_r_level,reason`
  - new_r_level: the new score, 0 to 10.

Local working files (git-ignored, never commit): `data/derived/topic_worksheets/` (made by the script), `data/derived/topic_work/CONV_topics.md` (your live-topic list), `data/derived/topic_work/CONV_recheck.csv`.

## 5. Your live-topic list (your memory of the open topics)
Keep `data/derived/topic_work/CONV_topics.md`. One line per open topic:
`topic words | message indices | last step seen | current scores`
- Add a line when a new topic appears. Update it at every step where its messages change.
- Remove a topic only when it is closed for good (say why in a note at the end of the file). Keep at most 10 earlier messages on the list for the current context. If you need more, drop the least useful one and say so.
- This list is how you find earlier messages for Part B.

## 6. Working method (chunks of 40 steps)
1. Make the worksheet (messages only): `python3 scripts/make_topic_worksheet.py CONV`. It writes `data/derived/topic_worksheets/CONV.md`.
2. Create the two label files with their headers (section 4) if they do not exist.
3. For each chunk of 40 steps (0 to 39, then 40 to 79, and so on):
   a. Re-read `research/RUBRIC_R1.md` and sections 2 and 3 of this prompt.
   b. Read the 40 worksheet lines. For each step: Part A row, then Part B rows, then update the live-topic list.
   c. Append the rows to the two label files.
   d. Run the partial check: `python3 scripts/check_topic_r.py CONV --partial`. It must print ALL CHECKS PASSED. If not, fix and check again.
   e. Keep notes per chunk: number of steps with no change, up changes, down changes, UNSURE steps, and anything unusual.

## 7. Quality checks
- **Blind recheck every 25th step.** For each step where step % 25 == 0 (0, 25, 50 ...), judge the ARRIVAL score again from the worksheet, without looking at the value you wrote. Write `data/derived/topic_work/CONV_recheck.csv` with header `step,r_level_recheck`. Count how many match `new_r.csv`. Write "agreement X of Y" in your notes. Do not change the old values to match the recheck; if you see a clear mistake, fix it and report it.
- **UNSURE**: if more than 10% of a conversation's steps are UNSURE, stop and report (section 10).

## 8. Finish one conversation
1. Full check: `python3 scripts/check_topic_r.py CONV`. It must print ALL CHECKS PASSED.
2. Build the full history: `python3 scripts/build_r_trajectories.py CONV`. It writes `data/derived/r_trajectories/CONV_r_by_step.csv` (local).
3. Store the compressed full history in the repo:
   ```bash
   mkdir -p datasets/thetatree-locomo-r-v3/trajectories
   gzip -c data/derived/r_trajectories/CONV_r_by_step.csv > datasets/thetatree-locomo-r-v3/trajectories/CONV_r_by_step.csv.gz
   ```
4. Commit the two label files and the compressed trajectory file only:
   ```bash
   git add datasets/thetatree-locomo-r-v3/labels/CONV_new_r.csv datasets/thetatree-locomo-r-v3/labels/CONV_updates.csv datasets/thetatree-locomo-r-v3/trajectories/CONV_r_by_step.csv.gz
   git commit -m "dynamic-r v3 CONV: N steps, up U, down D, UNSURE S, recheck X of Y"
   git push origin arena/3972b9d1-thetatree
   ```
   If the push is rejected: `git pull --rebase origin arena/3972b9d1-thetatree`, then push again. If it still fails, stop and report.
5. Never commit anything under `data/`.

## 9. Order of conversations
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
Total 5,882 steps. Test conversations are labelled exactly like the others. Do not look at any model result. If a worksheet count does not match the table, stop and report.

## 10. Stop conditions (stop, write the problem, and report)
- A check fails twice on the same chunk and you cannot fix it.
- More than 10% UNSURE in a conversation.
- A worksheet count does not match section 9.
- The branch is not `arena/3972b9d1-thetatree`, or a push fails twice.
- You are tempted to use citations, questions, or old labels. Do not. Stop and report.
- A rule here seems wrong or contradicts the data. Write it in `research/SCORING_ISSUES_V3.md`, push it to your branch, and report.
NOT stop conditions: finishing a chunk, finishing a conversation, or a change in your own live-topic list.

## 11. Final files (after all 10 conversations)
1. `datasets/thetatree-locomo-r-v3/README.md` in plain words: what the labels are (arrival score 0 to 10, then changes, up or down, with reasons, relative to the conversation and the current context), the file formats, how the trajectory file is built, counts per conversation, UNSURE per conversation, recheck agreement, known limits (one labeller; LoCoMo is simulated; labels are judgements, not facts about real people).
2. `datasets/thetatree-locomo-r-v3/CHANGELOG.md`: one entry (date, what, how many rows).
3. `research/R_V3_DYNAMIC_REPORT.md`: per conversation: steps, up / down / no-change counts, UNSURE, recheck agreement, problems, final check output.
4. Commit these three and push to `arena/3972b9d1-thetatree`.

## 12. Final report (your last message, plain words, short)
- Steps labelled (must be 5,882) and conversations done (must be 10).
- Totals: up, down and no-change steps. Changes to messages older than the last 20 (from your live-topic list).
- UNSURE total. Recheck agreement total (X of Y).
- Anything you could not do, and why.
- Anything in this prompt that seemed wrong to you.
