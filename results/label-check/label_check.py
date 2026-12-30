import sys, numpy as np, csv
sys.path.insert(0, '/tmp/check')
from thetatree.locomo import load_locomo_text
from sklearn.metrics import roc_auc_score
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss
from scipy.stats import spearmanr
text = load_locomo_text('/tmp/check/data/locomo/data/locomo10.json')
by_dia = {sid: {m['dia_id']: m['text'] for m in v['messages']} for sid, v in text.items()}
D = '/tmp/check/datasets/thetatree-locomo-r-v2/'
msgs = list(csv.DictReader(open(D + 'messages.csv')))
probes = list(csv.DictReader(open(D + 'probes.csv')))
# word counts in the same order as the dataset rows (sample_id, msg_index)
W, A2, B2, cited, conv, dia = [], [], [], [], [], []
for r in msgs:
    t = by_dia[r['sample_id']][r['dia_id']]
    W.append(len(t.split())); A2.append(float(r['A2_norm'])); B2.append(float(r['B2_pct']))
    cited.append(int(r['cited_by_questions'])); conv.append(r['sample_id']); dia.append(r['dia_id'])
W = np.array(W, float); A2 = np.array(A2); B2 = np.array(B2); cited = np.array(cited)
lw = np.log1p(W)
ev = (cited > 0).astype(int)
print('messages', len(W), '| cited (>0) share %.3f' % ev.mean(), '| A2 == 0 share %.3f' % (A2 == 0).mean())
print('B2 == lowest value share %.3f' % (B2 == B2.min()).mean())
print('--- how much is length? ---')
print('spearman(A2, log words)  %.3f' % spearmanr(A2, lw)[0])
print('spearman(B2, log words)  %.3f' % spearmanr(B2, lw)[0])
print('spearman(cited, log words) %.3f' % spearmanr(cited, lw)[0])
print('AUC cited>0 from log words   %.3f' % roc_auc_score(ev, lw))
print('AUC cited>0 from B2          %.3f' % roc_auc_score(ev, B2))
print('AUC cited>0 from A2          %.3f' % roc_auc_score(ev, A2))
print('--- within length bins (quintiles) ---')
edges = np.unique(np.quantile(W, np.linspace(0, 1, 6)))
for lo, hi in zip(edges[:-1], edges[1:]):
    m = (W >= lo) & (W <= hi + 1e-9)
    if m.sum() and 0 < ev[m].sum() < m.sum():
        print('  words %5.0f-%5.0f n=%4d cited=%3d  AUC A2 %.3f  AUC B2 %.3f' % (
            lo, hi, m.sum(), ev[m].sum(), roc_auc_score(ev[m], A2[m]), roc_auc_score(ev[m], B2[m])))
print('--- does the label add to length? (logistic, cited>0) ---')
Z1 = lw[:, None]; Z2 = np.column_stack([lw, A2]); Z3 = np.column_stack([lw, B2])
for name, Z in [('length', Z1), ('length+A2', Z2), ('length+B2', Z3)]:
    m = LogisticRegression(max_iter=2000).fit(Z, ev)
    print('  %-10s logloss %.4f' % (name, log_loss(ev, m.predict_proba(Z)[:, 1])))
print('--- A2 vs B2 agreement ---')
print('spearman(A2, B2) %.3f' % spearmanr(A2, B2)[0])
np.save('/tmp/check/labels.npy', np.column_stack([W, A2, B2, cited]))
