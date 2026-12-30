# Kaggle main run (workflow run 52779177336, commit 0f8c4b6bbebba9d197000fd86be0a4cf8983274d)
## status lines
15:19:12 a7medsleem/thetatree-main has status "KernelWorkerStatus.QUEUED"
15:19:42 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:20:13 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:20:43 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:21:13 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:21:44 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:22:14 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:22:44 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:23:15 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:23:45 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:24:15 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:24:46 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:25:16 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:25:46 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:26:17 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:26:47 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:27:18 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:27:48 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:28:18 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:28:49 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:29:19 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:29:50 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:30:20 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:30:50 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:31:21 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:31:51 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:32:21 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:32:52 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:33:22 a7medsleem/thetatree-main has status "KernelWorkerStatus.RUNNING"
15:33:52 a7medsleem/thetatree-main has status "KernelWorkerStatus.COMPLETE"
## output files
total 104
drwxr-xr-x  3 runner runner  4096 Dec 30 15:33 .
drwxr-xr-x 14 runner runner  4096 Dec 30 15:33 ..
drwxr-xr-x  2 runner runner  4096 Dec 30 15:33 cache
-rw-r--r--  1 runner runner 90587 Dec 30 15:33 thetatree-main.log
## kernel stdout (out/thetatree-main.log, decoded)
git clone arena/2d59beb7-thetatree: exit 0
commit: 0f8c4b6bbebba9d197000fd86be0a4cf8983274d
/kaggle/src/script.py:64: DeprecationWarning: Python 3.14 will, by default, filter extracted tar archives and reject files or modify their metadata. Use the filter argument to control this behavior.
  tf.extractall("/tmp/locomo_x")
LoCoMo file present: True
thetatree 0.1.0 from /tmp/ThetaTree/thetatree
numpy 2.1.3 python 3.13.18
grid: alphas=[1.0, 10.0, 100.0, 1000.0] balances=[False, True] lambdas=[0.0, 0.05, 0.1, 0.2, 0.3, 0.5, 1.0] bootstrap=1000 budgets=[50, 100, 200, 400]
RESULT_JSON {"exit": 0, "job": "tests", "last_line": "60 passed in 1.78s", "seconds": 4.3, "status": "OK"}
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
Loading weights:   0%|          | 0/103 [00:00<?, ?it/s]Loading weights: 100%|██████████| 103/103 [00:00<00:00, 1850.05it/s]
embedder: sentence-transformers/all-MiniLM-L6-v2
answerable probes: 1535 (adversarial and no-evidence excluded)
messages: 5882 in 10 conversations
RESULT_JSON {"job": "baselines", "methods": ["M0_recency", "M1_flat", "M2_navtree"], "seconds": 472.2, "status": "OK"}
RESULT_JSON {"control_lams": {"age": 0.05, "length": 0.2, "shuffled": 0.1}, "fold": "F1", "heldout_messages": 788, "job": "fold:F1", "m3_choice": {"alpha": 10.0, "balance": false, "inner_recall100": 0.2623930312080244, "lam": 0.2}, "pair": ["conv-26", "conv-30"], "seconds": 37.9, "status": "OK"}
RESULT_JSON {"control_lams": {"age": 0.0, "length": 0.2, "shuffled": 0.0}, "fold": "F2", "heldout_messages": 1292, "job": "fold:F2", "m3_choice": {"alpha": 10.0, "balance": false, "inner_recall100": 0.2630397754781745, "lam": 0.2}, "pair": ["conv-41", "conv-42"], "seconds": 34.3, "status": "OK"}
RESULT_JSON {"control_lams": {"age": 0.05, "length": 0.3, "shuffled": 0.1}, "fold": "F3", "heldout_messages": 1355, "job": "fold:F3", "m3_choice": {"alpha": 1.0, "balance": false, "inner_recall100": 0.2211123822989812, "lam": 0.3}, "pair": ["conv-43", "conv-44"], "seconds": 33.9, "status": "OK"}
RESULT_JSON {"control_lams": {"age": 0.05, "length": 0.3, "shuffled": 0.1}, "fold": "F4", "heldout_messages": 1370, "job": "fold:F4", "m3_choice": {"alpha": 10.0, "balance": false, "inner_recall100": 0.23067980871016838, "lam": 0.3}, "pair": ["conv-47", "conv-48"], "seconds": 33.8, "status": "OK"}
RESULT_JSON {"control_lams": {"age": 0.05, "length": 0.2, "shuffled": 0.1}, "fold": "F5", "heldout_messages": 1077, "job": "fold:F5", "m3_choice": {"alpha": 10.0, "balance": false, "inner_recall100": 0.2667740833532281, "lam": 0.3}, "pair": ["conv-49", "conv-50"], "seconds": 35.5, "status": "OK"}

SECTION 1: cache file kept on disk at /kaggle/working/cache/checkpoint.json (not printed: per-message rows are large)

SECTION 2: pooled Recall@B (any evidence in budget), %, probe-level bootstrap 95% CI
| Method | B | Recall any | CI low | CI high | Recall all |
|---|---|---|---|---|---|
| M0_recency | 50 | 0.13 | 0.00 | 0.33 | 0.07 |
| M0_recency | 100 | 0.20 | 0.00 | 0.46 | 0.13 |
| M0_recency | 200 | 0.59 | 0.26 | 0.98 | 0.46 |
| M0_recency | 400 | 2.41 | 1.69 | 3.19 | 1.63 |
| M1_flat | 50 | 12.51 | 10.94 | 14.33 | 9.90 |
| M1_flat | 100 | 21.89 | 19.80 | 24.10 | 16.74 |
| M1_flat | 200 | 31.86 | 29.38 | 34.07 | 24.50 |
| M1_flat | 400 | 43.65 | 41.24 | 46.12 | 34.07 |
| M2_navtree | 50 | 8.99 | 7.56 | 10.36 | 6.19 |
| M2_navtree | 100 | 20.39 | 18.50 | 22.48 | 14.92 |
| M2_navtree | 200 | 39.09 | 36.74 | 41.76 | 30.55 |
| M2_navtree | 400 | 54.14 | 51.60 | 56.74 | 43.45 |
| M3_thetatree | 50 | 14.14 | 12.44 | 15.96 | 10.75 |
| M3_thetatree | 100 | 24.56 | 22.28 | 26.78 | 17.59 |
| M3_thetatree | 200 | 35.57 | 33.29 | 38.05 | 26.91 |
| M3_thetatree | 400 | 48.86 | 46.38 | 51.21 | 37.92 |
| M4_age | 50 | 12.64 | 11.07 | 14.46 | 9.64 |
| M4_age | 100 | 21.76 | 19.67 | 23.97 | 16.68 |
| M4_age | 200 | 31.40 | 29.12 | 33.62 | 24.36 |
| M4_age | 400 | 43.71 | 41.17 | 46.32 | 34.07 |
| M4_length | 50 | 12.57 | 11.01 | 14.40 | 9.77 |
| M4_length | 100 | 23.97 | 21.82 | 26.19 | 18.31 |
| M4_length | 200 | 34.14 | 31.60 | 36.55 | 26.32 |
| M4_length | 400 | 43.19 | 40.72 | 45.60 | 33.62 |
| M4_shuffled | 50 | 12.83 | 11.21 | 14.53 | 10.23 |
| M4_shuffled | 100 | 21.69 | 19.61 | 23.71 | 16.55 |
| M4_shuffled | 200 | 31.99 | 29.64 | 34.27 | 24.69 |
| M4_shuffled | 400 | 42.80 | 40.39 | 45.15 | 33.22 |

SECTION 3: per fold Recall@B (any), %
M0_recency B=50: F1=0.00 F2=0.00 F3=0.33 F4=0.29 F5=0.00
M0_recency B=100: F1=0.00 F2=0.00 F3=0.66 F4=0.29 F5=0.00
M0_recency B=200: F1=0.87 F2=1.14 F3=0.66 F4=0.29 F5=0.00
M0_recency B=400: F1=2.60 F2=2.85 F3=4.65 F4=0.29 F5=1.93
M1_flat B=50: F1=10.39 F2=5.70 F3=20.27 F4=19.06 F5=7.07
M1_flat B=100: F1=16.88 F2=13.11 F3=35.55 F4=31.09 F5=12.22
M1_flat B=200: F1=23.38 F2=22.51 F3=49.50 F4=42.52 F5=19.94
M1_flat B=400: F1=38.96 F2=31.05 F3=60.47 F4=54.84 F5=32.80
M2_navtree B=50: F1=7.36 F2=7.98 F3=11.30 F4=11.14 F5=6.75
M2_navtree B=100: F1=16.88 F2=16.81 F3=25.25 F4=25.81 F5=16.40
M2_navtree B=200: F1=35.50 F2=33.33 F3=47.51 F4=46.33 F5=32.15
M2_navtree B=400: F1=48.92 F2=47.86 F3=67.44 F4=61.88 F5=43.73
M3_thetatree B=50: F1=12.12 F2=8.83 F3=23.59 F4=18.18 F5=8.04
M3_thetatree B=100: F1=16.88 F2=17.09 F3=37.54 F4=33.14 F5=16.72
M3_thetatree B=200: F1=28.57 F2=27.07 F3=48.84 F4=46.04 F5=26.05
M3_thetatree B=400: F1=43.29 F2=38.75 F3=63.12 F4=59.53 F5=38.91
M4_age B=50: F1=10.39 F2=5.70 F3=20.27 F4=19.65 F5=7.07
M4_age B=100: F1=16.45 F2=13.11 F3=35.55 F4=31.09 F5=11.90
M4_age B=200: F1=23.81 F2=22.51 F3=47.18 F4=42.52 F5=19.61
M4_age B=400: F1=41.56 F2=31.05 F3=59.47 F4=55.72 F5=31.19
M4_length B=50: F1=11.69 F2=8.26 F3=18.60 F4=16.42 F5=8.04
M4_length B=100: F1=19.48 F2=19.09 F3=34.55 F4=29.91 F5=16.08
M4_length B=200: F1=28.14 F2=26.78 F3=45.85 F4=42.23 F5=26.69
M4_length B=400: F1=39.83 F2=32.19 F3=55.48 F4=54.84 F5=33.44
M4_shuffled B=50: F1=11.69 F2=5.70 F3=19.93 F4=20.53 F5=6.43
M4_shuffled B=100: F1=16.02 F2=13.11 F3=33.22 F4=30.79 F5=14.47
M4_shuffled B=200: F1=24.24 F2=22.51 F3=49.17 F4=41.35 F5=21.54
M4_shuffled B=400: F1=39.39 F2=31.05 F3=58.80 F4=55.13 F5=29.58

SECTION 4: M3 minus each method, points (paired bootstrap CI)
B=50 M3 - M0_recency: +14.01 CI [+12.25, +15.83]
B=50 M3 - M1_flat: +1.63 CI [+0.39, +2.80]
B=50 M3 - M2_navtree: +5.15 CI [+3.19, +7.23]
B=50 M3 - M4_age: +1.50 CI [+0.26, +2.67]
B=50 M3 - M4_length: +1.56 CI [+0.26, +2.80]
B=50 M3 - M4_shuffled: +1.30 CI [+0.07, +2.48]
B=100 M3 - M0_recency: +24.36 CI [+22.08, +26.58]
B=100 M3 - M1_flat: +2.67 CI [+1.04, +4.23]
B=100 M3 - M2_navtree: +4.17 CI [+1.69, +6.51]
B=100 M3 - M4_age: +2.80 CI [+1.24, +4.30]
B=100 M3 - M4_length: +0.59 CI [-0.91, +2.21]
B=100 M3 - M4_shuffled: +2.87 CI [+1.37, +4.36]
B=200 M3 - M0_recency: +34.98 CI [+32.57, +37.46]
B=200 M3 - M1_flat: +3.71 CI [+2.08, +5.34]
B=200 M3 - M2_navtree: -3.52 CI [-5.73, -1.37]
B=200 M3 - M4_age: +4.17 CI [+2.67, +5.86]
B=200 M3 - M4_length: +1.43 CI [-0.20, +3.19]
B=200 M3 - M4_shuffled: +3.58 CI [+1.89, +5.21]
B=400 M3 - M0_recency: +46.45 CI [+43.78, +48.93]
B=400 M3 - M1_flat: +5.21 CI [+3.45, +6.64]
B=400 M3 - M2_navtree: -5.28 CI [-7.49, -3.19]
B=400 M3 - M4_age: +5.15 CI [+3.39, +6.64]
B=400 M3 - M4_length: +5.67 CI [+3.84, +7.36]
B=400 M3 - M4_shuffled: +6.06 CI [+4.43, +7.69]

SECTION 5: rival test (T1/T3, pass mark 3 points at B=100)
T1_T3 {"PASS": false, "best_rival_pooled": "M1_flat", "ci_above_zero": true, "ci_points": [1.0423452768729642, 4.234527687296417], "diff_points": 2.671009771986971, "folds_meeting_3": 0, "folds_ok": false, "per_fold": {"F1": {"best_rival": "M1_flat", "diff_points": 0.0, "meets_3": false}, "F2": {"best_rival": "M2_navtree", "diff_points": 0.28490028490028574, "meets_3": false}, "F3": {"best_rival": "M1_flat", "diff_points": 1.9933554817275767, "meets_3": false}, "F4": {"best_rival": "M1_flat", "diff_points": 2.052785923753664, "meets_3": false}, "F5": {"best_rival": "M2_navtree", "diff_points": 0.3215434083601282, "meets_3": false}}, "pooled_ge_3": false}

SECTION 6: radius correlation (T2) with usefulness A2_norm, pooled over held-out messages
T2 {"PASS_T2": false, "best_control": "length", "controls": {"age": -0.00837123984431639, "length": 0.34802158403620453, "shuffled": 0.025229680574628887}, "margin": 0.010260910886677688, "margin_ci": [-0.015664360659026932, 0.033433380998633744], "margin_ge_0_05": false, "partial_ci": [0.21452613586587527, 0.2613751888513213], "partial_positive_ci_excludes_0": true, "partial_rho_given_log_words": 0.23888906563782417, "rho": 0.3582824949228822, "rho_ci": [0.33625946124862804, 0.37930158702908784]}

SECTION 7: per-conversation Spearman (T2b)
T2b {"PASS_T2b": true, "max": 0.4461191049007647, "median": 0.35006731609229336, "min": 0.2611498841180581, "per_conversation": {"conv-26": 0.3273770811854535, "conv-30": 0.2849073503471919, "conv-41": 0.4461191049007647, "conv-42": 0.40976849526438724, "conv-43": 0.3874510113197336, "conv-44": 0.34792726829571047, "conv-47": 0.2611498841180581, "conv-48": 0.32721978264449847, "conv-49": 0.3942118604076906, "conv-50": 0.35220736388887625}}

SECTION 8: dev gate G1 and the full inner-selection tables (per fold, all rows)
G1 {"PASS_G1": true, "margin_points": 1.0, "mean_diff_points": 3.11190237057958, "note": "fixed margin of 1.0 point (seed stability removed, D35)", "per_fold": [{"diff_points": 3.2499832785917198, "fold": "F1", "m1_inner": 22.98931984221072, "m3_inner": 26.239303120802436}, {"diff_points": 2.3702317611807855, "fold": "F2", "m1_inner": 23.933745786636663, "m3_inner": 26.303977547817446}, {"diff_points": 3.7881823562769505, "fold": "F3", "m1_inner": 18.32305587362117, "m3_inner": 22.11123822989812}, {"diff_points": 3.6291428050943484, "fold": "F4", "m1_inner": 19.43883806592249, "m3_inner": 23.06798087101684}, {"diff_points": 2.5219716517540958, "fold": "F5", "m1_inner": 24.155436683568716, "m3_inner": 26.67740833532281}]}
INNER F1 M3 alpha=1.0 balance=False lam=0.0 inner_recall100=22.989 per_pair=[13.105, 35.548, 31.085, 12.219]
INNER F1 M3 alpha=1.0 balance=False lam=0.05 inner_recall100=24.227 per_pair=[14.245, 37.542, 32.258, 12.862]
INNER F1 M3 alpha=1.0 balance=False lam=0.1 inner_recall100=24.786 per_pair=[14.815, 38.538, 31.965, 13.826]
INNER F1 M3 alpha=1.0 balance=False lam=0.2 inner_recall100=26.094 per_pair=[17.094, 39.535, 31.672, 16.077]
INNER F1 M3 alpha=1.0 balance=False lam=0.3 inner_recall100=26.082 per_pair=[17.379, 38.206, 31.378, 17.363]
INNER F1 M3 alpha=1.0 balance=False lam=0.5 inner_recall100=24.931 per_pair=[17.949, 33.887, 30.205, 17.685]
INNER F1 M3 alpha=1.0 balance=False lam=1.0 inner_recall100=20.185 per_pair=[17.094, 26.246, 22.287, 15.113]
INNER F1 M3 alpha=1.0 balance=True lam=0.0 inner_recall100=22.989 per_pair=[13.105, 35.548, 31.085, 12.219]
INNER F1 M3 alpha=1.0 balance=True lam=0.05 inner_recall100=23.522 per_pair=[13.675, 35.88, 31.672, 12.862]
INNER F1 M3 alpha=1.0 balance=True lam=0.1 inner_recall100=23.922 per_pair=[13.675, 36.545, 31.965, 13.505]
INNER F1 M3 alpha=1.0 balance=True lam=0.2 inner_recall100=23.805 per_pair=[13.96, 36.877, 29.912, 14.469]
INNER F1 M3 alpha=1.0 balance=True lam=0.3 inner_recall100=23.701 per_pair=[13.675, 34.551, 30.499, 16.077]
INNER F1 M3 alpha=1.0 balance=True lam=0.5 inner_recall100=22.033 per_pair=[13.105, 32.558, 26.393, 16.077]
INNER F1 M3 alpha=1.0 balance=True lam=1.0 inner_recall100=15.101 per_pair=[10.826, 17.276, 18.475, 13.826]
INNER F1 M3 alpha=10.0 balance=False lam=0.0 inner_recall100=22.989 per_pair=[13.105, 35.548, 31.085, 12.219]
INNER F1 M3 alpha=10.0 balance=False lam=0.05 inner_recall100=24.449 per_pair=[14.815, 37.542, 32.258, 13.183]
INNER F1 M3 alpha=10.0 balance=False lam=0.1 inner_recall100=24.936 per_pair=[15.385, 38.538, 31.672, 14.148]
INNER F1 M3 alpha=10.0 balance=False lam=0.2 inner_recall100=26.239 per_pair=[17.094, 40.199, 32.551, 15.113]
INNER F1 M3 alpha=10.0 balance=False lam=0.3 inner_recall100=26.200 per_pair=[17.664, 37.542, 32.551, 17.042]
INNER F1 M3 alpha=10.0 balance=False lam=0.5 inner_recall100=24.981 per_pair=[17.094, 34.884, 29.619, 18.328]
INNER F1 M3 alpha=10.0 balance=False lam=1.0 inner_recall100=20.351 per_pair=[17.379, 26.246, 21.701, 16.077]
INNER F1 M3 alpha=10.0 balance=True lam=0.0 inner_recall100=22.989 per_pair=[13.105, 35.548, 31.085, 12.219]
INNER F1 M3 alpha=10.0 balance=True lam=0.05 inner_recall100=23.350 per_pair=[13.96, 35.548, 31.672, 12.219]
INNER F1 M3 alpha=10.0 balance=True lam=0.1 inner_recall100=23.740 per_pair=[14.53, 35.548, 31.378, 13.505]
INNER F1 M3 alpha=10.0 balance=True lam=0.2 inner_recall100=23.353 per_pair=[14.53, 33.887, 30.205, 14.791]
INNER F1 M3 alpha=10.0 balance=True lam=0.3 inner_recall100=22.113 per_pair=[14.815, 31.894, 27.273, 14.469]
INNER F1 M3 alpha=10.0 balance=True lam=0.5 inner_recall100=19.369 per_pair=[14.53, 26.246, 22.874, 13.826]
INNER F1 M3 alpha=10.0 balance=True lam=1.0 inner_recall100=14.124 per_pair=[11.966, 15.947, 17.009, 11.576]
INNER F1 M3 alpha=100.0 balance=False lam=0.0 inner_recall100=22.989 per_pair=[13.105, 35.548, 31.085, 12.219]
INNER F1 M3 alpha=100.0 balance=False lam=0.05 inner_recall100=24.072 per_pair=[13.96, 37.209, 32.258, 12.862]
INNER F1 M3 alpha=100.0 balance=False lam=0.1 inner_recall100=24.237 per_pair=[14.815, 37.542, 31.085, 13.505]
INNER F1 M3 alpha=100.0 balance=False lam=0.2 inner_recall100=25.047 per_pair=[16.524, 37.874, 31.965, 13.826]
INNER F1 M3 alpha=100.0 balance=False lam=0.3 inner_recall100=24.570 per_pair=[16.524, 35.88, 31.085, 14.791]
INNER F1 M3 alpha=100.0 balance=False lam=0.5 inner_recall100=23.312 per_pair=[18.234, 30.897, 29.326, 14.791]
INNER F1 M3 alpha=100.0 balance=False lam=1.0 inner_recall100=18.208 per_pair=[15.67, 21.927, 21.408, 13.826]
INNER F1 M3 alpha=100.0 balance=True lam=0.0 inner_recall100=22.989 per_pair=[13.105, 35.548, 31.085, 12.219]
INNER F1 M3 alpha=100.0 balance=True lam=0.05 inner_recall100=22.822 per_pair=[13.675, 35.216, 30.499, 11.897]
INNER F1 M3 alpha=100.0 balance=True lam=0.1 inner_recall100=23.639 per_pair=[15.1, 35.216, 31.378, 12.862]
INNER F1 M3 alpha=100.0 balance=True lam=0.2 inner_recall100=22.321 per_pair=[14.53, 32.89, 29.326, 12.54]
INNER F1 M3 alpha=100.0 balance=True lam=0.3 inner_recall100=20.826 per_pair=[13.96, 29.236, 27.566, 12.54]
INNER F1 M3 alpha=100.0 balance=True lam=0.5 inner_recall100=17.643 per_pair=[13.105, 24.917, 22.581, 9.968]
INNER F1 M3 alpha=100.0 balance=True lam=1.0 inner_recall100=12.968 per_pair=[11.966, 15.947, 14.956, 9.003]
INNER F1 M3 alpha=1000.0 balance=False lam=0.0 inner_recall100=22.989 per_pair=[13.105, 35.548, 31.085, 12.219]
INNER F1 M3 alpha=1000.0 balance=False lam=0.05 inner_recall100=23.665 per_pair=[14.245, 35.88, 31.672, 12.862]
INNER F1 M3 alpha=1000.0 balance=False lam=0.1 inner_recall100=23.994 per_pair=[14.245, 36.877, 31.672, 13.183]
INNER F1 M3 alpha=1000.0 balance=False lam=0.2 inner_recall100=24.376 per_pair=[14.815, 37.542, 31.965, 13.183]
INNER F1 M3 alpha=1000.0 balance=False lam=0.3 inner_recall100=24.298 per_pair=[15.67, 36.877, 30.499, 14.148]
INNER F1 M3 alpha=1000.0 balance=False lam=0.5 inner_recall100=21.881 per_pair=[16.809, 30.233, 26.979, 13.505]
INNER F1 M3 alpha=1000.0 balance=False lam=1.0 inner_recall100=17.905 per_pair=[15.954, 21.927, 20.235, 13.505]
INNER F1 M3 alpha=1000.0 balance=True lam=0.0 inner_recall100=22.989 per_pair=[13.105, 35.548, 31.085, 12.219]
INNER F1 M3 alpha=1000.0 balance=True lam=0.05 inner_recall100=22.905 per_pair=[13.675, 35.548, 30.499, 11.897]
INNER F1 M3 alpha=1000.0 balance=True lam=0.1 inner_recall100=23.231 per_pair=[14.815, 34.219, 31.672, 12.219]
INNER F1 M3 alpha=1000.0 balance=True lam=0.2 inner_recall100=21.930 per_pair=[14.245, 32.226, 29.032, 12.219]
INNER F1 M3 alpha=1000.0 balance=True lam=0.3 inner_recall100=20.563 per_pair=[13.675, 28.904, 28.739, 10.932]
INNER F1 M3 alpha=1000.0 balance=True lam=0.5 inner_recall100=17.074 per_pair=[13.105, 23.256, 22.287, 9.646]
INNER F1 M3 alpha=1000.0 balance=True lam=1.0 inner_recall100=12.333 per_pair=[11.681, 14.95, 14.663, 8.039]
INNER F1 age lam=0.0 inner_recall100=22.989
INNER F1 age lam=0.05 inner_recall100=23.123
INNER F1 age lam=0.1 inner_recall100=22.758
INNER F1 age lam=0.2 inner_recall100=21.093
INNER F1 age lam=0.3 inner_recall100=18.791
INNER F1 age lam=0.5 inner_recall100=16.532
INNER F1 age lam=1.0 inner_recall100=11.434
INNER F1 length lam=0.0 inner_recall100=22.989
INNER F1 length lam=0.05 inner_recall100=23.672
INNER F1 length lam=0.1 inner_recall100=24.738
INNER F1 length lam=0.2 inner_recall100=25.606
INNER F1 length lam=0.3 inner_recall100=25.353
INNER F1 length lam=0.5 inner_recall100=20.734
INNER F1 length lam=1.0 inner_recall100=13.835
INNER F1 shuffled lam=0.0 inner_recall100=22.989
INNER F1 shuffled lam=0.05 inner_recall100=23.044
INNER F1 shuffled lam=0.1 inner_recall100=23.180
INNER F1 shuffled lam=0.2 inner_recall100=23.017
INNER F1 shuffled lam=0.3 inner_recall100=21.551
INNER F1 shuffled lam=0.5 inner_recall100=17.348
INNER F1 shuffled lam=1.0 inner_recall100=11.744
INNER F2 M3 alpha=1.0 balance=False lam=0.0 inner_recall100=23.934 per_pair=[16.883, 35.548, 31.085, 12.219]
INNER F2 M3 alpha=1.0 balance=False lam=0.05 inner_recall100=24.490 per_pair=[16.883, 36.545, 31.672, 12.862]
INNER F2 M3 alpha=1.0 balance=False lam=0.1 inner_recall100=24.996 per_pair=[17.316, 36.877, 31.965, 13.826]
INNER F2 M3 alpha=1.0 balance=False lam=0.2 inner_recall100=26.054 per_pair=[16.45, 38.87, 33.138, 15.756]
INNER F2 M3 alpha=1.0 balance=False lam=0.3 inner_recall100=26.079 per_pair=[17.316, 36.877, 33.724, 16.399]
INNER F2 M3 alpha=1.0 balance=False lam=0.5 inner_recall100=24.621 per_pair=[17.749, 33.223, 30.792, 16.72]
INNER F2 M3 alpha=1.0 balance=False lam=1.0 inner_recall100=19.310 per_pair=[17.316, 22.259, 22.874, 14.791]
INNER F2 M3 alpha=1.0 balance=True lam=0.0 inner_recall100=23.934 per_pair=[16.883, 35.548, 31.085, 12.219]
INNER F2 M3 alpha=1.0 balance=True lam=0.05 inner_recall100=23.926 per_pair=[15.584, 35.88, 31.378, 12.862]
INNER F2 M3 alpha=1.0 balance=True lam=0.1 inner_recall100=24.886 per_pair=[16.017, 36.213, 32.845, 14.469]
INNER F2 M3 alpha=1.0 balance=True lam=0.2 inner_recall100=24.571 per_pair=[14.719, 36.545, 32.551, 14.469]
INNER F2 M3 alpha=1.0 balance=True lam=0.3 inner_recall100=24.651 per_pair=[14.719, 35.548, 32.258, 16.077]
INNER F2 M3 alpha=1.0 balance=True lam=0.5 inner_recall100=21.875 per_pair=[13.853, 27.575, 29.032, 17.042]
INNER F2 M3 alpha=1.0 balance=True lam=1.0 inner_recall100=16.133 per_pair=[12.554, 16.279, 19.941, 15.756]
INNER F2 M3 alpha=10.0 balance=False lam=0.0 inner_recall100=23.934 per_pair=[16.883, 35.548, 31.085, 12.219]
INNER F2 M3 alpha=10.0 balance=False lam=0.05 inner_recall100=24.705 per_pair=[16.45, 37.542, 31.965, 12.862]
INNER F2 M3 alpha=10.0 balance=False lam=0.1 inner_recall100=25.368 per_pair=[16.883, 37.542, 32.258, 14.791]
INNER F2 M3 alpha=10.0 balance=False lam=0.2 inner_recall100=26.304 per_pair=[16.883, 39.203, 34.018, 15.113]
INNER F2 M3 alpha=10.0 balance=False lam=0.3 inner_recall100=25.491 per_pair=[15.584, 37.542, 33.724, 15.113]
INNER F2 M3 alpha=10.0 balance=False lam=0.5 inner_recall100=23.883 per_pair=[16.017, 33.555, 30.205, 15.756]
INNER F2 M3 alpha=10.0 balance=False lam=1.0 inner_recall100=18.844 per_pair=[14.286, 22.924, 24.34, 13.826]
INNER F2 M3 alpha=10.0 balance=True lam=0.0 inner_recall100=23.934 per_pair=[16.883, 35.548, 31.085, 12.219]
INNER F2 M3 alpha=10.0 balance=True lam=0.05 inner_recall100=23.788 per_pair=[14.719, 36.545, 31.672, 12.219]
INNER F2 M3 alpha=10.0 balance=True lam=0.1 inner_recall100=24.271 per_pair=[14.719, 36.545, 31.672, 14.148]
INNER F2 M3 alpha=10.0 balance=True lam=0.2 inner_recall100=23.581 per_pair=[14.286, 34.219, 31.672, 14.148]
INNER F2 M3 alpha=10.0 balance=True lam=0.3 inner_recall100=22.206 per_pair=[13.42, 32.226, 29.032, 14.148]
INNER F2 M3 alpha=10.0 balance=True lam=0.5 inner_recall100=20.206 per_pair=[13.853, 27.575, 24.927, 14.469]
INNER F2 M3 alpha=10.0 balance=True lam=1.0 inner_recall100=14.240 per_pair=[10.823, 15.947, 17.009, 13.183]
INNER F2 M3 alpha=100.0 balance=False lam=0.0 inner_recall100=23.934 per_pair=[16.883, 35.548, 31.085, 12.219]
INNER F2 M3 alpha=100.0 balance=False lam=0.05 inner_recall100=24.372 per_pair=[16.45, 36.213, 31.965, 12.862]
INNER F2 M3 alpha=100.0 balance=False lam=0.1 inner_recall100=24.694 per_pair=[16.017, 37.874, 31.378, 13.505]
INNER F2 M3 alpha=100.0 balance=False lam=0.2 inner_recall100=25.540 per_pair=[16.883, 38.87, 32.258, 14.148]
INNER F2 M3 alpha=100.0 balance=False lam=0.3 inner_recall100=24.172 per_pair=[16.883, 35.216, 31.085, 13.505]
INNER F2 M3 alpha=100.0 balance=False lam=0.5 inner_recall100=23.506 per_pair=[16.45, 33.223, 30.205, 14.148]
INNER F2 M3 alpha=100.0 balance=False lam=1.0 inner_recall100=17.338 per_pair=[16.017, 20.266, 20.528, 12.54]
INNER F2 M3 alpha=100.0 balance=True lam=0.0 inner_recall100=23.934 per_pair=[16.883, 35.548, 31.085, 12.219]
INNER F2 M3 alpha=100.0 balance=True lam=0.05 inner_recall100=23.552 per_pair=[14.719, 36.213, 31.378, 11.897]
INNER F2 M3 alpha=100.0 balance=True lam=0.1 inner_recall100=23.496 per_pair=[15.152, 34.884, 31.085, 12.862]
INNER F2 M3 alpha=100.0 balance=True lam=0.2 inner_recall100=21.895 per_pair=[13.42, 32.558, 28.739, 12.862]
INNER F2 M3 alpha=100.0 balance=True lam=0.3 inner_recall100=21.074 per_pair=[13.853, 30.897, 26.686, 12.862]
INNER F2 M3 alpha=100.0 balance=True lam=0.5 inner_recall100=17.713 per_pair=[11.255, 25.914, 20.821, 12.862]
INNER F2 M3 alpha=100.0 balance=True lam=1.0 inner_recall100=11.921 per_pair=[11.255, 14.286, 13.783, 8.36]
INNER F2 M3 alpha=1000.0 balance=False lam=0.0 inner_recall100=23.934 per_pair=[16.883, 35.548, 31.085, 12.219]
INNER F2 M3 alpha=1000.0 balance=False lam=0.05 inner_recall100=24.055 per_pair=[16.45, 35.88, 31.672, 12.219]
INNER F2 M3 alpha=1000.0 balance=False lam=0.1 inner_recall100=24.622 per_pair=[16.45, 37.209, 31.965, 12.862]
INNER F2 M3 alpha=1000.0 balance=False lam=0.2 inner_recall100=24.774 per_pair=[16.017, 37.874, 31.378, 13.826]
INNER F2 M3 alpha=1000.0 balance=False lam=0.3 inner_recall100=23.889 per_pair=[16.883, 35.548, 29.619, 13.505]
INNER F2 M3 alpha=1000.0 balance=False lam=0.5 inner_recall100=22.068 per_pair=[17.316, 33.223, 25.513, 12.219]
INNER F2 M3 alpha=1000.0 balance=False lam=1.0 inner_recall100=16.609 per_pair=[16.017, 19.601, 20.528, 10.289]
INNER F2 M3 alpha=1000.0 balance=True lam=0.0 inner_recall100=23.934 per_pair=[16.883, 35.548, 31.085, 12.219]
INNER F2 M3 alpha=1000.0 balance=True lam=0.05 inner_recall100=23.312 per_pair=[14.719, 35.548, 31.085, 11.897]
INNER F2 M3 alpha=1000.0 balance=True lam=0.1 inner_recall100=22.697 per_pair=[13.853, 34.219, 30.499, 12.219]
INNER F2 M3 alpha=1000.0 balance=True lam=0.2 inner_recall100=22.325 per_pair=[13.853, 33.555, 29.032, 12.862]
INNER F2 M3 alpha=1000.0 balance=True lam=0.3 inner_recall100=20.488 per_pair=[13.42, 30.565, 26.393, 11.576]
INNER F2 M3 alpha=1000.0 balance=True lam=0.5 inner_recall100=17.054 per_pair=[9.957, 25.249, 21.114, 11.897]
INNER F2 M3 alpha=1000.0 balance=True lam=1.0 inner_recall100=10.799 per_pair=[9.091, 14.95, 11.437, 7.717]
INNER F2 age lam=0.0 inner_recall100=23.934
INNER F2 age lam=0.05 inner_recall100=23.745
INNER F2 age lam=0.1 inner_recall100=23.306
INNER F2 age lam=0.2 inner_recall100=21.137
INNER F2 age lam=0.3 inner_recall100=18.582
INNER F2 age lam=0.5 inner_recall100=15.819
INNER F2 age lam=1.0 inner_recall100=10.926
INNER F2 length lam=0.0 inner_recall100=23.934
INNER F2 length lam=0.05 inner_recall100=24.297
INNER F2 length lam=0.1 inner_recall100=25.332
INNER F2 length lam=0.2 inner_recall100=25.704
INNER F2 length lam=0.3 inner_recall100=25.166
INNER F2 length lam=0.5 inner_recall100=20.251
INNER F2 length lam=1.0 inner_recall100=12.224
INNER F2 shuffled lam=0.0 inner_recall100=23.934
INNER F2 shuffled lam=0.05 inner_recall100=23.693
INNER F2 shuffled lam=0.1 inner_recall100=23.809
INNER F2 shuffled lam=0.2 inner_recall100=23.063
INNER F2 shuffled lam=0.3 inner_recall100=21.783
INNER F2 shuffled lam=0.5 inner_recall100=17.210
INNER F2 shuffled lam=1.0 inner_recall100=11.841
INNER F3 M3 alpha=1.0 balance=False lam=0.0 inner_recall100=18.323 per_pair=[16.883, 13.105, 31.085, 12.219]
INNER F3 M3 alpha=1.0 balance=False lam=0.05 inner_recall100=18.837 per_pair=[16.883, 13.96, 31.965, 12.54]
INNER F3 M3 alpha=1.0 balance=False lam=0.1 inner_recall100=19.834 per_pair=[17.316, 15.67, 32.845, 13.505]
INNER F3 M3 alpha=1.0 balance=False lam=0.2 inner_recall100=20.757 per_pair=[17.316, 16.524, 33.431, 15.756]
INNER F3 M3 alpha=1.0 balance=False lam=0.3 inner_recall100=22.111 per_pair=[19.913, 17.094, 33.431, 18.006]
INNER F3 M3 alpha=1.0 balance=False lam=0.5 inner_recall100=21.240 per_pair=[16.883, 17.379, 31.085, 19.614]
INNER F3 M3 alpha=1.0 balance=False lam=1.0 inner_recall100=16.832 per_pair=[17.316, 12.821, 21.114, 16.077]
INNER F3 M3 alpha=1.0 balance=True lam=0.0 inner_recall100=18.323 per_pair=[16.883, 13.105, 31.085, 12.219]
INNER F3 M3 alpha=1.0 balance=True lam=0.05 inner_recall100=18.370 per_pair=[15.584, 13.39, 31.965, 12.54]
INNER F3 M3 alpha=1.0 balance=True lam=0.1 inner_recall100=18.882 per_pair=[15.584, 14.53, 32.551, 12.862]
INNER F3 M3 alpha=1.0 balance=True lam=0.2 inner_recall100=19.725 per_pair=[16.017, 16.239, 33.138, 13.505]
INNER F3 M3 alpha=1.0 balance=True lam=0.3 inner_recall100=19.700 per_pair=[16.017, 15.385, 31.965, 15.434]
INNER F3 M3 alpha=1.0 balance=True lam=0.5 inner_recall100=17.828 per_pair=[14.719, 14.53, 27.273, 14.791]
INNER F3 M3 alpha=1.0 balance=True lam=1.0 inner_recall100=14.838 per_pair=[12.554, 13.675, 19.941, 13.183]
INNER F3 M3 alpha=10.0 balance=False lam=0.0 inner_recall100=18.323 per_pair=[16.883, 13.105, 31.085, 12.219]
INNER F3 M3 alpha=10.0 balance=False lam=0.05 inner_recall100=18.970 per_pair=[16.45, 13.96, 31.965, 13.505]
INNER F3 M3 alpha=10.0 balance=False lam=0.1 inner_recall100=20.417 per_pair=[17.749, 15.67, 33.138, 15.113]
INNER F3 M3 alpha=10.0 balance=False lam=0.2 inner_recall100=21.328 per_pair=[17.316, 17.664, 34.897, 15.434]
INNER F3 M3 alpha=10.0 balance=False lam=0.3 inner_recall100=21.425 per_pair=[19.481, 18.234, 32.551, 15.434]
INNER F3 M3 alpha=10.0 balance=False lam=0.5 inner_recall100=21.474 per_pair=[19.048, 19.658, 30.792, 16.399]
INNER F3 M3 alpha=10.0 balance=False lam=1.0 inner_recall100=18.155 per_pair=[18.615, 15.67, 22.581, 15.756]
INNER F3 M3 alpha=10.0 balance=True lam=0.0 inner_recall100=18.323 per_pair=[16.883, 13.105, 31.085, 12.219]
INNER F3 M3 alpha=10.0 balance=True lam=0.05 inner_recall100=18.308 per_pair=[15.584, 12.821, 31.965, 12.862]
INNER F3 M3 alpha=10.0 balance=True lam=0.1 inner_recall100=19.276 per_pair=[16.883, 15.1, 32.258, 12.862]
INNER F3 M3 alpha=10.0 balance=True lam=0.2 inner_recall100=19.088 per_pair=[16.45, 15.954, 31.085, 12.862]
INNER F3 M3 alpha=10.0 balance=True lam=0.3 inner_recall100=19.271 per_pair=[15.584, 16.239, 30.792, 14.469]
INNER F3 M3 alpha=10.0 balance=True lam=0.5 inner_recall100=18.312 per_pair=[15.584, 17.094, 26.1, 14.469]
INNER F3 M3 alpha=10.0 balance=True lam=1.0 inner_recall100=14.664 per_pair=[13.853, 15.954, 17.595, 11.254]
INNER F3 M3 alpha=100.0 balance=False lam=0.0 inner_recall100=18.323 per_pair=[16.883, 13.105, 31.085, 12.219]
INNER F3 M3 alpha=100.0 balance=False lam=0.05 inner_recall100=18.966 per_pair=[16.45, 14.53, 31.378, 13.505]
INNER F3 M3 alpha=100.0 balance=False lam=0.1 inner_recall100=19.554 per_pair=[17.316, 14.815, 32.258, 13.826]
INNER F3 M3 alpha=100.0 balance=False lam=0.2 inner_recall100=19.782 per_pair=[16.45, 15.1, 33.431, 14.148]
INNER F3 M3 alpha=100.0 balance=False lam=0.3 inner_recall100=20.055 per_pair=[18.182, 15.954, 32.258, 13.826]
INNER F3 M3 alpha=100.0 balance=False lam=0.5 inner_recall100=19.712 per_pair=[17.749, 17.094, 30.499, 13.505]
INNER F3 M3 alpha=100.0 balance=False lam=1.0 inner_recall100=17.375 per_pair=[15.152, 18.234, 22.287, 13.826]
INNER F3 M3 alpha=100.0 balance=True lam=0.0 inner_recall100=18.323 per_pair=[16.883, 13.105, 31.085, 12.219]
INNER F3 M3 alpha=100.0 balance=True lam=0.05 inner_recall100=17.993 per_pair=[15.584, 12.821, 31.672, 11.897]
INNER F3 M3 alpha=100.0 balance=True lam=0.1 inner_recall100=18.824 per_pair=[16.017, 14.245, 33.138, 11.897]
INNER F3 M3 alpha=100.0 balance=True lam=0.2 inner_recall100=18.036 per_pair=[15.584, 15.1, 30.205, 11.254]
INNER F3 M3 alpha=100.0 balance=True lam=0.3 inner_recall100=18.209 per_pair=[15.584, 16.239, 28.152, 12.862]
INNER F3 M3 alpha=100.0 balance=True lam=0.5 inner_recall100=16.102 per_pair=[13.42, 15.1, 24.633, 11.254]
INNER F3 M3 alpha=100.0 balance=True lam=1.0 inner_recall100=12.576 per_pair=[12.987, 12.536, 16.422, 8.36]
INNER F3 M3 alpha=1000.0 balance=False lam=0.0 inner_recall100=18.323 per_pair=[16.883, 13.105, 31.085, 12.219]
INNER F3 M3 alpha=1000.0 balance=False lam=0.05 inner_recall100=18.653 per_pair=[16.45, 14.245, 31.378, 12.54]
INNER F3 M3 alpha=1000.0 balance=False lam=0.1 inner_recall100=19.271 per_pair=[16.45, 14.815, 31.672, 14.148]
INNER F3 M3 alpha=1000.0 balance=False lam=0.2 inner_recall100=19.587 per_pair=[16.883, 14.53, 33.431, 13.505]
INNER F3 M3 alpha=1000.0 balance=False lam=0.3 inner_recall100=19.292 per_pair=[16.883, 14.815, 31.965, 13.505]
INNER F3 M3 alpha=1000.0 balance=False lam=0.5 inner_recall100=19.280 per_pair=[17.749, 15.954, 29.912, 13.505]
INNER F3 M3 alpha=1000.0 balance=False lam=1.0 inner_recall100=15.864 per_pair=[14.719, 15.67, 20.528, 12.54]
INNER F3 M3 alpha=1000.0 balance=True lam=0.0 inner_recall100=18.323 per_pair=[16.883, 13.105, 31.085, 12.219]
INNER F3 M3 alpha=1000.0 balance=True lam=0.05 inner_recall100=17.922 per_pair=[15.584, 12.536, 31.672, 11.897]
INNER F3 M3 alpha=1000.0 balance=True lam=0.1 inner_recall100=18.619 per_pair=[15.152, 13.675, 33.431, 12.219]
INNER F3 M3 alpha=1000.0 balance=True lam=0.2 inner_recall100=17.985 per_pair=[15.584, 13.96, 30.499, 11.897]
INNER F3 M3 alpha=1000.0 balance=True lam=0.3 inner_recall100=17.890 per_pair=[16.017, 14.53, 28.152, 12.862]
INNER F3 M3 alpha=1000.0 balance=True lam=0.5 inner_recall100=16.168 per_pair=[15.584, 12.821, 24.047, 12.219]
INNER F3 M3 alpha=1000.0 balance=True lam=1.0 inner_recall100=11.607 per_pair=[12.121, 11.396, 15.836, 7.074]
INNER F3 age lam=0.0 inner_recall100=18.323
INNER F3 age lam=0.05 inner_recall100=18.348
INNER F3 age lam=0.1 inner_recall100=17.850
INNER F3 age lam=0.2 inner_recall100=16.500
INNER F3 age lam=0.3 inner_recall100=14.704
INNER F3 age lam=0.5 inner_recall100=13.507
INNER F3 age lam=1.0 inner_recall100=9.586
INNER F3 length lam=0.0 inner_recall100=18.323
INNER F3 length lam=0.05 inner_recall100=19.114
INNER F3 length lam=0.1 inner_recall100=20.256
INNER F3 length lam=0.2 inner_recall100=21.506
INNER F3 length lam=0.3 inner_recall100=21.585
INNER F3 length lam=0.5 inner_recall100=17.761
INNER F3 length lam=1.0 inner_recall100=11.846
INNER F3 shuffled lam=0.0 inner_recall100=18.323
INNER F3 shuffled lam=0.05 inner_recall100=18.697
INNER F3 shuffled lam=0.1 inner_recall100=19.216
INNER F3 shuffled lam=0.2 inner_recall100=18.374
INNER F3 shuffled lam=0.3 inner_recall100=17.988
INNER F3 shuffled lam=0.5 inner_recall100=15.469
INNER F3 shuffled lam=1.0 inner_recall100=10.254
INNER F4 M3 alpha=1.0 balance=False lam=0.0 inner_recall100=19.439 per_pair=[16.883, 13.105, 35.548, 12.219]
INNER F4 M3 alpha=1.0 balance=False lam=0.05 inner_recall100=20.532 per_pair=[16.883, 14.53, 37.209, 13.505]
INNER F4 M3 alpha=1.0 balance=False lam=0.1 inner_recall100=21.171 per_pair=[16.017, 15.67, 38.206, 14.791]
INNER F4 M3 alpha=1.0 balance=False lam=0.2 inner_recall100=22.442 per_pair=[16.45, 17.094, 38.538, 17.685]
INNER F4 M3 alpha=1.0 balance=False lam=0.3 inner_recall100=22.274 per_pair=[16.45, 16.809, 36.545, 19.293]
INNER F4 M3 alpha=1.0 balance=False lam=0.5 inner_recall100=22.123 per_pair=[16.883, 18.803, 32.226, 20.579]
INNER F4 M3 alpha=1.0 balance=False lam=1.0 inner_recall100=17.740 per_pair=[14.286, 17.094, 20.93, 18.65]
INNER F4 M3 alpha=1.0 balance=True lam=0.0 inner_recall100=19.439 per_pair=[16.883, 13.105, 35.548, 12.219]
INNER F4 M3 alpha=1.0 balance=True lam=0.05 inner_recall100=19.611 per_pair=[16.017, 13.675, 36.213, 12.54]
INNER F4 M3 alpha=1.0 balance=True lam=0.1 inner_recall100=20.079 per_pair=[15.152, 14.815, 35.88, 14.469]
INNER F4 M3 alpha=1.0 balance=True lam=0.2 inner_recall100=20.337 per_pair=[14.286, 15.385, 37.209, 14.469]
INNER F4 M3 alpha=1.0 balance=True lam=0.3 inner_recall100=20.362 per_pair=[15.152, 15.67, 34.551, 16.077]
INNER F4 M3 alpha=1.0 balance=True lam=0.5 inner_recall100=19.669 per_pair=[14.719, 15.385, 30.565, 18.006]
INNER F4 M3 alpha=1.0 balance=True lam=1.0 inner_recall100=15.250 per_pair=[12.121, 14.53, 18.272, 16.077]
INNER F4 M3 alpha=10.0 balance=False lam=0.0 inner_recall100=19.439 per_pair=[16.883, 13.105, 35.548, 12.219]
INNER F4 M3 alpha=10.0 balance=False lam=0.05 inner_recall100=20.495 per_pair=[16.45, 14.815, 37.209, 13.505]
INNER F4 M3 alpha=10.0 balance=False lam=0.1 inner_recall100=21.365 per_pair=[16.45, 15.67, 38.87, 14.469]
INNER F4 M3 alpha=10.0 balance=False lam=0.2 inner_recall100=21.747 per_pair=[16.017, 17.664, 37.874, 15.434]
INNER F4 M3 alpha=10.0 balance=False lam=0.3 inner_recall100=23.068 per_pair=[20.346, 17.664, 37.542, 16.72]
INNER F4 M3 alpha=10.0 balance=False lam=0.5 inner_recall100=22.286 per_pair=[19.481, 19.088, 32.89, 17.685]
INNER F4 M3 alpha=10.0 balance=False lam=1.0 inner_recall100=18.555 per_pair=[17.316, 20.228, 20.598, 16.077]
INNER F4 M3 alpha=10.0 balance=True lam=0.0 inner_recall100=19.439 per_pair=[16.883, 13.105, 35.548, 12.219]
INNER F4 M3 alpha=10.0 balance=True lam=0.05 inner_recall100=19.337 per_pair=[15.584, 13.675, 35.548, 12.54]
INNER F4 M3 alpha=10.0 balance=True lam=0.1 inner_recall100=19.221 per_pair=[14.286, 14.53, 34.884, 13.183]
INNER F4 M3 alpha=10.0 balance=True lam=0.2 inner_recall100=20.055 per_pair=[16.017, 16.809, 33.887, 13.505]
INNER F4 M3 alpha=10.0 balance=True lam=0.3 inner_recall100=19.623 per_pair=[14.286, 16.524, 32.89, 14.791]
INNER F4 M3 alpha=10.0 balance=True lam=0.5 inner_recall100=18.000 per_pair=[14.286, 15.67, 27.575, 14.469]
INNER F4 M3 alpha=10.0 balance=True lam=1.0 inner_recall100=14.201 per_pair=[13.42, 14.245, 16.279, 12.862]
INNER F4 M3 alpha=100.0 balance=False lam=0.0 inner_recall100=19.439 per_pair=[16.883, 13.105, 35.548, 12.219]
INNER F4 M3 alpha=100.0 balance=False lam=0.05 inner_recall100=20.035 per_pair=[16.45, 13.96, 36.545, 13.183]
INNER F4 M3 alpha=100.0 balance=False lam=0.1 inner_recall100=20.460 per_pair=[16.017, 15.1, 37.542, 13.183]
INNER F4 M3 alpha=100.0 balance=False lam=0.2 inner_recall100=21.137 per_pair=[16.883, 15.954, 38.206, 13.505]
INNER F4 M3 alpha=100.0 balance=False lam=0.3 inner_recall100=22.177 per_pair=[20.779, 16.239, 37.542, 14.148]
INNER F4 M3 alpha=100.0 balance=False lam=0.5 inner_recall100=20.217 per_pair=[18.182, 17.664, 30.233, 14.791]
INNER F4 M3 alpha=100.0 balance=False lam=1.0 inner_recall100=16.552 per_pair=[15.152, 17.949, 19.601, 13.505]
INNER F4 M3 alpha=100.0 balance=True lam=0.0 inner_recall100=19.439 per_pair=[16.883, 13.105, 35.548, 12.219]
INNER F4 M3 alpha=100.0 balance=True lam=0.05 inner_recall100=18.997 per_pair=[15.152, 13.39, 35.548, 11.897]
INNER F4 M3 alpha=100.0 balance=True lam=0.1 inner_recall100=19.097 per_pair=[14.719, 14.245, 34.884, 12.54]
INNER F4 M3 alpha=100.0 balance=True lam=0.2 inner_recall100=18.286 per_pair=[13.42, 13.96, 33.223, 12.54]
INNER F4 M3 alpha=100.0 balance=True lam=0.3 inner_recall100=17.942 per_pair=[14.719, 14.245, 31.229, 11.576]
INNER F4 M3 alpha=100.0 balance=True lam=0.5 inner_recall100=15.730 per_pair=[13.853, 12.821, 27.243, 9.003]
INNER F4 M3 alpha=100.0 balance=True lam=1.0 inner_recall100=11.461 per_pair=[12.554, 12.251, 14.286, 6.752]
INNER F4 M3 alpha=1000.0 balance=False lam=0.0 inner_recall100=19.439 per_pair=[16.883, 13.105, 35.548, 12.219]
INNER F4 M3 alpha=1000.0 balance=False lam=0.05 inner_recall100=19.850 per_pair=[16.45, 14.53, 35.88, 12.54]
INNER F4 M3 alpha=1000.0 balance=False lam=0.1 inner_recall100=20.078 per_pair=[16.017, 14.245, 36.545, 13.505]
INNER F4 M3 alpha=1000.0 balance=False lam=0.2 inner_recall100=20.707 per_pair=[16.017, 15.1, 38.206, 13.505]
INNER F4 M3 alpha=1000.0 balance=False lam=0.3 inner_recall100=21.177 per_pair=[19.048, 15.954, 35.88, 13.826]
INNER F4 M3 alpha=1000.0 balance=False lam=0.5 inner_recall100=20.293 per_pair=[19.048, 17.379, 31.561, 13.183]
INNER F4 M3 alpha=1000.0 balance=False lam=1.0 inner_recall100=16.893 per_pair=[16.45, 15.67, 22.591, 12.862]
INNER F4 M3 alpha=1000.0 balance=True lam=0.0 inner_recall100=19.439 per_pair=[16.883, 13.105, 35.548, 12.219]
INNER F4 M3 alpha=1000.0 balance=True lam=0.05 inner_recall100=18.842 per_pair=[15.152, 13.105, 35.216, 11.897]
INNER F4 M3 alpha=1000.0 balance=True lam=0.1 inner_recall100=18.985 per_pair=[15.152, 13.675, 35.216, 11.897]
INNER F4 M3 alpha=1000.0 balance=True lam=0.2 inner_recall100=18.071 per_pair=[14.286, 12.536, 33.887, 11.576]
INNER F4 M3 alpha=1000.0 balance=True lam=0.3 inner_recall100=17.325 per_pair=[15.152, 11.966, 31.894, 10.289]
INNER F4 M3 alpha=1000.0 balance=True lam=0.5 inner_recall100=15.495 per_pair=[13.853, 12.536, 26.91, 8.682]
INNER F4 M3 alpha=1000.0 balance=True lam=1.0 inner_recall100=10.933 per_pair=[12.121, 10.541, 15.282, 5.788]
INNER F4 age lam=0.0 inner_recall100=19.439
INNER F4 age lam=0.05 inner_recall100=19.464
INNER F4 age lam=0.1 inner_recall100=19.102
INNER F4 age lam=0.2 inner_recall100=17.591
INNER F4 age lam=0.3 inner_recall100=16.284
INNER F4 age lam=0.5 inner_recall100=14.106
INNER F4 age lam=1.0 inner_recall100=9.971
INNER F4 length lam=0.0 inner_recall100=19.439
INNER F4 length lam=0.05 inner_recall100=20.376
INNER F4 length lam=0.1 inner_recall100=21.547
INNER F4 length lam=0.2 inner_recall100=22.632
INNER F4 length lam=0.3 inner_recall100=22.745
INNER F4 length lam=0.5 inner_recall100=19.166
INNER F4 length lam=1.0 inner_recall100=13.067
INNER F4 shuffled lam=0.0 inner_recall100=19.439
INNER F4 shuffled lam=0.05 inner_recall100=19.559
INNER F4 shuffled lam=0.1 inner_recall100=19.837
INNER F4 shuffled lam=0.2 inner_recall100=18.588
INNER F4 shuffled lam=0.3 inner_recall100=17.427
INNER F4 shuffled lam=0.5 inner_recall100=15.217
INNER F4 shuffled lam=1.0 inner_recall100=10.644
INNER F5 M3 alpha=1.0 balance=False lam=0.0 inner_recall100=24.155 per_pair=[16.883, 13.105, 35.548, 31.085]
INNER F5 M3 alpha=1.0 balance=False lam=0.05 inner_recall100=24.977 per_pair=[16.45, 14.245, 37.542, 31.672]
INNER F5 M3 alpha=1.0 balance=False lam=0.1 inner_recall100=25.635 per_pair=[17.316, 15.385, 37.874, 31.965]
INNER F5 M3 alpha=1.0 balance=False lam=0.2 inner_recall100=26.005 per_pair=[17.316, 16.239, 38.206, 32.258]
INNER F5 M3 alpha=1.0 balance=False lam=0.3 inner_recall100=26.624 per_pair=[18.615, 17.379, 38.538, 31.965]
INNER F5 M3 alpha=1.0 balance=False lam=0.5 inner_recall100=25.374 per_pair=[18.615, 17.949, 33.555, 31.378]
INNER F5 M3 alpha=1.0 balance=False lam=1.0 inner_recall100=18.974 per_pair=[16.883, 15.385, 21.927, 21.701]
INNER F5 M3 alpha=1.0 balance=True lam=0.0 inner_recall100=24.155 per_pair=[16.883, 13.105, 35.548, 31.085]
INNER F5 M3 alpha=1.0 balance=True lam=0.05 inner_recall100=24.394 per_pair=[16.017, 13.675, 36.213, 31.672]
INNER F5 M3 alpha=1.0 balance=True lam=0.1 inner_recall100=25.067 per_pair=[16.017, 14.53, 36.877, 32.845]
INNER F5 M3 alpha=1.0 balance=True lam=0.2 inner_recall100=25.035 per_pair=[16.017, 16.239, 36.213, 31.672]
INNER F5 M3 alpha=1.0 balance=True lam=0.3 inner_recall100=24.509 per_pair=[17.316, 15.67, 34.551, 30.499]
INNER F5 M3 alpha=1.0 balance=True lam=0.5 inner_recall100=21.895 per_pair=[14.719, 17.094, 27.907, 27.859]
INNER F5 M3 alpha=1.0 balance=True lam=1.0 inner_recall100=16.498 per_pair=[14.286, 13.96, 14.286, 23.46]
INNER F5 M3 alpha=10.0 balance=False lam=0.0 inner_recall100=24.155 per_pair=[16.883, 13.105, 35.548, 31.085]
INNER F5 M3 alpha=10.0 balance=False lam=0.05 inner_recall100=24.813 per_pair=[16.45, 13.96, 36.877, 31.965]
INNER F5 M3 alpha=10.0 balance=False lam=0.1 inner_recall100=25.714 per_pair=[17.316, 15.954, 38.206, 31.378]
INNER F5 M3 alpha=10.0 balance=False lam=0.2 inner_recall100=26.153 per_pair=[17.749, 16.809, 37.209, 32.845]
INNER F5 M3 alpha=10.0 balance=False lam=0.3 inner_recall100=26.677 per_pair=[19.048, 18.234, 36.877, 32.551]
INNER F5 M3 alpha=10.0 balance=False lam=0.5 inner_recall100=24.938 per_pair=[19.048, 18.234, 32.558, 29.912]
INNER F5 M3 alpha=10.0 balance=False lam=1.0 inner_recall100=19.537 per_pair=[16.017, 17.664, 21.595, 22.874]
INNER F5 M3 alpha=10.0 balance=True lam=0.0 inner_recall100=24.155 per_pair=[16.883, 13.105, 35.548, 31.085]
INNER F5 M3 alpha=10.0 balance=True lam=0.05 inner_recall100=24.274 per_pair=[15.584, 13.96, 35.88, 31.672]
INNER F5 M3 alpha=10.0 balance=True lam=0.1 inner_recall100=24.664 per_pair=[16.017, 14.245, 35.548, 32.845]
INNER F5 M3 alpha=10.0 balance=True lam=0.2 inner_recall100=23.751 per_pair=[16.017, 14.815, 34.551, 29.619]
INNER F5 M3 alpha=10.0 balance=True lam=0.3 inner_recall100=23.203 per_pair=[16.45, 16.239, 32.558, 27.566]
INNER F5 M3 alpha=10.0 balance=True lam=0.5 inner_recall100=21.677 per_pair=[16.45, 15.1, 30.233, 24.927]
INNER F5 M3 alpha=10.0 balance=True lam=1.0 inner_recall100=13.978 per_pair=[12.987, 12.821, 11.628, 18.475]
INNER F5 M3 alpha=100.0 balance=False lam=0.0 inner_recall100=24.155 per_pair=[16.883, 13.105, 35.548, 31.085]
INNER F5 M3 alpha=100.0 balance=False lam=0.05 inner_recall100=24.799 per_pair=[16.45, 14.53, 36.545, 31.672]
INNER F5 M3 alpha=100.0 balance=False lam=0.1 inner_recall100=25.770 per_pair=[17.316, 15.67, 37.542, 32.551]
INNER F5 M3 alpha=100.0 balance=False lam=0.2 inner_recall100=25.828 per_pair=[17.749, 15.1, 38.206, 32.258]
INNER F5 M3 alpha=100.0 balance=False lam=0.3 inner_recall100=25.409 per_pair=[19.048, 15.954, 35.548, 31.085]
INNER F5 M3 alpha=100.0 balance=False lam=0.5 inner_recall100=23.792 per_pair=[19.048, 17.949, 30.897, 27.273]
INNER F5 M3 alpha=100.0 balance=False lam=1.0 inner_recall100=18.685 per_pair=[16.883, 16.809, 19.934, 21.114]
INNER F5 M3 alpha=100.0 balance=True lam=0.0 inner_recall100=24.155 per_pair=[16.883, 13.105, 35.548, 31.085]
INNER F5 M3 alpha=100.0 balance=True lam=0.05 inner_recall100=24.095 per_pair=[15.152, 13.675, 35.88, 31.672]
INNER F5 M3 alpha=100.0 balance=True lam=0.1 inner_recall100=24.089 per_pair=[15.584, 13.96, 34.551, 32.258]
INNER F5 M3 alpha=100.0 balance=True lam=0.2 inner_recall100=23.496 per_pair=[16.45, 14.245, 34.551, 28.739]
INNER F5 M3 alpha=100.0 balance=True lam=0.3 inner_recall100=22.889 per_pair=[18.615, 16.239, 30.897, 25.806]
INNER F5 M3 alpha=100.0 balance=True lam=0.5 inner_recall100=20.274 per_pair=[16.883, 15.385, 26.246, 22.581]
INNER F5 M3 alpha=100.0 balance=True lam=1.0 inner_recall100=12.648 per_pair=[12.987, 10.826, 13.289, 13.49]
INNER F5 M3 alpha=1000.0 balance=False lam=0.0 inner_recall100=24.155 per_pair=[16.883, 13.105, 35.548, 31.085]
INNER F5 M3 alpha=1000.0 balance=False lam=0.05 inner_recall100=24.716 per_pair=[16.45, 14.53, 36.213, 31.672]
INNER F5 M3 alpha=1000.0 balance=False lam=0.1 inner_recall100=25.210 per_pair=[16.883, 14.53, 36.877, 32.551]
INNER F5 M3 alpha=1000.0 balance=False lam=0.2 inner_recall100=25.480 per_pair=[16.45, 15.67, 37.542, 32.258]
INNER F5 M3 alpha=1000.0 balance=False lam=0.3 inner_recall100=25.055 per_pair=[18.182, 15.954, 35.88, 30.205]
INNER F5 M3 alpha=1000.0 balance=False lam=0.5 inner_recall100=23.110 per_pair=[18.182, 17.379, 29.9, 26.979]
INNER F5 M3 alpha=1000.0 balance=False lam=1.0 inner_recall100=18.252 per_pair=[16.45, 17.094, 18.937, 20.528]
INNER F5 M3 alpha=1000.0 balance=True lam=0.0 inner_recall100=24.155 per_pair=[16.883, 13.105, 35.548, 31.085]
INNER F5 M3 alpha=1000.0 balance=True lam=0.05 inner_recall100=24.095 per_pair=[15.152, 13.675, 35.88, 31.672]
INNER F5 M3 alpha=1000.0 balance=True lam=0.1 inner_recall100=23.946 per_pair=[15.584, 13.39, 34.551, 32.258]
INNER F5 M3 alpha=1000.0 balance=True lam=0.2 inner_recall100=23.332 per_pair=[16.45, 13.96, 33.887, 29.032]
INNER F5 M3 alpha=1000.0 balance=True lam=0.3 inner_recall100=22.998 per_pair=[18.615, 15.385, 31.894, 26.1]
INNER F5 M3 alpha=1000.0 balance=True lam=0.5 inner_recall100=20.167 per_pair=[16.883, 13.96, 27.243, 22.581]
INNER F5 M3 alpha=1000.0 balance=True lam=1.0 inner_recall100=12.216 per_pair=[12.987, 11.111, 13.621, 11.144]
INNER F5 age lam=0.0 inner_recall100=24.155
INNER F5 age lam=0.05 inner_recall100=24.261
INNER F5 age lam=0.1 inner_recall100=23.599
INNER F5 age lam=0.2 inner_recall100=21.903
INNER F5 age lam=0.3 inner_recall100=19.357
INNER F5 age lam=0.5 inner_recall100=16.987
INNER F5 age lam=1.0 inner_recall100=12.043
INNER F5 length lam=0.0 inner_recall100=24.155
INNER F5 length lam=0.05 inner_recall100=24.544
INNER F5 length lam=0.1 inner_recall100=25.694
INNER F5 length lam=0.2 inner_recall100=26.457
INNER F5 length lam=0.3 inner_recall100=26.043
INNER F5 length lam=0.5 inner_recall100=21.040
INNER F5 length lam=1.0 inner_recall100=13.025
INNER F5 shuffled lam=0.0 inner_recall100=24.155
INNER F5 shuffled lam=0.05 inner_recall100=23.660
INNER F5 shuffled lam=0.1 inner_recall100=24.473
INNER F5 shuffled lam=0.2 inner_recall100=23.178
INNER F5 shuffled lam=0.3 inner_recall100=21.389
INNER F5 shuffled lam=0.5 inner_recall100=18.037
INNER F5 shuffled lam=1.0 inner_recall100=12.040

SECTION 9: AGG_JSON
AGG_JSON_BEGIN
{"G1": {"PASS_G1": true, "margin_points": 1.0, "mean_diff_points": 3.11190237057958, "note": "fixed margin of 1.0 point (seed stability removed, D35)", "per_fold": [{"diff_points": 3.2499832785917198, "fold": "F1", "m1_inner": 22.98931984221072, "m3_inner": 26.239303120802436}, {"diff_points": 2.3702317611807855, "fold": "F2", "m1_inner": 23.933745786636663, "m3_inner": 26.303977547817446}, {"diff_points": 3.7881823562769505, "fold": "F3", "m1_inner": 18.32305587362117, "m3_inner": 22.11123822989812}, {"diff_points": 3.6291428050943484, "fold": "F4", "m1_inner": 19.43883806592249, "m3_inner": 23.06798087101684}, {"diff_points": 2.5219716517540958, "fold": "F5", "m1_inner": 24.155436683568716, "m3_inner": 26.67740833532281}]}, "T1_T3": {"PASS": false, "best_rival_pooled": "M1_flat", "ci_above_zero": true, "ci_points": [1.0423452768729642, 4.234527687296417], "diff_points": 2.671009771986971, "folds_meeting_3": 0, "folds_ok": false, "per_fold": {"F1": {"best_rival": "M1_flat", "diff_points": 0.0, "meets_3": false}, "F2": {"best_rival": "M2_navtree", "diff_points": 0.28490028490028574, "meets_3": false}, "F3": {"best_rival": "M1_flat", "diff_points": 1.9933554817275767, "meets_3": false}, "F4": {"best_rival": "M1_flat", "diff_points": 2.052785923753664, "meets_3": false}, "F5": {"best_rival": "M2_navtree", "diff_points": 0.3215434083601282, "meets_3": false}}, "pooled_ge_3": false}, "T2": {"PASS_T2": false, "best_control": "length", "controls": {"age": -0.00837123984431639, "length": 0.34802158403620453, "shuffled": 0.025229680574628887}, "margin": 0.010260910886677688, "margin_ci": [-0.015664360659026932, 0.033433380998633744], "margin_ge_0_05": false, "partial_ci": [0.21452613586587527, 0.2613751888513213], "partial_positive_ci_excludes_0": true, "partial_rho_given_log_words": 0.23888906563782417, "rho": 0.3582824949228822, "rho_ci": [0.33625946124862804, 0.37930158702908784]}, "T2b": {"PASS_T2b": true, "max": 0.4461191049007647, "median": 0.35006731609229336, "min": 0.2611498841180581, "per_conversation": {"conv-26": 0.3273770811854535, "conv-30": 0.2849073503471919, "conv-41": 0.4461191049007647, "conv-42": 0.40976849526438724, "conv-43": 0.3874510113197336, "conv-44": 0.34792726829571047, "conv-47": 0.2611498841180581, "conv-48": 0.32721978264449847, "conv-49": 0.3942118604076906, "conv-50": 0.35220736388887625}}, "budget_comparisons": {"50": {"M0_recency": {"ci_points": [12.247557003257329, 15.830618892508145], "diff_points": 14.006514657980457}, "M1_flat": {"ci_points": [0.39087947882736157, 2.801302931596091], "diff_points": 1.6286644951140066}, "M2_navtree": {"ci_points": [3.1921824104234524, 7.231270358306189], "diff_points": 5.14657980456026}, "M4_age": {"ci_points": [0.26058631921824105, 2.671009771986971], "diff_points": 1.498371335504886}, "M4_length": {"ci_points": [0.26058631921824105, 2.801302931596091], "diff_points": 1.5635179153094463}, "M4_shuffled": {"ci_points": [0.06514657980456026, 2.4755700325732897], "diff_points": 1.3029315960912053}}, "100": {"M0_recency": {"ci_points": [22.08469055374593, 26.579804560260584], "diff_points": 24.364820846905538}, "M1_flat": {"ci_points": [1.0423452768729642, 4.234527687296417], "diff_points": 2.671009771986971}, "M2_navtree": {"ci_points": [1.6938110749185669, 6.514657980456026], "diff_points": 4.169381107491857}, "M4_age": {"ci_points": [1.2377850162866448, 4.299674267100977], "diff_points": 2.801302931596091}, "M4_length": {"ci_points": [-0.9120521172638436, 2.214983713355049], "diff_points": 0.5863192182410424}, "M4_shuffled": {"ci_points": [1.3680781758957654, 4.364820846905538], "diff_points": 2.8664495114006514}}, "200": {"M0_recency": {"ci_points": [32.57328990228013, 37.45928338762215], "diff_points": 34.98371335504886}, "M1_flat": {"ci_points": [2.0846905537459284, 5.342019543973942], "diff_points": 3.713355048859935}, "M2_navtree": {"ci_points": [-5.732899022801303, -1.3680781758957654], "diff_points": -3.517915309446254}, "M4_age": {"ci_points": [2.671009771986971, 5.863192182410423], "diff_points": 4.169381107491857}, "M4_length": {"ci_points": [-0.19543973941368079, 3.1921824104234524], "diff_points": 1.4332247557003257}, "M4_shuffled": {"ci_points": [1.8892508143322475, 5.211726384364821], "diff_points": 3.5830618892508146}}, "400": {"M0_recency": {"ci_points": [43.77850162866449, 48.925081433224754], "diff_points": 46.44951140065147}, "M1_flat": {"ci_points": [3.452768729641694, 6.644951140065146], "diff_points": 5.211726384364821}, "M2_navtree": {"ci_points": [-7.491856677524431, -3.1921824104234524], "diff_points": -5.276872964169381}, "M4_age": {"ci_points": [3.3876221498371337, 6.644951140065146], "diff_points": 5.14657980456026}, "M4_length": {"ci_points": [3.8436482084690553, 7.361563517915309], "diff_points": 5.667752442996743}, "M4_shuffled": {"ci_points": [4.429967426710098, 7.687296416938111], "diff_points": 6.058631921824104}}}, "n_messages_heldout": 5882, "n_probes": 1535, "per_fold": {"F1": {"M0_recency": {"50": 0.0, "100": 0.0, "200": 0.008658008658008658, "400": 0.025974025974025976}, "M1_flat": {"50": 0.1038961038961039, "100": 0.16883116883116883, "200": 0.23376623376623376, "400": 0.38961038961038963}, "M2_navtree": {"50": 0.0735930735930736, "100": 0.16883116883116883, "200": 0.354978354978355, "400": 0.48917748917748916}, "M3_thetatree": {"50": 0.12121212121212122, "100": 0.16883116883116883, "200": 0.2857142857142857, "400": 0.4329004329004329}, "M4_age": {"50": 0.1038961038961039, "100": 0.1645021645021645, "200": 0.23809523809523808, "400": 0.4155844155844156}, "M4_length": {"50": 0.11688311688311688, "100": 0.19480519480519481, "200": 0.2813852813852814, "400": 0.39826839826839827}, "M4_shuffled": {"50": 0.11688311688311688, "100": 0.16017316017316016, "200": 0.24242424242424243, "400": 0.3939393939393939}}, "F2": {"M0_recency": {"50": 0.0, "100": 0.0, "200": 0.011396011396011397, "400": 0.02849002849002849}, "M1_flat": {"50": 0.05698005698005698, "100": 0.13105413105413105, "200": 0.22507122507122507, "400": 0.31054131054131057}, "M2_navtree": {"50": 0.07977207977207977, "100": 0.16809116809116809, "200": 0.3333333333333333, "400": 0.47863247863247865}, "M3_thetatree": {"50": 0.08831908831908832, "100": 0.17094017094017094, "200": 0.2706552706552707, "400": 0.38746438746438744}, "M4_age": {"50": 0.05698005698005698, "100": 0.13105413105413105, "200": 0.22507122507122507, "400": 0.31054131054131057}, "M4_length": {"50": 0.08262108262108261, "100": 0.1908831908831909, "200": 0.2678062678062678, "400": 0.32193732193732194}, "M4_shuffled": {"50": 0.05698005698005698, "100": 0.13105413105413105, "200": 0.22507122507122507, "400": 0.31054131054131057}}, "F3": {"M0_recency": {"50": 0.0033222591362126247, "100": 0.006644518272425249, "200": 0.006644518272425249, "400": 0.046511627906976744}, "M1_flat": {"50": 0.2026578073089701, "100": 0.3554817275747508, "200": 0.4950166112956811, "400": 0.6046511627906976}, "M2_navtree": {"50": 0.11295681063122924, "100": 0.25249169435215946, "200": 0.4750830564784053, "400": 0.6744186046511628}, "M3_thetatree": {"50": 0.23588039867109634, "100": 0.3754152823920266, "200": 0.4883720930232558, "400": 0.6312292358803987}, "M4_age": {"50": 0.2026578073089701, "100": 0.3554817275747508, "200": 0.4717607973421927, "400": 0.5946843853820598}, "M4_length": {"50": 0.18604651162790697, "100": 0.34551495016611294, "200": 0.4584717607973422, "400": 0.5548172757475083}, "M4_shuffled": {"50": 0.19933554817275748, "100": 0.33222591362126247, "200": 0.49169435215946844, "400": 0.5880398671096345}}, "F4": {"M0_recency": {"50": 0.002932551319648094, "100": 0.002932551319648094, "200": 0.002932551319648094, "400": 0.002932551319648094}, "M1_flat": {"50": 0.1906158357771261, "100": 0.31085043988269795, "200": 0.4252199413489736, "400": 0.5483870967741935}, "M2_navtree": {"50": 0.11143695014662756, "100": 0.25806451612903225, "200": 0.4633431085043988, "400": 0.6187683284457478}, "M3_thetatree": {"50": 0.18181818181818182, "100": 0.3313782991202346, "200": 0.4604105571847507, "400": 0.5953079178885631}, "M4_age": {"50": 0.19648093841642228, "100": 0.31085043988269795, "200": 0.4252199413489736, "400": 0.5571847507331378}, "M4_length": {"50": 0.16422287390029325, "100": 0.2991202346041056, "200": 0.4222873900293255, "400": 0.5483870967741935}, "M4_shuffled": {"50": 0.20527859237536658, "100": 0.30791788856304986, "200": 0.41348973607038125, "400": 0.5513196480938416}}, "F5": {"M0_recency": {"50": 0.0, "100": 0.0, "200": 0.0, "400": 0.01929260450160772}, "M1_flat": {"50": 0.0707395498392283, "100": 0.12218649517684887, "200": 0.19935691318327975, "400": 0.3279742765273312}, "M2_navtree": {"50": 0.06752411575562701, "100": 0.1639871382636656, "200": 0.3215434083601286, "400": 0.43729903536977494}, "M3_thetatree": {"50": 0.08038585209003216, "100": 0.16720257234726688, "200": 0.2604501607717042, "400": 0.3890675241157556}, "M4_age": {"50": 0.0707395498392283, "100": 0.1189710610932476, "200": 0.19614147909967847, "400": 0.31189710610932475}, "M4_length": {"50": 0.08038585209003216, "100": 0.1607717041800643, "200": 0.26688102893890675, "400": 0.33440514469453375}, "M4_shuffled": {"50": 0.06430868167202572, "100": 0.14469453376205788, "200": 0.21543408360128619, "400": 0.2958199356913183}}}, "pooled": {"M0_recency": {"50": {"all": 0.0006514657980456026, "any": 0.0013029315960912053, "hi": 0.003257328990228013, "lo": 0.0}, "100": {"all": 0.0013029315960912053, "any": 0.001954397394136808, "hi": 0.004560260586319218, "lo": 0.0}, "200": {"all": 0.004560260586319218, "any": 0.005863192182410423, "hi": 0.009771986970684038, "lo": 0.0026058631921824105}, "400": {"all": 0.016286644951140065, "any": 0.024104234527687295, "hi": 0.031921824104234525, "lo": 0.016938110749185668}}, "M1_flat": {"50": {"all": 0.09902280130293159, "any": 0.1250814332247557, "hi": 0.14332247557003258, "lo": 0.10944625407166124}, "100": {"all": 0.16742671009771987, "any": 0.21889250814332248, "hi": 0.24104234527687296, "lo": 0.19804560260586318}, "200": {"all": 0.24495114006514657, "any": 0.31856677524429966, "hi": 0.34071661237785017, "lo": 0.2938110749185668}, "400": {"all": 0.34071661237785017, "any": 0.4364820846905538, "hi": 0.46123778501628665, "lo": 0.41237785016286643}}, "M2_navtree": {"50": {"all": 0.06188925081433225, "any": 0.08990228013029317, "hi": 0.10358306188925082, "lo": 0.0755700325732899}, "100": {"all": 0.149185667752443, "any": 0.20390879478827362, "hi": 0.2247557003257329, "lo": 0.18501628664495115}, "200": {"all": 0.3055374592833876, "any": 0.39087947882736157, "hi": 0.4175895765472313, "lo": 0.3674267100977199}, "400": {"all": 0.43452768729641694, "any": 0.5413680781758957, "hi": 0.5674267100977198, "lo": 0.5159609120521172}}, "M3_thetatree": {"50": {"all": 0.10749185667752444, "any": 0.14136807817589578, "hi": 0.15960912052117263, "lo": 0.1244299674267101}, "100": {"all": 0.1758957654723127, "any": 0.24560260586319219, "hi": 0.26775244299674267, "lo": 0.22280130293159608}, "200": {"all": 0.26905537459283385, "any": 0.355700325732899, "hi": 0.38045602605863194, "lo": 0.33289902280130296}, "400": {"all": 0.3791530944625407, "any": 0.48859934853420195, "hi": 0.5120521172638437, "lo": 0.4638436482084691}}, "M4_age": {"50": {"all": 0.09641693811074918, "any": 0.12638436482084692, "hi": 0.14462540716612377, "lo": 0.11074918566775244}, "100": {"all": 0.16677524429967427, "any": 0.21758957654723127, "hi": 0.23973941368078175, "lo": 0.196742671009772}, "200": {"all": 0.24364820846905538, "any": 0.31400651465798046, "hi": 0.33615635179153097, "lo": 0.29120521172638436}, "400": {"all": 0.34071661237785017, "any": 0.43713355048859937, "hi": 0.4631921824104234, "lo": 0.41172638436482084}}, "M4_length": {"50": {"all": 0.09771986970684039, "any": 0.1257328990228013, "hi": 0.14397394136807817, "lo": 0.11009771986970684}, "100": {"all": 0.18306188925081432, "any": 0.23973941368078175, "hi": 0.26188925081433223, "lo": 0.2182410423452769}, "200": {"all": 0.26319218241042347, "any": 0.34136807817589576, "hi": 0.36547231270358305, "lo": 0.31596091205211724}, "400": {"all": 0.33615635179153097, "any": 0.4319218241042345, "hi": 0.4560260586319218, "lo": 0.40716612377850164}}, "M4_shuffled": {"50": {"all": 0.1022801302931596, "any": 0.12833876221498372, "hi": 0.14527687296416938, "lo": 0.11205211726384365}, "100": {"all": 0.16547231270358306, "any": 0.21693811074918568, "hi": 0.23713355048859935, "lo": 0.19609120521172638}, "200": {"all": 0.2469055374592834, "any": 0.3198697068403909, "hi": 0.34267100977198695, "lo": 0.2964169381107492}, "400": {"all": 0.3322475570032573, "any": 0.4280130293159609, "hi": 0.4514657980456026, "lo": 0.40390879478827363}}}}
AGG_JSON_END

SECTION 11: RUN STATUS
jobs finished: 7/7 (cached or run this time)
elapsed minutes: 13.9 of budget 100
ALL JOBS COMPLETE
/usr/local/lib/python3.13/dist-packages/mistune.py:435: SyntaxWarning: invalid escape sequence '\|'
  cells[i][c] = re.sub('\\\\\|', '|', cell)
/usr/local/lib/python3.13/dist-packages/nbconvert/filters/filter_links.py:36: SyntaxWarning: invalid escape sequence '\_'
  text = re.sub(r'_', '\_', text) # Escape underscores in display text
[NbConvertApp] Converting notebook __script__.ipynb to html
[NbConvertApp] Writing 338341 bytes to __results__.html

RESULT: RUN_OK
