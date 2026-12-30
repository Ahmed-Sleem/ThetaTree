import sys, csv, numpy as np
sys.path.insert(0,'/tmp/check')
from collections import defaultdict
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score
from thetatree.locomo import load_locomo_text
text = load_locomo_text('/tmp/check/data/locomo/data/locomo10.json')
by_dia = {sid:{m['dia_id']:m['text'] for m in v['messages']} for sid,v in text.items()}
nq = {sid: len(v['qa']) for sid,v in text.items()}
D='/tmp/check/datasets/thetatree-locomo-r-v2/'
rows=list(csv.DictReader(open(D+'messages.csv')))
print('columns:', list(rows[0].keys()))
W=[];A2=[];cited=[];conv=[]
for r in rows:
    W.append(len(by_dia[r['sample_id']][r['dia_id']].split()))
    A2.append(float(r['A2_norm'])); cited.append(int(r['cited_by_questions'])); conv.append(r['sample_id'])
W=np.array(W,float); A2=np.array(A2); cited=np.array(cited); conv=np.array(conv)
lw=np.log1p(W)
cmax=defaultdict(int)
for c,k in zip(conv,cited): cmax[c]=max(cmax[c],k)
print('\nper conversation: id, questions, max cited, messages, cited>0 messages')
for c in sorted(cmax):
    m=conv==c
    print(' ',c, nq[c], cmax[c], m.sum(), int((cited[m]>0).sum()))
ev=(cited>0).astype(int)
cands = {
 'A2 = cited / conv max': A2,
 'raw cited count': cited.astype(float),
 'cited / number of questions in conv': cited/np.array([nq[c] for c in conv]),
 'binary cited>0': ev.astype(float),
 'rank pct of cited in conv': np.array([0.0]*len(cited)),
}
# rank percentile within conversation (ties averaged)
from scipy.stats import rankdata
rp=np.zeros(len(cited))
for c in cmax:
    m=conv==c; rp[m]=rankdata(cited[m])/m.sum()
cands['rank pct of cited in conv']=rp
print('\nname | share>0 | spearman(v,log words) | R2 on log words | AUC of v for cited>0 (should be 1 for A2)')
for k,v in cands.items():
    rho=spearmanr(v,lw)[0]; r2=np.corrcoef(v,lw)[0,1]**2
    auc = roc_auc_score(ev,v) if v.std()>0 else float('nan')
    print(f'{k} | {np.mean(v>0):.3f} | {rho:.3f} | {r2:.3f} | {auc:.3f}')
np.save('/tmp/check/norm_candidates.npy', np.column_stack([W,cited,A2,rp,ev]))
