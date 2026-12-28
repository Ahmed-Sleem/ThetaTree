# PROMPT FOR THE DATASET AGENT — LoCoMo r-label dataset, v1 (rubric R1)

Copy everything below the line into a new agent session.

---

## 1. What this project is (read this first)

We are building **ThetaTree**, an idea about memory for AI agents. An agent stores its own past messages as points on a sphere. Each point has:
- an **angle θ** (what the message is about), and
- a **radius r** (how much the message is an overview that is needed later).

When an agent starts a new task, it loads the points it needs, with overview points (high r) always included. To test whether this works, we need to know which past messages were important later. We do not have that label. **Your job is to create it for one public dataset.**

The dataset is **LoCoMo** (a published benchmark of long chat conversations between two people, with questions that point to the chat messages needed to answer them). We will use your labels to test the idea.

## 2. Your job, in one sentence

For every message in the 10 LoCoMo conversations, write two scores by hand, following the rules below exactly, and commit the results to the repository.

The two scores are:
- **A — Future usefulness (evidence-based):** how much later questions depend on this message, weighted by how far ahead those questions are.
- **B — Overview-ness (judged from the message alone):** would an agent that kept only this message still understand the big picture of the conversation?

## 3. Ground rules (non-negotiable)

1. **Score by hand.** You do not write scoring code, and you do not use any scoring tool. The only arithmetic you may use is simple addition, and you must check it yourself.
2. **Never guess.** If you are not sure about a B level, write `UNSURE` in the notes column and leave the reason explained. Never invent a score.
3. **Never change the raw data.** `data/locomo/` is read-only. Do not edit, rename, or delete anything in it.
4. **Never copy scores.** Do not copy from another file, from another conversation, or from the calibration key.
5. **Never tune rules on the test conversations.** Test conversations are `conv-41` and `conv-47`. Score them like the others. Do not look at their scores while you decide how to apply a rule.
6. **Never commit raw data.** Commit only the files named in §6.
7. **Stop and report** when a rule seems wrong or the data does not match what this prompt says. Do not decide alone. Write the problem in `research/SCORING_ISSUES.md`, commit, push, and report it.

## 4. Setup (do this first)

1. Work only on the branch assigned to your session (shown in your session info). Do not hardcode a branch name from this document. Never create, rename, or switch branches.
2. Make sure the data is present: `bash scripts/fetch_datasets.sh locomo`.
   The file you need is `data/locomo/data/locomo10.json`. It contains 10 conversations.
3. Read these files in full, in this order:
   - `research/SCORING_INSTRUCTIONS.md` (the full scoring rules; this is your main reference)
   - `research/DECISIONS.md` (decision D6 and D8)
   - `research/calibration/CALIBRATION_R1_ITEMS.md` (calibration items)
4. Do not open `research/calibration/CALIBRATION_R1_KEY.md`.

## 5. Step-by-step plan

### Step 1 — Calibration (required before any real scoring)
1. Score the 30 items in `CALIBRATION_R1_ITEMS.md` using the B rubric (§8 below).
2. Write your answers to `research/calibration/CALIBRATION_R1_RESULTS_<your_name>.csv` with columns `item,dia_id,B_level,B_reason`.
3. Commit and push that file. Then message the auditor (in your final report) that calibration is done. The auditor will compare your answers with the key.
4. If the auditor reports that you missed more than 4 of 30, stop and wait for instructions.

### Step 2 — Conversation order
Score conversations in this order, one at a time: `conv-26`, `conv-30`, `conv-41`, `conv-42`, `conv-43`, `conv-44`, `conv-47`, `conv-48`, `conv-49`, `conv-50`.

Message counts (for planning): conv-26 419, conv-30 369, conv-41 663, conv-42 629, conv-43 680, conv-44 675, conv-47 689, conv-48 681, conv-49 509, conv-50 568. Total 5,882.

### Step 3 — For each conversation

**3a. Build the message list.**
- Walk through `conversation` in order: `session_1`, `session_2`, and so on (sort by the number). Skip the `*_date_time` keys.
- Each turn in a session has `dia_id`, `speaker`, and `text`. Each turn is one message.
- Number the messages `msg_index` = 0, 1, 2, … in that order.
- Let `N` = the total number of messages in the conversation.
- If a turn has an image (`img_url`), it is still one message. Score its text. If the text is empty, judge the `blip_caption` if present; if neither exists, B_level = 1 and note `image-only`.

**3b. Compute A by hand (worksheet).**
- Create `data/derived/r_labels/worksheets/<sample_id>_A.md` and write a tally there.
- Go through the `qa` list **one question at a time**. For each question, read its `evidence` list (dia_ids such as `D1:3`). For each dia_id, add the question to that message's tally.
- Count all evidence references you used. This total must equal the number of dia_ids in all `qa[].evidence` lists in the conversation. Write both numbers in the worksheet. If they do not match, recount until they do. If they still do not match, stop and report.
- Check that each evidence dia_id exists in the conversation. If one does not, stop and report it.
- For each message `i`, compute:
  - `d(i) = N - 1 - msg_index(i)`
  - `A_raw(i) = sum of d(i)` once for each question that cites `dia_id(i)`. (A message cited by 3 questions gets `3 × d(i)`.)
  - If no question cites it, `A_raw(i) = 0`.
- `A_norm(i) = A_raw(i) / max A_raw in this conversation`, rounded to 4 decimals. If the max is 0, all `A_norm` are 0.

**3c. Score B by hand (batches of 40).**
- Work through the messages in batches of 40 (batch 1 = messages 0–39, batch 2 = 40–79, and so on).
- **Before each batch,** re-read §8 (the B rubric). It is short.
- For each message, judge it **alone**, with the question: "If an agent kept only this message, would it still understand the big picture of this conversation?"
- **Do not look at the `qa` list or the evidence lists while you score B.** Those belong to A.
- Write `B_level` (1–5) and `B_reason` (3–8 words) for each message.
- After the batch, check: 40 rows (or fewer for the last batch), each level 1–5, each row has a reason.

**3d. Write the CSV.** `data/derived/r_labels/<sample_id>.csv` with this exact header:

```
sample_id,msg_index,speaker,session,dia_id,A_raw,A_norm,B_level,B_score,B_reason,notes,batch_id,rubric_version
```

- `B_score` = `(B_level - 1) / 4` written with 2 decimals (1→0.00, 2→0.25, 3→0.50, 4→0.75, 5→1.00).
- `notes` = `UNSURE` if you were unsure, `image-only` if relevant, otherwise empty.
- `batch_id` = for example `conv-26_b01`.
- `rubric_version` = `R1`.
- Each message appears exactly once.

**3e. Run the checks by hand (after the whole conversation).**
- [ ] Row count = N.
- [ ] Each `B_level` is an integer 1–5 and each `B_score` matches it.
- [ ] Each row has a non-empty `B_reason`.
- [ ] Your evidence total (after rule R1-E in SCORING_INSTRUCTIONS §3b) matches 2,819.
- [ ] Every `A_norm` is between 0 and 1, and the maximum in the conversation is exactly 1 (unless all are 0).
- [ ] Every evidence dia_id appears in your CSV.
- [ ] Count the `UNSURE` rows. If more than 10% of the conversation, stop and report.
- Write the check results and the counts in your conversation report (see §7).

**3f. Commit and push after each batch of B and after the checks.** Do not wait until the end.

### Step 4 — Final report (after all 10 conversations)
Write `data/derived/r_labels/REPORT.md` with: each conversation's row count, the UNSURE count, the evidence total, the check results, and any issues. Commit and push. Then send the final report.

## 6. Files you may write (only these)
- `data/derived/r_labels/<sample_id>.csv`
- `data/derived/r_labels/worksheets/<sample_id>_A.md`
- `data/derived/r_labels/REPORT.md`
- `research/calibration/CALIBRATION_R1_RESULTS_<your_name>.csv`
- `research/SCORING_ISSUES.md` (only when you stop and report)

Do not write anywhere else.

## 7. Git rules
- Branch: `arena/9e95e48a-thetatree` only.
- Commit after every batch and every check. Message format: `r-labels <sample_id> batch <n>: <rows> rows, <unsure> unsure`.
- Before each push: `git fetch origin` then `git pull --rebase origin arena/9e95e48a-thetatree`. Never force-push.
- If a push fails, fetch, rebase, and push again. If it still fails, stop and report.
- Never commit `data/locomo/` or any downloaded archive. Your derived CSVs in `data/derived/r_labels/` are committed; the rest of `data/` is ignored by Git.

## 8. Rubric R1 for score B (overview-ness)

Question: **"If an agent kept only this message, would it still understand the big picture of this conversation?"**

| Level | Meaning | Example |
|---|---|---|
| 5 | States a lasting goal, plan, decision, identity, or big life change that shapes the whole conversation. | "I've decided to move to Berlin next spring and start my own bakery." |
| 4 | States a general fact or pattern about a person or their life that still matters later. | "My sister has lived abroad for years, so we only talk on holidays." |
| 3 | A specific fact or event with some general meaning. | "I finally finished my first marathon last Sunday." |
| 2 | A specific detail that matters only locally in the conversation. | "The cafe on 5th street had a long line." |
| 1 | Greeting, filler, reaction, thanks, a question with no content, or a one-off remark. | "haha yes, same here!" |

Tie-breaks:
- Between two levels: choose the **lower** level, unless the message states a goal, decision, or identity. Then choose the higher level.
- A question with no information is at most level 2.
- Judge content, not length.
- Do not use the evidence or questions to decide B.

## 9. When to stop and report
- Calibration: more than 4 misses of 30.
- More than 10% UNSURE in one conversation.
- An evidence id that is not listed in `research/DATASET_ISSUES.md` is missing from the conversation, or your total does not match 2,819 after recounting.
- A check fails and you cannot fix it.
- A rule in this prompt seems wrong.

Stop, write `research/SCORING_ISSUES.md`, commit, push, and report. Do not continue to the next conversation until the issue is answered.

## 10. Final report format
- Calibration: your score out of 30 (the auditor fills in the comparison).
- Per conversation: sample_id, rows, batches, UNSURE count, evidence total, check results, issues.
- Commit hashes for the last commit of each conversation.
