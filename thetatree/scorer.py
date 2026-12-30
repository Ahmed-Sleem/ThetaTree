"""The r-score (usefulness) scorer: heads on frozen MiniLM vectors + log length.

Numpy helpers are pure; torch models import torch lazily.

Design (research/LABEL_DECISIONS.md, research/USER_STYLE_AND_DECISIONS.md):
- inputs per message: 384-d frozen MiniLM vector and log(1 + words) / 5 (length is an input);
- main target: A2 continuous (cited / conversation max); binary cited >= 1 is a sensitivity target;
- imbalance: class weights from the training pool only, all messages kept;
- per-conversation step: causal percentile among earlier messages of the same conversation;
- causal GRU: reads the conversation in order; r_t uses only messages up to t.
"""
import numpy as np

from thetatree.metrics import partial_spearman, spearman


# ---------- inputs and per-conversation step ----------------------------------

def log_length(words):
    """log(1 + words) / 5. Length in words, log-scaled so 5 and 50 words are not 10x apart."""
    return np.log1p(np.asarray(words, dtype=float)) / 5.0


def class_weights(ev):
    """Weight for positives = negatives / positives (training pool only). Negatives weigh 1."""
    ev = np.asarray(ev, dtype=float)
    n1 = ev.sum()
    n0 = len(ev) - n1
    w_pos = n0 / n1 if n1 > 0 else 1.0
    return np.where(ev > 0, w_pos, 1.0)


def causal_percentile(scores, conv, order):
    """Percentile of each message's score among messages of its conversation up to its own
    position (inclusive). Uses only earlier messages, so old values change only as the
    window grows, never because of a future message."""
    s_all = np.asarray(scores, dtype=float)
    conv = np.asarray(conv)
    order = np.asarray(order)
    out = np.zeros(len(s_all))
    for c in np.unique(conv):
        idx = np.where(conv == c)[0]
        idx = idx[np.argsort(order[idx], kind="stable")]
        s = s_all[idx]
        for j in range(len(idx)):
            out[idx[j]] = np.mean(s[: j + 1] <= s[j])
    return out


# ---------- metrics -----------------------------------------------------------

def auc(y, s):
    """ROC AUC by rank (Mann-Whitney). Ties count half."""
    y = np.asarray(y).astype(int)
    s = np.asarray(s, dtype=float)
    pos = s[y == 1]
    neg = s[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    greater = (pos[:, None] > neg[None, :]).sum()
    ties = (pos[:, None] == neg[None, :]).sum()
    return float((greater + 0.5 * ties) / (len(pos) * len(neg)))


def average_precision(y, s):
    """Average precision (area under precision-recall, step form). Random baseline = prevalence."""
    y = np.asarray(y).astype(int)
    s = np.asarray(s, dtype=float)
    order = np.argsort(-s, kind="stable")
    yy = y[order]
    if yy.sum() == 0:
        return float("nan")
    hits = np.cumsum(yy)
    prec = hits / np.arange(1, len(yy) + 1)
    return float((prec * yy).sum() / yy.sum())


def cut_metrics(y, s):
    """Predict positive for the top-k scores, k = number of true positives (prevalence cut).
    Returns accuracy, balanced accuracy, precision, recall at that cut, and majority accuracy."""
    y = np.asarray(y).astype(int)
    s = np.asarray(s, dtype=float)
    n, k = len(y), int(y.sum())
    pred = np.zeros(n, dtype=int)
    pred[np.argsort(-s, kind="stable")[:k]] = 1
    tp = int(((pred == 1) & (y == 1)).sum())
    tn = int(((pred == 0) & (y == 0)).sum())
    fp = int(((pred == 1) & (y == 0)).sum())
    fn = int(((pred == 0) & (y == 1)).sum())
    tpr = tp / max(tp + fn, 1)
    tnr = tn / max(tn + fp, 1)
    return {
        "accuracy_at_cut": (tp + tn) / n,
        "balanced_accuracy_at_cut": 0.5 * (tpr + tnr),
        "precision_at_cut": tp / max(tp + fp, 1),
        "recall_at_cut": tpr,
        "majority_accuracy": max(y.mean(), 1 - y.mean()),
    }


def score_metrics(s, A2, B2, lw, ev):
    """All metrics for one score vector on one set of messages.
    rho_A2 = same-source check; rho_B2 = independent rubric check; partial_* = given log length."""
    s = np.asarray(s, dtype=float)
    out = {
        "rho_A2": spearman(list(s), list(A2)),
        "rho_B2": spearman(list(s), list(B2)),
        "partial_A2_given_len": partial_spearman(list(s), list(A2), list(lw)),
        "partial_B2_given_len": partial_spearman(list(s), list(B2), list(lw)),
        "auc_cited": auc(ev, s),
        "ap_cited": average_precision(ev, s),
        "ap_baseline": float(np.mean(ev)),
    }
    out.update(cut_metrics(ev, s))
    return out


def paired_cluster_bootstrap(stat, groups, B=1000, seed=0):
    """Bootstrap over conversations (clusters). stat(idx) -> float on the message indices of the
    resampled conversations. Returns (point, lo, hi) of stat(all) with 95% percentile CI.
    Use stat = difference of two arms to get a paired CI."""
    groups = np.asarray(groups)
    uniq = np.unique(groups)
    rng = np.random.default_rng(seed)
    point = stat(np.arange(len(groups)))
    vals = []
    for _ in range(B):
        pick = rng.choice(uniq, size=len(uniq), replace=True)
        idx = np.concatenate([np.where(groups == g)[0] for g in pick])
        vals.append(stat(idx))
    vals = np.array([v for v in vals if np.isfinite(v)])
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return float(point), float(lo), float(hi)


# ---------- ridge (deterministic) ---------------------------------------------

def ridge_fit_predict(X, y, Xte, alpha=1.0):
    """Closed-form ridge with an unpenalised intercept. Deterministic."""
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    Xte = np.asarray(Xte, dtype=float)
    mu = X.mean(axis=0)
    ym = y.mean()
    Xc = X - mu
    beta = np.linalg.solve(Xc.T @ Xc + alpha * np.eye(X.shape[1]), Xc.T @ (y - ym))
    return (Xte - mu) @ beta + ym


# ---------- torch heads (lazy import) ------------------------------------------

def _torch():
    import torch
    return torch


def build_mlp(d_in, hidden=64, dropout=0.2):
    torch = _torch()
    return torch.nn.Sequential(
        torch.nn.Linear(d_in, hidden),
        torch.nn.ReLU(),
        torch.nn.Dropout(dropout),
        torch.nn.Linear(hidden, 1),
    )


def _mlp_loss(pred, y, w, kind):
    torch = _torch()
    if kind == "wmse":
        return (w * (pred - y) ** 2).sum() / w.sum()
    if kind == "bce":
        return (w * torch.nn.functional.binary_cross_entropy_with_logits(pred, y, reduction="none")).sum() / w.sum()
    raise ValueError(kind)


def fit_mlp(X, y, w, dev=None, *, hidden=64, dropout=0.2, weight_decay=1e-3, lr=1e-3,
            max_epochs=60, patience=5, batch_size=256, seed=0, kind="wmse"):
    """Train the head. kind: 'wmse' (weighted MSE on the continuous target) or 'bce' (binary target).
    dev = (X_dev, y_dev, w_dev) for early stopping on dev loss; best weights are restored.
    Returns (model, info) where info has best_epoch and the dev-loss curve."""
    torch = _torch()
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    model = build_mlp(X.shape[1], hidden, dropout)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=weight_decay)
    Xt = torch.tensor(np.asarray(X, dtype=np.float32))
    yt = torch.tensor(np.asarray(y, dtype=np.float32))
    wt = torch.tensor(np.asarray(w, dtype=np.float32))
    if dev is not None:
        Xd = torch.tensor(np.asarray(dev[0], dtype=np.float32))
        yd = torch.tensor(np.asarray(dev[1], dtype=np.float32))
        wd = torch.tensor(np.asarray(dev[2], dtype=np.float32))
    best = (float("inf"), None, -1)
    curve = []
    stale = 0
    for epoch in range(max_epochs):
        model.train()
        perm = rng.permutation(len(X))
        for i in range(0, len(X), batch_size):
            b = perm[i:i + batch_size]
            opt.zero_grad()
            loss = _mlp_loss(model(Xt[b]).squeeze(-1), yt[b], wt[b], kind)
            loss.backward()
            opt.step()
        model.eval()
        with torch.no_grad():
            dl = float(_mlp_loss(model(Xd).squeeze(-1), yd, wd, kind)) if dev is not None else 0.0
        curve.append(dl)
        if dl < best[0] - 1e-6:
            best = (dl, {k: v.clone() for k, v in model.state_dict().items()}, epoch)
            stale = 0
        else:
            stale += 1
            if dev is not None and stale >= patience:
                break
    if dev is not None and best[1] is not None:
        model.load_state_dict(best[1])
        best_epoch = best[2]
    else:
        best_epoch = len(curve) - 1
    model.eval()
    return model, {"best_epoch": best_epoch, "epochs_run": len(curve), "dev_curve": curve}


def predict_mlp(model, X):
    torch = _torch()
    model.eval()
    with torch.no_grad():
        return model(torch.tensor(np.asarray(X, dtype=np.float32))).squeeze(-1).numpy()


def build_gru(d_in, hidden=32, dropout=0.2):
    torch = _torch()

    class CausalGRU(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.drop = torch.nn.Dropout(dropout)
            self.gru = torch.nn.GRU(d_in, hidden, batch_first=True)
            self.head = torch.nn.Linear(hidden, 1)

        def forward(self, x):  # x: (1, T, d). Output at t depends only on inputs 0..t.
            h, _ = self.gru(self.drop(x))
            return self.head(h).squeeze(-1)

    return CausalGRU()


def _pad_batch(items):
    """Pad a list of (X, y, w) conversations to one batch. Padding has weight 0 and sits at the end,
    so the causal GRU's outputs for real messages are unchanged."""
    torch = _torch()
    T = max(x.shape[0] for x, _, _ in items)
    d = items[0][0].shape[1]
    Xb = np.zeros((len(items), T, d), dtype=np.float32)
    yb = np.zeros((len(items), T), dtype=np.float32)
    wb = np.zeros((len(items), T), dtype=np.float32)
    for i, (x, y, w) in enumerate(items):
        n = x.shape[0]
        Xb[i, :n] = x
        yb[i, :n] = y
        wb[i, :n] = w
    return torch.tensor(Xb), torch.tensor(yb), torch.tensor(wb)


def fit_gru(seqs, dev_seqs=None, *, hidden=32, dropout=0.2, weight_decay=1e-3, lr=1e-3,
            max_epochs=60, patience=5, seed=0, batch_convs=2):
    """seqs: list of dicts with X (T, d), y (T,), w (T,), one per conversation, in message order.
    Weighted MSE on the continuous target. Conversations are trained in small padded batches
    (batch_convs). Early stopping on dev_seqs (same format), best weights restored."""
    torch = _torch()
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    model = build_gru(seqs[0]["X"].shape[1], hidden, dropout)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=weight_decay)
    items = [(s["X"], s["y"], s["w"]) for s in seqs]
    dev_batch = _pad_batch([(s["X"], s["y"], s["w"]) for s in dev_seqs]) if dev_seqs else None
    best = (float("inf"), None, -1)
    curve, stale = [], 0
    for epoch in range(max_epochs):
        model.train()
        perm = rng.permutation(len(items))
        for i in range(0, len(items), batch_convs):
            Xb, yb, wb = _pad_batch([items[k] for k in perm[i:i + batch_convs]])
            opt.zero_grad()
            loss = _mlp_loss(model(Xb).reshape(-1), yb.reshape(-1), wb.reshape(-1), "wmse")
            loss.backward()
            opt.step()
        model.eval()
        if dev_batch is not None:
            with torch.no_grad():
                Xd, yd, wd = dev_batch
                dl = float(_mlp_loss(model(Xd).reshape(-1), yd.reshape(-1), wd.reshape(-1), "wmse"))
        else:
            dl = 0.0
        curve.append(dl)
        if dl < best[0] - 1e-6:
            best = (dl, {k: v.clone() for k, v in model.state_dict().items()}, epoch)
            stale = 0
        else:
            stale += 1
            if dev_batch is not None and stale >= patience:
                break
    if dev_batch is not None and best[1] is not None:
        model.load_state_dict(best[1])
        best_epoch = best[2]
    else:
        best_epoch = len(curve) - 1
    model.eval()
    return model, {"best_epoch": best_epoch, "epochs_run": len(curve), "dev_curve": curve}


def predict_gru(model, X):
    torch = _torch()
    model.eval()
    with torch.no_grad():
        return model(torch.tensor(np.asarray(X, dtype=np.float32))[None])[0].numpy()
