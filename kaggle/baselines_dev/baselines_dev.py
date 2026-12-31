# ThetaTree baselines on LoCoMo, grouped folds. Edit only the PARAMETERS block.
# Runs M0 (recency), M1 (flat similarity, MiniLM) and M2 (NavTree) on the five
# grouped folds. Prints and saves the tables. No fitted parameters.
import os
import subprocess
import sys
import tarfile
import urllib.request

# ---- PARAMETERS (the only lines to edit) -----------------------------------
REPO_URL = "https://github.com/Ahmed-Sleem/ThetaTree.git"
REF = "arena/2d59beb7-thetatree"                 # branch, tag or commit
LOCOMO_TGZ = "https://codeload.github.com/snap-research/locomo/tar.gz/refs/heads/main"
EMBEDDER = "minilm"                              # "minilm" (real) or "hashing" (smoke only)
BUDGETS = [50, 100, 200, 400]                    # words (D28)
OUT_DIR = "/kaggle/working"
# ----------------------------------------------------------------------------

REPO_DIR = os.path.join("/tmp", "ThetaTree")
lines = []


def say(text=""):
    print(text, flush=True)
    lines.append(text)


def run(cmd, cwd=None):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


code, log = run(["git", "clone", "--depth", "1", "--branch", REF, REPO_URL, REPO_DIR])
say(f"git clone {REF}: exit {code}")
if code != 0:
    print(log)
    raise SystemExit("clone failed")

# LoCoMo text (CC BY-NC 4.0): fetched at run time, not stored in the repo.
locomo_dir = os.path.join(REPO_DIR, "data", "locomo")
os.makedirs(locomo_dir, exist_ok=True)
tgz = "/tmp/locomo.tgz"
urllib.request.urlretrieve(LOCOMO_TGZ, tgz)
with tarfile.open(tgz) as tf:
    tf.extractall("/tmp/locomo_x")
root = next(os.path.join("/tmp/locomo_x", d) for d in os.listdir("/tmp/locomo_x"))
os.system(f"rm -rf {locomo_dir} && mv {root} {locomo_dir}")
say(f"LoCoMo fetched: {os.path.exists(os.path.join(locomo_dir, 'data', 'locomo10.json'))}")

if EMBEDDER == "minilm":
    try:
        import sentence_transformers  # noqa: F401
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "sentence-transformers"], check=True)

code, log = run([sys.executable, "-m", "pytest", "tests", "-q"], cwd=REPO_DIR)
say(f"pytest: exit {code}")
say(log.strip().splitlines()[-1] if log.strip() else "pytest: no output")

sys.path.insert(0, REPO_DIR)
from thetatree import evaluate  # noqa: E402
from thetatree.embed import minilm, hashing  # noqa: E402

embed = minilm() if EMBEDDER == "minilm" else hashing(256)
ctx = evaluate.build_context(os.path.join(locomo_dir, "data", "locomo10.json"),
                             os.path.join(REPO_DIR, "datasets", "thetatree-locomo-r-v2"), embed)
say(f"embedder: {ctx['embedder']}")
say(f"answerable probes: {len(ctx['probes'])} (adversarial and no-evidence excluded)")

results = evaluate.run_all(ctx, budgets=BUDGETS)
summary, _ = evaluate.summarise(results, budgets=BUDGETS)
say("")
say("## Recall (pooled over the five grouped folds, %)")
say(summary)
say("")
say("## Per fold (Recall@B, %)")
say(evaluate.per_fold(results, budgets=BUDGETS))
say("")
say("## M2 minus baselines (paired bootstrap, points)")
say(evaluate.paired_table(results, budgets=BUDGETS))

os.makedirs(OUT_DIR, exist_ok=True)
with open(os.path.join(OUT_DIR, "results.txt"), "w") as fh:
    fh.write("\n".join(lines) + "\n")
