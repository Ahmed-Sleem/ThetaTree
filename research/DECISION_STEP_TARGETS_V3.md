# Decision: how the v3 labels train the time-ordered model (round 4)
Date: 2026-12-30. Plain language.

## Question (from the user)
The model's score for a message changes as the chat grows (the shift rule). Does the dataset need a saved r for each message at each step, so that all of them can be trained on?

## Decision
No. The dataset keeps ONE label per message (r_level, judged alone with rubric R1). Training uses that one label at every step.

## Why
- The labeller judges a message alone, so its label does not change when the chat grows.
- Hand-labelling every step would need about 1.6 million judgements (sum over the 10 conversations of n(n+1)/2 with n = messages per conversation). That is not feasible and would not be reliable.
- The step-by-step values are MODEL OUTPUTS. The training code creates them: at step T it computes the score of every message 1..T with the shift rule, and compares each one with that message's single label. This trains on all steps without any extra labelling.

## What the labeller does
- Nothing changes. Same columns, same order (msg_index), same rubric. Do not add per-step or repeated values.

## Where the step values are saved
- The experiment code on Kaggle saves, per conversation, a table of message × step → model score. This is a result file (under results/), not a label.
