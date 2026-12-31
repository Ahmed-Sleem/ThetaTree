# ThetaTree LoCoMo r-label dataset — v3 (dynamic)

v3 is the dynamic r(i, t) dataset for the new scorer described in `research/VISION_V4_SPEC.md`.
v1 (`datasets/thetatree-locomo-r/`) and v2 (`datasets/thetatree-locomo-r-v2/`) are kept unchanged.

In v3, a message's score is **not fixed**. Every message gets a score from 0 to 10 when it arrives; later messages can raise, lower, or leave that score alone. The score means "how likely is this message to be reused later, given the current context", judged by our labelling agent using rubric `research/RUBRIC_R1.md`. No citation counts, questions, or evidence lists were used.

## Files

| path | what it is |
|---|---|
| `labels/CONV_new_r.csv` | one row per message at arrival (10 conversations, 5,882 rows total) |
| `labels/CONV_updates.csv` | every later change to an earlier message, with a reason (1,912 rows total) |
| `trajectories/CONV_r_by_step.csv.gz` | the full carry-forward history r(i, t) for all i ≤ t, one gzipped CSV per conversation (1,795,513 rows total) |

`CONV` is one of `conv-26`, `conv-30`, `conv-41`, `conv-42`, `conv-43`, `conv-44`, `conv-47`, `conv-48`, `conv-49`, `conv-50`. The approved split is unchanged (`datasets/thetatree-locomo-r/split.csv`): train = conv-26, 42, 43, 48, 49, 50; dev = conv-30, 44; test = conv-41, 47.

The message text is **not** in this folder. Fetch LoCoMo with `bash scripts/fetch_datasets.sh locomo` (CC BY-NC 4.0, Maharana et al., ACL 2024), then use `python scripts/make_topic_worksheet.py CONV` to regenerate the message-only worksheet.

## Columns

`labels/CONV_new_r.csv`: `step,dia_id,r_level,topic,reason,notes`
- `step`: message index in the conversation (0-based).
- `dia_id`: session and message id from LoCoMo, e.g. `D1:1`.
- `r_level`: integer 0–10 at arrival. Relative to the conversation: 10 = most reusable so far, 0 = least. No normalisation across conversations.
- `topic`: 2–4 lowercase words naming the topic.
- `reason`: short phrase naming the content that drove the score.
- `notes`: `UNSURE` or empty. Zero `UNSURE` in v3.

`labels/CONV_updates.csv`: `step,changed_index,new_r_level,reason`
- `step`: the step at which the change was written.
- `changed_index`: an **earlier** message index (< step). Updates to the current or a future message are forbidden by the validator.
- `new_r_level`: the new integer 0–10 value at that step (may be up, down, or the same as before).
- `reason`: short phrase explaining the change.

`trajectories/CONV_r_by_step.csv.gz`: `step,message_index,r_level`
- One row for every pair (i, t) with i ≤ t. The value is the carry-forward score: the arrival score, or the most recent update at or before step t.
- Total: 1,795,513 rows (spec estimate ~1.8 million). 1,648 of the 1,912 update rows actually changed the carried value; the other 264 restated the current value.

## How to read and rebuild

Current score of message i at step t = `r_level` in the trajectory gzip for `(step=t, message_index=i)`.
To rebuild from the label CSVs:

```bash
for c in conv-26 conv-30 conv-41 conv-42 conv-43 conv-44 conv-47 conv-48 conv-49 conv-50; do
  python3 scripts/check_topic_r.py "$c"      # validate labels and context rules
  python3 scripts/build_r_trajectories.py "$c"  # carry-forward, writes data/derived/r_trajectories/
done
```

`scripts/check_topic_r.py` checks row counts, index order, 0–10 range, `UNSURE` count, and that every update targets a strictly earlier message in the current context (last 20 messages plus up to 10 earlier live-topic messages). All 10 conversations pass.

## Known limits

- Labels come from one labelling agent under approved rubric R1; no independent second labeller. Blind same-agent recheck on steps `0, 25, 50, ...` agreed on 230 of 240 (95.8%); see `research/R_V3_DYNAMIC_REPORT.md` for the conv-42 discrepancy.
- The context is local (last 20 + up to 10 earlier live-topic messages), not the whole conversation. An old fact outside that context is not changed.
- Score 0 never occurs in the arrival labels; the lowest used value is 1 (greetings, thanks, reactions, filler, and empty questions).
- LoCoMo conversations are simulated by language models, not recorded from people.
- The test measures agreement with our labels, not ground-truth real reuse.

Licence: CC BY-NC 4.0 (same as v1 and v2). Attribution: LoCoMo (Maharana et al., ACL 2024).
