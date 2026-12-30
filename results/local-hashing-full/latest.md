# Local run with the HASHING embedder (stand-in, NOT the contract result)
Full grid, five folds, 1000 bootstrap resamples, cell kaggle/thetatree_main/thetatree_main.py at 6f09e94 (same code). Run in the sandbox because the MiniLM weights cannot be downloaded there. The real run is results/kaggle-main/latest.md.

repo: local /home/user/ThetaTree
commit: d7392329375d92633f1f2644b99ff7f2492f4434
LoCoMo file present: True
thetatree 0.1.0 from /home/user/ThetaTree/thetatree
numpy 2.4.6 python 3.11.2
grid: alphas=[1.0, 10.0, 100.0, 1000.0] balances=[False, True] lambdas=[0.0, 0.05, 0.1, 0.2, 0.3, 0.5, 1.0] bootstrap=1000 budgets=[50, 100, 200, 400]
embedder: hashing-smoke-256
answerable probes: 1535 (adversarial and no-evidence excluded)
messages: 5882 in 10 conversations
RESULT_JSON {"job": "baselines", "methods": ["M0_recency", "M1_flat", "M2_navtree"], "seconds": 164.3, "status": "OK"}
RESULT_JSON {"control_lams": {"age": 0.0, "length": 0.1, "shuffled": 0.0}, "fold": "F1", "heldout_messages": 788, "job": "fold:F1", "m3_choice": {"alpha": 100.0, "balance": false, "inner_recall100": 0.16774386535617036, "lam": 0.3}, "pair": ["conv-26", "conv-30"], "seconds": 21.1, "status": "OK"}
RESULT_JSON {"control_lams": {"age": 0.0, "length": 0.1, "shuffled": 0.0}, "fold": "F2", "heldout_messages": 1292, "job": "fold:F2", "m3_choice": {"alpha": 1000.0, "balance": false, "inner_recall100": 0.16048291105640652, "lam": 0.3}, "pair": ["conv-41", "conv-42"], "seconds": 18.4, "status": "OK"}
RESULT_JSON {"control_lams": {"age": 0.0, "length": 0.05, "shuffled": 0.0}, "fold": "F3", "heldout_messages": 1355, "job": "fold:F3", "m3_choice": {"alpha": 10.0, "balance": true, "inner_recall100": 0.1674674012346453, "lam": 0.2}, "pair": ["conv-43", "conv-44"], "seconds": 18.5, "status": "OK"}
RESULT_JSON {"control_lams": {"age": 0.0, "length": 0.1, "shuffled": 0.0}, "fold": "F4", "heldout_messages": 1370, "job": "fold:F4", "m3_choice": {"alpha": 100.0, "balance": false, "inner_recall100": 0.1559911226029524, "lam": 0.3}, "pair": ["conv-47", "conv-48"], "seconds": 17.9, "status": "OK"}
RESULT_JSON {"control_lams": {"age": 0.0, "length": 0.0, "shuffled": 0.0}, "fold": "F5", "heldout_messages": 1077, "job": "fold:F5", "m3_choice": {"alpha": 1000.0, "balance": true, "inner_recall100": 0.1587447866517634, "lam": 0.2}, "pair": ["conv-49", "conv-50"], "seconds": 19.6, "status": "OK"}

SECTION 1: cache file kept on disk at /tmp/full/cache/checkpoint.json (not printed: per-message rows are large)

SECTION 2: pooled Recall@B (any evidence in budget), %, probe-level bootstrap 95% CI
| Method | B | Recall any | CI low | CI high | Recall all |
|---|---|---|---|---|---|
| M0_recency | 50 | 0.13 | 0.00 | 0.33 | 0.07 |
| M0_recency | 100 | 0.20 | 0.00 | 0.46 | 0.13 |
| M0_recency | 200 | 0.59 | 0.26 | 0.98 | 0.46 |
| M0_recency | 400 | 2.41 | 1.69 | 3.19 | 1.63 |
| M1_flat | 50 | 7.56 | 6.32 | 8.79 | 6.38 |
| M1_flat | 100 | 13.62 | 11.92 | 15.24 | 11.60 |
| M1_flat | 200 | 19.67 | 17.72 | 21.63 | 16.68 |
| M1_flat | 400 | 26.32 | 24.10 | 28.53 | 21.89 |
| M2_navtree | 50 | 5.41 | 4.30 | 6.58 | 3.84 |
| M2_navtree | 100 | 11.79 | 10.23 | 13.42 | 8.93 |
| M2_navtree | 200 | 25.60 | 23.45 | 27.95 | 20.85 |
| M2_navtree | 400 | 39.09 | 36.61 | 41.76 | 32.18 |
| M3_thetatree | 50 | 9.19 | 7.69 | 10.68 | 7.95 |
| M3_thetatree | 100 | 16.22 | 14.33 | 18.05 | 13.36 |
| M3_thetatree | 200 | 22.02 | 20.07 | 24.04 | 18.11 |
| M3_thetatree | 400 | 31.21 | 28.99 | 33.49 | 24.17 |
| M4_age | 50 | 7.56 | 6.32 | 8.79 | 6.38 |
| M4_age | 100 | 13.68 | 11.99 | 15.31 | 11.66 |
| M4_age | 200 | 19.61 | 17.59 | 21.63 | 16.61 |
| M4_age | 400 | 26.25 | 23.91 | 28.53 | 21.82 |
| M4_length | 50 | 7.43 | 6.12 | 8.73 | 6.38 |
| M4_length | 100 | 13.49 | 11.86 | 15.11 | 11.60 |
| M4_length | 200 | 19.28 | 17.26 | 21.24 | 16.74 |
| M4_length | 400 | 26.84 | 24.76 | 29.12 | 22.35 |
| M4_shuffled | 50 | 7.56 | 6.32 | 8.79 | 6.38 |
| M4_shuffled | 100 | 13.68 | 11.99 | 15.31 | 11.66 |
| M4_shuffled | 200 | 19.61 | 17.59 | 21.63 | 16.61 |
| M4_shuffled | 400 | 26.25 | 23.91 | 28.53 | 21.82 |

SECTION 3: per fold Recall@B (any), %
M0_recency B=50: F1=0.00 F2=0.00 F3=0.33 F4=0.29 F5=0.00
M0_recency B=100: F1=0.00 F2=0.00 F3=0.66 F4=0.29 F5=0.00
M0_recency B=200: F1=0.87 F2=1.14 F3=0.66 F4=0.29 F5=0.00
M0_recency B=400: F1=2.60 F2=2.85 F3=4.65 F4=0.29 F5=1.93
M1_flat B=50: F1=6.93 F2=6.84 F3=6.98 F4=9.68 F5=7.07
M1_flat B=100: F1=11.69 F2=13.96 F3=11.30 F4=16.13 F5=14.15
M1_flat B=200: F1=19.05 F2=18.52 F3=19.27 F4=21.41 F5=19.94
M1_flat B=400: F1=25.11 F2=25.64 F3=25.91 F4=27.86 F5=26.69
M2_navtree B=50: F1=4.76 F2=6.27 F3=3.32 F4=7.04 F5=5.14
M2_navtree B=100: F1=9.52 F2=13.68 F3=8.64 F4=14.96 F5=10.93
M2_navtree B=200: F1=23.38 F2=25.07 F3=21.59 F4=30.21 F5=26.69
M2_navtree B=400: F1=37.23 F2=38.18 F3=40.20 F4=41.35 F5=37.94
M3_thetatree B=50: F1=6.93 F2=9.97 F3=8.31 F4=10.26 F5=9.65
M3_thetatree B=100: F1=13.42 F2=17.09 F3=15.28 F4=17.30 F5=17.04
M3_thetatree B=200: F1=19.48 F2=23.08 F3=19.27 F4=22.87 F5=24.44
M3_thetatree B=400: F1=26.84 F2=32.19 F3=28.90 F4=31.67 F5=35.05
M4_age B=50: F1=6.93 F2=6.84 F3=6.98 F4=9.68 F5=7.07
M4_age B=100: F1=12.12 F2=13.96 F3=11.30 F4=16.13 F5=14.15
M4_age B=200: F1=19.05 F2=18.23 F3=19.27 F4=21.41 F5=19.94
M4_age B=400: F1=25.11 F2=25.64 F3=25.91 F4=27.57 F5=26.69
M4_length B=50: F1=6.93 F2=7.69 F3=6.31 F4=8.80 F5=7.07
M4_length B=100: F1=10.82 F2=13.39 F3=11.63 F4=16.42 F5=14.15
M4_length B=200: F1=17.32 F2=18.80 F3=18.60 F4=21.11 F5=19.94
M4_length B=400: F1=25.54 F2=25.93 F3=27.57 F4=28.15 F5=26.69
M4_shuffled B=50: F1=6.93 F2=6.84 F3=6.98 F4=9.68 F5=7.07
M4_shuffled B=100: F1=12.12 F2=13.96 F3=11.30 F4=16.13 F5=14.15
M4_shuffled B=200: F1=19.05 F2=18.23 F3=19.27 F4=21.41 F5=19.94
M4_shuffled B=400: F1=25.11 F2=25.64 F3=25.91 F4=27.57 F5=26.69

SECTION 4: M3 minus each method, points (paired bootstrap CI)
B=50 M3 - M0_recency: +9.06 CI [+7.56, +10.55]
B=50 M3 - M1_flat: +1.63 CI [+0.46, +2.87]
B=50 M3 - M2_navtree: +3.78 CI [+2.08, +5.47]
B=50 M3 - M4_age: +1.63 CI [+0.46, +2.87]
B=50 M3 - M4_length: +1.76 CI [+0.65, +2.87]
B=50 M3 - M4_shuffled: +1.63 CI [+0.46, +2.87]
B=100 M3 - M0_recency: +16.03 CI [+14.07, +17.92]
B=100 M3 - M1_flat: +2.61 CI [+1.24, +4.04]
B=100 M3 - M2_navtree: +4.43 CI [+2.28, +6.45]
B=100 M3 - M4_age: +2.54 CI [+1.17, +3.97]
B=100 M3 - M4_length: +2.74 CI [+1.24, +4.04]
B=100 M3 - M4_shuffled: +2.54 CI [+1.17, +3.97]
B=200 M3 - M0_recency: +21.43 CI [+19.35, +23.45]
B=200 M3 - M1_flat: +2.35 CI [+0.91, +3.71]
B=200 M3 - M2_navtree: -3.58 CI [-5.73, -1.63]
B=200 M3 - M4_age: +2.41 CI [+0.98, +3.78]
B=200 M3 - M4_length: +2.74 CI [+1.37, +4.17]
B=200 M3 - M4_shuffled: +2.41 CI [+0.98, +3.78]
B=400 M3 - M0_recency: +28.79 CI [+26.38, +31.14]
B=400 M3 - M1_flat: +4.89 CI [+3.26, +6.38]
B=400 M3 - M2_navtree: -7.88 CI [-9.77, -6.25]
B=400 M3 - M4_age: +4.95 CI [+3.26, +6.45]
B=400 M3 - M4_length: +4.36 CI [+2.80, +5.93]
B=400 M3 - M4_shuffled: +4.95 CI [+3.26, +6.45]

SECTION 5: rival test (T1/T3, pass mark 3 points at B=100)
T1_T3 {"PASS": false, "best_rival_pooled": "M1_flat", "ci_above_zero": true, "ci_points": [1.2377850162866448, 4.039087947882736], "diff_points": 2.6058631921824107, "folds_meeting_3": 2, "folds_ok": false, "per_fold": {"F1": {"best_rival": "M1_flat", "diff_points": 1.7316017316017327, "meets_3": false}, "F2": {"best_rival": "M1_flat", "diff_points": 3.133903133903135, "meets_3": true}, "F3": {"best_rival": "M1_flat", "diff_points": 3.9867109634551494, "meets_3": true}, "F4": {"best_rival": "M1_flat", "diff_points": 1.1730205278592392, "meets_3": false}, "F5": {"best_rival": "M1_flat", "diff_points": 2.893890675241156, "meets_3": false}}, "pooled_ge_3": false}

SECTION 6: radius correlation (T2) with usefulness A2_norm, pooled over held-out messages
T2 {"PASS_T2": false, "best_control": "length", "controls": {"age": -0.00837123984431639, "length": 0.34802158403620453, "shuffled": 0.002617811508631373}, "margin": 0.04846500137500925, "margin_ci": [0.027089563728519006, 0.07065705011913975], "margin_ge_0_05": false, "partial_ci": [0.2378726975780013, 0.2838481121932653], "partial_positive_ci_excludes_0": true, "partial_rho_given_log_words": 0.26028877830915864, "rho": 0.3964865854112138, "rho_ci": [0.37557707069728086, 0.41662779023295343]}

SECTION 7: per-conversation Spearman (T2b)
T2b {"PASS_T2b": true, "max": 0.4693434976573093, "median": 0.4214815487076031, "min": 0.3072064621390981, "per_conversation": {"conv-26": 0.4653531014795108, "conv-30": 0.3072064621390981, "conv-41": 0.4693434976573093, "conv-42": 0.40891209929794586, "conv-43": 0.3276860751752074, "conv-44": 0.3185125871529415, "conv-47": 0.33627117224781294, "conv-48": 0.4671208112844099, "conv-49": 0.43405099811726033, "conv-50": 0.457295039791747}}

SECTION 8: dev gate G1 and the full inner-selection tables (per fold, all rows)
G1 {"PASS_G1": true, "mean_diff_points": 2.677811863966922, "note": "deterministic model: margin is the 0.01 floor", "per_fold": [{"diff_points": 2.891202223330272, "fold": "F1", "m1_inner": 13.883184312286764, "m3_inner": 16.774386535617037}, {"diff_points": 2.6248322530793455, "fold": "F2", "m1_inner": 13.423458852561307, "m3_inner": 16.04829110564065}, {"diff_points": 2.6571730466554646, "fold": "F3", "m1_inner": 14.089567076809065, "m3_inner": 16.74674012346453}, {"diff_points": 2.717882982221573, "fold": "F4", "m1_inner": 12.881229278073667, "m3_inner": 15.59911226029524}, {"diff_points": 2.4979688145479573, "fold": "F5", "m1_inner": 13.376509850628382, "m3_inner": 15.874478665176339}], "seed_margin_points": 1.0}
INNER F1 M3 alpha=1.0 balance=False lam=0.0 inner_recall100=13.883 per_pair=[13.96, 11.296, 16.129, 14.148]
INNER F1 M3 alpha=1.0 balance=False lam=0.05 inner_recall100=14.921 per_pair=[14.245, 13.289, 16.716, 15.434]
INNER F1 M3 alpha=1.0 balance=False lam=0.1 inner_recall100=15.250 per_pair=[14.245, 13.289, 16.422, 17.042]
INNER F1 M3 alpha=1.0 balance=False lam=0.2 inner_recall100=16.000 per_pair=[15.385, 15.615, 17.889, 15.113]
INNER F1 M3 alpha=1.0 balance=False lam=0.3 inner_recall100=14.831 per_pair=[15.1, 14.618, 16.422, 13.183]
INNER F1 M3 alpha=1.0 balance=False lam=0.5 inner_recall100=14.085 per_pair=[14.815, 13.621, 14.076, 13.826]
INNER F1 M3 alpha=1.0 balance=False lam=1.0 inner_recall100=10.765 per_pair=[11.966, 9.635, 10.85, 10.611]
INNER F1 M3 alpha=1.0 balance=True lam=0.0 inner_recall100=13.883 per_pair=[13.96, 11.296, 16.129, 14.148]
INNER F1 M3 alpha=1.0 balance=True lam=0.05 inner_recall100=14.612 per_pair=[13.675, 12.625, 16.716, 15.434]
INNER F1 M3 alpha=1.0 balance=True lam=0.1 inner_recall100=15.484 per_pair=[13.96, 13.953, 17.302, 16.72]
INNER F1 M3 alpha=1.0 balance=True lam=0.2 inner_recall100=15.881 per_pair=[15.1, 15.282, 16.422, 16.72]
INNER F1 M3 alpha=1.0 balance=True lam=0.3 inner_recall100=14.841 per_pair=[13.675, 14.95, 14.663, 16.077]
INNER F1 M3 alpha=1.0 balance=True lam=0.5 inner_recall100=13.288 per_pair=[13.105, 13.289, 12.61, 14.148]
INNER F1 M3 alpha=1.0 balance=True lam=1.0 inner_recall100=9.739 per_pair=[7.977, 11.628, 9.384, 9.968]
INNER F1 M3 alpha=10.0 balance=False lam=0.0 inner_recall100=13.883 per_pair=[13.96, 11.296, 16.129, 14.148]
INNER F1 M3 alpha=10.0 balance=False lam=0.05 inner_recall100=15.061 per_pair=[14.815, 12.957, 16.716, 15.756]
INNER F1 M3 alpha=10.0 balance=False lam=0.1 inner_recall100=15.245 per_pair=[14.245, 13.621, 16.716, 16.399]
INNER F1 M3 alpha=10.0 balance=False lam=0.2 inner_recall100=15.934 per_pair=[15.385, 15.615, 17.302, 15.434]
INNER F1 M3 alpha=10.0 balance=False lam=0.3 inner_recall100=15.840 per_pair=[15.954, 15.282, 17.009, 15.113]
INNER F1 M3 alpha=10.0 balance=False lam=0.5 inner_recall100=14.467 per_pair=[15.1, 14.95, 14.956, 12.862]
INNER F1 M3 alpha=10.0 balance=False lam=1.0 inner_recall100=10.381 per_pair=[12.251, 10.299, 9.971, 9.003]
INNER F1 M3 alpha=10.0 balance=True lam=0.0 inner_recall100=13.883 per_pair=[13.96, 11.296, 16.129, 14.148]
INNER F1 M3 alpha=10.0 balance=True lam=0.05 inner_recall100=14.364 per_pair=[13.96, 11.96, 16.422, 15.113]
INNER F1 M3 alpha=10.0 balance=True lam=0.1 inner_recall100=15.079 per_pair=[14.245, 12.957, 16.716, 16.399]
INNER F1 M3 alpha=10.0 balance=True lam=0.2 inner_recall100=15.736 per_pair=[14.53, 14.95, 16.422, 17.042]
INNER F1 M3 alpha=10.0 balance=True lam=0.3 inner_recall100=15.510 per_pair=[14.815, 15.282, 15.543, 16.399]
INNER F1 M3 alpha=10.0 balance=True lam=0.5 inner_recall100=13.296 per_pair=[12.821, 13.953, 12.903, 13.505]
INNER F1 M3 alpha=10.0 balance=True lam=1.0 inner_recall100=10.286 per_pair=[11.111, 11.296, 9.091, 9.646]
INNER F1 M3 alpha=100.0 balance=False lam=0.0 inner_recall100=13.883 per_pair=[13.96, 11.296, 16.129, 14.148]
INNER F1 M3 alpha=100.0 balance=False lam=0.05 inner_recall100=14.693 per_pair=[13.96, 12.957, 16.422, 15.434]
INNER F1 M3 alpha=100.0 balance=False lam=0.1 inner_recall100=15.261 per_pair=[13.96, 13.621, 16.422, 17.042]
INNER F1 M3 alpha=100.0 balance=False lam=0.2 inner_recall100=16.390 per_pair=[16.239, 16.611, 17.595, 15.113]
INNER F1 M3 alpha=100.0 balance=False lam=0.3 inner_recall100=16.774 per_pair=[17.379, 17.276, 17.009, 15.434]
INNER F1 M3 alpha=100.0 balance=False lam=0.5 inner_recall100=14.441 per_pair=[14.245, 13.621, 16.716, 13.183]
INNER F1 M3 alpha=100.0 balance=False lam=1.0 inner_recall100=10.142 per_pair=[11.966, 10.299, 10.264, 8.039]
INNER F1 M3 alpha=100.0 balance=True lam=0.0 inner_recall100=13.883 per_pair=[13.96, 11.296, 16.129, 14.148]
INNER F1 M3 alpha=100.0 balance=True lam=0.05 inner_recall100=14.515 per_pair=[14.245, 11.96, 16.422, 15.434]
INNER F1 M3 alpha=100.0 balance=True lam=0.1 inner_recall100=15.074 per_pair=[13.96, 12.957, 17.302, 16.077]
INNER F1 M3 alpha=100.0 balance=True lam=0.2 inner_recall100=15.940 per_pair=[15.385, 14.618, 16.716, 17.042]
INNER F1 M3 alpha=100.0 balance=True lam=0.3 inner_recall100=15.860 per_pair=[15.67, 14.95, 16.422, 16.399]
INNER F1 M3 alpha=100.0 balance=True lam=0.5 inner_recall100=13.462 per_pair=[13.105, 11.96, 14.956, 13.826]
INNER F1 M3 alpha=100.0 balance=True lam=1.0 inner_recall100=9.594 per_pair=[10.541, 10.299, 8.211, 9.325]
INNER F1 M3 alpha=1000.0 balance=False lam=0.0 inner_recall100=13.883 per_pair=[13.96, 11.296, 16.129, 14.148]
INNER F1 M3 alpha=1000.0 balance=False lam=0.05 inner_recall100=14.594 per_pair=[14.245, 12.625, 16.716, 14.791]
INNER F1 M3 alpha=1000.0 balance=False lam=0.1 inner_recall100=15.330 per_pair=[14.245, 13.289, 16.422, 17.363]
INNER F1 M3 alpha=1000.0 balance=False lam=0.2 inner_recall100=16.242 per_pair=[15.67, 15.947, 17.595, 15.756]
INNER F1 M3 alpha=1000.0 balance=False lam=0.3 inner_recall100=16.689 per_pair=[17.094, 17.276, 17.595, 14.791]
INNER F1 M3 alpha=1000.0 balance=False lam=0.5 inner_recall100=14.708 per_pair=[13.96, 13.953, 16.129, 14.791]
INNER F1 M3 alpha=1000.0 balance=False lam=1.0 inner_recall100=9.780 per_pair=[10.541, 9.635, 10.264, 8.682]
INNER F1 M3 alpha=1000.0 balance=True lam=0.0 inner_recall100=13.883 per_pair=[13.96, 11.296, 16.129, 14.148]
INNER F1 M3 alpha=1000.0 balance=True lam=0.05 inner_recall100=14.509 per_pair=[14.53, 12.292, 16.422, 14.791]
INNER F1 M3 alpha=1000.0 balance=True lam=0.1 inner_recall100=15.237 per_pair=[13.96, 13.289, 17.302, 16.399]
INNER F1 M3 alpha=1000.0 balance=True lam=0.2 inner_recall100=16.321 per_pair=[15.67, 14.95, 17.302, 17.363]
INNER F1 M3 alpha=1000.0 balance=True lam=0.3 inner_recall100=15.919 per_pair=[15.385, 14.618, 17.595, 16.077]
INNER F1 M3 alpha=1000.0 balance=True lam=0.5 inner_recall100=13.394 per_pair=[13.675, 12.292, 13.783, 13.826]
INNER F1 M3 alpha=1000.0 balance=True lam=1.0 inner_recall100=9.947 per_pair=[11.396, 10.299, 9.091, 9.003]
INNER F1 age lam=0.0 inner_recall100=13.883
INNER F1 age lam=0.05 inner_recall100=13.523
INNER F1 age lam=0.1 inner_recall100=13.377
INNER F1 age lam=0.2 inner_recall100=11.755
INNER F1 age lam=0.3 inner_recall100=10.610
INNER F1 age lam=0.5 inner_recall100=8.936
INNER F1 age lam=1.0 inner_recall100=6.051
INNER F1 length lam=0.0 inner_recall100=13.883
INNER F1 length lam=0.05 inner_recall100=14.214
INNER F1 length lam=0.1 inner_recall100=14.468
INNER F1 length lam=0.2 inner_recall100=13.311
INNER F1 length lam=0.3 inner_recall100=11.024
INNER F1 length lam=0.5 inner_recall100=8.447
INNER F1 length lam=1.0 inner_recall100=4.990
INNER F1 shuffled lam=0.0 inner_recall100=13.883
INNER F1 shuffled lam=0.05 inner_recall100=13.147
INNER F1 shuffled lam=0.1 inner_recall100=12.278
INNER F1 shuffled lam=0.2 inner_recall100=10.936
INNER F1 shuffled lam=0.3 inner_recall100=9.931
INNER F1 shuffled lam=0.5 inner_recall100=7.253
INNER F1 shuffled lam=1.0 inner_recall100=4.709
INNER F2 M3 alpha=1.0 balance=False lam=0.0 inner_recall100=13.423 per_pair=[12.121, 11.296, 16.129, 14.148]
INNER F2 M3 alpha=1.0 balance=False lam=0.05 inner_recall100=14.523 per_pair=[12.987, 12.957, 16.716, 15.434]
INNER F2 M3 alpha=1.0 balance=False lam=0.1 inner_recall100=15.009 per_pair=[14.286, 12.957, 16.716, 16.077]
INNER F2 M3 alpha=1.0 balance=False lam=0.2 inner_recall100=16.042 per_pair=[15.584, 14.618, 17.889, 16.077]
INNER F2 M3 alpha=1.0 balance=False lam=0.3 inner_recall100=15.547 per_pair=[15.152, 15.615, 17.595, 13.826]
INNER F2 M3 alpha=1.0 balance=False lam=0.5 inner_recall100=12.892 per_pair=[12.121, 14.618, 12.61, 12.219]
INNER F2 M3 alpha=1.0 balance=False lam=1.0 inner_recall100=9.113 per_pair=[7.359, 10.299, 8.504, 10.289]
INNER F2 M3 alpha=1.0 balance=True lam=0.0 inner_recall100=13.423 per_pair=[12.121, 11.296, 16.129, 14.148]
INNER F2 M3 alpha=1.0 balance=True lam=0.05 inner_recall100=14.254 per_pair=[12.554, 12.957, 16.716, 14.791]
INNER F2 M3 alpha=1.0 balance=True lam=0.1 inner_recall100=15.359 per_pair=[14.719, 13.953, 17.009, 15.756]
INNER F2 M3 alpha=1.0 balance=True lam=0.2 inner_recall100=15.168 per_pair=[14.719, 14.95, 15.249, 15.756]
INNER F2 M3 alpha=1.0 balance=True lam=0.3 inner_recall100=14.266 per_pair=[13.853, 14.286, 13.49, 15.434]
INNER F2 M3 alpha=1.0 balance=True lam=0.5 inner_recall100=12.689 per_pair=[11.255, 13.621, 11.73, 14.148]
INNER F2 M3 alpha=1.0 balance=True lam=1.0 inner_recall100=8.277 per_pair=[6.494, 12.625, 4.985, 9.003]
INNER F2 M3 alpha=10.0 balance=False lam=0.0 inner_recall100=13.423 per_pair=[12.121, 11.296, 16.129, 14.148]
INNER F2 M3 alpha=10.0 balance=False lam=0.05 inner_recall100=14.131 per_pair=[12.121, 11.96, 17.009, 15.434]
INNER F2 M3 alpha=10.0 balance=False lam=0.1 inner_recall100=15.074 per_pair=[13.853, 13.621, 16.422, 16.399]
INNER F2 M3 alpha=10.0 balance=False lam=0.2 inner_recall100=15.257 per_pair=[13.42, 14.286, 17.889, 15.434]
INNER F2 M3 alpha=10.0 balance=False lam=0.3 inner_recall100=15.009 per_pair=[13.42, 14.286, 18.182, 14.148]
INNER F2 M3 alpha=10.0 balance=False lam=0.5 inner_recall100=13.349 per_pair=[11.255, 14.618, 14.663, 12.862]
INNER F2 M3 alpha=10.0 balance=False lam=1.0 inner_recall100=9.321 per_pair=[6.926, 12.292, 9.384, 8.682]
INNER F2 M3 alpha=10.0 balance=True lam=0.0 inner_recall100=13.423 per_pair=[12.121, 11.296, 16.129, 14.148]
INNER F2 M3 alpha=10.0 balance=True lam=0.05 inner_recall100=14.387 per_pair=[12.121, 12.957, 16.716, 15.756]
INNER F2 M3 alpha=10.0 balance=True lam=0.1 inner_recall100=15.294 per_pair=[13.853, 13.621, 17.302, 16.399]
INNER F2 M3 alpha=10.0 balance=True lam=0.2 inner_recall100=15.570 per_pair=[15.152, 14.95, 16.422, 15.756]
INNER F2 M3 alpha=10.0 balance=True lam=0.3 inner_recall100=15.373 per_pair=[14.286, 15.615, 15.836, 15.756]
INNER F2 M3 alpha=10.0 balance=True lam=0.5 inner_recall100=12.907 per_pair=[9.957, 15.615, 13.196, 12.862]
INNER F2 M3 alpha=10.0 balance=True lam=1.0 inner_recall100=8.345 per_pair=[6.494, 11.96, 5.279, 9.646]
INNER F2 M3 alpha=100.0 balance=False lam=0.0 inner_recall100=13.423 per_pair=[12.121, 11.296, 16.129, 14.148]
INNER F2 M3 alpha=100.0 balance=False lam=0.05 inner_recall100=14.307 per_pair=[12.121, 12.957, 16.716, 15.434]
INNER F2 M3 alpha=100.0 balance=False lam=0.1 inner_recall100=14.991 per_pair=[13.853, 13.289, 16.422, 16.399]
INNER F2 M3 alpha=100.0 balance=False lam=0.2 inner_recall100=15.397 per_pair=[13.853, 15.615, 17.009, 15.113]
INNER F2 M3 alpha=100.0 balance=False lam=0.3 inner_recall100=15.342 per_pair=[12.987, 15.615, 17.009, 15.756]
INNER F2 M3 alpha=100.0 balance=False lam=0.5 inner_recall100=13.095 per_pair=[9.957, 14.286, 14.956, 13.183]
INNER F2 M3 alpha=100.0 balance=False lam=1.0 inner_recall100=8.896 per_pair=[6.494, 11.96, 9.091, 8.039]
INNER F2 M3 alpha=100.0 balance=True lam=0.0 inner_recall100=13.423 per_pair=[12.121, 11.296, 16.129, 14.148]
INNER F2 M3 alpha=100.0 balance=True lam=0.05 inner_recall100=14.070 per_pair=[12.121, 12.625, 16.422, 15.113]
INNER F2 M3 alpha=100.0 balance=True lam=0.1 inner_recall100=15.147 per_pair=[13.853, 13.621, 16.716, 16.399]
INNER F2 M3 alpha=100.0 balance=True lam=0.2 inner_recall100=16.023 per_pair=[14.719, 15.615, 16.716, 17.042]
INNER F2 M3 alpha=100.0 balance=True lam=0.3 inner_recall100=15.239 per_pair=[12.987, 14.618, 17.595, 15.756]
INNER F2 M3 alpha=100.0 balance=True lam=0.5 inner_recall100=13.153 per_pair=[10.823, 13.621, 14.663, 13.505]
INNER F2 M3 alpha=100.0 balance=True lam=1.0 inner_recall100=8.820 per_pair=[4.329, 11.628, 9.677, 9.646]
INNER F2 M3 alpha=1000.0 balance=False lam=0.0 inner_recall100=13.423 per_pair=[12.121, 11.296, 16.129, 14.148]
INNER F2 M3 alpha=1000.0 balance=False lam=0.05 inner_recall100=14.146 per_pair=[12.121, 12.957, 16.716, 14.791]
INNER F2 M3 alpha=1000.0 balance=False lam=0.1 inner_recall100=14.963 per_pair=[13.42, 13.289, 16.422, 16.72]
INNER F2 M3 alpha=1000.0 balance=False lam=0.2 inner_recall100=15.438 per_pair=[13.42, 15.947, 17.595, 14.791]
INNER F2 M3 alpha=1000.0 balance=False lam=0.3 inner_recall100=16.048 per_pair=[13.853, 16.611, 17.009, 16.72]
INNER F2 M3 alpha=1000.0 balance=False lam=0.5 inner_recall100=13.205 per_pair=[10.39, 13.621, 14.663, 14.148]
INNER F2 M3 alpha=1000.0 balance=False lam=1.0 inner_recall100=9.042 per_pair=[5.628, 10.631, 10.264, 9.646]
INNER F2 M3 alpha=1000.0 balance=True lam=0.0 inner_recall100=13.423 per_pair=[12.121, 11.296, 16.129, 14.148]
INNER F2 M3 alpha=1000.0 balance=True lam=0.05 inner_recall100=14.151 per_pair=[12.121, 12.625, 16.422, 15.434]
INNER F2 M3 alpha=1000.0 balance=True lam=0.1 inner_recall100=15.230 per_pair=[13.853, 13.953, 16.716, 16.399]
INNER F2 M3 alpha=1000.0 balance=True lam=0.2 inner_recall100=15.173 per_pair=[12.987, 14.618, 17.009, 16.077]
INNER F2 M3 alpha=1000.0 balance=True lam=0.3 inner_recall100=14.984 per_pair=[12.554, 14.618, 17.009, 15.756]
INNER F2 M3 alpha=1000.0 balance=True lam=0.5 inner_recall100=12.751 per_pair=[9.957, 12.292, 15.249, 13.505]
INNER F2 M3 alpha=1000.0 balance=True lam=1.0 inner_recall100=8.587 per_pair=[3.463, 11.296, 10.264, 9.325]
INNER F2 age lam=0.0 inner_recall100=13.423
INNER F2 age lam=0.05 inner_recall100=13.385
INNER F2 age lam=0.1 inner_recall100=12.698
INNER F2 age lam=0.2 inner_recall100=10.928
INNER F2 age lam=0.3 inner_recall100=9.635
INNER F2 age lam=0.5 inner_recall100=8.172
INNER F2 age lam=1.0 inner_recall100=5.962
INNER F2 length lam=0.0 inner_recall100=13.423
INNER F2 length lam=0.05 inner_recall100=13.751
INNER F2 length lam=0.1 inner_recall100=13.826
INNER F2 length lam=0.2 inner_recall100=12.706
INNER F2 length lam=0.3 inner_recall100=9.835
INNER F2 length lam=0.5 inner_recall100=7.575
INNER F2 length lam=1.0 inner_recall100=4.540
INNER F2 shuffled lam=0.0 inner_recall100=13.423
INNER F2 shuffled lam=0.05 inner_recall100=13.052
INNER F2 shuffled lam=0.1 inner_recall100=12.122
INNER F2 shuffled lam=0.2 inner_recall100=11.459
INNER F2 shuffled lam=0.3 inner_recall100=10.403
INNER F2 shuffled lam=0.5 inner_recall100=8.281
INNER F2 shuffled lam=1.0 inner_recall100=5.742
INNER F3 M3 alpha=1.0 balance=False lam=0.0 inner_recall100=14.090 per_pair=[12.121, 13.96, 16.129, 14.148]
INNER F3 M3 alpha=1.0 balance=False lam=0.05 inner_recall100=15.039 per_pair=[13.42, 14.53, 16.129, 16.077]
INNER F3 M3 alpha=1.0 balance=False lam=0.1 inner_recall100=15.666 per_pair=[13.853, 15.67, 16.422, 16.72]
INNER F3 M3 alpha=1.0 balance=False lam=0.2 inner_recall100=16.059 per_pair=[16.017, 15.954, 15.543, 16.72]
INNER F3 M3 alpha=1.0 balance=False lam=0.3 inner_recall100=15.314 per_pair=[14.719, 16.524, 15.543, 14.469]
INNER F3 M3 alpha=1.0 balance=False lam=0.5 inner_recall100=13.551 per_pair=[12.121, 14.53, 14.37, 13.183]
INNER F3 M3 alpha=1.0 balance=False lam=1.0 inner_recall100=9.214 per_pair=[7.359, 11.111, 9.384, 9.003]
INNER F3 M3 alpha=1.0 balance=True lam=0.0 inner_recall100=14.090 per_pair=[12.121, 13.96, 16.129, 14.148]
INNER F3 M3 alpha=1.0 balance=True lam=0.05 inner_recall100=14.627 per_pair=[12.121, 14.53, 16.422, 15.434]
INNER F3 M3 alpha=1.0 balance=True lam=0.1 inner_recall100=15.247 per_pair=[12.987, 14.245, 16.716, 17.042]
INNER F3 M3 alpha=1.0 balance=True lam=0.2 inner_recall100=15.163 per_pair=[13.853, 14.245, 15.836, 16.72]
INNER F3 M3 alpha=1.0 balance=True lam=0.3 inner_recall100=14.059 per_pair=[12.987, 12.536, 14.956, 15.756]
INNER F3 M3 alpha=1.0 balance=True lam=0.5 inner_recall100=11.515 per_pair=[10.39, 12.251, 10.557, 12.862]
INNER F3 M3 alpha=1.0 balance=True lam=1.0 inner_recall100=8.095 per_pair=[8.225, 8.547, 8.211, 7.395]
INNER F3 M3 alpha=10.0 balance=False lam=0.0 inner_recall100=14.090 per_pair=[12.121, 13.96, 16.129, 14.148]
INNER F3 M3 alpha=10.0 balance=False lam=0.05 inner_recall100=14.832 per_pair=[12.554, 14.245, 16.129, 16.399]
INNER F3 M3 alpha=10.0 balance=False lam=0.1 inner_recall100=14.966 per_pair=[13.42, 14.53, 15.836, 16.077]
INNER F3 M3 alpha=10.0 balance=False lam=0.2 inner_recall100=15.624 per_pair=[15.152, 14.815, 16.129, 16.399]
INNER F3 M3 alpha=10.0 balance=False lam=0.3 inner_recall100=15.816 per_pair=[15.152, 15.67, 17.009, 15.434]
INNER F3 M3 alpha=10.0 balance=False lam=0.5 inner_recall100=12.990 per_pair=[10.823, 14.815, 13.783, 12.54]
INNER F3 M3 alpha=10.0 balance=False lam=1.0 inner_recall100=9.166 per_pair=[6.494, 13.39, 9.384, 7.395]
INNER F3 M3 alpha=10.0 balance=True lam=0.0 inner_recall100=14.090 per_pair=[12.121, 13.96, 16.129, 14.148]
INNER F3 M3 alpha=10.0 balance=True lam=0.05 inner_recall100=14.502 per_pair=[11.688, 14.815, 16.716, 14.791]
INNER F3 M3 alpha=10.0 balance=True lam=0.1 inner_recall100=15.725 per_pair=[13.42, 14.815, 17.302, 17.363]
INNER F3 M3 alpha=10.0 balance=True lam=0.2 inner_recall100=16.747 per_pair=[16.017, 15.954, 17.009, 18.006]
INNER F3 M3 alpha=10.0 balance=True lam=0.3 inner_recall100=15.602 per_pair=[14.286, 16.239, 16.129, 15.756]
INNER F3 M3 alpha=10.0 balance=True lam=0.5 inner_recall100=12.948 per_pair=[10.823, 13.39, 14.076, 13.505]
INNER F3 M3 alpha=10.0 balance=True lam=1.0 inner_recall100=8.775 per_pair=[5.628, 11.966, 8.504, 9.003]
INNER F3 M3 alpha=100.0 balance=False lam=0.0 inner_recall100=14.090 per_pair=[12.121, 13.96, 16.129, 14.148]
INNER F3 M3 alpha=100.0 balance=False lam=0.05 inner_recall100=14.367 per_pair=[11.688, 14.245, 16.422, 15.113]
INNER F3 M3 alpha=100.0 balance=False lam=0.1 inner_recall100=15.209 per_pair=[13.42, 14.245, 16.129, 17.042]
INNER F3 M3 alpha=100.0 balance=False lam=0.2 inner_recall100=15.599 per_pair=[13.42, 16.239, 17.302, 15.434]
INNER F3 M3 alpha=100.0 balance=False lam=0.3 inner_recall100=16.137 per_pair=[14.719, 17.094, 17.302, 15.434]
INNER F3 M3 alpha=100.0 balance=False lam=0.5 inner_recall100=13.410 per_pair=[9.091, 14.245, 15.836, 14.469]
INNER F3 M3 alpha=100.0 balance=False lam=1.0 inner_recall100=9.104 per_pair=[5.628, 12.251, 11.144, 7.395]
INNER F3 M3 alpha=100.0 balance=True lam=0.0 inner_recall100=14.090 per_pair=[12.121, 13.96, 16.129, 14.148]
INNER F3 M3 alpha=100.0 balance=True lam=0.05 inner_recall100=14.693 per_pair=[12.121, 14.53, 17.009, 15.113]
INNER F3 M3 alpha=100.0 balance=True lam=0.1 inner_recall100=15.394 per_pair=[12.987, 14.245, 17.302, 17.042]
INNER F3 M3 alpha=100.0 balance=True lam=0.2 inner_recall100=16.162 per_pair=[14.286, 15.67, 17.009, 17.685]
INNER F3 M3 alpha=100.0 balance=True lam=0.3 inner_recall100=15.223 per_pair=[12.121, 15.1, 17.595, 16.077]
INNER F3 M3 alpha=100.0 balance=True lam=0.5 inner_recall100=13.782 per_pair=[10.39, 15.954, 14.956, 13.826]
INNER F3 M3 alpha=100.0 balance=True lam=1.0 inner_recall100=9.026 per_pair=[3.896, 12.536, 9.384, 10.289]
INNER F3 M3 alpha=1000.0 balance=False lam=0.0 inner_recall100=14.090 per_pair=[12.121, 13.96, 16.129, 14.148]
INNER F3 M3 alpha=1000.0 balance=False lam=0.05 inner_recall100=14.440 per_pair=[11.688, 14.245, 16.716, 15.113]
INNER F3 M3 alpha=1000.0 balance=False lam=0.1 inner_recall100=15.397 per_pair=[12.987, 14.815, 16.422, 17.363]
INNER F3 M3 alpha=1000.0 balance=False lam=0.2 inner_recall100=16.003 per_pair=[13.853, 16.809, 17.595, 15.756]
INNER F3 M3 alpha=1000.0 balance=False lam=0.3 inner_recall100=16.104 per_pair=[14.286, 16.809, 17.889, 15.434]
INNER F3 M3 alpha=1000.0 balance=False lam=0.5 inner_recall100=13.863 per_pair=[9.957, 13.96, 16.422, 15.113]
INNER F3 M3 alpha=1000.0 balance=False lam=1.0 inner_recall100=8.755 per_pair=[4.762, 12.251, 9.971, 8.039]
INNER F3 M3 alpha=1000.0 balance=True lam=0.0 inner_recall100=14.090 per_pair=[12.121, 13.96, 16.129, 14.148]
INNER F3 M3 alpha=1000.0 balance=True lam=0.05 inner_recall100=14.693 per_pair=[12.121, 14.53, 17.009, 15.113]
INNER F3 M3 alpha=1000.0 balance=True lam=0.1 inner_recall100=15.638 per_pair=[13.42, 14.815, 17.595, 16.72]
INNER F3 M3 alpha=1000.0 balance=True lam=0.2 inner_recall100=16.300 per_pair=[14.286, 15.954, 17.595, 17.363]
INNER F3 M3 alpha=1000.0 balance=True lam=0.3 inner_recall100=15.258 per_pair=[12.554, 15.1, 17.302, 16.077]
INNER F3 M3 alpha=1000.0 balance=True lam=0.5 inner_recall100=13.268 per_pair=[8.658, 15.954, 14.956, 13.505]
INNER F3 M3 alpha=1000.0 balance=True lam=1.0 inner_recall100=8.638 per_pair=[3.03, 13.105, 9.091, 9.325]
INNER F3 age lam=0.0 inner_recall100=14.090
INNER F3 age lam=0.05 inner_recall100=13.837
INNER F3 age lam=0.1 inner_recall100=12.902
INNER F3 age lam=0.2 inner_recall100=11.262
INNER F3 age lam=0.3 inner_recall100=10.016
INNER F3 age lam=0.5 inner_recall100=8.457
INNER F3 age lam=1.0 inner_recall100=5.963
INNER F3 length lam=0.0 inner_recall100=14.090
INNER F3 length lam=0.05 inner_recall100=14.121
INNER F3 length lam=0.1 inner_recall100=14.017
INNER F3 length lam=0.2 inner_recall100=13.135
INNER F3 length lam=0.3 inner_recall100=10.098
INNER F3 length lam=0.5 inner_recall100=7.529
INNER F3 length lam=1.0 inner_recall100=4.718
INNER F3 shuffled lam=0.0 inner_recall100=14.090
INNER F3 shuffled lam=0.05 inner_recall100=13.316
INNER F3 shuffled lam=0.1 inner_recall100=12.815
INNER F3 shuffled lam=0.2 inner_recall100=11.539
INNER F3 shuffled lam=0.3 inner_recall100=9.841
INNER F3 shuffled lam=0.5 inner_recall100=8.113
INNER F3 shuffled lam=1.0 inner_recall100=4.708
INNER F4 M3 alpha=1.0 balance=False lam=0.0 inner_recall100=12.881 per_pair=[12.121, 13.96, 11.296, 14.148]
INNER F4 M3 alpha=1.0 balance=False lam=0.05 inner_recall100=13.714 per_pair=[12.554, 14.245, 12.625, 15.434]
INNER F4 M3 alpha=1.0 balance=False lam=0.1 inner_recall100=14.990 per_pair=[13.853, 15.1, 14.286, 16.72]
INNER F4 M3 alpha=1.0 balance=False lam=0.2 inner_recall100=15.202 per_pair=[13.853, 16.239, 15.282, 15.434]
INNER F4 M3 alpha=1.0 balance=False lam=0.3 inner_recall100=14.965 per_pair=[14.286, 16.809, 14.618, 14.148]
INNER F4 M3 alpha=1.0 balance=False lam=0.5 inner_recall100=12.876 per_pair=[10.823, 14.53, 13.289, 12.862]
INNER F4 M3 alpha=1.0 balance=False lam=1.0 inner_recall100=9.916 per_pair=[7.359, 11.396, 10.299, 10.611]
INNER F4 M3 alpha=1.0 balance=True lam=0.0 inner_recall100=12.881 per_pair=[12.121, 13.96, 11.296, 14.148]
INNER F4 M3 alpha=1.0 balance=True lam=0.05 inner_recall100=13.140 per_pair=[12.121, 13.675, 12.292, 14.469]
INNER F4 M3 alpha=1.0 balance=True lam=0.1 inner_recall100=14.824 per_pair=[15.152, 15.1, 13.289, 15.756]
INNER F4 M3 alpha=1.0 balance=True lam=0.2 inner_recall100=14.613 per_pair=[15.152, 14.245, 13.621, 15.434]
INNER F4 M3 alpha=1.0 balance=True lam=0.3 inner_recall100=14.437 per_pair=[16.017, 13.96, 13.621, 14.148]
INNER F4 M3 alpha=1.0 balance=True lam=0.5 inner_recall100=12.290 per_pair=[11.688, 11.966, 13.289, 12.219]
INNER F4 M3 alpha=1.0 balance=True lam=1.0 inner_recall100=8.080 per_pair=[7.359, 8.262, 9.302, 7.395]
INNER F4 M3 alpha=10.0 balance=False lam=0.0 inner_recall100=12.881 per_pair=[12.121, 13.96, 11.296, 14.148]
INNER F4 M3 alpha=10.0 balance=False lam=0.05 inner_recall100=13.532 per_pair=[11.255, 14.815, 12.625, 15.434]
INNER F4 M3 alpha=10.0 balance=False lam=0.1 inner_recall100=14.391 per_pair=[14.286, 14.245, 12.957, 16.077]
INNER F4 M3 alpha=10.0 balance=False lam=0.2 inner_recall100=15.326 per_pair=[13.42, 16.524, 15.282, 16.077]
INNER F4 M3 alpha=10.0 balance=False lam=0.3 inner_recall100=15.131 per_pair=[12.987, 16.809, 15.615, 15.113]
INNER F4 M3 alpha=10.0 balance=False lam=0.5 inner_recall100=13.573 per_pair=[10.823, 15.67, 14.618, 13.183]
INNER F4 M3 alpha=10.0 balance=False lam=1.0 inner_recall100=9.499 per_pair=[6.494, 12.821, 10.963, 7.717]
INNER F4 M3 alpha=10.0 balance=True lam=0.0 inner_recall100=12.881 per_pair=[12.121, 13.96, 11.296, 14.148]
INNER F4 M3 alpha=10.0 balance=True lam=0.05 inner_recall100=13.746 per_pair=[12.121, 14.815, 12.292, 15.756]
INNER F4 M3 alpha=10.0 balance=True lam=0.1 inner_recall100=14.548 per_pair=[14.286, 14.53, 13.621, 15.756]
INNER F4 M3 alpha=10.0 balance=True lam=0.2 inner_recall100=15.106 per_pair=[15.152, 14.245, 14.95, 16.077]
INNER F4 M3 alpha=10.0 balance=True lam=0.3 inner_recall100=14.495 per_pair=[13.853, 15.385, 13.953, 14.791]
INNER F4 M3 alpha=10.0 balance=True lam=0.5 inner_recall100=12.864 per_pair=[9.957, 13.675, 15.282, 12.54]
INNER F4 M3 alpha=10.0 balance=True lam=1.0 inner_recall100=9.964 per_pair=[7.792, 11.111, 11.628, 9.325]
INNER F4 M3 alpha=100.0 balance=False lam=0.0 inner_recall100=12.881 per_pair=[12.121, 13.96, 11.296, 14.148]
INNER F4 M3 alpha=100.0 balance=False lam=0.05 inner_recall100=13.572 per_pair=[11.688, 14.53, 12.957, 15.113]
INNER F4 M3 alpha=100.0 balance=False lam=0.1 inner_recall100=14.304 per_pair=[13.853, 13.675, 13.289, 16.399]
INNER F4 M3 alpha=100.0 balance=False lam=0.2 inner_recall100=15.520 per_pair=[13.853, 16.524, 15.947, 15.756]
INNER F4 M3 alpha=100.0 balance=False lam=0.3 inner_recall100=15.599 per_pair=[13.853, 16.809, 16.944, 14.791]
INNER F4 M3 alpha=100.0 balance=False lam=0.5 inner_recall100=13.286 per_pair=[9.957, 15.385, 14.618, 13.183]
INNER F4 M3 alpha=100.0 balance=False lam=1.0 inner_recall100=8.678 per_pair=[5.195, 10.826, 11.296, 7.395]
INNER F4 M3 alpha=100.0 balance=True lam=0.0 inner_recall100=12.881 per_pair=[12.121, 13.96, 11.296, 14.148]
INNER F4 M3 alpha=100.0 balance=True lam=0.05 inner_recall100=13.928 per_pair=[12.554, 15.1, 12.625, 15.434]
INNER F4 M3 alpha=100.0 balance=True lam=0.1 inner_recall100=14.258 per_pair=[13.42, 14.245, 13.289, 16.077]
INNER F4 M3 alpha=100.0 balance=True lam=0.2 inner_recall100=15.273 per_pair=[13.42, 15.67, 15.282, 16.72]
INNER F4 M3 alpha=100.0 balance=True lam=0.3 inner_recall100=15.151 per_pair=[12.554, 15.385, 15.947, 16.72]
INNER F4 M3 alpha=100.0 balance=True lam=0.5 inner_recall100=13.625 per_pair=[9.091, 15.67, 14.95, 14.791]
INNER F4 M3 alpha=100.0 balance=True lam=1.0 inner_recall100=9.294 per_pair=[4.329, 12.536, 11.628, 8.682]
INNER F4 M3 alpha=1000.0 balance=False lam=0.0 inner_recall100=12.881 per_pair=[12.121, 13.96, 11.296, 14.148]
INNER F4 M3 alpha=1000.0 balance=False lam=0.05 inner_recall100=13.429 per_pair=[11.688, 13.96, 12.957, 15.113]
INNER F4 M3 alpha=1000.0 balance=False lam=0.1 inner_recall100=14.276 per_pair=[13.42, 13.675, 13.289, 16.72]
INNER F4 M3 alpha=1000.0 balance=False lam=0.2 inner_recall100=15.547 per_pair=[12.987, 16.524, 16.279, 16.399]
INNER F4 M3 alpha=1000.0 balance=False lam=0.3 inner_recall100=15.559 per_pair=[13.42, 17.094, 16.611, 15.113]
INNER F4 M3 alpha=1000.0 balance=False lam=0.5 inner_recall100=13.230 per_pair=[10.823, 13.675, 13.953, 14.469]
INNER F4 M3 alpha=1000.0 balance=False lam=1.0 inner_recall100=8.873 per_pair=[5.628, 10.541, 10.963, 8.36]
INNER F4 M3 alpha=1000.0 balance=True lam=0.0 inner_recall100=12.881 per_pair=[12.121, 13.96, 11.296, 14.148]
INNER F4 M3 alpha=1000.0 balance=True lam=0.05 inner_recall100=13.931 per_pair=[12.554, 15.1, 12.957, 15.113]
INNER F4 M3 alpha=1000.0 balance=True lam=0.1 inner_recall100=14.184 per_pair=[12.554, 14.815, 13.289, 16.077]
INNER F4 M3 alpha=1000.0 balance=True lam=0.2 inner_recall100=15.362 per_pair=[12.554, 16.239, 15.615, 17.042]
INNER F4 M3 alpha=1000.0 balance=True lam=0.3 inner_recall100=15.071 per_pair=[12.121, 14.53, 15.947, 17.685]
INNER F4 M3 alpha=1000.0 balance=True lam=0.5 inner_recall100=13.016 per_pair=[8.225, 15.385, 14.95, 13.505]
INNER F4 M3 alpha=1000.0 balance=True lam=1.0 inner_recall100=9.298 per_pair=[5.628, 12.251, 10.631, 8.682]
INNER F4 age lam=0.0 inner_recall100=12.881
INNER F4 age lam=0.05 inner_recall100=12.776
INNER F4 age lam=0.1 inner_recall100=12.162
INNER F4 age lam=0.2 inner_recall100=10.547
INNER F4 age lam=0.3 inner_recall100=9.336
INNER F4 age lam=0.5 inner_recall100=7.958
INNER F4 age lam=1.0 inner_recall100=5.845
INNER F4 length lam=0.0 inner_recall100=12.881
INNER F4 length lam=0.05 inner_recall100=12.775
INNER F4 length lam=0.1 inner_recall100=13.068
INNER F4 length lam=0.2 inner_recall100=12.679
INNER F4 length lam=0.3 inner_recall100=10.043
INNER F4 length lam=0.5 inner_recall100=8.021
INNER F4 length lam=1.0 inner_recall100=5.011
INNER F4 shuffled lam=0.0 inner_recall100=12.881
INNER F4 shuffled lam=0.05 inner_recall100=12.438
INNER F4 shuffled lam=0.1 inner_recall100=11.976
INNER F4 shuffled lam=0.2 inner_recall100=10.958
INNER F4 shuffled lam=0.3 inner_recall100=9.538
INNER F4 shuffled lam=0.5 inner_recall100=7.523
INNER F4 shuffled lam=1.0 inner_recall100=4.554
INNER F5 M3 alpha=1.0 balance=False lam=0.0 inner_recall100=13.377 per_pair=[12.121, 13.96, 11.296, 16.129]
INNER F5 M3 alpha=1.0 balance=False lam=0.05 inner_recall100=14.344 per_pair=[13.42, 14.245, 13.289, 16.422]
INNER F5 M3 alpha=1.0 balance=False lam=0.1 inner_recall100=15.055 per_pair=[14.719, 14.245, 13.953, 17.302]
INNER F5 M3 alpha=1.0 balance=False lam=0.2 inner_recall100=15.599 per_pair=[14.719, 15.385, 15.282, 17.009]
INNER F5 M3 alpha=1.0 balance=False lam=0.3 inner_recall100=15.041 per_pair=[15.152, 14.815, 14.95, 15.249]
INNER F5 M3 alpha=1.0 balance=False lam=0.5 inner_recall100=13.373 per_pair=[12.121, 13.675, 13.621, 14.076]
INNER F5 M3 alpha=1.0 balance=False lam=1.0 inner_recall100=9.988 per_pair=[7.359, 11.111, 10.631, 10.85]
INNER F5 M3 alpha=1.0 balance=True lam=0.0 inner_recall100=13.377 per_pair=[12.121, 13.96, 11.296, 16.129]
INNER F5 M3 alpha=1.0 balance=True lam=0.05 inner_recall100=13.881 per_pair=[13.42, 13.39, 12.292, 16.422]
INNER F5 M3 alpha=1.0 balance=True lam=0.1 inner_recall100=14.597 per_pair=[13.853, 14.53, 13.289, 16.716]
INNER F5 M3 alpha=1.0 balance=True lam=0.2 inner_recall100=15.008 per_pair=[15.152, 15.385, 13.953, 15.543]
INNER F5 M3 alpha=1.0 balance=True lam=0.3 inner_recall100=13.748 per_pair=[13.42, 14.245, 12.957, 14.37]
INNER F5 M3 alpha=1.0 balance=True lam=0.5 inner_recall100=11.246 per_pair=[10.39, 12.821, 10.631, 11.144]
INNER F5 M3 alpha=1.0 balance=True lam=1.0 inner_recall100=8.402 per_pair=[6.494, 9.972, 8.638, 8.504]
INNER F5 M3 alpha=10.0 balance=False lam=0.0 inner_recall100=13.377 per_pair=[12.121, 13.96, 11.296, 16.129]
INNER F5 M3 alpha=10.0 balance=False lam=0.05 inner_recall100=14.164 per_pair=[12.121, 14.53, 13.289, 16.716]
INNER F5 M3 alpha=10.0 balance=False lam=0.1 inner_recall100=14.694 per_pair=[13.853, 13.96, 13.953, 17.009]
INNER F5 M3 alpha=10.0 balance=False lam=0.2 inner_recall100=15.313 per_pair=[13.853, 14.815, 15.282, 17.302]
INNER F5 M3 alpha=10.0 balance=False lam=0.3 inner_recall100=15.822 per_pair=[14.719, 16.239, 15.615, 16.716]
INNER F5 M3 alpha=10.0 balance=False lam=0.5 inner_recall100=14.364 per_pair=[11.688, 16.524, 14.286, 14.956]
INNER F5 M3 alpha=10.0 balance=False lam=1.0 inner_recall100=10.902 per_pair=[7.792, 12.536, 10.963, 12.317]
INNER F5 M3 alpha=10.0 balance=True lam=0.0 inner_recall100=13.377 per_pair=[12.121, 13.96, 11.296, 16.129]
INNER F5 M3 alpha=10.0 balance=True lam=0.05 inner_recall100=14.239 per_pair=[13.42, 14.53, 12.292, 16.716]
INNER F5 M3 alpha=10.0 balance=True lam=0.1 inner_recall100=14.564 per_pair=[13.42, 14.245, 13.289, 17.302]
INNER F5 M3 alpha=10.0 balance=True lam=0.2 inner_recall100=15.335 per_pair=[15.152, 14.815, 14.95, 16.422]
INNER F5 M3 alpha=10.0 balance=True lam=0.3 inner_recall100=14.421 per_pair=[14.719, 15.385, 12.625, 14.956]
INNER F5 M3 alpha=10.0 balance=True lam=0.5 inner_recall100=12.951 per_pair=[11.255, 15.1, 11.96, 13.49]
INNER F5 M3 alpha=10.0 balance=True lam=1.0 inner_recall100=8.344 per_pair=[6.494, 10.541, 9.302, 7.038]
INNER F5 M3 alpha=100.0 balance=False lam=0.0 inner_recall100=13.377 per_pair=[12.121, 13.96, 11.296, 16.129]
INNER F5 M3 alpha=100.0 balance=False lam=0.05 inner_recall100=13.531 per_pair=[11.688, 13.39, 12.625, 16.422]
INNER F5 M3 alpha=100.0 balance=False lam=0.1 inner_recall100=14.408 per_pair=[14.286, 13.675, 12.957, 16.716]
INNER F5 M3 alpha=100.0 balance=False lam=0.2 inner_recall100=15.550 per_pair=[13.853, 15.1, 15.947, 17.302]
INNER F5 M3 alpha=100.0 balance=False lam=0.3 inner_recall100=15.866 per_pair=[12.987, 16.524, 16.944, 17.009]
INNER F5 M3 alpha=100.0 balance=False lam=0.5 inner_recall100=13.749 per_pair=[9.957, 15.954, 12.957, 16.129]
INNER F5 M3 alpha=100.0 balance=False lam=1.0 inner_recall100=9.974 per_pair=[6.061, 11.396, 11.296, 11.144]
INNER F5 M3 alpha=100.0 balance=True lam=0.0 inner_recall100=13.377 per_pair=[12.121, 13.96, 11.296, 16.129]
INNER F5 M3 alpha=100.0 balance=True lam=0.05 inner_recall100=14.035 per_pair=[12.554, 14.245, 12.625, 16.716]
INNER F5 M3 alpha=100.0 balance=True lam=0.1 inner_recall100=14.753 per_pair=[13.853, 14.53, 13.621, 17.009]
INNER F5 M3 alpha=100.0 balance=True lam=0.2 inner_recall100=15.592 per_pair=[13.853, 15.385, 14.95, 18.182]
INNER F5 M3 alpha=100.0 balance=True lam=0.3 inner_recall100=14.988 per_pair=[12.987, 15.67, 14.286, 17.009]
INNER F5 M3 alpha=100.0 balance=True lam=0.5 inner_recall100=12.831 per_pair=[9.957, 15.954, 11.628, 13.783]
INNER F5 M3 alpha=100.0 balance=True lam=1.0 inner_recall100=8.805 per_pair=[5.195, 11.966, 8.97, 9.091]
INNER F5 M3 alpha=1000.0 balance=False lam=0.0 inner_recall100=13.377 per_pair=[12.121, 13.96, 11.296, 16.129]
INNER F5 M3 alpha=1000.0 balance=False lam=0.05 inner_recall100=13.830 per_pair=[11.688, 13.96, 12.957, 16.716]
INNER F5 M3 alpha=1000.0 balance=False lam=0.1 inner_recall100=14.356 per_pair=[13.42, 13.96, 13.621, 16.422]
INNER F5 M3 alpha=1000.0 balance=False lam=0.2 inner_recall100=15.585 per_pair=[13.42, 15.67, 15.947, 17.302]
INNER F5 M3 alpha=1000.0 balance=False lam=0.3 inner_recall100=15.787 per_pair=[12.987, 15.954, 16.611, 17.595]
INNER F5 M3 alpha=1000.0 balance=False lam=0.5 inner_recall100=13.223 per_pair=[9.524, 14.245, 13.289, 15.836]
INNER F5 M3 alpha=1000.0 balance=False lam=1.0 inner_recall100=9.496 per_pair=[5.628, 10.541, 10.963, 10.85]
INNER F5 M3 alpha=1000.0 balance=True lam=0.0 inner_recall100=13.377 per_pair=[12.121, 13.96, 11.296, 16.129]
INNER F5 M3 alpha=1000.0 balance=True lam=0.05 inner_recall100=14.189 per_pair=[12.554, 14.53, 12.957, 16.716]
INNER F5 M3 alpha=1000.0 balance=True lam=0.1 inner_recall100=14.718 per_pair=[13.42, 14.53, 13.621, 17.302]
INNER F5 M3 alpha=1000.0 balance=True lam=0.2 inner_recall100=15.874 per_pair=[12.987, 17.379, 14.95, 18.182]
INNER F5 M3 alpha=1000.0 balance=True lam=0.3 inner_recall100=14.516 per_pair=[11.688, 15.67, 14.286, 16.422]
INNER F5 M3 alpha=1000.0 balance=True lam=0.5 inner_recall100=12.569 per_pair=[8.658, 15.954, 11.296, 14.37]
INNER F5 M3 alpha=1000.0 balance=True lam=1.0 inner_recall100=8.157 per_pair=[3.463, 11.396, 8.97, 8.798]
INNER F5 age lam=0.0 inner_recall100=13.377
INNER F5 age lam=0.05 inner_recall100=13.124
INNER F5 age lam=0.1 inner_recall100=12.759
INNER F5 age lam=0.2 inner_recall100=11.186
INNER F5 age lam=0.3 inner_recall100=9.770
INNER F5 age lam=0.5 inner_recall100=8.280
INNER F5 age lam=1.0 inner_recall100=6.011
INNER F5 length lam=0.0 inner_recall100=13.377
INNER F5 length lam=0.05 inner_recall100=13.249
INNER F5 length lam=0.1 inner_recall100=13.315
INNER F5 length lam=0.2 inner_recall100=12.668
INNER F5 length lam=0.3 inner_recall100=10.022
INNER F5 length lam=0.5 inner_recall100=7.845
INNER F5 length lam=1.0 inner_recall100=4.597
INNER F5 shuffled lam=0.0 inner_recall100=13.377
INNER F5 shuffled lam=0.05 inner_recall100=13.025
INNER F5 shuffled lam=0.1 inner_recall100=12.905
INNER F5 shuffled lam=0.2 inner_recall100=11.586
INNER F5 shuffled lam=0.3 inner_recall100=10.065
INNER F5 shuffled lam=0.5 inner_recall100=8.467
INNER F5 shuffled lam=1.0 inner_recall100=5.658

SECTION 9: seed stability (T4)
T4 {"reason": "the length head is deterministic (closed-form ridge): two seeds would give identical numbers, so no seed variation exists to measure in this model", "status": "not run"}

SECTION 10: AGG_JSON
AGG_JSON_BEGIN
{"G1": {"PASS_G1": true, "mean_diff_points": 2.677811863966922, "note": "deterministic model: margin is the 0.01 floor", "per_fold": [{"diff_points": 2.891202223330272, "fold": "F1", "m1_inner": 13.883184312286764, "m3_inner": 16.774386535617037}, {"diff_points": 2.6248322530793455, "fold": "F2", "m1_inner": 13.423458852561307, "m3_inner": 16.04829110564065}, {"diff_points": 2.6571730466554646, "fold": "F3", "m1_inner": 14.089567076809065, "m3_inner": 16.74674012346453}, {"diff_points": 2.717882982221573, "fold": "F4", "m1_inner": 12.881229278073667, "m3_inner": 15.59911226029524}, {"diff_points": 2.4979688145479573, "fold": "F5", "m1_inner": 13.376509850628382, "m3_inner": 15.874478665176339}], "seed_margin_points": 1.0}, "T1_T3": {"PASS": false, "best_rival_pooled": "M1_flat", "ci_above_zero": true, "ci_points": [1.2377850162866448, 4.039087947882736], "diff_points": 2.6058631921824107, "folds_meeting_3": 2, "folds_ok": false, "per_fold": {"F1": {"best_rival": "M1_flat", "diff_points": 1.7316017316017327, "meets_3": false}, "F2": {"best_rival": "M1_flat", "diff_points": 3.133903133903135, "meets_3": true}, "F3": {"best_rival": "M1_flat", "diff_points": 3.9867109634551494, "meets_3": true}, "F4": {"best_rival": "M1_flat", "diff_points": 1.1730205278592392, "meets_3": false}, "F5": {"best_rival": "M1_flat", "diff_points": 2.893890675241156, "meets_3": false}}, "pooled_ge_3": false}, "T2": {"PASS_T2": false, "best_control": "length", "controls": {"age": -0.00837123984431639, "length": 0.34802158403620453, "shuffled": 0.002617811508631373}, "margin": 0.04846500137500925, "margin_ci": [0.027089563728519006, 0.07065705011913975], "margin_ge_0_05": false, "partial_ci": [0.2378726975780013, 0.2838481121932653], "partial_positive_ci_excludes_0": true, "partial_rho_given_log_words": 0.26028877830915864, "rho": 0.3964865854112138, "rho_ci": [0.37557707069728086, 0.41662779023295343]}, "T2b": {"PASS_T2b": true, "max": 0.4693434976573093, "median": 0.4214815487076031, "min": 0.3072064621390981, "per_conversation": {"conv-26": 0.4653531014795108, "conv-30": 0.3072064621390981, "conv-41": 0.4693434976573093, "conv-42": 0.40891209929794586, "conv-43": 0.3276860751752074, "conv-44": 0.3185125871529415, "conv-47": 0.33627117224781294, "conv-48": 0.4671208112844099, "conv-49": 0.43405099811726033, "conv-50": 0.457295039791747}}, "T4": {"reason": "the length head is deterministic (closed-form ridge): two seeds would give identical numbers, so no seed variation exists to measure in this model", "status": "not run"}, "budget_comparisons": {"50": {"M0_recency": {"ci_points": [7.55700325732899, 10.553745928338762], "diff_points": 9.055374592833875}, "M1_flat": {"ci_points": [0.4560260586319218, 2.8664495114006514], "diff_points": 1.6286644951140066}, "M2_navtree": {"ci_points": [2.0846905537459284, 5.472312703583062], "diff_points": 3.778501628664495}, "M4_age": {"ci_points": [0.4560260586319218, 2.8664495114006514], "diff_points": 1.6286644951140066}, "M4_length": {"ci_points": [0.6514657980456027, 2.8664495114006514], "diff_points": 1.758957654723127}, "M4_shuffled": {"ci_points": [0.4560260586319218, 2.8664495114006514], "diff_points": 1.6286644951140066}}, "100": {"M0_recency": {"ci_points": [14.071661237785015, 17.91530944625407], "diff_points": 16.026058631921824}, "M1_flat": {"ci_points": [1.2377850162866448, 4.039087947882736], "diff_points": 2.6058631921824107}, "M2_navtree": {"ci_points": [2.2801302931596092, 6.449511400651466], "diff_points": 4.429967426710098}, "M4_age": {"ci_points": [1.1726384364820848, 3.973941368078176], "diff_points": 2.5407166123778504}, "M4_length": {"ci_points": [1.2377850162866448, 4.039087947882736], "diff_points": 2.736156351791531}, "M4_shuffled": {"ci_points": [1.1726384364820848, 3.973941368078176], "diff_points": 2.5407166123778504}}, "200": {"M0_recency": {"ci_points": [19.348534201954397, 23.452768729641694], "diff_points": 21.433224755700326}, "M1_flat": {"ci_points": [0.9120521172638436, 3.713355048859935], "diff_points": 2.3452768729641695}, "M2_navtree": {"ci_points": [-5.732899022801303, -1.6286644951140066], "diff_points": -3.5830618892508146}, "M4_age": {"ci_points": [0.9771986970684038, 3.778501628664495], "diff_points": 2.4104234527687294}, "M4_length": {"ci_points": [1.3680781758957654, 4.169381107491857], "diff_points": 2.736156351791531}, "M4_shuffled": {"ci_points": [0.9771986970684038, 3.778501628664495], "diff_points": 2.4104234527687294}}, "400": {"M0_recency": {"ci_points": [26.384364820846905, 31.140065146579804], "diff_points": 28.794788273615634}, "M1_flat": {"ci_points": [3.257328990228013, 6.384364820846905], "diff_points": 4.88599348534202}, "M2_navtree": {"ci_points": [-9.77198697068404, -6.254071661237785], "diff_points": -7.8827361563517915}, "M4_age": {"ci_points": [3.257328990228013, 6.449511400651466], "diff_points": 4.951140065146579}, "M4_length": {"ci_points": [2.801302931596091, 5.928338762214984], "diff_points": 4.364820846905538}, "M4_shuffled": {"ci_points": [3.257328990228013, 6.449511400651466], "diff_points": 4.951140065146579}}}, "n_messages_heldout": 5882, "n_probes": 1535, "per_fold": {"F1": {"M0_recency": {"50": 0.0, "100": 0.0, "200": 0.008658008658008658, "400": 0.025974025974025976}, "M1_flat": {"50": 0.06926406926406926, "100": 0.11688311688311688, "200": 0.19047619047619047, "400": 0.2510822510822511}, "M2_navtree": {"50": 0.047619047619047616, "100": 0.09523809523809523, "200": 0.23376623376623376, "400": 0.3722943722943723}, "M3_thetatree": {"50": 0.06926406926406926, "100": 0.1341991341991342, "200": 0.19480519480519481, "400": 0.2683982683982684}, "M4_age": {"50": 0.06926406926406926, "100": 0.12121212121212122, "200": 0.19047619047619047, "400": 0.2510822510822511}, "M4_length": {"50": 0.06926406926406926, "100": 0.10822510822510822, "200": 0.17316017316017315, "400": 0.2554112554112554}, "M4_shuffled": {"50": 0.06926406926406926, "100": 0.12121212121212122, "200": 0.19047619047619047, "400": 0.2510822510822511}}, "F2": {"M0_recency": {"50": 0.0, "100": 0.0, "200": 0.011396011396011397, "400": 0.02849002849002849}, "M1_flat": {"50": 0.06837606837606838, "100": 0.1396011396011396, "200": 0.18518518518518517, "400": 0.2564102564102564}, "M2_navtree": {"50": 0.06267806267806268, "100": 0.13675213675213677, "200": 0.25071225071225073, "400": 0.3817663817663818}, "M3_thetatree": {"50": 0.09971509971509972, "100": 0.17094017094017094, "200": 0.23076923076923078, "400": 0.32193732193732194}, "M4_age": {"50": 0.06837606837606838, "100": 0.1396011396011396, "200": 0.18233618233618235, "400": 0.2564102564102564}, "M4_length": {"50": 0.07692307692307693, "100": 0.1339031339031339, "200": 0.18803418803418803, "400": 0.25925925925925924}, "M4_shuffled": {"50": 0.06837606837606838, "100": 0.1396011396011396, "200": 0.18233618233618235, "400": 0.2564102564102564}}, "F3": {"M0_recency": {"50": 0.0033222591362126247, "100": 0.006644518272425249, "200": 0.006644518272425249, "400": 0.046511627906976744}, "M1_flat": {"50": 0.06976744186046512, "100": 0.11295681063122924, "200": 0.19269102990033224, "400": 0.2591362126245847}, "M2_navtree": {"50": 0.03322259136212625, "100": 0.08637873754152824, "200": 0.2159468438538206, "400": 0.4019933554817276}, "M3_thetatree": {"50": 0.08305647840531562, "100": 0.15282392026578073, "200": 0.19269102990033224, "400": 0.28903654485049834}, "M4_age": {"50": 0.06976744186046512, "100": 0.11295681063122924, "200": 0.19269102990033224, "400": 0.2591362126245847}, "M4_length": {"50": 0.06312292358803986, "100": 0.11627906976744186, "200": 0.18604651162790697, "400": 0.2757475083056478}, "M4_shuffled": {"50": 0.06976744186046512, "100": 0.11295681063122924, "200": 0.19269102990033224, "400": 0.2591362126245847}}, "F4": {"M0_recency": {"50": 0.002932551319648094, "100": 0.002932551319648094, "200": 0.002932551319648094, "400": 0.002932551319648094}, "M1_flat": {"50": 0.0967741935483871, "100": 0.16129032258064516, "200": 0.21407624633431085, "400": 0.2785923753665689}, "M2_navtree": {"50": 0.07038123167155426, "100": 0.1495601173020528, "200": 0.3020527859237537, "400": 0.41348973607038125}, "M3_thetatree": {"50": 0.10263929618768329, "100": 0.17302052785923755, "200": 0.2287390029325513, "400": 0.31671554252199413}, "M4_age": {"50": 0.0967741935483871, "100": 0.16129032258064516, "200": 0.21407624633431085, "400": 0.2756598240469208}, "M4_length": {"50": 0.08797653958944282, "100": 0.16422287390029325, "200": 0.21114369501466276, "400": 0.28152492668621704}, "M4_shuffled": {"50": 0.0967741935483871, "100": 0.16129032258064516, "200": 0.21407624633431085, "400": 0.2756598240469208}}, "F5": {"M0_recency": {"50": 0.0, "100": 0.0, "200": 0.0, "400": 0.01929260450160772}, "M1_flat": {"50": 0.0707395498392283, "100": 0.1414790996784566, "200": 0.19935691318327975, "400": 0.26688102893890675}, "M2_navtree": {"50": 0.05144694533762058, "100": 0.10932475884244373, "200": 0.26688102893890675, "400": 0.37942122186495175}, "M3_thetatree": {"50": 0.09646302250803858, "100": 0.17041800643086816, "200": 0.24437299035369775, "400": 0.3504823151125402}, "M4_age": {"50": 0.0707395498392283, "100": 0.1414790996784566, "200": 0.19935691318327975, "400": 0.26688102893890675}, "M4_length": {"50": 0.0707395498392283, "100": 0.1414790996784566, "200": 0.19935691318327975, "400": 0.26688102893890675}, "M4_shuffled": {"50": 0.0707395498392283, "100": 0.1414790996784566, "200": 0.19935691318327975, "400": 0.26688102893890675}}}, "pooled": {"M0_recency": {"50": {"all": 0.0006514657980456026, "any": 0.0013029315960912053, "hi": 0.003257328990228013, "lo": 0.0}, "100": {"all": 0.0013029315960912053, "any": 0.001954397394136808, "hi": 0.004560260586319218, "lo": 0.0}, "200": {"all": 0.004560260586319218, "any": 0.005863192182410423, "hi": 0.009771986970684038, "lo": 0.0026058631921824105}, "400": {"all": 0.016286644951140065, "any": 0.024104234527687295, "hi": 0.031921824104234525, "lo": 0.016938110749185668}}, "M1_flat": {"50": {"all": 0.06384364820846905, "any": 0.0755700325732899, "hi": 0.08794788273615635, "lo": 0.06319218241042346}, "100": {"all": 0.11596091205211727, "any": 0.13615635179153093, "hi": 0.152442996742671, "lo": 0.11921824104234528}, "200": {"all": 0.16677524429967427, "any": 0.196742671009772, "hi": 0.21628664495114006, "lo": 0.1771986970684039}, "400": {"all": 0.21889250814332248, "any": 0.26319218241042347, "hi": 0.2853420195439739, "lo": 0.24104234527687296}}, "M2_navtree": {"50": {"all": 0.038436482084690554, "any": 0.054071661237785014, "hi": 0.06579804560260587, "lo": 0.04299674267100977}, "100": {"all": 0.08925081433224756, "any": 0.11791530944625407, "hi": 0.13420195439739413, "lo": 0.1022801302931596}, "200": {"all": 0.20846905537459284, "any": 0.25602605863192185, "hi": 0.27947882736156354, "lo": 0.23452768729641693}, "400": {"all": 0.3218241042345277, "any": 0.39087947882736157, "hi": 0.4175895765472313, "lo": 0.36612377850162864}}, "M3_thetatree": {"50": {"all": 0.07947882736156352, "any": 0.09185667752442997, "hi": 0.10684039087947883, "lo": 0.07687296416938111}, "100": {"all": 0.13355048859934854, "any": 0.16221498371335505, "hi": 0.18045602605863192, "lo": 0.14332247557003258}, "200": {"all": 0.18110749185667752, "any": 0.2201954397394137, "hi": 0.24039087947882737, "lo": 0.2006514657980456}, "400": {"all": 0.24169381107491858, "any": 0.31205211726384363, "hi": 0.33485342019543973, "lo": 0.2899022801302932}}, "M4_age": {"50": {"all": 0.06384364820846905, "any": 0.0755700325732899, "hi": 0.08794788273615635, "lo": 0.06319218241042346}, "100": {"all": 0.11661237785016286, "any": 0.13680781758957655, "hi": 0.15309446254071662, "lo": 0.11986970684039087}, "200": {"all": 0.16612377850162866, "any": 0.19609120521172638, "hi": 0.21628664495114006, "lo": 0.1758957654723127}, "400": {"all": 0.2182410423452769, "any": 0.2625407166123778, "hi": 0.2853420195439739, "lo": 0.23908794788273616}}, "M4_length": {"50": {"all": 0.06384364820846905, "any": 0.0742671009771987, "hi": 0.08729641693811074, "lo": 0.06123778501628664}, "100": {"all": 0.11596091205211727, "any": 0.13485342019543975, "hi": 0.1511400651465798, "lo": 0.11856677524429968}, "200": {"all": 0.16742671009771987, "any": 0.19283387622149836, "hi": 0.21237785016286645, "lo": 0.17263843648208468}, "400": {"all": 0.2234527687296417, "any": 0.26840390879478826, "hi": 0.29120521172638436, "lo": 0.247557003257329}}, "M4_shuffled": {"50": {"all": 0.06384364820846905, "any": 0.0755700325732899, "hi": 0.08794788273615635, "lo": 0.06319218241042346}, "100": {"all": 0.11661237785016286, "any": 0.13680781758957655, "hi": 0.15309446254071662, "lo": 0.11986970684039087}, "200": {"all": 0.16612377850162866, "any": 0.19609120521172638, "hi": 0.21628664495114006, "lo": 0.1758957654723127}, "400": {"all": 0.2182410423452769, "any": 0.2625407166123778, "hi": 0.2853420195439739, "lo": 0.23908794788273616}}}}
AGG_JSON_END

SECTION 11: RUN STATUS
jobs finished: 6/6 (cached or run this time)
elapsed minutes: 5.1 of budget 100
ALL JOBS COMPLETE
DONE 0
