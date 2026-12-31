# ThetaTree v4 scorer (research/VISION_V4_SPEC.md; locked model: causal re-run attention, D63).
# Runs on Kaggle GPU. Only the PARAMETERS block is edited (the workflow sets SMOKE_DUMMY for smoke runs).
# SMOKE_DUMMY = True: no labels needed. Builds a small dummy dataset in /tmp, runs the GPU tests and the
#                     full pipeline (holdout and CV) with the hashing embedder. Numbers are NOT results.
# SMOKE_DUMMY = False: real run on the labels on the branch (stops first if any label file is missing).
import json
import os
import subprocess
import sys
import tarfile
import urllib.request

# ---- PARAMETERS (the only lines to edit) -----------------------------------
SMOKE_DUMMY = True
REPO_URL = "https://github.com/Ahmed-Sleem/ThetaTree.git"
REF = "arena/56d9b377-thetatree"                 # branch with thetatree/dyn_* and the scripts
LOCAL_REPO = ""                                  # local checkout to use instead of cloning (tests only)
LOCOMO_TGZ = "https://codeload.github.com/snap-research/locomo/tar.gz/refs/heads/main"
EMBEDDER = "minilm"                              # real run: "minilm"; smoke always uses "hashing"
SEEDS = 5                                        # 5 seeds per model (spec §7)
MAX_EPOCHS = 80                                  # budget: ~1-2 s per epoch at n~680 on CPU, less on GPU
PATIENCE = 10                                    # early stop on inner dev
RESULTS_DIR = "/kaggle/working/results"
# ----------------------------------------------------------------------------

LABEL_SAMPLES = ["conv-26", "conv-42", "conv-43", "conv-48", "conv-49", "conv-50", "conv-30", "conv-44",
                 "conv-41", "conv-47"]


def out(line=""):
    print(line, flush=True)


if LOCAL_REPO:
    REPO_DIR = LOCAL_REPO
else:
    REPO_DIR = os.path.join("/tmp", "ThetaTree")
    p = subprocess.run(["git", "clone", "--depth", "1", "--branch", REF, REPO_URL, REPO_DIR],
                       capture_output=True, text=True)
    out(f"git clone {REF}: exit {p.returncode}")
    if p.returncode != 0:
        out(p.stderr)
        raise SystemExit("clone failed")
out("commit: " + subprocess.run(["git", "-C", REPO_DIR, "rev-parse", "HEAD"],
                                capture_output=True, text=True).stdout.strip())
out(f"MODE: {'SMOKE (dummy data, hashing embedder)' if SMOKE_DUMMY else 'REAL RUN'}")

needed = [("torch", "torch"), ("transformers", "transformers")]
if EMBEDDER == "minilm" and not SMOKE_DUMMY:
    needed.append(("sentence_transformers", "sentence-transformers"))
for module, pip_name in needed:
    try:
        __import__(module)
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", pip_name], check=False)

sys.path.insert(0, REPO_DIR)
os.chdir(REPO_DIR)
import numpy as np  # noqa: E402
import torch  # noqa: E402
out(f"numpy {np.__version__} torch {torch.__version__} python {sys.version.split()[0]}")
out(f"cuda available: {torch.cuda.is_available()}" + (f" device: {torch.cuda.get_device_name(0)}"
                                                      if torch.cuda.is_available() else ""))
if not torch.cuda.is_available():
    out("WARNING: no GPU visible. The GPU tests will be skipped and the run is CPU only.")

locomo_json = None
if SMOKE_DUMMY:
    root = "/tmp/dummy_v4"
    sys.path.insert(0, os.path.join(REPO_DIR, "tests"))
    import _dyn_fixture as F  # noqa: E402
    F.build(root)
    locomo_json = os.path.join(root, "data", "locomo", "data", "locomo10.json")
    out(f"dummy data built in {root} (10 conversations, small)")
    embedder, seeds, max_epochs, patience = "hashing", 2, 3, 2
else:
    root = REPO_DIR
    locomo_dir = os.path.join(REPO_DIR, "data", "locomo")
    if not os.path.exists(os.path.join(locomo_dir, "data", "locomo10.json")):
        os.makedirs(locomo_dir, exist_ok=True)
        tgz = "/tmp/locomo.tgz"
        urllib.request.urlretrieve(LOCOMO_TGZ, tgz)
        with tarfile.open(tgz) as tf:
            tf.extractall("/tmp/locomo_x")
        src = next(os.path.join("/tmp/locomo_x", d) for d in os.listdir("/tmp/locomo_x"))
        os.system(f"rm -rf {locomo_dir} && mv {src} {locomo_dir}")
    locomo_json = os.path.join(locomo_dir, "data", "locomo10.json")
    traj = os.path.join(REPO_DIR, "datasets", "thetatree-locomo-r-v4", "trajectories")
    have = {f.split("_r_by_step")[0] for f in os.listdir(traj)} if os.path.isdir(traj) else set()
    missing = [s for s in LABEL_SAMPLES if s not in have]
    if missing:
        out(f"LABELS MISSING for {missing}. Nothing run.")
        raise SystemExit(2)
    out("labels present for all 10 conversations")
    embedder, seeds, max_epochs, patience = EMBEDDER, SEEDS, MAX_EPOCHS, PATIENCE

p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-rs", "tests/test_dyn_protocol_metrics.py",
                    "tests/test_dyn_data.py", "tests/test_dyn_model.py", "tests/test_dyn_train.py",
                    "tests/test_dyn_run_smoke.py", "tests/test_dyn_encoder.py", "tests/test_dyn_gpu.py",
                    "tests/test_check_r_v4.py"], cwd=REPO_DIR, capture_output=True, text=True)
out("TESTS exit=%d" % p.returncode)
out(p.stdout[-4000:])
if p.returncode != 0:
    out(p.stderr[-3000:])
    raise SystemExit("tests failed")

os.makedirs(RESULTS_DIR, exist_ok=True)
from thetatree import dyn_run  # noqa: E402
for mode in ["holdout", "cv"]:
    out(f"RUN {mode} embedder={embedder} seeds={seeds} max_epochs={max_epochs} root={root}")
    rpath = os.path.join(RESULTS_DIR, f"dyn_v4_{mode}_{'smoke' if SMOKE_DUMMY else 'real'}.json")
    dyn_run.main(["--root", root, "--locomo", locomo_json, "--mode", mode, "--embedder", embedder,
                  "--seeds", str(seeds), "--max-epochs", str(max_epochs), "--patience", str(patience),
                  "--out", rpath])
    with open(rpath, encoding="utf-8") as fh:
        rep = json.load(fh)
    out("RESULT " + json.dumps({k: rep[k] for k in ["mode", "pooled_model", "best_control",
                                                    "bootstrap_diff_ci95", "pass_rule_passed"]
                                if k in rep}, default=float)[:6000])
out("ALL JOBS COMPLETE")
