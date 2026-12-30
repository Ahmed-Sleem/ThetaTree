# ThetaTree main run: tests, baselines (M0-M2), M3 with controls, grouped CV, statistics.
# One cell. Only the PARAMETERS block is edited. Everything is printed (no plots).
import hashlib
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
SMOKE = False                                    # True: tiny grid, 50 bootstrap resamples, all code paths
RUN_TESTS = True                                 # run tests/ before the experiment
BUDGET_MINUTES = 100                             # hard stop between jobs (rules section 3)
OUT_DIR = "/kaggle/working"
CACHE_DIR = "/kaggle/working/cache"              # resume aid only (rules section 4)
# ----------------------------------------------------------------------------

T_START = time.time()
PRINTED = []
JOB_ORDER = (["tests"] if RUN_TESTS else []) + ["baselines"] + [f"fold:{n}" for n in ["F1", "F2", "F3", "F4", "F5"]]


def out(line=""):
    print(line, flush=True)
    PRINTED.append(line)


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
    p = subprocess.run(["git", "clone", "--depth", "1", "--branch", REF, REPO_URL, REPO_DIR],
                       capture_output=True, text=True)
    out(f"git clone {REF}: exit {p.returncode}")
    if p.returncode != 0:
        out(p.stderr)
        raise SystemExit("clone failed")
commit = subprocess.run(["git", "-C", REPO_DIR, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
out(f"commit: {commit or 'unknown'}")

locomo_dir = os.path.join(REPO_DIR, "data", "locomo")
if not os.path.exists(os.path.join(locomo_dir, "data", "locomo10.json")):
    os.makedirs(locomo_dir, exist_ok=True)
    tgz = "/tmp/locomo.tgz"
    urllib.request.urlretrieve(LOCOMO_TGZ, tgz)
    with tarfile.open(tgz) as tf:
        tf.extractall("/tmp/locomo_x")
    root = next(os.path.join("/tmp/locomo_x", d) for d in os.listdir("/tmp/locomo_x"))
    os.system(f"rm -rf {locomo_dir} && mv {root} {locomo_dir}")
LOCOMO_JSON = os.path.join(locomo_dir, "data", "locomo10.json")
out(f"LoCoMo file present: {os.path.exists(LOCOMO_JSON)}")

if EMBEDDER == "minilm":
    try:
        import sentence_transformers  # noqa: F401
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "sentence-transformers"], check=True)

sys.path.insert(0, REPO_DIR)
import numpy as np  # noqa: E402
from thetatree import analysis, evaluate, m3, main_run, __version__  # noqa: E402
from thetatree.embed import minilm, hashing  # noqa: E402
from thetatree.locomo import FOLDS  # noqa: E402

out(f"thetatree {__version__} from {os.path.join(REPO_DIR, 'thetatree')}")
out(f"numpy {np.__version__} python {sys.version.split()[0]}")

if SMOKE:
    m3.ALPHAS = [100.0]
    m3.BALANCES = [False, True]
    m3.LAMBDAS = [0.0, 0.3]
    analysis.N_BOOT = 50
    out("MODE: SMOKE (tiny grid, 50 bootstrap resamples). Numbers are not results.")
out(f"grid: alphas={m3.ALPHAS} balances={m3.BALANCES} lambdas={m3.LAMBDAS} "
    f"bootstrap={analysis.N_BOOT} budgets={analysis.BUDGETS}")

# ---- cache (resume) --------------------------------------------------------
os.makedirs(CACHE_DIR, exist_ok=True)
CACHE_PATH = os.path.join(CACHE_DIR, "checkpoint.json")
cache_key_base = f"{commit}|{EMBEDDER}|smoke={SMOKE}"
cache = {}
if os.path.exists(CACHE_PATH):
    try:
        with open(CACHE_PATH) as fh:
            loaded = json.load(fh)
        cache = loaded if loaded.get("_base") == cache_key_base else {}
        out(f"cache loaded: {len(cache) - 1 if cache else 0} jobs (matching commit/embedder/mode)"
            if cache else "cache: present but for another commit/embedder/mode, starting fresh")
    except Exception as exc:  # corrupt cache: warn, start fresh (rules 4.6)
        out(f"cache unreadable ({exc!r}); starting fresh")
        cache = {}
cache["_base"] = cache_key_base


def _plain(o):
    """numpy scalars -> Python numbers (json cannot write them directly)."""
    if hasattr(o, "item"):
        return o.item()
    if isinstance(o, (set, tuple)):
        return list(o)
    raise TypeError(f"not serialisable: {type(o)}")


def save_cache():
    tmp = CACHE_PATH + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(cache, fh, default=_plain)
    os.replace(tmp, CACHE_PATH)


def fix_fold(fo):
    """JSON turns integer budget keys into strings; restore them after a resume."""
    if fo is not None:
        fo["probe_rows"] = {m: {int(B): v for B, v in by.items()} for m, by in fo["probe_rows"].items()}
    return fo


def run_job(key, fn, summarise):
    """Run one job unless it is cached. Errors are recorded and the queue continues."""
    if key in cache:
        res = cache[key]
        if key.startswith("fold:"):
            res = fix_fold(res)
        out_json("RESULT_JSON", {"job": key, "status": "CACHED", **summarise(res)})
        return res
    if elapsed_min() > BUDGET_MINUTES:
        out(f"[BUDGET] stop before job {key}: elapsed {elapsed_min():.1f} min > {BUDGET_MINUTES} min")
        return None
    t0 = time.time()
    try:
        res = fn()
        cache[key] = res
        save_cache()
        out_json("RESULT_JSON", {"job": key, "status": "OK", "seconds": round(time.time() - t0, 1),
                                 **summarise(res)})
        return fix_fold(res) if key.startswith("fold:") else res
    except Exception as exc:
        tb = traceback.format_exc().strip().splitlines()[-6:]
        out_json("RESULT_JSON", {"job": key, "status": "ERROR", "error": repr(exc), "traceback_tail": tb})
        return None


# ---- jobs ------------------------------------------------------------------
def job_tests():
    p = subprocess.run([sys.executable, "-m", "pytest", "tests", "-q"], cwd=REPO_DIR,
                       capture_output=True, text=True)
    last = p.stdout.strip().splitlines()[-1] if p.stdout.strip() else ""
    return {"exit": p.returncode, "last_line": last, "log_tail": p.stdout[-1500:]}


def summ_tests(r):
    return {"exit": r["exit"], "last_line": r["last_line"]}


def emb_fn():
    return minilm() if EMBEDDER == "minilm" else hashing(256)


ctx = None
if RUN_TESTS:
    run_job("tests", job_tests, summ_tests)

embed = emb_fn()
out(f"embedder: {getattr(embed, 'name', '?')}")
ctx = evaluate.build_context(LOCOMO_JSON, os.path.join(REPO_DIR, "datasets", "thetatree-locomo-r-v2"), embed)
evaluate.attach_cosines(ctx)
out(f"answerable probes: {len(ctx['probes'])} (adversarial and no-evidence excluded)")
out(f"messages: {sum(len(a['a2']) for a in ctx['arr'].values())} in {len(ctx['arr'])} conversations")


def job_baselines():
    rows = evaluate.run_all(ctx)
    return {f"{m}|{b}": [[r["any"], r["all"]] for r in v] for (m, b), v in rows.items()}


def summ_baselines(r):
    return {"methods": sorted({k.split('|')[0] for k in r})}


def job_fold(name, pair):
    def fn():
        fo = m3.run_fold(ctx, name, pair, None)
        return fo
    return fn


def summ_fold(fo):
    return {"fold": fo["fold"], "pair": fo["pair"], "m3_choice": {k: fo["m3_choice"][k] for k in
            ["alpha", "balance", "lam", "inner_recall100"]},
            "control_lams": {k: v["lam"] for k, v in fo["control_choice"].items()},
            "heldout_messages": len(fo["messages"])}


base_rows = run_job("baselines", job_baselines, summ_baselines)
fold_results = {}
for name, pair in FOLDS:
    key = f"fold:{name}"
    fold_results[name] = run_job(key, job_fold(name, pair), summ_fold)

# ---- rebuild baseline rows from the cache (same numbers, probe order) ------
done_folds = [fold_results[n] for n, _ in FOLDS if fold_results.get(n) is not None]
complete = base_rows is not None and len(done_folds) == len(FOLDS)
if base_rows is not None:
    baseline_rows = {}
    for k, v in base_rows.items():
        m, b = k.split("|")
        baseline_rows[(m, int(b))] = [{"any": a, "all": al, "fold": ctx["probes"][i]["fold"],
                                       "sample_id": ctx["probes"][i]["sample_id"]}
                                      for i, (a, al) in enumerate(v)]

# ---- sections --------------------------------------------------------------
out("")
out(f"SECTION 1: cache file kept on disk at {CACHE_PATH} (not printed: per-message rows are large)")

summary = None
if complete:
    try:
        summary = main_run.summarise(ctx, baseline_rows, done_folds)
    except Exception:
        out("SUMMARY ERROR:")
        out(traceback.format_exc())
        complete = False
if summary is not None:
    P = summary["pooled"]
    out("")
    out("SECTION 2: pooled Recall@B (any evidence in budget), %, probe-level bootstrap 95% CI")
    out("| Method | B | Recall any | CI low | CI high | Recall all |")
    out("|---|---|---|---|---|---|")
    for m in P:
        for B in analysis.BUDGETS:
            v = P[m][B]
            out(f"| {m} | {B} | {100*v['any']:.2f} | {100*v['lo']:.2f} | {100*v['hi']:.2f} | {100*v['all']:.2f} |")
    out("")
    out("SECTION 3: per fold Recall@B (any), %")
    for m in P:
        for B in analysis.BUDGETS:
            cells = " ".join(f"{n}={100*summary['per_fold'][n][m][B]:.2f}" for n, _ in FOLDS)
            out(f"{m} B={B}: {cells}")
    out("")
    out("SECTION 4: M3 minus each method, points (paired bootstrap CI)")
    for B in analysis.BUDGETS:
        for other, v in summary["budget_comparisons"][B].items():
            out(f"B={B} M3 - {other}: {v['diff_points']:+.2f} CI [{v['ci_points'][0]:+.2f}, {v['ci_points'][1]:+.2f}]")
    out("")
    t13 = summary["T1_T3"]
    out("SECTION 5: rival test (T1/T3, pass mark 3 points at B=100)")
    out_json("T1_T3", t13)
    out("")
    t2 = summary["T2"]
    out("SECTION 6: radius correlation (T2) with usefulness A2_norm, pooled over held-out messages")
    out_json("T2", t2)
    out("")
    out("SECTION 7: per-conversation Spearman (T2b)")
    out_json("T2b", summary["T2b"])
    out("")
    out("SECTION 8: dev gate G1 and the full inner-selection tables (per fold, all rows)")
    out_json("G1", summary["G1"])
    for fo in done_folds:
        for row in fo["m3_table"]:
            out(f"INNER {fo['fold']} M3 alpha={row['alpha']} balance={row['balance']} lam={row['lam']} "
                f"inner_recall100={100*row['inner_recall100']:.3f} per_pair={[round(100*x, 3) for x in row['per_pair']]}")
        for kind, tab in fo["control_tables"].items():
            for row in tab:
                out(f"INNER {fo['fold']} {kind} lam={row['lam']} inner_recall100={100*row['inner_recall100']:.3f}")
    out("")
    out("SECTION 9: seed stability (T4)")
    out_json("T4", summary["T4"])
    out("")
    out("SECTION 10: AGG_JSON")
    out("AGG_JSON_BEGIN")
    out(json.dumps(summary, sort_keys=True, default=_plain))
    out("AGG_JSON_END")

jobs_total = len(JOB_ORDER)
jobs_done = sum(1 for k in JOB_ORDER if (k in cache))
out("")
out("SECTION 11: RUN STATUS")
out(f"jobs finished: {jobs_done}/{jobs_total} (cached or run this time)")
out(f"elapsed minutes: {elapsed_min():.1f} of budget {BUDGET_MINUTES}")
out("ALL JOBS COMPLETE" if complete and jobs_done == jobs_total and summary is not None
    else "RE-RUN THIS CELL to continue")

os.makedirs(OUT_DIR, exist_ok=True)
with open(os.path.join(OUT_DIR, "console.txt"), "w") as fh:
    fh.write("\n".join(PRINTED) + "\n")
