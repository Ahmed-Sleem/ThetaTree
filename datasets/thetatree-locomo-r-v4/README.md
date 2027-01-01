# ThetaTree dataset v4: dependency labels (sparse, round 8, D64)

Plain language. Built from LoCoMo (Maharana et al., ACL 2024, CC BY-NC 4.0). The message text is not stored here: fetch it with `bash scripts/fetch_datasets.sh locomo`.

## Status

EMPTY. The labels have not been written yet. The rule-based labels and the rejected round-8 sets were removed. The labelling agent writes the new labels with `research/PROMPT_DATASET_V4_SPARSE.md`.

## What the labels are

At each step t, the next message t+1 is read. Each earlier message i (i <= t) that t+1 depends on gets one row: a score from 1 to 10, two exact quotes (one from t+1, one from message i), and a reason code. A message with no row has score 0 at that step. Nothing is carried forward.

## Files

- `labels/<sample>_refs.csv`: the rows (header: step,message_index,score,quote_next,quote_old,code,note).
- `labels/<sample>_recheck.csv`: 10 blind re-judged steps per conversation.
- `trajectories/<sample>_r_by_step.csv.gz`: written by the checker after a PASS. One row for every pair (step, message) with message <= step, 0 where there is no label. This is the file the model reads.

## Checks

```
python3 scripts/check_r_v4.py <sample>              # must print PASS
python3 scripts/check_r_v4.py <sample> --write-gz   # after PASS only
```
The checker refuses quotes that are not exact parts of the cited messages, formula-like patterns, one-score spreads, and recheck disagreement.
