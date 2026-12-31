# Kaggle eval run (workflow run 52665065853)
## status lines
02:43:18 a7medsleem/thetatree-eval has status "KernelWorkerStatus.QUEUED"
02:43:49 a7medsleem/thetatree-eval has status "KernelWorkerStatus.COMPLETE"
## output files
total 16
drwxr-xr-x  2 runner runner 4096 Dec 30 02:43 .
drwxr-xr-x 14 runner runner 4096 Dec 30 02:43 ..
-rw-r--r--  1 runner runner  290 Dec 30 02:43 results.txt
-rw-r--r--  1 runner runner 1825 Dec 30 02:43 thetatree-eval.log
### out/results.txt
git clone arena/2d59beb7-thetatree: exit 0
thetatree 0.1.0 from /tmp/ThetaTree/thetatree/__init__.py
pytest: exit 0
.................................                                        [100%]
33 passed in 2.63s

smoke causal_radius len=12 first=0.5 last=0.822
smoke retrieve=['b', 'a']

### out/thetatree-eval.log
[{"stream_name":"stdout","time":11.58162891,"data":".................................                                        [100%]\n"}
,{"stream_name":"stdout","time":11.581744919,"data":"33 passed in 2.63s\n"}
,{"stream_name":"stdout","time":11.581752844,"data":"\n"}
,{"stream_name":"stdout","time":11.581766993,"data":"git clone arena/2d59beb7-thetatree: exit 0\n"}
,{"stream_name":"stdout","time":11.581771717,"data":"thetatree 0.1.0 from /tmp/ThetaTree/thetatree/__init__.py\n"}
,{"stream_name":"stdout","time":11.581776014999999,"data":"pytest: exit 0\n"}
,{"stream_name":"stdout","time":11.58178045,"data":".................................                                        [100%]\n"}
,{"stream_name":"stdout","time":11.581785092,"data":"33 passed in 2.63s\n"}
,{"stream_name":"stdout","time":11.581789569,"data":"\n"}
,{"stream_name":"stdout","time":11.581793783,"data":"smoke causal_radius len=12 first=0.5 last=0.822\n"}
,{"stream_name":"stdout","time":11.581798153,"data":"smoke retrieve=['b', 'a']\n"}
,{"stream_name":"stderr","time":14.429675965,"data":"/usr/local/lib/python3.13/dist-packages/mistune.py:435: SyntaxWarning: invalid escape sequence '\\|'\n"}
,{"stream_name":"stderr","time":14.429722573,"data":"  cells[i][c] = re.sub('\\\\\\\\\\|', '|', cell)\n"}
,{"stream_name":"stderr","time":14.809305138,"data":"/usr/local/lib/python3.13/dist-packages/nbconvert/filters/filter_links.py:36: SyntaxWarning: invalid escape sequence '\\_'\n"}
,{"stream_name":"stderr","time":14.809337691,"data":"  text = re.sub(r'_', '\\_', text) # Escape underscores in display text\n"}
,{"stream_name":"stderr","time":15.855263135,"data":"[NbConvertApp] Converting notebook __script__.ipynb to html\n"}
,{"stream_name":"stderr","time":17.345790907,"data":"[NbConvertApp] Writing 284563 bytes to __results__.html\n"}
]
RESULT: TESTS_PASSED
