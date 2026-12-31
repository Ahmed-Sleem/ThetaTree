# Kaggle GPU smoke run (workflow run 52407240390)
## status lines
23:20:26 a7medsleem/thetatree-gpu-smoke has status "KernelWorkerStatus.QUEUED"
23:20:57 a7medsleem/thetatree-gpu-smoke has status "KernelWorkerStatus.RUNNING"
23:21:27 a7medsleem/thetatree-gpu-smoke has status "KernelWorkerStatus.COMPLETE"
## output files
total 16
drwxr-xr-x  2 runner runner 4096 Dec 28 23:21 .
drwxr-xr-x 12 runner runner 4096 Dec 28 23:21 ..
-rw-r--r--  1 runner runner 4613 Dec 28 23:21 thetatree-gpu-smoke.log
### out/thetatree-gpu-smoke.log
[{"stream_name":"stdout","time":1.7991372970000001,"data":"python 3.13.16\n"}
,{"stream_name":"stdout","time":1.832259304,"data":"Mon Dec 28 23:20:31 2026       \n"}
,{"stream_name":"stdout","time":1.832284864,"data":"+-----------------------------------------------------------------------------------------+\n"}
,{"stream_name":"stdout","time":1.832289563,"data":"| NVIDIA-SMI 580.178.04             Driver Version: 580.178.04     CUDA Version: 13.0     |\n"}
,{"stream_name":"stdout","time":1.8322949099999999,"data":"+-----------------------------------------+------------------------+----------------------+\n"}
,{"stream_name":"stdout","time":1.832302181,"data":"| GPU  Name                 Persistence-M | Bus-Id          Disp.A | Volatile Uncorr. ECC |\n"}
,{"stream_name":"stdout","time":1.832304756,"data":"| Fan  Temp   Perf          Pwr:Usage/Cap |           Memory-Usage | GPU-Util  Compute M. |\n"}
,{"stream_name":"stdout","time":1.83230714,"data":"|                                         |                        |               MIG M. |\n"}
,{"stream_name":"stdout","time":1.8323095980000002,"data":"|=========================================+========================+======================|\n"}
,{"stream_name":"stdout","time":1.921623525,"data":"|   0  Tesla T4                       Off |   00000000:00:04.0 Off |                    0 |\n"}
,{"stream_name":"stdout","time":1.9216427120000001,"data":"| N/A   51C    P8             11W /   70W |       0MiB /  15360MiB |      0%      Default |\n"}
,{"stream_name":"stdout","time":1.9216462349999999,"data":"|                                         |                        |                  N/A |\n"}
,{"stream_name":"stdout","time":1.921648862,"data":"+-----------------------------------------+------------------------+----------------------+\n"}
,{"stream_name":"stdout","time":1.921651392,"data":"|   1  Tesla T4                       Off |   00000000:00:05.0 Off |                    0 |\n"}
,{"stream_name":"stdout","time":1.921653724,"data":"| N/A   57C    P8             14W /   70W |       0MiB /  15360MiB |      0%      Default |\n"}
,{"stream_name":"stdout","time":1.921656015,"data":"|                                         |                        |                  N/A |\n"}
,{"stream_name":"stdout","time":1.921658302,"data":"+-----------------------------------------+------------------------+----------------------+\n"}
,{"stream_name":"stdout","time":1.922328229,"data":"\n"}
,{"stream_name":"stdout","time":1.922338602,"data":"+-----------------------------------------------------------------------------------------+\n"}
,{"stream_name":"stdout","time":1.92234247,"data":"| Processes:                                                                              |\n"}
,{"stream_name":"stdout","time":1.922346,"data":"|  GPU   GI   CI              PID   Type   Process name                        GPU Memory |\n"}
,{"stream_name":"stdout","time":1.9223511869999999,"data":"|        ID   ID                                                               Usage      |\n"}
,{"stream_name":"stdout","time":1.922358491,"data":"|=========================================================================================|\n"}
,{"stream_name":"stdout","time":1.9238708340000001,"data":"|  No running processes found                                                             |\n"}
,{"stream_name":"stdout","time":1.923884926,"data":"+-----------------------------------------------------------------------------------------+\n"}
,{"stream_name":"stdout","time":17.701941412,"data":"torch 2.11.0+cu130 cuda True\n"}
,{"stream_name":"stdout","time":17.743359516,"data":"gpu Tesla T4\n"}
,{"stream_name":"stdout","time":18.34667449,"data":"matmul ok True\n"}
,{"stream_name":"stdout","time":18.346716186,"data":"SMOKE_OK\n"}
,{"stream_name":"stderr","time":26.931680244,"data":"/usr/local/lib/python3.13/dist-packages/mistune.py:435: SyntaxWarning: invalid escape sequence '\\|'\n"}
,{"stream_name":"stderr","time":26.931711784,"data":"  cells[i][c] = re.sub('\\\\\\\\\\|', '|', cell)\n"}
,{"stream_name":"stderr","time":27.364283826,"data":"/usr/local/lib/python3.13/dist-packages/nbconvert/filters/filter_links.py:36: SyntaxWarning: invalid escape sequence '\\_'\n"}
,{"stream_name":"stderr","time":27.364316611,"data":"  text = re.sub(r'_', '\\_', text) # Escape underscores in display text\n"}
,{"stream_name":"stderr","time":28.319365168,"data":"[NbConvertApp] Converting notebook __script__.ipynb to html\n"}
,{"stream_name":"stderr","time":29.792982616,"data":"[NbConvertApp] Writing 276307 bytes to __results__.html\n"}
]
RESULT: SMOKE_OK
