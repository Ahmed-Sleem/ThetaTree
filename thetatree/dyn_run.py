"""Runner for the v4 dynamic r scorer (vision v4 spec §9 and §10).

Two modes:
  --mode cv       grouped 5-fold CV over the five fixed pairs (main evidence, D51).
                  Outer fold k: test = pair k; inner dev = pair (k+1) mod 5; inner train = the other 6.
                  Arch (GRU vs Mamba-style) chosen on inner dev, mean over seeds.
  --mode holdout  approved split: train 6, dev conv-30/44 (arch and early stopping), test conv-41/47.
Arms: gru, mamba (5 seeds each by default), controls: recency, length, constant (train mean).
Writes a JSON report. The pass rule is printed as PROPOSED until the user approves the margin.
"""
import argparse
import json
import os
import sys

import numpy as np

from thetatree import dyn_data as D
from thetatree import dyn_metrics as M
from thetatree import dyn_model as MOD
from thetatree import dyn_protocol as P
from thetatree import dyn_train as T


def load_convs(root, embed, locomo_path, split_path=None):
    """Return {sample: dict} with the tensors and targets for the 10 conversations."""
    import torch
    from thetatree.locomo import load_locomo_text
    data = load_locomo_text(locomo_path)
    convs = {}
    split_path = split_path or os.path.join(root, D.SPLIT_CSV)
    for sample in sum(D.read_split(split_path).values(), []):
        msgs = data[sample]["messages"]
        n, R = D.load_trajectory(sample, root=root)
        if n != len(msgs):
            raise ValueError(f"{sample}: {n} steps in the labels but {len(msgs)} messages in LoCoMo")
        D.check_dia_ids(sample, [m["dia_id"] for m in msgs], root=root)
        words = D.word_counts([m["text"] for m in msgs])
        E = torch.tensor(np.asarray(embed([m["text"] for m in msgs]), dtype=np.float32))
        convs[sample] = {
            "sample": sample, "n": n, "Y": R,
            "L": torch.tensor(P.log_length(words), dtype=torch.float32),
            "age": torch.tensor(P.age_matrix(n), dtype=torch.float32),
            "E": E, "words": words,
        }
    return convs


MAX_EPOCHS = 80   # budget: ~1-2 s per epoch at n~680 on CPU; 50 fits must fit the Kaggle cap
PATIENCE = 10


def control_preds(c, train_mean):
    return {
        "control_recency": P.recency_control(c["n"]),
        "control_length": P.length_control(c["words"]),
        "control_constant": np.full((c["n"], c["n"]), float(train_mean)),
    }


def run_arm(arch, train_ids, dev_ids, test_ids, convs, seeds, class_w, log):
    """Train `arch` for each seed on train_ids (early stop on dev_ids). Return per-seed info."""
    d_in = convs[train_ids[0]]["E"].shape[1]
    out = []
    for seed in seeds:
        make = lambda: MOD.build_scorer(arch, d_in=d_in)
        model, info = T.fit(make, [convs[s] for s in train_ids], [convs[s] for s in dev_ids],
                            lambda c: c["E"], class_w, seed=seed, max_epochs=MAX_EPOCHS,
                            patience=PATIENCE)
        test_pred = T.predict(model, [convs[s] for s in test_ids], lambda c: c["E"])
        train_rho = T.pooled_spearman(model, [convs[s] for s in train_ids], lambda c: c["E"])
        out.append({"seed": seed, "test_pred": test_pred, "train_spearman": train_rho,
                    "dev_spearman": info["best_dev_spearman"], "best_epoch": info["best_epoch"]})
        log(f"  {arch} seed {seed}: best_epoch {info['best_epoch']} dev {info['best_dev_spearman']:.4f}")
    return out


def evaluate_fold(test_ids, convs, pred_by_conv):
    targets = {s: convs[s]["Y"] for s in test_ids}
    words = {s: convs[s]["words"] for s in test_ids}
    p, y, ll = M.flatten_pairs(pred_by_conv, targets, words)
    return M.summarise(p, y, ll)


def run_fold(train_ids, dev_ids, test_ids, convs, seeds, log):
    class_w = T.bin_class_weights([convs[s]["Y"] for s in train_ids])
    train_mean = float(np.mean(np.concatenate(
        [convs[s]["Y"][P.lower_mask(convs[s]["n"])] for s in train_ids])))
    arms = {}
    for arch in ["gru", "mamba"]:
        arms[arch] = run_arm(arch, train_ids, dev_ids, test_ids, convs, seeds, class_w, log)
    # choose the arch on inner dev (mean over seeds)
    dev_mean = {a: float(np.mean([r["dev_spearman"] for r in arms[a]])) for a in arms}
    chosen = max(dev_mean, key=lambda a: dev_mean[a] if np.isfinite(dev_mean[a]) else -9)
    controls = {}
    for s in test_ids:
        for k, v in control_preds(convs[s], train_mean).items():
            controls.setdefault(k, {})[s] = v
    return {"train": train_ids, "dev": dev_ids, "test": test_ids, "chosen_arch": chosen,
            "dev_mean_by_arch": dev_mean, "class_weights": class_w.tolist(),
            "runs": arms[chosen], "controls": controls}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["cv", "holdout"], default="cv")
    ap.add_argument("--embedder", choices=["minilm", "hashing"], default="minilm")
    ap.add_argument("--root", default=".")
    ap.add_argument("--locomo", default=os.path.join("data", "locomo", "data", "locomo10.json"))
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--max-epochs", type=int, default=80)
    ap.add_argument("--patience", type=int, default=10)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    log = lambda m: print(m, file=sys.stderr, flush=True)

    from thetatree import embed as EM
    embed = EM.minilm() if args.embedder == "minilm" else EM.hashing()
    convs = load_convs(args.root, embed, args.locomo)
    split = D.read_split(os.path.join(args.root, D.SPLIT_CSV))
    seeds = list(range(args.seeds))
    global MAX_EPOCHS, PATIENCE
    MAX_EPOCHS, PATIENCE = args.max_epochs, args.patience

    if args.mode == "holdout":
        folds = [("holdout", split["train"], split["dev"], split["test"])]
    else:
        pairs = [list(p) for _, p in D.FOLD_PAIRS]
        folds = []
        for k in range(5):
            test = pairs[k]
            dev = pairs[(k + 1) % 5]
            train = [s for j in range(5) if j not in (k, (k + 1) % 5) for s in pairs[j]]
            folds.append((f"fold{k+1}", train, dev, test))

    results = []
    for name, train, dev, test in folds:
        log(f"{name}: train {train} dev {dev} test {test}")
        results.append({"name": name, **run_fold(train, dev, test, convs, seeds, log)})

    # pooled test predictions across folds (each conversation is in exactly one test set)
    report = {"mode": args.mode, "embedder": embed.name, "seeds": seeds, "folds": []}
    pooled_model = {"per_conv": {}}
    for f in results:
        fold_out = {"name": f["name"], "chosen_arch": f["chosen_arch"], "test": f["test"],
                    "dev_mean_by_arch": f["dev_mean_by_arch"], "seeds": []}
        seed_metrics = []
        for r in f["runs"]:
            m = evaluate_fold(f["test"], convs, r["test_pred"])
            m["train_spearman"] = r["train_spearman"]
            m["overfit_gap"] = r["train_spearman"] - m["spearman"]
            seed_metrics.append(m)
            fold_out["seeds"].append({"seed": r["seed"], "best_epoch": r["best_epoch"], "metrics": m})
        fold_out["mean_test_spearman"] = float(np.mean([m["spearman"] for m in seed_metrics]))
        fold_out["sd_test_spearman"] = float(np.std([m["spearman"] for m in seed_metrics], ddof=1)) if len(seed_metrics) > 1 else 0.0
        fold_out["mean_overfit_gap"] = float(np.mean([m["overfit_gap"] for m in seed_metrics]))
        fold_out["controls"] = {}
        for cname, per in f["controls"].items():
            fold_out["controls"][cname] = evaluate_fold(f["test"], convs, per)
        report["folds"].append(fold_out)
        for s in f["test"]:
            pooled_model["per_conv"].setdefault(s, [])
        # keep per-seed predictions of the pooled arm for bootstrap (mean over seeds)
        for s in f["test"]:
            mean_pred = np.mean([r["test_pred"][s] for r in f["runs"]], axis=0)
            pooled_model["per_conv"][s] = mean_pred
        for cname, per in f["controls"].items():
            pooled_model.setdefault(cname, {}).update(per)

    samples = list(pooled_model["per_conv"].keys())
    targets = {s: convs[s]["Y"] for s in samples}
    words = {s: convs[s]["words"] for s in samples}
    model_all = M.summarise(*M.flatten_pairs(pooled_model["per_conv"], targets, words))
    ctrl_all = {c: M.summarise(*M.flatten_pairs(pooled_model[c], targets, words))
                for c in ["control_recency", "control_length", "control_constant"]}
    best_ctrl = max(ctrl_all, key=lambda c: ctrl_all[c]["spearman"]
                    if np.isfinite(ctrl_all[c]["spearman"]) else -9)
    per_a = []
    per_b = []
    per_len = []
    for s in samples:
        pa, ya, ll = M.flatten_pairs({s: pooled_model["per_conv"][s]}, {s: targets[s]}, {s: words[s]})
        pb, _, _ = M.flatten_pairs({s: pooled_model[best_ctrl][s]}, {s: targets[s]}, {s: words[s]})
        per_a.append((pa, ya)); per_b.append((pb, ya)); per_len.append((pa, ya, ll))
    from thetatree.dyn_train import paired_bootstrap_ci
    lo, hi = paired_bootstrap_ci(per_a, per_b)
    rng = np.random.default_rng(0)
    plen = []
    for _ in range(500):
        idx = rng.integers(0, len(samples), size=len(samples))
        pa = np.concatenate([per_len[j][0] for j in idx])
        ya = np.concatenate([per_len[j][1] for j in idx])
        ll = np.concatenate([per_len[j][2] for j in idx])
        v = M.partial_spearman_np(pa, ya, ll)
        if np.isfinite(v):
            plen.append(v)
    len_ci = (float(np.percentile(plen, 2.5)), float(np.percentile(plen, 97.5)))
    wins = sum(1 for f in report["folds"]
               if f["mean_test_spearman"] - f["controls"][best_ctrl]["spearman"] > 0)
    gap = float(np.mean([f["mean_overfit_gap"] for f in report["folds"]]))
    passed, checks = T.pass_rule(model_all["spearman"], ctrl_all[best_ctrl]["spearman"], lo, wins,
                                 model_all["bias_by_bin"], gap, len_ci)
    bias_conv = {}
    for s in samples:
        pa, ya, _ = M.flatten_pairs({s: pooled_model["per_conv"][s]}, {s: targets[s]}, {s: words[s]})
        bias_conv[s] = float(np.mean(pa) - np.mean(ya))
    report.update({
        "bias_by_conversation": bias_conv,
        "pooled_model": model_all, "pooled_controls": ctrl_all, "best_control": best_ctrl,
        "bootstrap_diff_ci95": [lo, hi], "length_partial_ci95": list(len_ci),
        "folds_model_beats_best_control": wins, "mean_overfit_gap": gap,
        "pass_rule_checks": checks, "pass_rule_passed": bool(passed),
        "pass_rule_status": "PROPOSED (margin 0.05 awaits user yes)",
        "limit": "Agreement with our r labels only. Not ground truth. No citation counts.",
    })
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2, default=float)
    log(f"wrote {args.out}: pooled spearman {model_all['spearman']:.4f}, "
        f"best control {best_ctrl} {ctrl_all[best_ctrl]['spearman']:.4f}, pass={passed}")
    return report


if __name__ == "__main__":
    main()
