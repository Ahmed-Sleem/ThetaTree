# ThetaTree v4 dynamic r scorer (research/VISION_V4_SPEC.md). Run 1: MiniLM frozen. Runs on Kaggle GPU (round 7).
# Only the PARAMETERS block is edited. Everything is printed. Results are saved to /kaggle/working/results.
import json
import os
import subprocess
import sys
import tarfile
import urllib.request

# ---- PARAMETERS (the only lines to edit) -----------------------------------
REPO_URL = "https://github.com/Ahmed-Sleem/ThetaTree.git"
REF = "arena/56d9b377-thetatree"                 # branch with thetatree/dyn_* and the v3 labels
LOCAL_REPO = ""                                  # local checkout to use instead of cloning (tests only)
LOCOMO_TGZ = "https://codeload.github.com/snap-research/locomo/tar.gz/refs/heads/main"
EMBEDDER = "minilm"                              # "minilm" (real, Kaggle) or "hashing" (smoke only)
SEEDS = 5                                        # 5 seeds per neural arm (spec §7)
MAX_EPOCHS = 80                                  # ~1-2 s per epoch at n~680 on CPU
PATIENCE = 10                                    # early stop on inner dev
RUN_TESTS = True
RESULTS_DIR = "/kaggle/working/results"
# ----------------------------------------------------------------------------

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

locomo_dir = os.path.join(REPO_DIR, "data", "locomo")
if not os.path.exists(os.path.join(locomo_dir, "data", "locomo10.json")):
    os.makedirs(locomo_dir, exist_ok=True)
    tgz = "/tmp/locomo.tgz"
    urllib.request.urlretrieve(LOCOMO_TGZ, tgz)
    with tarfile.open(tgz) as tf:
        tf.extractall("/tmp/locomo_x")
    root = next(os.path.join("/tmp/locomo_x", d) for d in os.listdir("/tmp/locomo_x"))
    os.system(f"rm -rf {locomo_dir} && mv {root} {locomo_dir}")

# The labels must exist before any compute is spent.
traj = os.path.join(REPO_DIR, "datasets", "thetatree-locomo-r-v3", "trajectories")
missing = []
if os.path.isdir(traj):
    have = {f.split("_r_by_step")[0] for f in os.listdir(traj)}
else:
    have = set()
for s in ["conv-26", "conv-42", "conv-43", "conv-48", "conv-49", "conv-50", "conv-30", "conv-44",
          "conv-41", "conv-47"]:
    if s not in have:
        missing.append(s)
if missing:
    out(f"LABELS MISSING for {missing}. Nothing run. Merge the labelling branch first.")
    raise SystemExit(2)
out("labels present for all 10 conversations")

needed = [("torch", "torch"), ("transformers", "transformers")]
if EMBEDDER == "minilm":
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

if RUN_TESTS:
    p = subprocess.run([sys.executable, "-m", "pytest", "-q", "tests/test_dyn_protocol_metrics.py",
                        "tests/test_dyn_data.py", "tests/test_dyn_model.py", "tests/test_dyn_train.py",
                        "tests/test_dyn_run_smoke.py", "tests/test_dyn_encoder.py"], cwd=REPO_DIR, capture_output=True, text=True)
    out("TESTS dyn exit=%d" % p.returncode)
    out(p.stdout[-3000:])
    if p.returncode != 0:
        out(p.stderr[-3000:])
        raise SystemExit("tests failed")

os.makedirs(RESULTS_DIR, exist_ok=True)
from thetatree import dyn_run  # noqa: E402
locomo_json = os.path.join(locomo_dir, "data", "locomo10.json")
for mode in ["holdout", "cv"]:
    out(f"RUN {mode} embedder={EMBEDDER} seeds={SEEDS} max_epochs={MAX_EPOCHS}")
    dyn_run.main(["--mode", mode, "--embedder", EMBEDDER, "--seeds", str(SEEDS),
                  "--max-epochs", str(MAX_EPOCHS), "--patience", str(PATIENCE), "--locomo", locomo_json,
                  "--out", os.path.join(RESULTS_DIR, f"dyn_v4_{mode}_{EMBEDDER}.json")])
    with open(os.path.join(RESULTS_DIR, f"dyn_v4_{mode}_{EMBEDDER}.json"), encoding="utf-8") as fh:
        rep = json.load(fh)
    out("RESULT " + json.dumps({k: rep[k] for k in ["mode", "pooled_model", "pooled_controls",
                                                    "best_control", "bootstrap_diff_ci95",
                                                    "length_partial_ci95", "folds_model_beats_best_control",
                                                    "mean_overfit_gap", "pass_rule_checks",
                                                    "pass_rule_passed"] if k in rep},
                               default=float)[:20000])
out("ALL JOBS COMPLETE")
