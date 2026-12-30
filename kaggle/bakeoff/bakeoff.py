# ThetaTree architecture bake-off + diagnostics (research/ARCH_BAKEOFF_CONTRACT.md v1.1).
# One cell. Only the PARAMETERS block is edited. Everything is printed (no result files written
# by the cell; the workflow saves the printed log to results/).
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
SMOKE = False                                    # True: first config of each grid, 1 seed (diagnostics still run)
RUN_TESTS = True                                 # run tests/ before the experiment
RUN_BENCH = True                                 # time one fit per neural arch on cpu and on gpu
RUN_DIAG = True                                  # the 'why' diagnostics per outer fold
NEURAL = ["mlp", "transformer", "gnn"]           # stochastic: refit with every seed
SEEDS_NEURAL = [0, 1, 2, 3, 4]                   # 5 seeds (Colas et al. 2018 minimum; see contract 5b)
ARCHS = ["ridge", "mlp", "gbm", "transformer", "gnn"]
BUDGET_MINUTES = 150                             # hard stop between jobs
CACHE_DIR = "/kaggle/working/cache_bakeoff"      # resume aid only
# ----------------------------------------------------------------------------

T_START = time.time()


def out(line=""):
    print(line, flush=True)


def out_json(tag, obj):
    out(f"{tag} " + json.dumps(obj, sort_keys=True, default=str))


def elapsed_min():
    return (time.time() - T_START) / 60.0


# ---- checkout and data -----------------------------------------------------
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
from thetatree import archs, bakeoff, diagnose, evaluate, __version__  # noqa: E402
from thetatree.embed import minilm, hashing  # noqa: E402
from thetatree.locomo import FOLDS  # noqa: E402

import torch  # noqa: E402
GPU = torch.cuda.is_available()
out(f"thetatree {__version__}; numpy {np.__version__}; torch {torch.__version__}; python {sys.version.split()[0]}")
out(f"device: {'cuda ' + torch.cuda.get_device_name(0) if GPU else 'cpu only'}")
out(f"EMBEDDER={EMBEDDER} SMOKE={SMOKE} ARCHS={ARCHS} NEURAL_SEEDS={SEEDS_NEURAL} BUDGET={BUDGET_MINUTES} min")
out(f"grids (pruned, contract 4b): " + json.dumps(archs.GRIDS, sort_keys=True))

# ---- cache (resume aid) ----------------------------------------------------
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
        out(f"cache: {len(CACHE)} entries loaded from {CACHE_PATH}")
    except Exception as e:
        out(f"cache unreadable ({e}); starting clean")
        CACHE = {}


def save_cache():
    tmp = CACHE_PATH + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(clean(CACHE), fh)
    os.replace(tmp, CACHE_PATH)


def compact(res):
    """Printable subset of a fold result: no per-message radii."""
    return {
        "fold": res["fold"], "pair": res["pair"], "arch": res["arch"],
        "choice": res["choice"], "n_probes": res["n_probes"], "n_messages": res["n_messages"],
        "rho_length_heldout": res["rho_length_heldout"],
        "per_seed": [{k: p[k] for k in ("seed", "rho_heldout", "rho_train", "gap", "recall100")}
                     for p in res["per_seed"]],
    }


# ---- tests -----------------------------------------------------------------
if RUN_TESTS:
    p = subprocess.run([sys.executable, "-m", "pytest", "tests", "-q"], cwd=REPO_DIR,
                       capture_output=True, text=True)
    last = p.stdout.strip().splitlines()[-1] if p.stdout.strip() else ""
    out_json("TESTS", {"exit": p.returncode, "last_line": last})
    if p.returncode != 0:
        out(p.stdout[-3000:])
        raise SystemExit("tests failed; bake-off not run")

# ---- context ---------------------------------------------------------------
embed = minilm() if EMBEDDER == "minilm" else hashing(256)
ctx = evaluate.build_context(LOCOMO_JSON, os.path.join(REPO_DIR, "datasets", "thetatree-locomo-r-v2"), embed)
evaluate.attach_cosines(ctx)
out(f"context: {len(ctx['arr'])} conversations, {len(ctx['probes'])} probes")

# ---- device benchmark: one fit per neural arch, cpu vs gpu -------------------
BENCH_T = {}
if RUN_BENCH:
    train_bench = [s for n, p in FOLDS[1:] for s in p]
    for arch in NEURAL:
        cfg = archs.GRIDS[arch][0]
        for dev in (["cpu", "cuda"] if GPU else ["cpu"]):
            os.environ["THETATREE_DEVICE"] = dev
            t = time.time()
            archs.fit_predict(arch, cfg, ctx, train_bench, list(FOLDS[0][1]), seed=0)
            BENCH_T[(arch, dev)] = time.time() - t
            out_json("BENCH", {"arch": arch, "device": dev, "cfg": cfg, "secs": round(time.time() - t, 1)})
    os.environ.pop("THETATREE_DEVICE", None)
    # choose the device with the lower total bench time (GPU only if it is actually faster)
    tot = {}
    for dev in ("cpu", "cuda"):
        tot[dev] = sum(b for (a, d), b in BENCH_T.items() if d == dev) if BENCH_T else float("inf")
    if GPU and tot["cuda"] < tot["cpu"]:
        chosen = "cuda"
    else:
        chosen = "cpu"
        os.environ["THETATREE_DEVICE"] = "cpu"
    out_json("DEVICE_CHOICE", {"chosen": chosen, "total_secs": {k: round(v, 1) for k, v in tot.items()}})

# ---- bake-off jobs: one per arch and fold ------------------------------------
GRIDS = {k: v[:1] for k, v in archs.GRIDS.items()} if SMOKE else archs.GRIDS
FOLD_NAMES = [n for n, _ in FOLDS]
JOBS = [(a, f) for a in ARCHS for f in FOLD_NAMES]
out(f"jobs: {len(JOBS)} (one per arch and fold)")

results = {a: [] for a in ARCHS}
stopped = False
for arch, fold in JOBS:
    key = f"{arch}:{fold}"
    if key in CACHE:
        res = CACHE[key]
        out_json("RESULT_JSON", {"job": key, "status": "CACHED", **compact(res)})
    else:
        if elapsed_min() > BUDGET_MINUTES:
            out(f"[BUDGET] stop before job {key}: elapsed {elapsed_min():.1f} min > {BUDGET_MINUTES} min")
            stopped = True
            break
        if arch in NEURAL and not SMOKE:
            seeds = SEEDS_NEURAL
        else:
            seeds = [0]
        t = time.time()
        try:
            res = bakeoff.run_fold(ctx, fold, dict(FOLDS)[fold], arch, seeds, GRIDS[arch])
        except Exception:
            out(f"[JOB FAILED] {key}")
            out(traceback.format_exc()[-2000:])
            raise
        res = clean(res)
        CACHE[key] = res
        save_cache()
        out_json("RESULT_JSON", {"job": key, "status": "RAN", "secs": round(time.time() - t, 1), **compact(res)})
    results[arch].append(res)

out(f"jobs done: {sum(len(v) for v in results.values())} of {len(JOBS)}; elapsed {elapsed_min():.1f} min")

# ---- summary (arches with all folds) ------------------------------------------
complete = {a: frs for a, frs in results.items() if len(frs) == len(FOLD_NAMES)}
if "ridge" not in complete:
    out("SUMMARY skipped: ridge (the baseline) is not complete")
else:
    summ = bakeoff.summarise(ctx, complete, FOLD_NAMES)
    for arch in ARCHS:
        if arch not in summ:
            out(f"SUMMARY {arch}: incomplete (budget stop)")
            continue
        s = summ[arch]
        out_json("SUMMARY", {
            "arch": arch, "verdict": s.get("verdict"), "seeds": s["seeds"],
            "rho_mean": s["rho_mean"], "rho_sd": s["rho_sd"], "rho_per_seed": s["rho_per_seed"],
            "rho_length": s["rho_length"], "margin_over_length": s["margin_over_length"],
            "diff_vs_ridge": s.get("diff_vs_ridge"), "folds_at_least_ridge": s.get("folds_at_least_ridge"),
            "fold_rho": s["fold_rho"], "gap_mean": s["gap_mean"], "fold_gap": s["fold_gap"],
            "recall100_mean": s["recall100_mean"], "recall100_per_seed": s["recall100_per_seed"],
            "per_conv_median_per_seed": s["per_conv_median_per_seed"],
            "chosen_cfg_per_fold": s["chosen_cfg_per_fold"],
        })

# ---- diagnostics: why (per outer fold, then pooled) ---------------------------
if RUN_DIAG and "ridge" in complete:
    POOL_RADII = {}
    POOL_HELD = []
    POOL_LEN = {}
    for fold in FOLD_NAMES:
        key = f"diag:{fold}"
        held = list(dict(FOLDS)[fold])
        train = [s for n, p in FOLDS if n != fold for s in p]
        inner = [p for n, p in FOLDS if n != fold]
        if key in CACHE:
            dres, rad = CACHE[key]["diag"], CACHE[key]["radii"]
            out_json("DIAG_JSON", {"fold": fold, "status": "CACHED", "diag": dres})
        else:
            if elapsed_min() > BUDGET_MINUTES + 30:
                out(f"[BUDGET] diagnostics stop before {key}")
                break
            neural_radii = {}
            for arch in NEURAL:
                fr = next((r for r in results.get(arch, []) if r["fold"] == fold), None)
                if fr is not None:
                    neural_radii[arch] = fr["per_seed"][0]["radii"]
            t = time.time()
            dres, rad = diagnose.fold_diagnostics(ctx, train, held, inner, neural_radii=neural_radii)
            dres_c, rad_c = clean(dres), clean(rad)
            CACHE[key] = {"diag": dres_c, "radii": rad_c}
            save_cache()
            out_json("DIAG_JSON", {"fold": fold, "status": "RAN", "secs": round(time.time() - t, 1), "diag": dres_c})
            dres, rad = dres_c, rad_c
        POOL_HELD.extend(held)
        for name, rr in rad.items():
            POOL_RADII.setdefault(name, {}).update(rr)
        for arch in NEURAL:   # neural radii from the bake-off (chosen config, seed 0)
            fr = next((r for r in results.get(arch, []) if r["fold"] == fold), None)
            if fr is not None:
                POOL_RADII.setdefault(arch, {}).update(fr["per_seed"][0]["radii"])
    # pooled over the 5 held-out folds
    pooled = {}
    for name, rr in POOL_RADII.items():
        pooled[name] = diagnose.length_profile(ctx, POOL_HELD, rr)
    pooled["A2_label"] = diagnose.length_profile(ctx, POOL_HELD, {s: ctx["arr"][s]["a2"].tolist() for s in POOL_HELD})
    out_json("DIAG_POOLED_LENGTH", pooled)
    out_json("DIAG_POOLED_BINS_M3", diagnose.bin_by_length(ctx, POOL_HELD, POOL_RADII["M3_radius"]))
    out_json("DIAG_POOLED_BINS_A2", diagnose.bin_by_length(ctx, POOL_HELD, {s: ctx["arr"][s]["a2"].tolist() for s in POOL_HELD}))

out(f"STATUS {'BUDGET_STOP' if stopped else 'ALL_JOBS_COMPLETE'}; elapsed {elapsed_min():.1f} min of {BUDGET_MINUTES}")
