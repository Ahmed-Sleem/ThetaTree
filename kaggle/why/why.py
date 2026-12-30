# ThetaTree 'why' follow-up (research/ARCH_BAKEOFF_CONTRACT.md v1.2). One cell; only PARAMETERS
# are edited. Recall at the same word budget for each candidate radius, lambda chosen on inner data
# only, paired bootstrap against M3 and against NavTree. Everything printed; the workflow saves the log.
import json
import os
import subprocess
import sys
import tarfile
import time
import traceback
import urllib.request

# ---- PARAMETERS (the only lines to edit) -----------------------------------
REPO_URL = "https://github.com/Ahmed-Sleem/ThetaTree.git"
REF = "arena/2d59beb7-thetatree"                 # branch, tag or commit
LOCAL_REPO = ""                                  # local checkout to use instead of cloning (tests only)
LOCOMO_TGZ = "https://codeload.github.com/snap-research/locomo/tar.gz/refs/heads/main"
EMBEDDER = "minilm"                              # "minilm" (real, Kaggle) or "hashing" (smoke only)
SMOKE = False                                    # True: 1 seed for the MLP ensemble
RUN_TESTS = True                                 # run tests/ before the experiment
MLP_SEEDS = [0, 1, 2, 3, 4]                      # MLP candidate = mean raw score over these seeds
# MLP config per outer fold = the config the bake-off chose on inner data (results/kaggle-bakeoff/latest.md)
MLP_CFG = {
    "F1": {"epochs": 100, "hidden": 128, "wd": 0.01},
    "F2": {"epochs": 30, "hidden": 128, "wd": 0.01},
    "F3": {"epochs": 100, "hidden": 128, "wd": 0.01},
    "F4": {"epochs": 100, "hidden": 32, "wd": 0.01},
    "F5": {"epochs": 100, "hidden": 128, "wd": 0.01},
}
BUDGET_MINUTES = 120                             # hard stop between folds
CACHE_DIR = "/kaggle/working/cache_why"          # resume aid only
# ----------------------------------------------------------------------------

T_START = time.time()


def out(line=""):
    print(line, flush=True)


def out_json(tag, obj):
    out(f"{tag} " + json.dumps(obj, sort_keys=True, default=str))


def elapsed_min():
    return (time.time() - T_START) / 60.0


if LOCAL_REPO:
    REPO_DIR = LOCAL_REPO
    out(f"repo: local {LOCAL_REPO}")
else:
    REPO_DIR = os.path.join("/tmp", "ThetaTree")
    if not os.path.exists(os.path.join(REPO_DIR, ".git")):
        p = subprocess.run(["git", "clone", "--depth", "1", "--branch", REF, REPO_URL, REPO_DIR],
                           capture_output=True, text=True)
        out(f"git clone {REF}: exit {p.returncode}")
        if p.returncode != 0:
            out(p.stderr)
            raise SystemExit("clone failed")
commit = subprocess.run(["git", "-C", REPO_DIR, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
out(f"commit: {commit or 'unknown'}")

locomo_dir = os.path.join(REPO_DIR, "data", "locomo")
LOCOMO_JSON = os.path.join(locomo_dir, "data", "locomo10.json")
if not os.path.exists(LOCOMO_JSON):
    os.makedirs(locomo_dir, exist_ok=True)
    tgz = "/tmp/locomo.tgz"
    urllib.request.urlretrieve(LOCOMO_TGZ, tgz)
    with tarfile.open(tgz) as tf:
        tf.extractall("/tmp/locomo_extract")
    root = next(os.path.join("/tmp/locomo_extract", d) for d in os.listdir("/tmp/locomo_extract"))
    os.system(f"rm -rf {locomo_dir} && mv {root} {locomo_dir}")
out(f"LoCoMo file present: {os.path.exists(LOCOMO_JSON)}")

if EMBEDDER == "minilm":
    try:
        import sentence_transformers  # noqa: F401
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "sentence-transformers"], check=True)

sys.path.insert(0, REPO_DIR)
import numpy as np  # noqa: E402
import torch  # noqa: E402
from thetatree import diagnose, evaluate, m3, __version__  # noqa: E402
from thetatree.embed import minilm, hashing  # noqa: E402
from thetatree.locomo import FOLDS  # noqa: E402

out(f"thetatree {__version__}; numpy {np.__version__}; torch {torch.__version__}; "
    f"device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'cpu'}")
out(f"EMBEDDER={EMBEDDER} SMOKE={SMOKE} MLP_SEEDS={MLP_SEEDS} BUDGET={BUDGET_MINUTES} min")

os.makedirs(CACHE_DIR, exist_ok=True)
CACHE_PATH = os.path.join(CACHE_DIR, "checkpoint.json")


def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, float) and o != o:
        return None
    return o


CACHE = {}
if os.path.exists(CACHE_PATH):
    try:
        with open(CACHE_PATH) as fh:
            CACHE = json.load(fh)
        out(f"cache: {len(CACHE)} entries loaded")
    except Exception as e:
        out(f"cache unreadable ({e}); starting clean")
        CACHE = {}


def save_cache():
    tmp = CACHE_PATH + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(clean(CACHE), fh)
    os.replace(tmp, CACHE_PATH)


if RUN_TESTS:
    p = subprocess.run([sys.executable, "-m", "pytest", "tests", "-q"], cwd=REPO_DIR,
                       capture_output=True, text=True)
    last = p.stdout.strip().splitlines()[-1] if p.stdout.strip() else ""
    out_json("TESTS", {"exit": p.returncode, "last_line": last})
    if p.returncode != 0:
        out(p.stdout[-3000:])
        raise SystemExit("tests failed; follow-up not run")

embed = minilm() if EMBEDDER == "minilm" else hashing(256)
ctx = evaluate.build_context(LOCOMO_JSON, os.path.join(REPO_DIR, "datasets", "thetatree-locomo-r-v2"), embed)
evaluate.attach_cosines(ctx)
out(f"context: {len(ctx['arr'])} conversations, {len(ctx['probes'])} probes")

FOLD_NAMES = [n for n, _ in FOLDS]
seeds = [0] if SMOKE else MLP_SEEDS
RES = {}
for fold in FOLD_NAMES:
    key = f"why:{fold}"
    if key in CACHE:
        RES[fold] = CACHE[key]
        out_json("WHY_FOLD", {"fold": fold, "status": "CACHED", "lambda": RES[fold]["lambda"]})
        continue
    if elapsed_min() > BUDGET_MINUTES:
        out(f"[BUDGET] stop before {key}: elapsed {elapsed_min():.1f} min")
        break
    held = list(dict(FOLDS)[fold])
    train = [s for n, p in FOLDS if n != fold for s in p]
    inner = [p for n, p in FOLDS if n != fold]
    t = time.time()
    try:
        r = diagnose.followup_fold(ctx, fold, held, train, inner, MLP_CFG[fold], seeds)
    except Exception:
        out(f"[JOB FAILED] {key}")
        out(traceback.format_exc()[-2000:])
        raise
    r = clean(r)
    CACHE[key] = r
    save_cache()
    RES[fold] = r
    out_json("WHY_FOLD", {"fold": fold, "status": "RAN", "secs": round(time.time() - t, 1),
                          "alpha": r["alpha"], "balance": r["balance"], "lambda": r["lambda"],
                          "inner_lambda_scores": r["inner_lambda_scores"]})

# ---- pooled over the folds that finished ------------------------------------
done = [f for f in FOLD_NAMES if f in RES]
out(f"folds done: {done}")
CANDS = ["M3_ridge", "MLP", "residual", "length", "M1_flat", "M2_navtree"]
BUDG = ["50", "100", "200", "400"]
pool_hits = {c: {B: [] for B in BUDG} for c in CANDS}
pool_probe_ids = []
pool_held = []
pool_radii = {c: {} for c in ["M3_ridge", "MLP", "residual", "length"]}
for f in done:
    r = RES[f]
    pool_probe_ids += r["probe_ids"]
    pool_held += r["held"]
    for c in CANDS:
        for B in BUDG:
            pool_hits[c][B] += [float(x) for x in r["hits"][c][B]]
    for c in pool_radii:
        pool_radii[c].update(r["radii"][c])

summary = {}
for B in BUDG:
    rows = {}
    for c in CANDS:
        h = pool_hits[c][B]
        rows[c] = round(100 * sum(h) / len(h), 2) if h else None
    diffs = {}
    for c in CANDS:
        if c == "M3_ridge":
            continue
        d_m3 = diagnose.paired_bootstrap(pool_hits[c][B], pool_hits["M3_ridge"][B])
        d_nav = diagnose.paired_bootstrap(pool_hits[c][B], pool_hits["M2_navtree"][B])
        diffs[c] = {"vs_M3_points": [round(100 * d_m3["diff"], 2), [round(100 * x, 2) for x in d_m3["ci"]]],
                    "vs_NavTree_points": [round(100 * d_nav["diff"], 2), [round(100 * x, 2) for x in d_nav["ci"]]]}
    summary[B] = {"recall_pct_pooled": rows, "paired_diffs": diffs}
    out_json("RECALL_BUDGET", {"budget": int(B), "recall_pct_pooled": rows, "paired_diffs": diffs,
                               "n_probes": len(pool_hits["M3_ridge"][B])})

# per fold recall at B=100 and B=200 (to see fold-to-fold stability)
for B in ["100", "200"]:
    for c in CANDS:
        per = []
        pos = 0
        for f in done:
            n = len(RES[f]["probe_ids"])
            h = pool_hits[c][B][pos:pos + n]
            pos += n
            per.append(round(100 * sum(h) / max(1, len(h)), 2))
        out_json("RECALL_PER_FOLD", {"budget": int(B), "cand": c, "per_fold_pct": per})

# chosen lambda per fold
for f in done:
    out_json("LAMBDA_CHOSEN", {"fold": f, "lambda": RES[f]["lambda"], "alpha": RES[f]["alpha"],
                               "balance": RES[f]["balance"]})

# length dependence of each radius, pooled over held-out conversations
for c in pool_radii:
    if pool_radii[c]:
        out_json("LENGTH_PROFILE", {"cand": c, **{k: v for k, v in diagnose.length_profile(ctx, pool_held, pool_radii[c]).items()}})
out_json("LENGTH_PROFILE", {"cand": "A2_label", **diagnose.length_profile(
    ctx, pool_held, {s: ctx["arr"][s]["a2"].tolist() for s in pool_held})})

# is the evidence message short? percentile of its word count inside its conversation
probe_idx_all = m3.probes_of(ctx, pool_held)
out_json("EVIDENCE_WORDS", diagnose.evidence_percentiles(
    ctx, probe_idx_all, {s: ctx["arr"][s]["words"] for s in pool_held}))
out_json("EVIDENCE_A2", diagnose.evidence_percentiles(
    ctx, probe_idx_all, {s: ctx["arr"][s]["a2"].tolist() for s in pool_held}))

out(f"STATUS {'ALL_FOLDS_DONE' if len(done) == len(FOLD_NAMES) else 'PARTIAL'}; elapsed {elapsed_min():.1f} min")
