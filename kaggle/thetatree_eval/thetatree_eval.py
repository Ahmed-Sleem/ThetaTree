# ThetaTree Kaggle cell. Edit only the PARAMETERS block; everything else is fixed.
# Clones the public repo, runs the package tests, prints and saves the results.
import os
import subprocess
import sys

# ---- PARAMETERS (the only lines to edit) -----------------------------------
REPO_URL = "https://github.com/Ahmed-Sleem/ThetaTree.git"
REF = "arena/2d59beb7-thetatree"   # branch, tag or commit to test
RUN_TESTS = True                   # pytest over tests/
PYTEST_ARGS = ["-q"]               # extra pytest flags
OUT_DIR = "/kaggle/working"        # where results are saved
# ----------------------------------------------------------------------------

REPO_DIR = os.path.join("/tmp", "ThetaTree")   # clone outside the output folder
results = []


def run(cmd, cwd=None):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr)


code, log = run(["git", "clone", "--depth", "1", "--branch", REF, REPO_URL, REPO_DIR])
results.append(f"git clone {REF}: exit {code}")
if code != 0:
    print(log)
    raise SystemExit("clone failed")

sys.path.insert(0, REPO_DIR)
import thetatree  # noqa: E402  (imported from the cloned repo)
from thetatree import ThetaTreeMemory, causal_radius, select_by_budget  # noqa: E402

results.append(f"thetatree {thetatree.__version__} from {thetatree.__file__}")

if RUN_TESTS:
    code, log = run([sys.executable, "-m", "pytest", "tests", *PYTEST_ARGS], cwd=REPO_DIR)
    results.append(f"pytest: exit {code}")
    results.append(log)
    print(log)

# Smoke check of the public API on a tiny conversation (not a result).
r = causal_radius([1] * 12, [float(i % 4) for i in range(12)], m0=10)
results.append(f"smoke causal_radius len={len(r)} first={r[0]} last={r[-1]:.3f}")
mem = ThetaTreeMemory(m0=2)
mem.add("a", 1, "one two", raw=0.0, vector=[1.0, 0.0])
mem.add("b", 1, "three", raw=1.0, vector=[0.0, 1.0])
results.append(f"smoke retrieve={mem.retrieve([0.0, 1.0], budget_words=3, lam=0.0)}")

summary = "\n".join(results)
print(summary)
os.makedirs(OUT_DIR, exist_ok=True)
with open(os.path.join(OUT_DIR, "results.txt"), "w") as fh:
    fh.write(summary + "\n")
