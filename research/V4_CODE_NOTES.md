# v4 code notes (for review before the final run)

Plain words. The code implements `research/VISION_V4_SPEC.md`. Modules: `thetatree/dyn_*.py`. Tests: `tests/test_dyn_*.py` (smoke, offline).

## What the code does
- Prefix protocol: the model is causal. Row t (step t) uses messages 0..t only. Tested: changing later messages does not change earlier rows, and feeding one message at a time gives the same row as the full run.
- Output: `10 * sigmoid(z)`, always 0 to 10. Target: the carry-forward label r(i, t) from `trajectories/<conv>_r_by_step.csv.gz`.
- Models: GRU (hidden 32) and a Mamba-style selective block (state 16, width 32; simplified sequential loop, not the CUDA kernel). About 8k params (under 50k).
- Age input: bucket of (t - i), 11 buckets with edges 1, 2, 3, 5, 9, 17, 33, 65, 129, 257 (a learned embedding added in the head). Spec §5 says "age bucket" but does not give edges, so these are my choice.
- Controls: recency, length (percentile of log length among messages 0..t), constant (training mean).
- Metrics: all of spec §7, including majority-bin accuracy next to accuracy, AUC and AP for r >= 7, per-bin and per-conversation bias, overfit gap, 5-seed SD, length partial correlation.
- Pass rule: spec §10, approved in round 6. Margin is 0.10 (my choice; raised from 0.05).

## Fixed in round 6 review
- GRU hidden was 16 and Mamba state/width were not the spec's 16/32. Now GRU 32, Mamba state 16 width 32.
- Age was a raw number. Now a bucket, as the spec says.

## Choices the spec left open (please confirm)
1. Loss: squared error on the 0-10 output, weighted per pair by its target bin's weight. Bin weights are inverse frequency on the training pool only: `N / (4 * count_bin)`.
2. Early stopping: on pooled Spearman of the dev conversations. Max 80 epochs, patience 10 (budget: about 1 to 2 s per epoch at n ~ 680 on CPU).
3. Nested CV (D51, spec §9): outer fold k tests pair k. Inner dev = the next pair (k+1 mod 5). Inner train = the other six conversations. The arch (GRU or Mamba) is chosen by mean inner-dev Spearman over the 5 seeds.
4. Per-conversation step: one conversation is one optimizer step (all its pairs). Conversations are seen in stream order.
5. Bootstrap: 1000 paired conversation resamples for the difference from the best control. 500 for the length partial correlation.
6. Pass rule: "best control" = the control with the highest pooled Spearman. "3 of 5 folds" = folds where the model's mean Spearman beats that control.

## Round 7 update (current)
- Model: causal re-run attention (D63), locked. GRU and Mamba-style block removed.
- Labels: new labelling run (v4, usefulness, one step ahead) not started yet; old v3 labels are history.
- Split: conversation-level 80/20 (5 folds, 2 conversations held out each) accepted by the user.
- CPU timing: about 35 s per conversation per epoch at n=680 (measured). Real GPU timing comes from the Kaggle smoke run.

## Not done yet
- Run 2 (MiniLM layer 6 unfrozen, D56): `build_top_encoder` exists and is tested on a tiny random BERT. It is NOT wired into `dyn_run.py` yet. Run 1 first.
- Real MiniLM: the sandbox cannot reach Hugging Face. The real MiniLM run is only on Kaggle (`kaggle/dyn_v4/`, workflow `kaggle-dyn-v4.yml`, manual start). Its first step checks that all 10 label trajectories exist on the branch, and stops if any is missing.
- Labels: conv-26 and conv-42 are on the labelling branch (`arena/3972b9d1-thetatree`) as of this note. They load and match LoCoMo (419 and 629 steps, dia_id order matches). The other 8 are pending.

## Early look at the controls (2 conversations only, not a result)
On conv-26 and conv-42 together: length control Spearman 0.56, recency -0.03. Length is a strong control, so the model has to beat length, not only recency.
