# Combination sweep (research pilot, 2026-12-30)

Script: `pilot3_sweep.py` (imports `pilot.py`, `pilot2.py`). Output: `results_pilot3_sweep.json`, log `pilot3_stdout.txt`.
Text model: TF-IDF + ridge, fit on TRAIN. Dev: 204 answerable probes (one probe = 0.0049 Recall). Test: 302 probes, read once.

## Pre-registered selection rule (written before results)
1. Score every combination on DEV only; lambda chosen on DEV (Recall@100 grid).
2. Winner = highest DEV Recall@100. Tie-break (within 0.005): higher DEV partial rho with usefulness A given log(words).
3. TEST read once: winner and fixed baselines only.
4. No within-conversation whole-conversation ranks (causality): excluded.

## DEV results (all combinations)
| Combination | DEV Recall@100 | lambda | rho_A pooled / per-conv median | rho_B pooled / per-conv median | partial rho_A given log(words) |
|---|---|---|---|---|---|
| A_usefulness | 0.3137 | 0.2 | 0.361 / 0.348 | 0.448 / 0.494 | 0.236 |
| B_overview | 0.2990 | 0.3 | 0.349 / 0.344 | 0.464 / 0.510 | 0.195 |
| A_balanced_weights | 0.3088 | 0.2 | 0.356 / 0.342 | 0.443 / 0.491 | 0.227 |
| A_log_target | 0.3186 | 0.5 | 0.361 / 0.350 | 0.451 / 0.498 | 0.238 |
| AB_label_average_target | 0.3088 | 0.3 | 0.368 / 0.361 | 0.480 / 0.527 | 0.224 |
| C_equal_z | 0.3088 | 0.3 | 0.371 / 0.363 | 0.482 / 0.530 | 0.227 |
| W_0.2A | 0.3088 | 0.2 | 0.361 / 0.354 | 0.476 / 0.523 | 0.210 |
| W_0.4A | 0.3088 | 0.3 | 0.369 / 0.362 | 0.482 / 0.530 | 0.222 |
| W_0.6A | 0.3088 | 0.2 | 0.372 / 0.362 | 0.478 / 0.527 | 0.231 |
| W_0.8A | 0.3088 | 0.3 | 0.369 / 0.357 | 0.466 / 0.514 | 0.236 |
| PROD_sigmoid | 0.3137 | 0.3 | 0.374 / 0.367 | 0.490 / 0.533 | 0.262 |
| MIN_z | 0.3186 | 0.2 | 0.360 / 0.352 | 0.472 / 0.522 | 0.223 |
| MAX_z | 0.3088 | 0.1 | 0.370 / 0.361 | 0.470 / 0.516 | 0.221 |
| GATE_A_times_B | 0.3186 | 0.3 | 0.362 / 0.350 | 0.451 / 0.496 | 0.253 |
| STACK_linear | 0.3088 | 0.3 | 0.369 / 0.362 | 0.482 / 0.530 | 0.222 |
Controls on DEV: flat cosine 0.2794; length-only best 0.2990.

## Selection
- Top DEV Recall@100 = 0.3186. Within 0.005: A_usefulness, A_log_target, PROD_sigmoid, MIN_z, GATE_A_times_B.
- Tie-break by partial rho_A: PROD_sigmoid (0.262) is highest. **Winner by the rule: PROD_sigmoid** (sigmoid(zA) x sigmoid(zB)), lambda 0.3.
- Caveat: the whole top group is within 2 probes on dev. The selection is effectively a tie-break, not a clear win.

## TEST (read once)
Recall@B, test, 302 probes:
| Method | B=50 | B=100 | B=200 | B=400 |
|---|---|---|---|---|
| flat_cosine | 0.1523 | 0.2517 | 0.3278 | 0.4139 |
| length_only_control | 0.1523 | 0.2583 | 0.3477 | 0.4272 |
| A_usefulness | 0.1656 | 0.3046 | 0.4106 | 0.4669 |
| C_equal_z | 0.1987 | 0.3013 | 0.4040 | 0.4669 |
| PROD_sigmoid | 0.2020 | 0.3013 | 0.4007 | 0.4603 |

Paired bootstrap at B=100 (1000 resamples):
- PROD minus A usefulness: diff -0.0033, 95% CI [-0.0265, +0.0199] (no difference).
- PROD minus length-only control: +0.0430, CI [+0.0099, +0.0795].
- A usefulness minus length-only: +0.0464, CI [+0.0199, +0.0762].

## Reading
- Every combination lands within about two probes of every other on dev. No combination is clearly better than usefulness alone.
- On test, the rule's winner (PROD) equals usefulness alone (A). Both beat the length-only control by about 4 to 5 points at B=100.
- Therefore the sweep does not justify a combined radius. Simplest defensible default: usefulness alone (A). The pre-registered rule still names PROD; the user decides (see DECISIONS D48).

## Not done / limits
- TF-IDF text, not MiniLM. Test read once for the winner, so no further test looks are allowed for this sweep.
- Stacking (STACK_linear) uses out-of-fold predictions on train grouped by conversation.
- NavTree-style rival (M2) not in this sweep.
