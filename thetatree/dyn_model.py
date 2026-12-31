"""The dynamic r scorer (vision v4, spec §5). Torch is imported only when a model is built.

Structure (one model, trained end to end):
  message i -> P_i = tanh(Linear(embedding_i))                     (small projection, 384 -> 16)
  messages 0..t -> causal sequence layer -> state S_t              (GRU baseline, or Mamba-style gated scan)
  pair (i, t):  z = w . tanh(P_i + U S_t + a(t-i) * wa) + b + wl * log_length_i
  output r_hat(i, t) = 10 * sigmoid(z)                              (always 0..10)

Causality: S_t uses messages 0..t only; the pair (i, t) uses P_i (message i), S_t and the age t-i.
So r_hat(i, t) never depends on a message after t. tests/test_dyn_model.py checks this.
The whole (n, n) matrix is computed in one pass; entries with i > t are ignored by the loss.
"""


def build_scorer(arch, d_in=384, proj=16, hidden=16, dropout=0.2):
    import torch
    import torch.nn as nn

    class SelectiveGate(nn.Module):
        """Mamba-style selective recurrence (simplified, sequential): the forget gate a_t depends
        on the current input, so the model chooses what to keep. Not the Mamba CUDA kernel."""

        def __init__(self, d, h):
            super().__init__()
            self.wa = nn.Linear(d, h)
            self.wc = nn.Linear(d, h)
            self.wz = nn.Linear(d, h)
            self.h = h

        def forward(self, x):  # x: (1, n, d)
            n = x.shape[1]
            a = torch.sigmoid(self.wa(x))
            u = self.wc(x)
            g = torch.nn.functional.silu(self.wz(x))
            state = x.new_zeros(1, self.h)
            outs = []
            for t in range(n):
                state = a[:, t] * state + (1 - a[:, t]) * u[:, t]
                outs.append(state * g[:, t])
            return torch.stack(outs, dim=1)  # (1, n, h): output t uses inputs 0..t only

    class Scorer(nn.Module):
        def __init__(self):
            super().__init__()
            self.arch = arch
            self.proj = nn.Linear(d_in, proj)
            self.drop = nn.Dropout(dropout)
            if arch == "gru":
                self.seq = nn.GRU(proj + 1, hidden, batch_first=True)
            elif arch == "mamba":
                self.seq = SelectiveGate(proj + 1, hidden)
            else:
                raise ValueError(f"unknown arch {arch}")
            self.u = nn.Linear(hidden, proj)
            self.wa = nn.Parameter(torch.zeros(proj))
            self.out = nn.Linear(proj, 1)
            self.wl = nn.Parameter(torch.zeros(1))

        def forward(self, E, L, age):
            # E: (n, d_in) embeddings; L: (n,) log length; age: (n, n) with age[t, i] = t - i (i <= t)
            P = self.drop(torch.tanh(self.proj(E)))            # (n, proj)
            x = torch.cat([P, L[:, None]], dim=1)[None]         # (1, n, proj+1)
            if self.arch == "gru":
                S, _ = self.seq(x)
            else:
                S = self.seq(x)
            S = S[0]                                            # (n, hidden)
            US = self.u(S)                                      # (n, proj), row t
            hid = torch.tanh(P[None, :, :] + US[:, None, :] + age[:, :, None] * self.wa[None, None, :])
            z = self.out(hid).squeeze(-1) + self.wl * L[None, :]
            return 10.0 * torch.sigmoid(z)                      # (n, n), [t, i]

    return Scorer()


def build_top_encoder(name, n_frozen_layers):
    """Run 2 encoder: MiniLM with the first `n_frozen_layers` transformer layers frozen and the
    rest trainable; mean pooling. The output layer (MLM head) is not loaded (bare encoder).
    Heavy: needs transformers (Kaggle has it). Tested with a tiny random BERT, no download."""
    import torch
    import torch.nn as nn
    from transformers import AutoModel

    model = AutoModel.from_pretrained(name)
    layers = model.encoder.layer
    for p in model.parameters():
        p.requires_grad = False
    for layer in layers[n_frozen_layers:]:
        for p in layer.parameters():
            p.requires_grad = True

    class TopEncoder(nn.Module):
        def __init__(self):
            super().__init__()
            self.model = model

        def forward(self, ids, mask):
            hidden = self.model(input_ids=ids, attention_mask=mask).last_hidden_state
            m = mask.float()[..., None]
            pooled = (hidden * m).sum(1) / m.sum(1).clamp_min(1e-9)
            return torch.nn.functional.normalize(pooled, dim=-1)

    return TopEncoder()
