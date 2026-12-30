# Kaggle scorer run (workflow run 52852878405, commit af321ae84ed6447b950728a59dc96c547b62b2a9)
## status lines
22:27:04 a7medsleem/thetatree-scorer has status "KernelWorkerStatus.QUEUED"
22:27:34 a7medsleem/thetatree-scorer has status "KernelWorkerStatus.RUNNING"
22:28:05 a7medsleem/thetatree-scorer has status "KernelWorkerStatus.RUNNING"
22:28:35 a7medsleem/thetatree-scorer has status "KernelWorkerStatus.RUNNING"
22:29:06 a7medsleem/thetatree-scorer has status "KernelWorkerStatus.RUNNING"
22:29:36 a7medsleem/thetatree-scorer has status "KernelWorkerStatus.RUNNING"
22:30:06 a7medsleem/thetatree-scorer has status "KernelWorkerStatus.RUNNING"
22:30:37 a7medsleem/thetatree-scorer has status "KernelWorkerStatus.RUNNING"
22:31:07 a7medsleem/thetatree-scorer has status "KernelWorkerStatus.COMPLETE"
## output files
total 36
drwxr-xr-x  3 runner runner  4096 Dec 30 22:31 .
drwxr-xr-x 14 runner runner  4096 Dec 30 22:31 ..
drwxr-xr-x  2 runner runner  4096 Dec 30 22:31 cache
-rw-r--r--  1 runner runner 22328 Dec 30 22:31 thetatree-scorer.log
## kernel stdout (out/thetatree-scorer.log, decoded)
git clone arena/2d59beb7-thetatree: exit 0
commit: af321ae84ed6447b950728a59dc96c547b62b2a9
/kaggle/src/script.py:85: DeprecationWarning: Python 3.14 will, by default, filter extracted tar archives and reject files or modify their metadata. Use the filter argument to control this behavior.
  tf.extractall("/tmp/locomo_x")
LoCoMo file present: True
thetatree 0.1.0 from /tmp/ThetaTree/thetatree
numpy 2.1.3 python 3.13.18
MODE: SMOKE (1 seed, tiny grid, 3 epochs, 20 bootstrap). Numbers are not results.
grid: ridge_alpha=[1.0] mlp_hidden=[32] mlp_wd=[0.001] gru_hidden=[16] epochs<=3 patience=2 seeds=[0] arms=['length_only', 'ridge_A2', 'mlp_A2', 'mlp_A2_wtd', 'mlp_bce_wtd', 'gru_A2_wtd'] bootstrap=20
TESTS scorer exit=0
..............                                                           [100%]
14 passed in 8.66s

messages 5882 | conversations 10 | cited>=1 share 0.243 | A2 zero share 0.757
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
Loading weights:   0%|          | 0/103 [00:00<?, ?it/s]Loading weights: 100%|██████████| 103/103 [00:00<00:00, 2534.84it/s]
embeddings computed: (5882, 384) from sentence-transformers/all-MiniLM-L6-v2 in 87.1s
features: 385 columns (384 MiniLM + 1 log length); encoder output layer removed: yes
JOB {"config": {}, "epochs": null, "inner_rho_A2": null, "key": "F1|length_only|0", "seconds": 0.0, "test_rho_A2": 0.3458928756700911, "train_rho_A2": 0.34794429256544906}
JOB {"config": {"alpha": 1.0}, "epochs": null, "inner_rho_A2": null, "key": "F1|ridge_A2|0", "seconds": 0.1, "test_rho_A2": 0.39144869967479107, "train_rho_A2": 0.519336584436233}
JOB {"config": {"hidden": 32, "wd": 0.001}, "epochs": 3, "inner_rho_A2": 0.3306339075909397, "key": "F1|mlp_A2|0", "seconds": 0.5, "test_rho_A2": 0.3165106059946576, "train_rho_A2": 0.44570487799437336}
JOB {"config": {"hidden": 32, "wd": 0.001}, "epochs": 2, "inner_rho_A2": 0.30397248474765254, "key": "F1|mlp_A2_wtd|0", "seconds": 0.5, "test_rho_A2": 0.307328560205238, "train_rho_A2": 0.39030147183019864}
JOB {"config": {"hidden": 32, "wd": 0.001}, "epochs": 3, "inner_rho_A2": 0.2853998255659194, "key": "F1|mlp_bce_wtd|0", "seconds": 0.5, "test_rho_A2": 0.2754226502721509, "train_rho_A2": 0.35518429330360335}
JOB {"config": {"hidden": 16, "wd": 0.001}, "epochs": 1, "inner_rho_A2": 0.03352269452191291, "key": "F1|gru_A2_wtd|0", "seconds": 11.9, "test_rho_A2": 0.01337796666529548, "train_rho_A2": 0.062148910460310104}
fold F1 done: test pair ['conv-26', 'conv-30'], train pool 8 conversations, elapsed 2.5 min
JOB {"config": {}, "epochs": null, "inner_rho_A2": null, "key": "F2|length_only|0", "seconds": 0.0, "test_rho_A2": 0.3166385583209948, "train_rho_A2": 0.3566303090396183}
JOB {"config": {"alpha": 1.0}, "epochs": null, "inner_rho_A2": null, "key": "F2|ridge_A2|0", "seconds": 0.1, "test_rho_A2": 0.4765937693808433, "train_rho_A2": 0.5037289739858852}
JOB {"config": {"hidden": 32, "wd": 0.001}, "epochs": 2, "inner_rho_A2": 0.27164546188300953, "key": "F2|mlp_A2|0", "seconds": 0.4, "test_rho_A2": 0.38826869411708764, "train_rho_A2": 0.382057742391762}
JOB {"config": {"hidden": 32, "wd": 0.001}, "epochs": 2, "inner_rho_A2": 0.2562339106994428, "key": "F2|mlp_A2_wtd|0", "seconds": 0.4, "test_rho_A2": 0.39890808312716625, "train_rho_A2": 0.37164854304722034}
JOB {"config": {"hidden": 32, "wd": 0.001}, "epochs": 3, "inner_rho_A2": 0.2506872084664728, "key": "F2|mlp_bce_wtd|0", "seconds": 0.4, "test_rho_A2": 0.348583568386088, "train_rho_A2": 0.3396085013714498}
JOB {"config": {"hidden": 16, "wd": 0.001}, "epochs": 1, "inner_rho_A2": 0.021772926002690585, "key": "F2|gru_A2_wtd|0", "seconds": 10.6, "test_rho_A2": 0.06276287716004696, "train_rho_A2": 0.04673951954566838}
fold F2 done: test pair ['conv-41', 'conv-42'], train pool 8 conversations, elapsed 2.7 min
JOB {"config": {}, "epochs": null, "inner_rho_A2": null, "key": "F3|length_only|0", "seconds": 0.0, "test_rho_A2": 0.3582292734023526, "train_rho_A2": 0.34575095255070143}
JOB {"config": {"alpha": 1.0}, "epochs": null, "inner_rho_A2": null, "key": "F3|ridge_A2|0", "seconds": 0.1, "test_rho_A2": 0.41540151122235935, "train_rho_A2": 0.5275770613132672}
JOB {"config": {"hidden": 32, "wd": 0.001}, "epochs": 2, "inner_rho_A2": 0.2893790246176459, "key": "F3|mlp_A2|0", "seconds": 0.4, "test_rho_A2": 0.3369642878536738, "train_rho_A2": 0.3940031538624536}
JOB {"config": {"hidden": 32, "wd": 0.001}, "epochs": 2, "inner_rho_A2": 0.29101345803390444, "key": "F3|mlp_A2_wtd|0", "seconds": 0.4, "test_rho_A2": 0.32425110891773073, "train_rho_A2": 0.3870535457923621}
JOB {"config": {"hidden": 32, "wd": 0.001}, "epochs": 3, "inner_rho_A2": 0.26309884028974184, "key": "F3|mlp_bce_wtd|0", "seconds": 0.4, "test_rho_A2": 0.2663929026666638, "train_rho_A2": 0.3363998224012148}
JOB {"config": {"hidden": 16, "wd": 0.001}, "epochs": 1, "inner_rho_A2": 0.03554026402872838, "key": "F3|gru_A2_wtd|0", "seconds": 10.5, "test_rho_A2": 0.012321079157937679, "train_rho_A2": 0.07093413923749949}
fold F3 done: test pair ['conv-43', 'conv-44'], train pool 8 conversations, elapsed 2.9 min
JOB {"config": {}, "epochs": null, "inner_rho_A2": null, "key": "F4|length_only|0", "seconds": 0.0, "test_rho_A2": 0.30537829978891906, "train_rho_A2": 0.3588277252519735}
JOB {"config": {"alpha": 1.0}, "epochs": null, "inner_rho_A2": null, "key": "F4|ridge_A2|0", "seconds": 0.1, "test_rho_A2": 0.3953392424009332, "train_rho_A2": 0.5222069967833753}
JOB {"config": {"hidden": 32, "wd": 0.001}, "epochs": 3, "inner_rho_A2": 0.3413366109688677, "key": "F4|mlp_A2|0", "seconds": 0.4, "test_rho_A2": 0.3106898172003589, "train_rho_A2": 0.4549283214640328}
JOB {"config": {"hidden": 32, "wd": 0.001}, "epochs": 2, "inner_rho_A2": 0.3144705332056481, "key": "F4|mlp_A2_wtd|0", "seconds": 0.4, "test_rho_A2": 0.2511097494185277, "train_rho_A2": 0.3873695135917706}
JOB {"config": {"hidden": 32, "wd": 0.001}, "epochs": 3, "inner_rho_A2": 0.28301169954184274, "key": "F4|mlp_bce_wtd|0", "seconds": 0.4, "test_rho_A2": 0.2665256628554056, "train_rho_A2": 0.35633748466087856}
JOB {"config": {"hidden": 16, "wd": 0.001}, "epochs": 1, "inner_rho_A2": 0.02574519438603815, "key": "F4|gru_A2_wtd|0", "seconds": 10.5, "test_rho_A2": 0.04574532790210157, "train_rho_A2": 0.082380312191468}
fold F4 done: test pair ['conv-47', 'conv-48'], train pool 8 conversations, elapsed 3.1 min
JOB {"config": {}, "epochs": null, "inner_rho_A2": null, "key": "F5|length_only|0", "seconds": 0.0, "test_rho_A2": 0.4129966552214502, "train_rho_A2": 0.33092447120460855}
JOB {"config": {"alpha": 1.0}, "epochs": null, "inner_rho_A2": null, "key": "F5|ridge_A2|0", "seconds": 0.1, "test_rho_A2": 0.39117849748191585, "train_rho_A2": 0.508891409698316}
JOB {"config": {"hidden": 32, "wd": 0.001}, "epochs": 3, "inner_rho_A2": 0.3241964607938872, "key": "F5|mlp_A2|0", "seconds": 0.5, "test_rho_A2": 0.31840922685869877, "train_rho_A2": 0.41717075601145315}
JOB {"config": {"hidden": 32, "wd": 0.001}, "epochs": 3, "inner_rho_A2": 0.32215039198965467, "key": "F5|mlp_A2_wtd|0", "seconds": 0.5, "test_rho_A2": 0.31882582892057654, "train_rho_A2": 0.4087567605106664}
JOB {"config": {"hidden": 32, "wd": 0.001}, "epochs": 3, "inner_rho_A2": 0.2744290443831208, "key": "F5|mlp_bce_wtd|0", "seconds": 0.4, "test_rho_A2": 0.2794100868124647, "train_rho_A2": 0.3408689714719391}
JOB {"config": {"hidden": 16, "wd": 0.001}, "epochs": 2, "inner_rho_A2": 0.03549067904445651, "key": "F5|gru_A2_wtd|0", "seconds": 12.3, "test_rho_A2": 0.09899300516900866, "train_rho_A2": 0.11378208406938292}
fold F5 done: test pair ['conv-49', 'conv-50'], train pool 8 conversations, elapsed 3.4 min
experiment finished in 1.1 min

=== POOLED RESULTS (all 5 test folds, every message scored by the model that never saw its conversation) ===
ARM {"accuracy_at_cut": "0.7402 (sd 0.0000)", "ap_baseline": "0.2431", "ap_cited": "0.4595 (sd 0.0000)", "arm": "length_only", "auc_cited": "0.7279 (sd 0.0000)", "balanced_accuracy_at_cut": "0.6471 (sd 0.0000)", "majority_accuracy": "0.7569 (sd 0.0000)", "partial_A2_given_len": "nan (sd nan)", "partial_B2_given_len": "nan (sd nan)", "precision_at_cut": "0.4657 (sd 0.0000)", "recall_at_cut": "0.4657 (sd 0.0000)", "rho_A2": "0.3480 (sd 0.0000)", "rho_B2": "0.5208 (sd 0.0000)", "seeds": 1}
ARM_PERCENTILE {"arm": "length_only", "auc_cited": 0.7341, "rho_A2": 0.3563, "rho_B2": 0.5176}
ARM {"accuracy_at_cut": "0.7650 (sd 0.0000)", "ap_baseline": "0.2431", "ap_cited": "0.5115 (sd 0.0000)", "arm": "ridge_A2", "auc_cited": "0.7725 (sd 0.0000)", "balanced_accuracy_at_cut": "0.6808 (sd 0.0000)", "majority_accuracy": "0.7569 (sd 0.0000)", "partial_A2_given_len": "0.2704 (sd 0.0000)", "partial_B2_given_len": "0.3153 (sd 0.0000)", "precision_at_cut": "0.5168 (sd 0.0000)", "recall_at_cut": "0.5168 (sd 0.0000)", "rho_A2": "0.4137 (sd 0.0000)", "rho_B2": "0.5321 (sd 0.0000)", "seeds": 1}
ARM_PERCENTILE {"arm": "ridge_A2", "auc_cited": 0.7725, "rho_A2": 0.4146, "rho_B2": 0.5429}
ARM {"accuracy_at_cut": "0.7164 (sd 0.0000)", "ap_baseline": "0.2431", "ap_cited": "0.4133 (sd 0.0000)", "arm": "mlp_A2", "auc_cited": "0.7035 (sd 0.0000)", "balanced_accuracy_at_cut": "0.6147 (sd 0.0000)", "majority_accuracy": "0.7569 (sd 0.0000)", "partial_A2_given_len": "0.1933 (sd 0.0000)", "partial_B2_given_len": "0.2209 (sd 0.0000)", "precision_at_cut": "0.4168 (sd 0.0000)", "recall_at_cut": "0.4168 (sd 0.0000)", "rho_A2": "0.3073 (sd 0.0000)", "rho_B2": "0.3844 (sd 0.0000)", "seeds": 1}
ARM_PERCENTILE {"arm": "mlp_A2", "auc_cited": 0.7193, "rho_A2": 0.3327, "rho_B2": 0.4133}
ARM {"accuracy_at_cut": "0.7083 (sd 0.0000)", "ap_baseline": "0.2431", "ap_cited": "0.3964 (sd 0.0000)", "arm": "mlp_A2_wtd", "auc_cited": "0.6922 (sd 0.0000)", "balanced_accuracy_at_cut": "0.6036 (sd 0.0000)", "majority_accuracy": "0.7569 (sd 0.0000)", "partial_A2_given_len": "0.1808 (sd 0.0000)", "partial_B2_given_len": "0.2040 (sd 0.0000)", "precision_at_cut": "0.4000 (sd 0.0000)", "recall_at_cut": "0.4000 (sd 0.0000)", "rho_A2": "0.2900 (sd 0.0000)", "rho_B2": "0.3605 (sd 0.0000)", "seeds": 1}
ARM_PERCENTILE {"arm": "mlp_A2_wtd", "auc_cited": 0.7106, "rho_A2": 0.3207, "rho_B2": 0.4002}
ARM {"accuracy_at_cut": "0.6984 (sd 0.0000)", "ap_baseline": "0.2431", "ap_cited": "0.3776 (sd 0.0000)", "arm": "mlp_bce_wtd", "auc_cited": "0.6690 (sd 0.0000)", "balanced_accuracy_at_cut": "0.5902 (sd 0.0000)", "majority_accuracy": "0.7569 (sd 0.0000)", "partial_A2_given_len": "0.1695 (sd 0.0000)", "partial_B2_given_len": "0.1497 (sd 0.0000)", "precision_at_cut": "0.3797 (sd 0.0000)", "recall_at_cut": "0.3797 (sd 0.0000)", "rho_A2": "0.2535 (sd 0.0000)", "rho_B2": "0.2742 (sd 0.0000)", "seeds": 1}
ARM_PERCENTILE {"arm": "mlp_bce_wtd", "auc_cited": 0.6905, "rho_A2": 0.2877, "rho_B2": 0.332}
ARM {"accuracy_at_cut": "0.6467 (sd 0.0000)", "ap_baseline": "0.2431", "ap_cited": "0.2705 (sd 0.0000)", "arm": "gru_A2_wtd", "auc_cited": "0.5412 (sd 0.0000)", "balanced_accuracy_at_cut": "0.5200 (sd 0.0000)", "majority_accuracy": "0.7569 (sd 0.0000)", "partial_A2_given_len": "0.0123 (sd 0.0000)", "partial_B2_given_len": "-0.1224 (sd 0.0000)", "precision_at_cut": "0.2734 (sd 0.0000)", "recall_at_cut": "0.2734 (sd 0.0000)", "rho_A2": "0.0524 (sd 0.0000)", "rho_B2": "-0.0425 (sd 0.0000)", "seeds": 1}
ARM_PERCENTILE {"arm": "gru_A2_wtd", "auc_cited": 0.5419, "rho_A2": 0.0581, "rho_B2": 0.0552}

=== OVERFITTING CHECK (rho with A2; train = outer training pool, test = held-out pair) ===
OVERFIT {"arm": "length_only", "gap_max": 0.0534, "gap_mean": 0.0002, "test_rho_mean": 0.3478, "train_rho_mean": 0.348}
OVERFIT {"arm": "ridge_A2", "gap_max": 0.1279, "gap_mean": 0.1024, "test_rho_mean": 0.414, "train_rho_mean": 0.5163}
OVERFIT {"arm": "mlp_A2", "gap_max": 0.1442, "gap_mean": 0.0846, "test_rho_mean": 0.3342, "train_rho_mean": 0.4188}
OVERFIT {"arm": "mlp_A2_wtd", "gap_max": 0.1363, "gap_mean": 0.0689, "test_rho_mean": 0.3201, "train_rho_mean": 0.389}
OVERFIT {"arm": "mlp_bce_wtd", "gap_max": 0.0898, "gap_mean": 0.0584, "test_rho_mean": 0.2873, "train_rho_mean": 0.3457}
OVERFIT {"arm": "gru_A2_wtd", "gap_max": 0.0586, "gap_mean": 0.0286, "test_rho_mean": 0.0466, "train_rho_mean": 0.0752}

=== PAIRED TESTS (cluster bootstrap over conversations; margins vs the best control) ===
PAIRED {"arm": "mlp_A2", "best_control": "ridge_A2", "ci": [-0.1214, -0.0961], "folds_arm_ge_control": "0 of 5", "margin_rho_A2": -0.1064, "partial_ci": [0.1527, 0.2355], "partial_rho_A2_given_len": 0.1933, "verdict_T2_proposed": "FAIL"}
PAIRED {"arm": "mlp_A2_wtd", "best_control": "ridge_A2", "ci": [-0.1415, -0.1003], "folds_arm_ge_control": "0 of 5", "margin_rho_A2": -0.1237, "partial_ci": [0.1242, 0.2333], "partial_rho_A2_given_len": 0.1808, "verdict_T2_proposed": "FAIL"}
PAIRED {"arm": "mlp_bce_wtd", "best_control": "ridge_A2", "ci": [-0.1863, -0.1404], "folds_arm_ge_control": "0 of 5", "margin_rho_A2": -0.1602, "partial_ci": [0.1218, 0.2081], "partial_rho_A2_given_len": 0.1695, "verdict_T2_proposed": "FAIL"}
PAIRED {"arm": "gru_A2_wtd", "best_control": "ridge_A2", "ci": [-0.3938, -0.3241], "folds_arm_ge_control": "0 of 5", "margin_rho_A2": -0.3613, "partial_ci": [-0.0125, 0.045], "partial_rho_A2_given_len": 0.0123, "verdict_T2_proposed": "FAIL"}

=== DECISIONS THE USER ASKED FOR ===
IMBALANCE_WEIGHTING {"ap_cited_unwtd": 0.4133, "ap_cited_wtd": 0.3964, "ci": [-0.0397, 0.0014], "rho_A2_diff_wtd_minus_unwtd": -0.0173}
PERCENTILE_EFFECT {"arm": "length_only", "rho_A2_causal_percentile": 0.3563, "rho_A2_global": 0.348}
PERCENTILE_EFFECT {"arm": "ridge_A2", "rho_A2_causal_percentile": 0.4146, "rho_A2_global": 0.4137}
PERCENTILE_EFFECT {"arm": "mlp_A2", "rho_A2_causal_percentile": 0.3327, "rho_A2_global": 0.3073}
PERCENTILE_EFFECT {"arm": "mlp_A2_wtd", "rho_A2_causal_percentile": 0.3207, "rho_A2_global": 0.29}
PERCENTILE_EFFECT {"arm": "mlp_bce_wtd", "rho_A2_causal_percentile": 0.2877, "rho_A2_global": 0.2535}
PERCENTILE_EFFECT {"arm": "gru_A2_wtd", "rho_A2_causal_percentile": 0.0581, "rho_A2_global": 0.0524}

=== VERDICT RULE (proposed in this cell; contract T2 margin plus checks) ===
PASS needs: margin over best control >= 0.05 on rho(A2), paired CI lower bound > 0, >= 3 of 5 folds at or above control, partial rho given length CI lower bound > 0.
Overfit gap (train minus test rho) is reported; no gap threshold is applied in this cell.
Verdicts: {"mlp_A2": "FAIL", "mlp_A2_wtd": "FAIL", "mlp_bce_wtd": "FAIL", "gru_A2_wtd": "FAIL"}
models not saved (SAVE_MODELS off or SMOKE)
DONE in 3.5 min
ALL JOBS COMPLETE
/usr/local/lib/python3.13/dist-packages/mistune.py:435: SyntaxWarning: invalid escape sequence '\|'
  cells[i][c] = re.sub('\\\\\|', '|', cell)
/usr/local/lib/python3.13/dist-packages/nbconvert/filters/filter_links.py:36: SyntaxWarning: invalid escape sequence '\_'
  text = re.sub(r'_', '\_', text) # Escape underscores in display text
[NbConvertApp] Converting notebook __script__.ipynb to html
[NbConvertApp] Writing 413469 bytes to __results__.html

RESULT: RUN_OK
