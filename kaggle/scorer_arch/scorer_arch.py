# ThetaTree scorer architectures (r-score, target A2): frozen MiniLM with its output layer
# removed, plus trainable heads. Nested CV over the 5 contract fold pairs. One cell.
# Only the PARAMETERS block is edited. Everything is printed. The trained heads are saved to
# /kaggle/working/models (the user asked for this so later tasks load them instead of retraining).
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
SMOKE = False                                    # True: 1 seed, 1 grid config, 3 epochs, 20 bootstrap resamples
RUN_TESTS = True                                 # run tests/ first
SEEDS = [0, 1, 2, 3, 4]                          # 5 seeds for learned arms (master rules)
ARMS = ["length_only", "ridge_A2", "mlp_A2", "mlp_A2_wtd", "mlp_bce_wtd", "gru_A2_wtd"]
RIDGE_ALPHAS = [1.0, 10.0]
MLP_HIDDEN = [32, 64]
MLP_WD = [1e-3, 1e-2]
GRU_HIDDEN = [32]                                # one config keeps the GRU inside the budget
MAX_EPOCHS = 60
PATIENCE = 5
N_BOOT = 1000                                    # paired cluster bootstrap resamples (over conversations)
SAVE_MODELS = True                               # save each learned head, trained on all 10 conversations
BUDGET_MINUTES = 110                             # hard stop between jobs
CACHE_DIR = "/kaggle/working/cache"              # resume aid only
MODELS_DIR = "/kaggle/working/models"
# ----------------------------------------------------------------------------

T_START = time.time()
INCOMPLETE = []  # job keys skipped by the budget stop or failed with an error


def out(line=""):
    print(line, flush=True)


def out_json(tag, obj):
    out(f"{tag} " + json.dumps(obj, sort_keys=True, default=str))


def elapsed_min():
    return (time.time() - T_START) / 60.0


if SMOKE:
    SEEDS = [0]
    RIDGE_ALPHAS = [1.0]
    MLP_HIDDEN = [32]
    MLP_WD = [1e-3]
    GRU_HIDDEN = [16]
    MAX_EPOCHS = 3
    PATIENCE = 2
    N_BOOT = 20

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

try:
    import torch  # noqa: F401
except ImportError:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "torch"], check=False)
if EMBEDDER == "minilm":
    try:
        import transformers  # noqa: F401
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "transformers"], check=True)

sys.path.insert(0, REPO_DIR)
import numpy as np  # noqa: E402
from thetatree import __version__  # noqa: E402
from thetatree import scorer as S  # noqa: E402
from thetatree.locomo import FOLDS, load_locomo_text, load_tables  # noqa: E402
from thetatree.embed import hashing  # noqa: E402

out(f"thetatree {__version__} from {os.path.join(REPO_DIR, 'thetatree')}")
out(f"numpy {np.__version__} python {sys.version.split()[0]}")
out("MODE: SMOKE (1 seed, tiny grid, 3 epochs, 20 bootstrap). Numbers are not results." if SMOKE
    else "MODE: FULL")
out(f"grid: ridge_alpha={RIDGE_ALPHAS} mlp_hidden={MLP_HIDDEN} mlp_wd={MLP_WD} gru_hidden={GRU_HIDDEN} "
    f"epochs<={MAX_EPOCHS} patience={PATIENCE} seeds={SEEDS} arms={ARMS} bootstrap={N_BOOT}")

# ---- tests (import the package, do not re-implement it) ----------------------
if RUN_TESTS:
    if REPO_DIR != "/tmp/ThetaTree" and not os.path.isdir(os.path.join(REPO_DIR, "tests")):
        out("tests: no tests/ folder in this checkout")
    else:
        p = subprocess.run([sys.executable, "-m", "pytest", "-q", "tests/test_scorer.py"], cwd=REPO_DIR,
                           capture_output=True, text=True)
        out("TESTS scorer exit=%d" % p.returncode)
        out(p.stdout[-3000:])
        if p.returncode != 0:
            out(p.stderr[-3000:])

# ---- data ---------------------------------------------------------------------
text = load_locomo_text(LOCOMO_JSON)
by_dia = {sid: {m["dia_id"]: m["text"] for m in v["messages"]} for sid, v in text.items()}
ds = os.path.join(REPO_DIR, "datasets", "thetatree-locomo-r-v2")
import csv  # noqa: E402

rows = sorted(csv.DictReader(open(os.path.join(ds, "messages.csv"), encoding="utf-8")),
              key=lambda r: (r["sample_id"], int(r["msg_index"])))
conv = np.array([r["sample_id"] for r in rows])
msg_index = np.array([int(r["msg_index"]) for r in rows])
txt = [by_dia[r["sample_id"]][r["dia_id"]] for r in rows]
words = np.array([len(t.split()) for t in txt], dtype=float)
lw = S.log_length(words)
A2 = np.array([float(r["A2_norm"]) for r in rows])
B2 = np.array([float(r["B2_pct"]) for r in rows])
cited = np.array([int(r["cited_by_questions"]) for r in rows])
ev = (cited > 0).astype(int)
N = len(rows)
out(f"messages {N} | conversations {len(set(conv))} | cited>=1 share {ev.mean():.3f} | A2 zero share {(A2 == 0).mean():.3f}")

# ---- embeddings (frozen MiniLM, output layer removed) ---------------------------
os.makedirs(CACHE_DIR, exist_ok=True)
if EMBEDDER == "minilm":
    from thetatree.encoder import load_frozen_minilm
    embed = load_frozen_minilm()
else:
    embed = hashing(384)
emb_name = getattr(embed, "name", EMBEDDER)
EMB_PATH = os.path.join(CACHE_DIR, f"emb_{hashlib.md5(emb_name.encode()).hexdigest()}_{N}.npy")
if os.path.exists(EMB_PATH):
    E = np.load(EMB_PATH)
    out(f"embeddings loaded from cache: {E.shape} ({emb_name})")
else:
    t0 = time.time()
    E = np.asarray(embed(txt), dtype=float)
    np.save(EMB_PATH, E)
    out(f"embeddings computed: {E.shape} from {emb_name} in {time.time() - t0:.1f}s")
X = np.column_stack([E, lw])          # 384 MiniLM dims + log length
out(f"features: {X.shape[1]} columns (384 MiniLM + 1 log length); encoder output layer removed: "
    f"{'yes' if EMBEDDER == 'minilm' else 'n/a (hashing smoke)'}")

ALL_CONVS = sorted(set(conv))
FOLD_LIST = [(name, list(pair)) for name, pair in FOLDS]


def seqs_for(convs, target, w):
    """One sequence per conversation, in message order, for the causal GRU."""
    out_list = []
    for c in convs:
        idx = np.where(conv == c)[0]
        out_list.append({"idx": idx, "X": X[idx], "y": target[idx], "w": w[idx]})
    return out_list


def inner_pairs(train_convs):
    """Split the 8 training conversations into 4 pairs for inner selection (sorted order)."""
    tc = sorted(train_convs)
    return [tc[2 * k: 2 * k + 2] for k in range(len(tc) // 2)]


def spearman_arr(a, b):
    return S.spearman(list(a), list(b))


def fit_predict(arm, cfg, tr, te, seed, dev=None, epochs=None):
    """Train arm on indices tr; return (score for te, score for tr, info).
    dev: indices for early stopping (inner selection only). epochs: fixed epochs (final fit)."""
    if arm == "length_only":
        return lw[te], lw[tr], {}
    if arm == "ridge_A2":
        pred_te = S.ridge_fit_predict(X[tr], A2[tr], X[te], alpha=cfg["alpha"])
        pred_tr = S.ridge_fit_predict(X[tr], A2[tr], X[tr], alpha=cfg["alpha"])
        return pred_te, pred_tr, {}
    weighted = arm in ("mlp_A2_wtd", "mlp_bce_wtd", "gru_A2_wtd")
    w_all = np.ones(N)
    if weighted:
        w_all[tr] = S.class_weights(ev[tr])
    if arm.startswith("mlp"):
        kind = "bce" if arm == "mlp_bce_wtd" else "wmse"
        target = ev.astype(float) if kind == "bce" else A2
        dev_arg = None
        if dev is not None and epochs is None:
            dev_arg = (X[dev], target[dev], w_all[dev] if weighted else np.ones(len(dev)))
        model, info = S.fit_mlp(X[tr], target[tr], w_all[tr], dev=dev_arg, hidden=cfg["hidden"],
                                weight_decay=cfg["wd"], max_epochs=epochs or MAX_EPOCHS,
                                patience=PATIENCE, seed=seed, kind=kind)
        return S.predict_mlp(model, X[te]), S.predict_mlp(model, X[tr]), info
    if arm == "gru_A2_wtd":
        tr_convs = sorted(set(conv[tr]))
        te_convs = sorted(set(conv[te]))
        dev_convs = sorted(set(conv[dev])) if dev is not None else None
        seqs = seqs_for(tr_convs, A2, w_all)
        dev_seqs = seqs_for(dev_convs, A2, w_all) if (dev_convs and epochs is None) else None
        model, info = S.fit_gru(seqs, dev_seqs, hidden=cfg["hidden"], weight_decay=cfg["wd"],
                                max_epochs=epochs or MAX_EPOCHS, patience=PATIENCE, seed=seed)
        pred_te = np.zeros(len(te))
        pos_te = {g: k for k, g in enumerate(te)}
        for s in seqs_for(te_convs, A2, w_all):
            pr = S.predict_gru(model, s["X"])
            for g, v in zip(s["idx"], pr):
                if g in pos_te:
                    pred_te[pos_te[g]] = v
        pred_tr = np.zeros(len(tr))
        pos_tr = {g: k for k, g in enumerate(tr)}
        for s in seqs:
            pr = S.predict_gru(model, s["X"])
            for g, v in zip(s["idx"], pr):
                pred_tr[pos_tr[g]] = v
        return pred_te, pred_tr, info
    raise ValueError(arm)


def grid_for(arm):
    if arm == "length_only":
        return [{}]
    if arm == "ridge_A2":
        return [{"alpha": a} for a in RIDGE_ALPHAS]
    if arm == "gru_A2_wtd":
        return [{"hidden": h, "wd": 1e-3} for h in GRU_HIDDEN]
    return [{"hidden": h, "wd": w} for h in MLP_HIDDEN for w in MLP_WD]


def select_config(arm, train_convs, seed):
    """Nested selection INSIDE the outer training pool: 4 inner pairs, choose by mean inner rho(A2)."""
    grid = grid_for(arm)
    if len(grid) == 1:
        cfg = grid[0]
        if arm.startswith(("mlp", "gru")):
            # still need an epoch count: use inner early stopping once with this config
            pass
        else:
            return cfg, None, {"grid": grid, "inner": {}}
    pairs = inner_pairs(train_convs)
    res = {}
    for cfg in grid:
        rhos, eps = [], []
        for dp in pairs:
            dev = np.where(np.isin(conv, dp))[0]
            tr = np.where(np.isin(conv, [c for c in train_convs if c not in dp]))[0]
            pred_dev, _, info = fit_predict(arm, cfg, tr, dev, seed, dev=dev)
            rhos.append(spearman_arr(pred_dev, A2[dev]))
            if "best_epoch" in info:
                eps.append(info["best_epoch"] + 1)
        res[json.dumps(cfg, sort_keys=True)] = {"mean_inner_rho_A2": float(np.mean(rhos)),
                                                "epochs": int(round(np.mean(eps))) if eps else None}
    best_key = max(res, key=lambda k: res[k]["mean_inner_rho_A2"])
    best_cfg = json.loads(best_key)
    return best_cfg, res[best_key]["epochs"], {"grid": grid, "inner": res}


# ---- cache (resume) -------------------------------------------------------------
CACHE_PATH = os.path.join(CACHE_DIR, "checkpoint.json")
cache_key_base = f"{commit}|{EMBEDDER}|smoke={SMOKE}|seeds={SEEDS}|arms={ARMS}|epochs={MAX_EPOCHS}"
cache = {}
if os.path.exists(CACHE_PATH):
    try:
        with open(CACHE_PATH) as fh:
            loaded = json.load(fh)
        cache = loaded if loaded.get("_base") == cache_key_base else {}
        out(f"cache: {len(cache) - 1} jobs loaded (matching settings)" if cache else
            "cache: present but for other settings, starting fresh")
    except Exception as exc:
        out(f"cache unreadable ({exc!r}); starting fresh")
        cache = {}
cache["_base"] = cache_key_base


def save_cache():
    tmp = CACHE_PATH + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(cache, fh, default=lambda o: o.item() if hasattr(o, "item") else list(o))
    os.replace(tmp, CACHE_PATH)


def run_job(key, fn):
    if key in cache:
        out(f"[cached] {key}")
        return cache[key]
    if elapsed_min() > BUDGET_MINUTES:
        out(f"[budget stop] {key} not run (elapsed {elapsed_min():.0f} min > {BUDGET_MINUTES})")
        INCOMPLETE.append(key)
        return None
    t0 = time.time()
    try:
        res = fn()
    except Exception as exc:  # record and continue the queue (rules)
        out(f"[error] {key}: {exc!r}")
        out(traceback.format_exc()[-1500:])
        INCOMPLETE.append(key)
        return None
    res["seconds"] = round(time.time() - t0, 1)
    cache[key] = res
    save_cache()
    out_json("JOB", {"key": key, "seconds": res["seconds"], "config": res.get("config"),
                     "epochs": res.get("epochs"), "inner_rho_A2": res.get("inner_rho_A2"),
                     "test_rho_A2": res.get("test_rho_A2"), "train_rho_A2": res.get("train_rho_A2")})
    return res


# ---- the experiment ---------------------------------------------------------------
t_all = time.time()
RESULTS = {}      # (arm, seed) -> full-length prediction array (each message from its own test fold)
FOLD_OF = np.empty(N, dtype=object)
for fname, pair in FOLD_LIST:
    te = np.where(np.isin(conv, pair))[0]
    tr_convs = [c for c in ALL_CONVS if c not in pair]
    tr = np.where(np.isin(conv, tr_convs))[0]
    FOLD_OF[te] = fname
    for arm in ARMS:
        seeds = [0] if arm in ("length_only", "ridge_A2") else SEEDS
        for seed in seeds:
            key = f"{fname}|{arm}|{seed}"

            def job(arm=arm, seed=seed, tr=tr, te=te, tr_convs=tr_convs):
                cfg, epochs, sel = select_config(arm, tr_convs, seed)
                pred_te, pred_tr, info = fit_predict(arm, cfg, tr, te, seed, epochs=epochs)
                inner_best = max(v["mean_inner_rho_A2"] for v in sel["inner"].values()) if sel["inner"] else None
                return {"config": cfg, "epochs": epochs, "pred_te": list(map(float, pred_te)),
                        "te_idx": list(map(int, te)), "train_rho_A2": spearman_arr(pred_tr, A2[tr]),
                        "test_rho_A2": spearman_arr(pred_te, A2[te]), "inner_rho_A2": inner_best,
                        "selection": sel}

            res = run_job(key, job)
            if res is None:
                continue
            full = RESULTS.setdefault((arm, seed), np.full(N, np.nan))
            full[np.array(res["te_idx"])] = np.array(res["pred_te"])
    out(f"fold {fname} done: test pair {pair}, train pool {len(tr_convs)} conversations, "
        f"elapsed {elapsed_min():.1f} min")

out(f"experiment finished in {(time.time() - t_all) / 60:.1f} min")

# ---- results: pooled metrics, paired statistics, verdicts -----------------------------------
out("\n=== POOLED RESULTS (all 5 test folds, every message scored by the model that never saw its conversation) ===")
lens_rho = {}
summary = {}
for arm in ARMS:
    seeds_ok = [s for s in (SEEDS if arm not in ("length_only", "ridge_A2") else [0]) if (arm, s) in RESULTS]
    if not seeds_ok:
        out(f"{arm}: no results (budget or error)")
        continue
    per_seed = []
    for s in seeds_ok:
        sc = RESULTS[(arm, s)]
        m = ~np.isnan(sc)
        met = S.score_metrics(sc[m], A2[m], B2[m], lw[m], ev[m])
        pct = S.causal_percentile(np.where(m, sc, 0.0), conv, msg_index)
        met_pct = S.score_metrics(pct[m], A2[m], B2[m], lw[m], ev[m])
        per_seed.append((s, met, met_pct))
    summary[arm] = per_seed
    keys = ["rho_A2", "rho_B2", "partial_A2_given_len", "partial_B2_given_len", "auc_cited", "ap_cited",
            "accuracy_at_cut", "balanced_accuracy_at_cut", "precision_at_cut", "recall_at_cut", "majority_accuracy"]
    line = {"arm": arm, "seeds": len(seeds_ok)}
    for k in keys:
        if arm == "length_only" and k.startswith("partial"):
            continue  # length has no part left after removing length
        vals = [p[1][k] for p in per_seed]
        line[k] = f"{np.mean(vals):.4f} (sd {np.std(vals):.4f})"
    line["ap_baseline"] = f"{per_seed[0][1]['ap_baseline']:.4f}"
    out_json("ARM", line)
    out_json("ARM_PERCENTILE", {"arm": arm, "rho_A2": round(float(np.mean([p[2]["rho_A2"] for p in per_seed])), 4),
                                "rho_B2": round(float(np.mean([p[2]["rho_B2"] for p in per_seed])), 4),
                                "auc_cited": round(float(np.mean([p[2]["auc_cited"] for p in per_seed])), 4)})

# overfitting: train vs test rho(A2)
out("\n=== OVERFITTING CHECK (rho with A2; train = outer training pool, test = held-out pair) ===")
for arm in ARMS:
    if arm not in summary:
        continue
    gaps = []
    for fname, pair in FOLD_LIST:
        for s in (SEEDS if arm not in ("length_only", "ridge_A2") else [0]):
            key = f"{fname}|{arm}|{s}"
            if key in cache:
                gaps.append((fname, s, cache[key]["train_rho_A2"], cache[key]["test_rho_A2"]))
    if gaps:
        g = [x[2] - x[3] for x in gaps]
        out_json("OVERFIT", {"arm": arm, "train_rho_mean": round(float(np.mean([x[2] for x in gaps])), 4),
                             "test_rho_mean": round(float(np.mean([x[3] for x in gaps])), 4),
                             "gap_mean": round(float(np.mean(g)), 4), "gap_max": round(float(np.max(g)), 4)})

# paired statistics: seed-averaged scores, bootstrap over conversations
def seed_mean(arm):
    arrs = [RESULTS[(arm, s)] for s in SEEDS if (arm, s) in RESULTS]
    if not arrs:
        arrs = [RESULTS[(arm, 0)]] if (arm, 0) in RESULTS else []
    return np.nanmean(np.vstack(arrs), axis=0) if arrs else None


CONTROL_ARMS = [a for a in ("length_only", "ridge_A2") if a in summary]
ctrl_arm_pool = {a: seed_mean(a) for a in CONTROL_ARMS}


def fold_rhos(sc):
    vals = []
    for fname, pair in FOLD_LIST:
        m = np.isin(conv, pair)
        vals.append(spearman_arr(sc[m], A2[m]))
    return vals


out("\n=== PAIRED TESTS (cluster bootstrap over conversations; margins vs the best control) ===")
verdicts = {}
for arm in ARMS:
    if arm not in summary or arm in ("length_only", "ridge_A2"):  # controls are not candidates
        continue
    sc = seed_mean(arm)
    if sc is None:
        continue
    ctrl = {a: ctrl_arm_pool[a] for a in CONTROL_ARMS}
    best_ctrl = max(CONTROL_ARMS, key=lambda a: spearman_arr(np.nan_to_num(ctrl[a]), A2))
    cs = ctrl[best_ctrl]
    groups = conv
    point, lo, hi = S.paired_cluster_bootstrap(
        lambda idx, sc=sc, cs=cs: spearman_arr(sc[idx][~np.isnan(sc[idx])], A2[idx][~np.isnan(sc[idx])]) -
        spearman_arr(cs[idx][~np.isnan(cs[idx])], A2[idx][~np.isnan(cs[idx])]),
        groups, B=N_BOOT, seed=1)
    fr_arm = fold_rhos(np.nan_to_num(sc))
    fr_ctrl = fold_rhos(np.nan_to_num(cs))
    folds_ok = int(sum(a >= b for a, b in zip(fr_arm, fr_ctrl)))
    pp, plo, phi = S.paired_cluster_bootstrap(
        lambda idx, sc=sc: S.partial_spearman(list(sc[idx]), list(A2[idx]), list(lw[idx])),
        groups, B=N_BOOT, seed=2)
    entry = {"arm": arm, "best_control": best_ctrl,
             "margin_rho_A2": round(point, 4), "ci": [round(lo, 4), round(hi, 4)],
             "folds_arm_ge_control": f"{folds_ok} of 5",
             "partial_rho_A2_given_len": round(pp, 4), "partial_ci": [round(plo, 4), round(phi, 4)]}
    ok = (point >= 0.05) and (lo > 0) and (folds_ok >= 3) and (plo > 0)
    entry["verdict_T2_proposed"] = "PASS" if ok else "FAIL"
    verdicts[arm] = entry
    out_json("PAIRED", entry)

out("\n=== DECISIONS THE USER ASKED FOR ===")
if "mlp_A2_wtd" in summary and "mlp_A2" in summary:
    a = seed_mean("mlp_A2_wtd")
    b = seed_mean("mlp_A2")
    pt, lo, hi = S.paired_cluster_bootstrap(
        lambda idx: spearman_arr(a[idx], A2[idx]) - spearman_arr(b[idx], A2[idx]), conv, B=N_BOOT, seed=3)
    apa = np.mean([p[1]["ap_cited"] for p in summary["mlp_A2_wtd"]])
    apb = np.mean([p[1]["ap_cited"] for p in summary["mlp_A2"]])
    out_json("IMBALANCE_WEIGHTING", {"rho_A2_diff_wtd_minus_unwtd": round(pt, 4), "ci": [round(lo, 4), round(hi, 4)],
                                     "ap_cited_wtd": round(float(apa), 4), "ap_cited_unwtd": round(float(apb), 4)})
for arm in ARMS:
    if arm in summary:
        pr = [p[1]["rho_A2"] for p in summary[arm]]
        pp_ = [p[2]["rho_A2"] for p in summary[arm]]
        out_json("PERCENTILE_EFFECT", {"arm": arm, "rho_A2_global": round(float(np.mean(pr)), 4),
                                       "rho_A2_causal_percentile": round(float(np.mean(pp_)), 4)})

out("\n=== VERDICT RULE (proposed in this cell; contract T2 margin plus checks) ===")
out("PASS needs: margin over best control >= 0.05 on rho(A2), paired CI lower bound > 0, "
    ">= 3 of 5 folds at or above control, partial rho given length CI lower bound > 0.")
out("Overfit gap (train minus test rho) is reported; no gap threshold is applied in this cell.")
out("Verdicts: " + json.dumps({k: v["verdict_T2_proposed"] for k, v in verdicts.items()}))

# ---- save the heads (trained on all 10 conversations, for reuse; NOT used for any test number) ----
if SAVE_MODELS and not SMOKE:
    os.makedirs(MODELS_DIR, exist_ok=True)
    import torch  # noqa: F811
    all_idx = np.arange(N)
    for arm in ["mlp_A2", "mlp_A2_wtd", "mlp_bce_wtd", "gru_A2_wtd"]:
        if arm not in summary:
            continue
        try:
            grid = grid_for(arm)
            cfg = grid[len(grid) // 2]  # middle grid point; the saved head is for reuse, not a test number
            eps = int(np.mean([cache[f"{f}|{arm}|0"]["epochs"] or MAX_EPOCHS for f, _ in FOLD_LIST])) + 0
            kind = "bce" if arm == "mlp_bce_wtd" else "wmse"
            target = ev.astype(float) if kind == "bce" else A2
            w_all = S.class_weights(ev) if arm.endswith("wtd") else np.ones(N)
            if arm == "gru_A2_wtd":
                seqs = seqs_for(ALL_CONVS, A2, w_all)
                model, info = S.fit_gru(seqs, None, hidden=cfg["hidden"], weight_decay=cfg["wd"],
                                        max_epochs=eps, patience=PATIENCE, seed=0)
                state = model.state_dict()
                meta_arch = {"type": "causal_gru", "hidden": cfg["hidden"], "d_in": int(X.shape[1])}
            else:
                model, info = S.fit_mlp(X, target, w_all, dev=None, hidden=cfg["hidden"],
                                        weight_decay=cfg["wd"], max_epochs=eps, patience=PATIENCE,
                                        seed=0, kind=kind)
                state = model.state_dict()
                meta_arch = {"type": "mlp", "hidden": cfg["hidden"], "d_in": int(X.shape[1]), "dropout": 0.2}
            path = os.path.join(MODELS_DIR, f"{arm}.pt")
            torch.save(state, path)
            sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
            meta = {"arm": arm, "architecture": meta_arch, "epochs": eps, "seed": 0,
                    "encoder": emb_name, "encoder_output_layer_removed": EMBEDDER == "minilm",
                    "features": "384 MiniLM mean-pooled dims + log(1+words)/5",
                    "target": "A2_norm (continuous)" if kind == "wmse" else "cited>=1 (binary)",
                    "weights": "class weights from all 10 conversations (negatives/positives)" if arm.endswith("wtd") else "none",
                    "trained_on": "all 10 conversations (for reuse; not a test number)",
                    "commit": commit, "sha256": sha, "file_bytes": os.path.getsize(path)}
            with open(os.path.join(MODELS_DIR, f"{arm}.json"), "w") as fh:
                json.dump(meta, fh, indent=2)
            out_json("SAVED_MODEL", {"arm": arm, "file": path, "bytes": meta["file_bytes"], "sha256": sha,
                                     "epochs": eps, "config": cfg})
        except Exception as exc:
            out(f"[save error] {arm}: {exc!r}")
            out(traceback.format_exc()[-1000:])
else:
    out("models not saved (SAVE_MODELS off or SMOKE)")

out(f"DONE in {elapsed_min():.1f} min")
if INCOMPLETE:
    out("JOBS INCOMPLETE: " + ", ".join(INCOMPLETE))
else:
    out("ALL JOBS COMPLETE")
