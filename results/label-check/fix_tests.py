"""Local proxy tests (TF-IDF text encoder stands in for MiniLM; MiniLM cannot be downloaded in this sandbox).
Tests: (1) citation consistency, (2) class weighting vs none on binary label, (3) causal per-conversation
percentile vs global score, (4) length-only control. Grouped CV over the 5 contract fold pairs. No tuning (C=1)."""
import sys, csv, json, re, numpy as np
from collections import defaultdict
from scipy.stats import spearmanr
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, average_precision_score
from scipy.sparse import hstack, csr_matrix
C = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
ROOT = sys.argv[1]            # repo or snapshot containing thetatree/ and datasets/
LOCOMO = sys.argv[2]          # path to locomo10.json
sys.path.insert(0, ROOT)
from thetatree.locomo import load_locomo_text
text = load_locomo_text(LOCOMO)
D = ROOT + '/datasets/thetatree-locomo-r-v2/'
msgs = list(csv.DictReader(open(D + 'messages.csv')))
probes = list(csv.DictReader(open(D + 'probes.csv')))
by_dia = {s: {m['dia_id']: m['text'] for m in v['messages']} for s, v in text.items()}

# (1) citation consistency: recount citations from probe evidence and compare with the stored column
cnt = defaultdict(int)
for p in probes:
    for d in filter(None, p['evidence_ids'].split(';')):
        cnt[(p['sample_id'], d)] += 1
mism = sum(1 for m in msgs if cnt[(m['sample_id'], m['dia_id'])] != int(m['cited_by_questions']))
print(f'[1] citation check: messages whose recount differs from stored count: {mism} of {len(msgs)}')

ids = sorted({m['sample_id'] for m in msgs})
folds = [(ids[2 * k], ids[2 * k + 1]) for k in range(5)]
print('[folds]', folds)
W = np.array([len(by_dia[m['sample_id']][m['dia_id']].split()) for m in msgs], float)
lw = np.log1p(W)
A2 = np.array([float(m['A2_norm']) for m in msgs])
B2 = np.array([float(m['B2_pct']) for m in msgs])
cited = np.array([int(m['cited_by_questions']) for m in msgs])
ev = (cited > 0).astype(int)
conv = np.array([m['sample_id'] for m in msgs])
midx = np.array([int(m['msg_index']) for m in msgs])
txt = [by_dia[m['sample_id']][m['dia_id']] for m in msgs]

def partial(x, y, z):
    Z = np.column_stack([np.ones_like(z), z])
    rx = x - Z @ np.linalg.lstsq(Z, x, rcond=None)[0]
    ry = y - Z @ np.linalg.lstsq(Z, y, rcond=None)[0]
    return spearmanr(rx, ry)[0]

def boot_ci(f, n, idx_fn, B=300, seed=0):
    rng = np.random.default_rng(seed); vals = []
    for _ in range(B):
        i = rng.integers(0, n, n)
        vals.append(f(i))
    return np.percentile(vals, [2.5, 97.5])

def causal_pct(score):
    out = np.zeros_like(score)
    for c in np.unique(conv):
        m = np.where(conv == c)[0]; m = m[np.argsort(midx[m])]
        for j, i in enumerate(m):
            out[i] = np.mean(score[m[:j + 1]] <= score[i])   # uses only messages up to i
    return out

variants = ['unweighted', 'class_weight_balanced', 'length_only_control', 'ridge_on_A2', 'ridge_on_B2']
P = {v: np.zeros(len(msgs)) for v in variants}
Ptr_auc = {v: [] for v in variants}
Pfold = {v: [] for v in variants}
for test_convs in folds:
    te = np.isin(conv, test_convs); tr = ~te
    vec = TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True).fit([t for t, k in zip(txt, tr) if k])
    X = vec.transform(txt)
    Xl = csr_matrix(lw[:, None] / 5)
    X = hstack([X, Xl]).tocsr()
    for v in variants:
        if v == 'ridge_on_A2':
            from sklearn.linear_model import Ridge
            m = Ridge(alpha=1.0).fit(X[tr], A2[tr]); s = m.predict(X)
        elif v == 'ridge_on_B2':
            from sklearn.linear_model import Ridge
            m = Ridge(alpha=1.0).fit(X[tr], B2[tr]); s = m.predict(X)
        elif v == 'length_only_control':
            m = LogisticRegression(C=C, max_iter=2000).fit(Xl[tr], ev[tr]); s = m.decision_function(Xl)
        else:
            cw = None if v == 'unweighted' else 'balanced'
            m = LogisticRegression(C=C, max_iter=2000, class_weight=cw).fit(X[tr], ev[tr]); s = m.decision_function(X)
        P[v][te] = s[te]
        Ptr_auc[v].append(roc_auc_score(ev[tr], s[tr]))
        Pfold[v].append(roc_auc_score(ev[te], s[te]))

print(f'\n[config] logistic C={C}, ridge alpha=1.0, TF-IDF 1-2gram min_df=2 fit on training pool, log words/5 appended')
print('\n[2] binary label (cited >= 1), pooled over 5 held-out pairs; prevalence test = %.3f' % ev.mean())
print('variant | test AUC | train AUC (overfit check) | test AP (random = %.3f) | rho with A2 | rho with B2 | rho with A2 partial on log words' % ev.mean())
out = {}
for v in variants:
    s = P[v]
    te = np.isin(conv, [c for f in folds for c in f])
    auc = roc_auc_score(ev, s); ap = average_precision_score(ev, s)
    rA = spearmanr(s, A2)[0]; rB = spearmanr(s, B2)[0]; pA = partial(s, A2, lw)
    out[v] = (auc, ap, rA, rB, pA)
    print(f'{v} | {auc:.3f} (folds {min(Pfold[v]):.3f}-{max(Pfold[v]):.3f}) | {np.mean(Ptr_auc[v]):.3f} | {ap:.3f} | {rA:.3f} | {rB:.3f} | {pA:.3f}')

print('\n[3] global score vs causal per-conversation percentile (class-weighted model)')
s = P['class_weight_balanced']
pct = causal_pct(s)
print('score | rho with A2 | rho with B2 | AUC binary')
for name, v in [('global score', s), ('causal percentile in conversation', pct)]:
    print(f'{name} | {spearmanr(v, A2)[0]:.3f} | {spearmanr(v, B2)[0]:.3f} | {roc_auc_score(ev, v):.3f}')
means = [float(np.mean(s[conv == c])) for c in ids]
print('per-conversation mean of global score (spread shows scale issue): min %.2f max %.2f sd %.2f' % (min(means), max(means), np.std(means)))

print('\n[4] length only control (same test pairs): AUC %.3f, rho with A2 %.3f, rho with B2 %.3f' % (
    roc_auc_score(ev, P['length_only_control']), spearmanr(P['length_only_control'], A2)[0], spearmanr(P['length_only_control'], B2)[0]))

np.savez(f'/tmp/check/fix_scores_C{C}.npz', **{k: v for k, v in P.items()}, pct=pct, lw=lw, A2=A2, B2=B2, ev=ev)
