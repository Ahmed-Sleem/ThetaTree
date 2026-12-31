"""Training, early stopping, class weights, bootstrap and the pass rule (vision v4, spec §6, §10).

One conversation is one training step (its pairs i <= t, causal model, one pass over the stream).
Loss: class-weighted squared error on the 0-10 output. Weight of a pair = weight of its target bin,
where bin weights are inverse frequency on the TRAINING pool only: w_b = N / (4 * count_b).
"""
import numpy as np

from thetatree.dyn_metrics import spearman_np
from thetatree.dyn_protocol import lower_mask, target_bin


def device():
    """GPU when available (Kaggle GPU), else CPU. Round 7: all runs on Kaggle GPU."""
    import torch
    return "cuda" if torch.cuda.is_available() else "cpu"


def bin_class_weights(train_targets):
    """train_targets: list of (n, n) arrays (NaN above diagonal). Returns np.array of 4 weights."""
    vals = np.concatenate([y[lower_mask(y.shape[0])] for y in train_targets])
    counts = np.bincount(target_bin(vals), minlength=4).astype(float)
    counts = np.maximum(counts, 1.0)
    return len(vals) / (4.0 * counts)


def predict(model, convs, embed_fn):
    """convs: list of dict(sample, n, Y, L, E). Returns {sample: (n,n) numpy}, NaN above the diagonal."""
    import torch
    model.eval()
    dev = next(model.parameters()).device
    out = {}
    with torch.no_grad():
        for c in convs:
            E = embed_fn(c).to(dev)
            r = model(E, c["L"].to(dev)).cpu().numpy()
            out[c["sample"]] = r
    return out


def pooled_spearman(model, convs, embed_fn):
    from thetatree.dyn_metrics import flatten_pairs
    preds = predict(model, convs, embed_fn)
    targets = {c["sample"]: c["Y"] for c in convs}
    p, y, _ = flatten_pairs(preds, targets)
    return spearman_np(p, y)


def fit(make_model, train_convs, dev_convs, embed_fn, class_w, *, seed=0, lr=1e-2,
        weight_decay=1e-4, max_epochs=200, patience=20, log=None):
    """Train one model. Early stopping on the pooled Spearman of dev_convs (higher is better).
    Returns (best_model_state_loaded_model, history)."""
    import torch
    torch.manual_seed(seed)
    np.random.seed(seed)
    dev = device()
    model = make_model().to(dev)
    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.Adam(params, lr=lr, weight_decay=weight_decay)
    cw = torch.tensor(class_w, dtype=torch.float32)  # moved to dev in the loop
    best, best_state, best_epoch, bad = -np.inf, None, -1, 0
    history = []
    for epoch in range(max_epochs):
        model.train()
        for c in train_convs:  # stream order, one conversation per step
            Y = torch.tensor(c["Y"], dtype=torch.float32, device=dev)
            n = Y.shape[0]
            tri = torch.tril(torch.ones(n, n, dtype=torch.bool, device=dev))
            y_all = torch.nan_to_num(Y, nan=0.0)
            bins = torch.bucketize(y_all, torch.tensor([3.5, 6.5, 8.5], device=dev))
            w_all = cw.to(dev)[bins].masked_fill(~tri, 0.0)
            W = w_all.sum()                      # total weight of this conversation's pairs
            E = embed_fn(c).to(dev)
            L = c["L"].to(dev)
            opt.zero_grad()
            # chunk by chunk: backward per chunk (memory), gradients add up to the full loss
            for t_idx, pred in model.forward_chunks(E, L):
                m = tri[t_idx]
                p = pred.masked_fill(~m, 0.0)
                yy = y_all[t_idx]
                loss_c = (w_all[t_idx] * (p - yy) ** 2).sum() / W
                loss_c.backward()
            opt.step()
        dev_rho = pooled_spearman(model, dev_convs, embed_fn) if dev_convs else float("nan")
        history.append({"epoch": epoch, "dev_spearman": dev_rho})
        score = dev_rho if np.isfinite(dev_rho) else -np.inf
        if score > best:
            best, best_epoch, bad = score, epoch, 0
            best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
        else:
            bad += 1
            if bad >= patience:
                break
        if log:
            log(f"epoch {epoch} dev_spearman {dev_rho:.4f}")
    if best_state is not None:
        model.load_state_dict(best_state)
    model.eval()
    return model, {"history": history, "best_epoch": best_epoch, "best_dev_spearman": best}


def paired_bootstrap_ci(per_conv_a, per_conv_b, B=1000, seed=0, level=0.95):
    """Paired conversation bootstrap of pooled Spearman(a) - Spearman(b).
    per_conv_a/b: lists of (pred, target) flat arrays, one per conversation, aligned."""
    rng = np.random.default_rng(seed)
    k = len(per_conv_a)
    diffs = []
    for _ in range(B):
        idx = rng.integers(0, k, size=k)
        pa = np.concatenate([per_conv_a[j][0] for j in idx])
        ya = np.concatenate([per_conv_a[j][1] for j in idx])
        pb = np.concatenate([per_conv_b[j][0] for j in idx])
        d = spearman_np(pa, ya) - spearman_np(pb, ya)
        diffs.append(d)
    diffs = np.array([d for d in diffs if np.isfinite(d)])
    lo, hi = np.percentile(diffs, [(1 - level) / 2 * 100, (1 + level) / 2 * 100])
    return float(lo), float(hi)


def pass_rule(model_pooled, best_control_pooled, ci_lo, folds_model_wins, bias_by_bin,
              overfit_gap, length_partial_ci, *, margin=0.10, min_folds=3, bias_tol=1.0,
              gap_tol=0.10):
    """The pass rule (spec §10, approved in round 6 with margin 0.10). Returns (passed, details)."""
    checks = {
        "beats_best_control_by_margin": (model_pooled - best_control_pooled) >= margin,
        "bootstrap_ci_above_0": ci_lo > 0,
        "wins_in_min_folds": folds_model_wins >= min_folds,
        "bias_within_1_per_bin": all(abs(v) <= bias_tol for v in bias_by_bin.values() if np.isfinite(v)),
        "overfit_gap_below_0.10": overfit_gap < gap_tol,
        "length_partial_ci_above_0": length_partial_ci[0] > 0,
    }
    return all(checks.values()), checks
