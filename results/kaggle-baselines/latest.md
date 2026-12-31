# Kaggle baselines run (workflow run 52669696120)
## status lines
03:17:43 a7medsleem/thetatree-baselines has status "KernelWorkerStatus.QUEUED"
03:18:14 a7medsleem/thetatree-baselines has status "KernelWorkerStatus.RUNNING"
03:18:44 a7medsleem/thetatree-baselines has status "KernelWorkerStatus.RUNNING"
03:19:15 a7medsleem/thetatree-baselines has status "KernelWorkerStatus.RUNNING"
03:19:45 a7medsleem/thetatree-baselines has status "KernelWorkerStatus.RUNNING"
03:20:15 a7medsleem/thetatree-baselines has status "KernelWorkerStatus.RUNNING"
03:20:46 a7medsleem/thetatree-baselines has status "KernelWorkerStatus.RUNNING"
03:21:16 a7medsleem/thetatree-baselines has status "KernelWorkerStatus.RUNNING"
03:21:47 a7medsleem/thetatree-baselines has status "KernelWorkerStatus.RUNNING"
03:22:17 a7medsleem/thetatree-baselines has status "KernelWorkerStatus.RUNNING"
03:22:47 a7medsleem/thetatree-baselines has status "KernelWorkerStatus.RUNNING"
03:23:18 a7medsleem/thetatree-baselines has status "KernelWorkerStatus.RUNNING"
03:23:48 a7medsleem/thetatree-baselines has status "KernelWorkerStatus.RUNNING"
03:24:19 a7medsleem/thetatree-baselines has status "KernelWorkerStatus.RUNNING"
03:24:49 a7medsleem/thetatree-baselines has status "KernelWorkerStatus.RUNNING"
03:25:20 a7medsleem/thetatree-baselines has status "KernelWorkerStatus.RUNNING"
03:25:50 a7medsleem/thetatree-baselines has status "KernelWorkerStatus.RUNNING"
03:26:20 a7medsleem/thetatree-baselines has status "KernelWorkerStatus.RUNNING"
03:26:51 a7medsleem/thetatree-baselines has status "KernelWorkerStatus.RUNNING"
03:27:21 a7medsleem/thetatree-baselines has status "KernelWorkerStatus.RUNNING"
03:27:52 a7medsleem/thetatree-baselines has status "KernelWorkerStatus.RUNNING"
03:28:22 a7medsleem/thetatree-baselines has status "KernelWorkerStatus.COMPLETE"
git clone arena/2d59beb7-thetatree: exit 0
LoCoMo fetched: True
pytest: exit 0
44 passed in 1.12s
embedder: sentence-transformers/all-MiniLM-L6-v2
answerable probes: 1535 (adversarial and no-evidence excluded)

## Recall (pooled over the five grouped folds, %)
| Method | Budget | Recall@B (any) | 95% CI | Recall-all | Probes |
|---|---|---|---|---|---|
| M0_recency | 50 | 0.1 | [0.0, 0.3] | 0.1 | 1535 |
| M0_recency | 100 | 0.2 | [0.0, 0.5] | 0.1 | 1535 |
| M0_recency | 200 | 0.6 | [0.3, 1.0] | 0.5 | 1535 |
| M0_recency | 400 | 2.4 | [1.7, 3.2] | 1.6 | 1535 |
| M1_flat | 50 | 12.5 | [10.9, 14.2] | 9.9 | 1535 |
| M1_flat | 100 | 21.9 | [19.9, 24.2] | 16.7 | 1535 |
| M1_flat | 200 | 31.9 | [29.5, 34.3] | 24.5 | 1535 |
| M1_flat | 400 | 43.6 | [41.2, 46.2] | 34.1 | 1535 |
| M2_navtree | 50 | 9.0 | [7.6, 10.4] | 6.2 | 1535 |
| M2_navtree | 100 | 20.4 | [18.5, 22.5] | 14.9 | 1535 |
| M2_navtree | 200 | 39.1 | [36.6, 41.4] | 30.6 | 1535 |
| M2_navtree | 400 | 54.1 | [51.7, 56.7] | 43.5 | 1535 |

## Per fold (Recall@B, %)
| Method | Budget | F1 | F2 | F3 | F4 | F5 |
|---|---|---|---|---|---|---|
| M0_recency | 50 | 0.0 (n=231) | 0.0 (n=351) | 0.3 (n=301) | 0.3 (n=341) | 0.0 (n=311) |
| M0_recency | 100 | 0.0 (n=231) | 0.0 (n=351) | 0.7 (n=301) | 0.3 (n=341) | 0.0 (n=311) |
| M0_recency | 200 | 0.9 (n=231) | 1.1 (n=351) | 0.7 (n=301) | 0.3 (n=341) | 0.0 (n=311) |
| M0_recency | 400 | 2.6 (n=231) | 2.8 (n=351) | 4.7 (n=301) | 0.3 (n=341) | 1.9 (n=311) |
| M1_flat | 50 | 10.4 (n=231) | 5.7 (n=351) | 20.3 (n=301) | 19.1 (n=341) | 7.1 (n=311) |
| M1_flat | 100 | 16.9 (n=231) | 13.1 (n=351) | 35.5 (n=301) | 31.1 (n=341) | 12.2 (n=311) |
| M1_flat | 200 | 23.4 (n=231) | 22.5 (n=351) | 49.5 (n=301) | 42.5 (n=341) | 19.9 (n=311) |
| M1_flat | 400 | 39.0 (n=231) | 31.1 (n=351) | 60.5 (n=301) | 54.8 (n=341) | 32.8 (n=311) |
| M2_navtree | 50 | 7.4 (n=231) | 8.0 (n=351) | 11.3 (n=301) | 11.1 (n=341) | 6.8 (n=311) |
| M2_navtree | 100 | 16.9 (n=231) | 16.8 (n=351) | 25.2 (n=301) | 25.8 (n=341) | 16.4 (n=311) |
| M2_navtree | 200 | 35.5 (n=231) | 33.3 (n=351) | 47.5 (n=301) | 46.3 (n=341) | 32.2 (n=311) |
| M2_navtree | 400 | 48.9 (n=231) | 47.9 (n=351) | 67.4 (n=301) | 61.9 (n=341) | 43.7 (n=311) |

## M2 minus baselines (paired bootstrap, points)
| Budget | M2 - M1 (points) | 95% CI | M2 - M0 (points) | 95% CI |
|---|---|---|---|---|
| 50 | -3.5 | [-5.3, -1.6] | +8.9 | [+7.5, +10.2] |
| 100 | -1.5 | [-3.8, +0.8] | +20.2 | [+18.2, +22.3] |
| 200 | +7.2 | [+5.0, +9.6] | +38.5 | [+36.0, +41.0] |
| 400 | +10.5 | [+8.2, +12.8] | +51.7 | [+49.1, +54.5] |

## kernel log tail
11) |\n"}
,{"stream_name":"stdout","time":589.001173895,"data":"| M0_recency | 400 | 2.6 (n=231) | 2.8 (n=351) | 4.7 (n=301) | 0.3 (n=341) | 1.9 (n=311) |\n"}
,{"stream_name":"stdout","time":589.001177266,"data":"| M1_flat | 50 | 10.4 (n=231) | 5.7 (n=351) | 20.3 (n=301) | 19.1 (n=341) | 7.1 (n=311) |\n"}
,{"stream_name":"stdout","time":589.001180114,"data":"| M1_flat | 100 | 16.9 (n=231) | 13.1 (n=351) | 35.5 (n=301) | 31.1 (n=341) | 12.2 (n=311) |\n"}
,{"stream_name":"stdout","time":589.00118294,"data":"| M1_flat | 200 | 23.4 (n=231) | 22.5 (n=351) | 49.5 (n=301) | 42.5 (n=341) | 19.9 (n=311) |\n"}
,{"stream_name":"stdout","time":589.00118582,"data":"| M1_flat | 400 | 39.0 (n=231) | 31.1 (n=351) | 60.5 (n=301) | 54.8 (n=341) | 32.8 (n=311) |\n"}
,{"stream_name":"stdout","time":589.001188538,"data":"| M2_navtree | 50 | 7.4 (n=231) | 8.0 (n=351) | 11.3 (n=301) | 11.1 (n=341) | 6.8 (n=311) |\n"}
,{"stream_name":"stdout","time":589.001193133,"data":"| M2_navtree | 100 | 16.9 (n=231) | 16.8 (n=351) | 25.2 (n=301) | 25.8 (n=341) | 16.4 (n=311) |\n"}
,{"stream_name":"stdout","time":589.001198394,"data":"| M2_navtree | 200 | 35.5 (n=231) | 33.3 (n=351) | 47.5 (n=301) | 46.3 (n=341) | 32.2 (n=311) |\n"}
,{"stream_name":"stdout","time":589.001203079,"data":"| M2_navtree | 400 | 48.9 (n=231) | 47.9 (n=351) | 67.4 (n=301) | 61.9 (n=341) | 43.7 (n=311) |\n"}
,{"stream_name":"stdout","time":589.001207835,"data":"\n"}
,{"stream_name":"stdout","time":589.001212191,"data":"## M2 minus baselines (paired bootstrap, points)\n"}
,{"stream_name":"stdout","time":594.872603903,"data":"| Budget | M2 - M1 (points) | 95% CI | M2 - M0 (points) | 95% CI |\n"}
,{"stream_name":"stdout","time":594.872672646,"data":"|---|---|---|---|---|\n"}
,{"stream_name":"stdout","time":594.872679206,"data":"| 50 | -3.5 | [-5.3, -1.6] | +8.9 | [+7.5, +10.2] |\n"}
,{"stream_name":"stdout","time":594.872683469,"data":"| 100 | -1.5 | [-3.8, +0.8] | +20.2 | [+18.2, +22.3] |\n"}
,{"stream_name":"stdout","time":594.872687669,"data":"| 200 | +7.2 | [+5.0, +9.6] | +38.5 | [+36.0, +41.0] |\n"}
,{"stream_name":"stdout","time":594.872691884,"data":"| 400 | +10.5 | [+8.2, +12.8] | +51.7 | [+49.1, +54.5] |\n"}
,{"stream_name":"stderr","time":600.258633326,"data":"/usr/local/lib/python3.13/dist-packages/mistune.py:435: SyntaxWarning: invalid escape sequence '\\|'\n"}
,{"stream_name":"stderr","time":600.258683333,"data":"  cells[i][c] = re.sub('\\\\\\\\\\|', '|', cell)\n"}
,{"stream_name":"stderr","time":600.598431153,"data":"/usr/local/lib/python3.13/dist-packages/nbconvert/filters/filter_links.py:36: SyntaxWarning: invalid escape sequence '\\_'\n"}
,{"stream_name":"stderr","time":600.59846848,"data":"  text = re.sub(r'_', '\\_', text) # Escape underscores in display text\n"}
,{"stream_name":"stderr","time":601.67034826,"data":"[NbConvertApp] Converting notebook __script__.ipynb to html\n"}
,{"stream_name":"stderr","time":603.139593278,"data":"[NbConvertApp] Writing 289898 bytes to __results__.html\n"}
]RESULT: RUN_OK
