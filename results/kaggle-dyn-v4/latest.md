# Kaggle v4 dynamic r run (workflow run 52884525420, commit 61347c608aea705cdcfdaaac40d860b07480b531)
## status lines
02:13:12 a7medsleem/thetatree-dyn-v4 has status "KernelWorkerStatus.QUEUED"
02:13:43 a7medsleem/thetatree-dyn-v4 has status "KernelWorkerStatus.RUNNING"
02:14:13 a7medsleem/thetatree-dyn-v4 has status "KernelWorkerStatus.RUNNING"
02:14:43 a7medsleem/thetatree-dyn-v4 has status "KernelWorkerStatus.COMPLETE"
## output files
total 20
drwxr-xr-x  3 runner runner 4096 Dec 31 02:14 .
drwxr-xr-x 15 runner runner 4096 Dec 31 02:14 ..
drwxr-xr-x  2 runner runner 4096 Dec 31 02:14 results
-rw-r--r--  1 runner runner 6885 Dec 31 02:14 thetatree-dyn-v4.log
## kernel stdout (out/thetatree-dyn-v4.log, decoded)
git clone arena/56d9b377-thetatree: exit 0
commit: 61347c608aea705cdcfdaaac40d860b07480b531
MODE: SMOKE (dummy data, hashing embedder)
numpy 2.1.3 torch 2.11.0+cu130 python 3.13.16
cuda available: True device: Tesla T4
dummy data built in /tmp/dummy_v4 (10 conversations, small)
TESTS exit=0
..........................................                               [100%]
42 passed in 27.29s

RUN holdout embedder=hashing seeds=2 max_epochs=3 root=/tmp/dummy_v4
holdout: train ['conv-26', 'conv-42', 'conv-43', 'conv-48', 'conv-49', 'conv-50'] dev ['conv-30', 'conv-44'] test ['conv-41', 'conv-47']
  attn seed 0: best_epoch 2 dev 0.0190
  attn seed 1: best_epoch 2 dev 0.0236
wrote /kaggle/working/results/dyn_v4_holdout_smoke.json: pooled spearman 0.0516, best control control_recency 0.1384, pass=False
RESULT {"mode": "holdout", "pooled_model": {"n_pairs": 121, "spearman": 0.051552484496237894, "pearson": 0.020725054531818447, "mae": 3.0643856111636834, "rmse": 3.5537222663142, "accuracy_exact": 0.09917355371900827, "accuracy_within1": 0.2231404958677686, "majority_bin_accuracy": 0.39669421487603307, "balanced_accuracy_bins": 0.25, "bias_by_bin": {"0-3": 4.7532446483771, "4-6": 0.947884769439697, "7-8": -1.4866273516700375, "9-10": -3.246044936003509}, "bias_max_abs": 4.7532446483771, "balanced_accuracy_by_bin": {"0-3": 0.0, "4-6": 1.0, "7-8": 0.0, "9-10": 0.0}, "auc_high_r": 0.5131278538812786, "ap_high_r": 0.45842369677537603, "ap_high_r_chance": 0.39669421487603307, "partial_spearman_given_length": 0.04965571327713901, "spearman_length_vs_target": 0.04043357511297308}, "best_control": "control_recency", "bootstrap_diff_ci95": [-0.08876737381971794, -0.07032618212982802], "pass_rule_passed": false}
RUN cv embedder=hashing seeds=2 max_epochs=3 root=/tmp/dummy_v4
fold1: train ['conv-43', 'conv-44', 'conv-47', 'conv-48', 'conv-49', 'conv-50'] dev ['conv-41', 'conv-42'] test ['conv-26', 'conv-30']
  attn seed 0: best_epoch 0 dev -0.0242
  attn seed 1: best_epoch 2 dev -0.1862
fold2: train ['conv-26', 'conv-30', 'conv-47', 'conv-48', 'conv-49', 'conv-50'] dev ['conv-43', 'conv-44'] test ['conv-41', 'conv-42']
  attn seed 0: best_epoch 1 dev -0.0652
  attn seed 1: best_epoch 1 dev -0.0980
fold3: train ['conv-26', 'conv-30', 'conv-41', 'conv-42', 'conv-49', 'conv-50'] dev ['conv-47', 'conv-48'] test ['conv-43', 'conv-44']
  attn seed 0: best_epoch 0 dev 0.0358
  attn seed 1: best_epoch 0 dev -0.0693
fold4: train ['conv-26', 'conv-30', 'conv-41', 'conv-42', 'conv-43', 'conv-44'] dev ['conv-49', 'conv-50'] test ['conv-47', 'conv-48']
  attn seed 0: best_epoch 2 dev -0.0512
  attn seed 1: best_epoch 0 dev -0.1204
fold5: train ['conv-41', 'conv-42', 'conv-43', 'conv-44', 'conv-47', 'conv-48'] dev ['conv-26', 'conv-30'] test ['conv-49', 'conv-50']
  attn seed 0: best_epoch 1 dev 0.0695
  attn seed 1: best_epoch 1 dev -0.0036
wrote /kaggle/working/results/dyn_v4_cv_smoke.json: pooled spearman -0.0711, best control control_recency 0.0193, pass=False
RESULT {"mode": "cv", "pooled_model": {"n_pairs": 678, "spearman": -0.07107004670172308, "pearson": -0.07562917619021584, "mae": 2.9507991712001926, "rmse": 3.4469112989980344, "accuracy_exact": 0.08112094395280237, "accuracy_within1": 0.2669616519174041, "majority_bin_accuracy": 0.3893805309734513, "balanced_accuracy_bins": 0.23257856724575443, "bias_by_bin": {"0-3": 4.472368643139348, "4-6": 0.8279206473776641, "7-8": -1.7197614066097717, "9-10": -3.763387211367615}, "bias_max_abs": 4.472368643139348, "balanced_accuracy_by_bin": {"0-3": 0.0, "4-6": 0.8936170212765957, "7-8": 0.03669724770642202, "9-10": 0.0}, "auc_high_r": 0.4557913697235492, "ap_high_r": 0.31687950315244146, "ap_high_r_chance": 0.3333333333333333, "partial_spearman_given_length": -0.07068013844436727, "spearman_length_vs_target": 0.007516997720279701}, "best_control": "control_recency", "bootstrap_diff_ci95": [-0.22549908282013062, 0.07531360465047345], "pass_rule_passed": false}
ALL JOBS COMPLETE
/usr/local/lib/python3.13/dist-packages/mistune.py:435: SyntaxWarning: invalid escape sequence '\|'
  cells[i][c] = re.sub('\\\\\|', '|', cell)
/usr/local/lib/python3.13/dist-packages/nbconvert/filters/filter_links.py:36: SyntaxWarning: invalid escape sequence '\_'
  text = re.sub(r'_', '\_', text) # Escape underscores in display text
[NbConvertApp] Converting notebook __script__.ipynb to html
[NbConvertApp] Writing 301626 bytes to __results__.html

RESULT: RUN_OK
