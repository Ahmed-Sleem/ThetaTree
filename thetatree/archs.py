"""Five candidate scorers for the radius (research/ARCH_BAKEOFF_CONTRACT.md).

Each candidate maps messages to a raw score. The radius is then made by the same causal rule
(radius.causal_radius), so only the scorer differs between candidates.

Inputs: the frozen MiniLM vector and log(word count). `age` is never used (it counts messages up to
the end of the conversation, so it would leak the future).

Causality:
- ridge, mlp, gbm: pointwise (a message's score uses only that message).
- transformer: causal attention mask (message i attends to messages 0..i only).
- gnn: message i aggregates only over earlier messages j < i.

torch and sklearn are imported inside the functions, so the rest of the package works without them.
"""
import random

import numpy as np

from thetatree import m3
from thetatree.length_head import predict as ridge_predict
from thetatree.radius import causal_radius, DEFAULT_M0

ARCHS = ["ridge", "mlp", "gbm", "transformer", "gnn"]
NEURAL = ("mlp", "transformer", "gnn")

GRIDS = {
    "ridge": [{"alpha": a, "balance": b} for a in [1.0, 10.0, 100.0, 1000.0] for b in [False, True]],
    "mlp": [{"hidden": h, "wd": w, "epochs": e} for h in [32, 128] for w in [1e-4, 1e-2] for e in [30, 100]],
    "gbm": [{"lr": lr, "iters": it} for lr in [0.05, 0.1] for it in [100, 300]],
    "transformer": [{"wd": w, "epochs": e} for w in [1e-4, 1e-2] for e in [30, 100]],
    "gnn": [{"k": k, "epochs": e} for k in [5, 15] for e in [30, 100]],
}

MAX_LEN = 2048       # longest conversation in LoCoMo is about 1,600 messages
PREV_WINDOW = 3      # gnn: the 3 previous messages are always neighbours


def _torch():
    import torch
    return torch


def _seed_all(seed):
    random.seed(seed)
    np.random.seed(seed)
    _torch().manual_seed(seed)


def features(ctx, sids):
    """Per-message matrix [unit vector, log1p(words)/5] in conversation order, and the conv ids."""
    X, conv = [], []
    for i, s in enumerate(sids):
        arr = ctx["arr"][s]
        w = np.log1p(np.asarray(arr["words"], dtype=float)) / 5.0
        X.append(np.column_stack([arr["V"], w]))
        conv.append(np.full(len(w), i))
    return np.vstack(X), np.concatenate(conv)


def targets(ctx, sids):
    return np.concatenate([ctx["arr"][s]["a2"] for s in sids])


def _split(ctx, sids, flat):
    """Flat per-message vector -> {sid: list} in the same conversation order used by features()."""
    out, pos = {}, 0
    for s in sids:
        n = len(ctx["arr"][s]["a2"])
        out[s] = [float(x) for x in flat[pos:pos + n]]
        pos += n
    return out


def causal_adjacency(V, k, prev_window=PREV_WINDOW):
    """Row i: the k most similar earlier messages plus up to `prev_window` previous messages, mean-normalised.
    Row 0 has no neighbours. Entries with j >= i are always zero (causal)."""
    n = V.shape[0]
    S = V @ V.T
    A = np.zeros((n, n))
    for i in range(1, n):
        top = np.argsort(-S[i, :i])[:min(k, i)]
        A[i, top] = 1.0
        A[i, max(0, i - prev_window):i] = 1.0
    A = A / np.maximum(A.sum(axis=1, keepdims=True), 1.0)
    return A


def build_transformer(d_in, D=64, layers=2, heads=4, max_len=MAX_LEN):
    torch = _torch()
    nn = torch.nn

    class CausalTF(nn.Module):
        def __init__(self):
            super().__init__()
            self.inp = nn.Linear(d_in, D)
            self.pos = nn.Embedding(max_len, D)
            enc = nn.TransformerEncoderLayer(D, heads, dim_feedforward=2 * D, dropout=0.1, batch_first=True)
            self.enc = nn.TransformerEncoder(enc, num_layers=layers, enable_nested_tensor=False)
            self.out = nn.Linear(D, 1)

        def forward(self, x):                       # x: (1, n, d_in)
            n = x.shape[1]
            h = self.inp(x) + self.pos(torch.arange(n))[None]
            mask = torch.triu(torch.full((n, n), float("-inf")), diagonal=1)
            h = self.enc(h, mask=mask)
            return self.out(h).squeeze(-1)           # (1, n)

    return CausalTF()


def build_gnn(d_in, H=64, layers=2):
    torch = _torch()
    nn = torch.nn

    class CausalGNN(nn.Module):
        def __init__(self):
            super().__init__()
            self.inp = nn.Linear(d_in, H)
            self.self_lin = nn.ModuleList([nn.Linear(H, H) for _ in range(layers)])
            self.nei_lin = nn.ModuleList([nn.Linear(H, H) for _ in range(layers)])
            self.out = nn.Linear(H, 1)

        def forward(self, x, A):                    # x: (n, d_in), A: (n, n) causal
            h = torch.relu(self.inp(x))
            for sl, nl in zip(self.self_lin, self.nei_lin):
                h = torch.relu(sl(h) + A @ nl(h))
            return self.out(h).squeeze(-1)

    return CausalGNN()


def _fit_neural(ctx, train_sids, cfg, seed, arch):
    torch = _torch()
    _seed_all(seed)
    d_in = ctx["arr"][train_sids[0]]["V"].shape[1] + 1
    per_conv = []
    for s in train_sids:
        arr = ctx["arr"][s]
        x = np.column_stack([arr["V"], np.log1p(np.asarray(arr["words"], dtype=float)) / 5.0])
        per_conv.append((torch.tensor(x, dtype=torch.float32),
                         torch.tensor(arr["a2"], dtype=torch.float32),
                         torch.tensor(causal_adjacency(arr["V"], cfg["k"]), dtype=torch.float32) if arch == "gnn" else None))
    if arch == "mlp":
        X = torch.cat([p[0] for p in per_conv])
        y = torch.cat([p[1] for p in per_conv])
        model = torch.nn.Sequential(torch.nn.Linear(d_in, cfg["hidden"]), torch.nn.ReLU(),
                                    torch.nn.Dropout(0.1), torch.nn.Linear(cfg["hidden"], 1))
        opt = torch.optim.Adam(model.parameters(), lr=1e-3, weight_decay=cfg["wd"])
        g = torch.Generator().manual_seed(seed)
        for _ in range(cfg["epochs"]):
            model.train()
            perm = torch.randperm(len(X), generator=g)
            for i in range(0, len(X), 256):
                idx = perm[i:i + 256]
                loss = ((model(X[idx]).squeeze(1) - y[idx]) ** 2).mean()
                opt.zero_grad()
                loss.backward()
                opt.step()
        model.eval()
        return ("mlp", model)
    if arch == "transformer":
        model = build_transformer(d_in, D=32, layers=1, heads=4)
        opt = torch.optim.Adam(model.parameters(), lr=3e-3, weight_decay=cfg["wd"])
        order_rng = random.Random(seed)
        for _ in range(cfg["epochs"]):
            model.train()
            order = list(range(len(per_conv)))
            order_rng.shuffle(order)
            for j in order:
                x, y, _ = per_conv[j]
                loss = ((model(x[None])[0] - y) ** 2).mean()
                opt.zero_grad()
                loss.backward()
                opt.step()
        model.eval()
        return ("transformer", model)
    if arch == "gnn":
        model = build_gnn(d_in)
        opt = torch.optim.Adam(model.parameters(), lr=1e-3, weight_decay=1e-4)
        order_rng = random.Random(seed)
        for _ in range(cfg["epochs"]):
            model.train()
            order = list(range(len(per_conv)))
            order_rng.shuffle(order)
            for j in order:
                x, y, A = per_conv[j]
                loss = ((model(x, A) - y) ** 2).mean()
                opt.zero_grad()
                loss.backward()
                opt.step()
        model.eval()
        return ("gnn", model)
    raise ValueError(arch)


def _predict_neural(ctx, kind, model, sids, cfg):
    torch = _torch()
    out = {}
    with torch.no_grad():
        for s in sids:
            arr = ctx["arr"][s]
            x = torch.tensor(np.column_stack([arr["V"], np.log1p(np.asarray(arr["words"], dtype=float)) / 5.0]),
                             dtype=torch.float32)
            if kind == "mlp":
                raw = model(x).squeeze(1)
            elif kind == "transformer":
                raw = model(x[None])[0]
            else:
                A = torch.tensor(causal_adjacency(arr["V"], cfg["k"]), dtype=torch.float32)
                raw = model(x, A)
            out[s] = [float(v) for v in raw.numpy()]
    return out


def fit_predict(arch, cfg, ctx, train_sids, eval_sids, seed=0):
    """Train on train_sids; return raw scores {"train": {sid: [...]}, "eval": {sid: [...]}}."""
    train_sids, eval_sids = list(train_sids), list(eval_sids)
    if arch == "ridge":
        beta, intercept = m3.train_head(ctx, train_sids, cfg["alpha"], cfg["balance"])
        def pred(sids):
            return {s: ridge_predict(beta, intercept, ctx["arr"][s]["V"]).tolist() for s in sids}
        return {"train": pred(train_sids), "eval": pred(eval_sids)}
    if arch == "gbm":
        from sklearn.ensemble import HistGradientBoostingRegressor
        X, _ = features(ctx, train_sids)
        model = HistGradientBoostingRegressor(max_iter=cfg["iters"], learning_rate=cfg["lr"],
                                              max_depth=3, random_state=seed)
        model.fit(X, targets(ctx, train_sids))
        def pred(sids):
            Xs, _ = features(ctx, sids)
            return _split(ctx, sids, model.predict(Xs))
        return {"train": pred(train_sids), "eval": pred(eval_sids)}
    if arch in NEURAL:
        kind, model = _fit_neural(ctx, train_sids, cfg, seed, arch)
        return {"train": _predict_neural(ctx, kind, model, train_sids, cfg),
                "eval": _predict_neural(ctx, kind, model, eval_sids, cfg)}
    raise ValueError(f"unknown arch {arch}")


def radii_from_raw(ctx, raw_by_sid):
    """Same causal session-end rule as the M3 pipeline."""
    return {s: causal_radius(ctx["arr"][s]["sess"], raw, DEFAULT_M0) for s, raw in raw_by_sid.items()}
