"""Second pilot pass: length control, partial correlation, combined score, cold-start sensitivity.
Research only. Fit on train; dev chooses; test read once for the final table.
Uses the same loaders as pilot.py.
"""
import json, math, random
import numpy as np
from scipy.stats import spearmanr
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import Ridge
from pilot import load, per_conv, rho, within_norm

ROOT = "/home/user/ThetaTree"
BUDGETS = [50, 100, 200, 400]
LAMS = [0.0, 0.05, 0.1, 0.2, 0.3, 0.5, 1.0]

def causal(cm, raw, M0):
    out = {}
    for m in cm:
        i = m["msg_index"]
        if m["session"] == 1:
            hist = [raw[x["msg_index"]] for x in cm if x["session"] == 1 and x["msg_index"] < i]
        else:
            hist = [raw[x["msg_index"]] for x in cm if x["session"] < m["session"]]
        if len(hist) < M0:
            out[i] = 0.5; continue
        mu = float(np.mean(hist)); sd = max(float(np.std(hist)), 1e-3)
        out[i] = 1 / (1 + math.exp(-(raw[i] - mu) / sd))
    return out

def main():
    msgs, probes, qa, split = load()
    convs = per_conv(msgs)
    train = [m for m in msgs if split[m["sample_id"]] == "train"]
    for sid, cm in convs.items():
        for k, v in within_norm(cm, "Blev").items():
            pass
    tB = {}
    for sid, cm in convs.items():
        tB.update({(sid, k): v for k, v in within_norm(cm, "Blev").items()})
    for m in msgs:
        m["B"] = tB[(m["sample_id"], m["msg_index"])]
    vec = TfidfVectorizer(min_df=2, sublinear_tf=True, stop_words="english")
    vec.fit([m["text"] for m in train])
    Xtr = vec.transform([m["text"] for m in train])
    Xall = vec.transform([m["text"] for m in msgs])
    ytr = {"A": np.array([m["A"] for m in train]), "B": np.array([m["B"] for m in train])}
    alphas = {"A": 10.0, "B": 3.0}  # chosen on dev in pilot.py
    mdl = {k: Ridge(alpha=alphas[k]).fit(Xtr, ytr[k]) for k in ["A", "B"]}
    p = {k: mdl[k].predict(Xall) for k in ["A", "B"]}
    # standardise with TRAIN statistics only
    stat = {k: (float(np.mean(mdl[k].predict(Xtr))), float(np.std(mdl[k].predict(Xtr)))) for k in ["A", "B"]}
    zc = {k: (p[k] - stat[k][0]) / stat[k][1] for k in ["A", "B"]}
    p["C"] = zc["A"] + zc["B"]               # equal-weight loss-level combination (train-standardised)
    p["LEN"] = np.array([m["words"] for m in msgs], dtype=float)
    for j, m in enumerate(msgs):
        for k in ["A", "B", "C", "LEN"]:
            m["s_" + k] = float(p[k][j])
    maxw = max(m["words"] for m in msgs)
    res = {}

    # ---- length confound (pooled over dev and test; diagnostic) ----
    def resid_rho(part, key, tgt):
        pool = [m for m in msgs if split[m["sample_id"]] == part]
        r = np.array([m[key] for m in pool]); y = np.array([m[tgt] for m in pool])
        w = np.log1p(np.array([m["words"] for m in pool], dtype=float))
        def res_of(v):
            A = np.vstack([np.ones_like(w), w]).T
            beta, *_ = np.linalg.lstsq(A, v, rcond=None)
            return v - A @ beta
        return round(float(spearmanr(res_of(r), res_of(y)).correlation), 4)
    res["partial_rho_given_loglen"] = {
        f"{part}|{key}|{tgt}": resid_rho(part, key, tgt)
        for part in ["dev", "test"] for key in ["s_A", "s_B", "s_C"] for tgt in ["A", "B"]}

    # ---- relativity of combined score and cold-start sensitivity (dev only for choice) ----
    def rad_rho(part, key, tgt, M0):
        pool = [m for m in msgs if split[m["sample_id"]] == part]
        per = []; r_all = []; y_all = []
        for sid in sorted({m["sample_id"] for m in pool}):
            cm = convs[sid]
            raw = {m["msg_index"]: m[key] for m in cm}
            rad = causal(cm, raw, M0)
            sub = [m for m in cm if split[sid] == part]
            per.append(rho([rad[m["msg_index"]] for m in sub], [m[tgt] for m in sub]))
            r_all += [rad[m["msg_index"]] for m in sub]; y_all += [m[tgt] for m in sub]
        return round(float(rho(r_all, y_all)), 4), round(float(np.nanmedian(per)), 4)
    res["cold_start_sensitivity_dev_B"] = {
        f"M0={M0}|s_{k}|tgt={t}": rad_rho("dev", "s_" + k, t, M0)
        for M0 in [5, 10, 30] for k in ["A", "B", "C"] for t in ["A", "B"]}
    res["cold_start_sensitivity_test"] = {
        f"M0={M0}|s_{k}|tgt={t}": rad_rho("test", "s_" + k, t, M0)
        for M0 in [5, 10, 30] for k in ["A", "B", "C"] for t in ["A", "B"]}

    # ---- retrieval with length-matched controls ----
    ans = [pr for pr in probes if pr["probe_type"] == "answerable" and pr["evidence_ids"]]
    qtext = {(sid, j): q["question"] for sid, qs in qa.items() for j, q in enumerate(qs)}
    cos_cache = {}
    def cos(sid, pr, cm):
        key = (sid, pr["question_index"])
        if key not in cos_cache:
            q = vec.transform([qtext[(sid, int(pr["question_index"]))]])
            Xm = vec.transform([m["text"] for m in cm])
            cos_cache[key] = (Xm @ q.T).toarray().ravel()
        return cos_cache[key]
    rad_cache = {}
    def rad(sid, key, M0=10):
        if (sid, key, M0) not in rad_cache:
            cm = convs[sid]
            rad_cache[(sid, key, M0)] = causal(cm, {m["msg_index"]: m["s_" + key] for m in cm}, M0)
        return rad_cache[(sid, key, M0)]
    def recall(part, B, score_fn):
        hits = []
        for pr in ans:
            sid = pr["sample_id"]
            if split[sid] != part: continue
            cm = convs[sid]
            sc = score_fn(sid, pr, cm)
            order = sorted(range(len(cm)), key=lambda j: (-sc[j], cm[j]["msg_index"]))
            used = 0; sel = set()
            for j in order:
                if used + cm[j]["words"] > B: break
                used += cm[j]["words"]; sel.add(cm[j]["dia_id"])
            hits.append(int(bool(set(pr["evidence_ids"].split(";")) & sel)))
        return hits
    def mean(h): return sum(h) / len(h)

    def m3(key, lam):
        def f(sid, pr, cm):
            r = np.array([rad(sid, key)[m["msg_index"]] for m in cm])
            return cos(sid, pr, cm) + lam * r
        return f
    def m3len(lam):
        def f(sid, pr, cm):
            L = np.array([m["words"] / maxw for m in cm])
            return cos(sid, pr, cm) + lam * L
        return f
    variants = {"M1_flat": (lambda: (lambda sid, pr, cm: cos(sid, pr, cm)), [0.0]),
                "M3_radius_A": (lambda l: m3("A", l), LAMS),
                "M3_radius_B": (lambda l: m3("B", l), LAMS),
                "M3_radius_C": (lambda l: m3("C", l), LAMS),
                "M3_length_only": (lambda l: m3len(l), LAMS)}
    best = {}
    dev_tab = {}
    for name, (mk, grid) in variants.items():
        for B in [100]:
            scores = {}
            for lam in grid:
                fn = mk() if name == "M1_flat" else mk(lam)
                scores[lam] = round(mean(recall("dev", B, fn)), 4)
            lam_star = max(grid, key=lambda l: scores[l])
            best[name] = lam_star
            dev_tab[name] = {str(k): v for k, v in scores.items()}
    res["dev_B100_by_lambda"] = dev_tab
    res["lambda_chosen_dev"] = {k: v for k, v in best.items()}
    test_tab = {}
    for name, (mk, grid) in variants.items():
        lam = best[name]
        fn = mk() if name == "M1_flat" else mk(lam)
        test_tab[name] = {}
        for B in BUDGETS:
            h = recall("test", B, fn)
            test_tab[name][B] = round(mean(h), 4)
        if name == "M3_radius_A" or name == "M1_flat":
            test_tab[name]["hits_B100"] = recall("test", 100, fn)
    res["test_recall_any_by_budget"] = {k: {kk: vv for kk, vv in v.items() if kk != "hits_B100"} for k, v in test_tab.items()}
    # paired bootstrap: radius_C vs length_only at B=100
    h_c = recall("test", 100, m3("C", best["M3_radius_C"]))
    h_l = recall("test", 100, m3len(best["M3_length_only"]))
    h_1 = recall("test", 100, cos_fn := (lambda sid, pr, cm: cos(sid, pr, cm)))
    rng = random.Random(0); n = len(h_c)
    def boot(a, b):
        d = []
        for _ in range(1000):
            s = [rng.randrange(n) for _ in range(n)]
            d.append(sum(a[i] - b[i] for i in s) / n)
        d.sort(); return [round(d[25], 4), round(d[974], 4)], round((sum(a) - sum(b)) / n, 4)
    res["paired_B100_test"] = {
        "C_minus_length": boot(h_c, h_l),
        "C_minus_flat": boot(h_c, h_1),
        "length_minus_flat": boot(h_l, h_1)}
    res["n_test_probes"] = n
    json.dump(res, open(f"{ROOT}/research/pilot/results_pilot2.json", "w"), indent=2, default=str)
    print(json.dumps(res, indent=1, default=str))

if __name__ == "__main__":
    main()
