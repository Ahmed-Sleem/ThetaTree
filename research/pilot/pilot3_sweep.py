"""Combination sweep for the radius score (research only).

PRE-REGISTERED SELECTION RULE (fixed before any result was computed):
  1. Every combination is scored on DEV only.
  2. For each combination, lambda is chosen on DEV (Recall@100 grid).
  3. Winner = highest DEV Recall@100 at its lambda.
     Tie-break (within 0.005): higher DEV partial rho with usefulness A given log(words).
  4. TEST is computed once, for the winner and for the fixed baselines
     (flat cosine, usefulness A alone, equal-weight C, length-only control).
  5. Causality: no combination may use within-conversation ranks over the whole
     conversation (excluded: RANKAVG). Radius always uses the causal session-end rule, M0=10.
Inputs: same as pilot.py and pilot2.py. Fit on TRAIN only.
"""
import json, math, random
import numpy as np
from scipy.stats import spearmanr
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import Ridge, LinearRegression
from sklearn.model_selection import GroupKFold
from pilot import load, per_conv, rho, within_norm
from pilot2 import causal

ROOT = "/home/user/ThetaTree"
LAMS = [0.0, 0.05, 0.1, 0.2, 0.3, 0.5, 1.0]
M0 = 10

def main():
    msgs, probes, qa, split = load()
    convs = per_conv(msgs)
    tB = {}
    for sid, cm in convs.items():
        tB.update({(sid, k): v for k, v in within_norm(cm, "Blev").items()})
    for m in msgs:
        m["B"] = tB[(m["sample_id"], m["msg_index"])]
        m["Alog"] = math.log1p(m["A"] * 10)      # compressed usefulness (A is mostly zero)
    train_idx = [j for j, m in enumerate(msgs) if split[m["sample_id"]] == "train"]
    train = [msgs[j] for j in train_idx]
    vec = TfidfVectorizer(min_df=2, sublinear_tf=True, stop_words="english")
    vec.fit([m["text"] for m in train])
    Xtr = vec.transform([m["text"] for m in train])
    Xall = vec.transform([m["text"] for m in msgs])
    groups = np.array([m["sample_id"] for m in train])
    yA = np.array([m["A"] for m in train]); yB = np.array([m["B"] for m in train])
    yAlog = np.array([m["Alog"] for m in train]); yAB = (yA + yB) / 2

    # class-balanced weights for usefulness: nonzero messages get weight so that
    # the weighted share of nonzero equals 0.5 (DenseWeight-style balance, train only)
    nz = yA > 0
    w_bal = np.where(nz, 0.5 / nz.mean(), 0.5 / (1 - nz.mean()))

    mA = Ridge(alpha=10.0).fit(Xtr, yA)
    mB = Ridge(alpha=3.0).fit(Xtr, yB)
    mAbal = Ridge(alpha=10.0).fit(Xtr, yA, sample_weight=w_bal)
    mAlog = Ridge(alpha=10.0).fit(Xtr, yAlog)
    mAB = Ridge(alpha=5.0).fit(Xtr, yAB)

    # out-of-fold predictions on train (grouped by conversation) for the stacker
    oofA = np.zeros(len(train)); oofB = np.zeros(len(train))
    for tr, te in GroupKFold(n_splits=5).split(Xtr, yA, groups):
        oofA[te] = Ridge(alpha=10.0).fit(Xtr[tr], yA[tr]).predict(Xtr[te])
        oofB[te] = Ridge(alpha=3.0).fit(Xtr[tr], yB[tr]).predict(Xtr[te])
    stacker = LinearRegression().fit(np.vstack([oofA, oofB]).T, yA)

    pA = mA.predict(Xall); pB = mB.predict(Xall)
    pAbal = mAbal.predict(Xall); pAlog = mAlog.predict(Xall); pAB = mAB.predict(Xall)
    pstack = stacker.predict(np.vstack([pA, pB]).T)
    trA = mA.predict(Xtr); trB = mB.predict(Xtr)
    zA = (pA - trA.mean()) / trA.std(); zB = (pB - trB.mean()) / trB.std()
    sA = 1 / (1 + np.exp(-zA)); sB = 1 / (1 + np.exp(-zB))

    combos = {
        "A_usefulness": pA,
        "B_overview": pB,
        "A_balanced_weights": pAbal,
        "A_log_target": pAlog,
        "AB_label_average_target": pAB,
        "C_equal_z": zA + zB,
        "W_0.2A": 0.2 * zA + 0.8 * zB,
        "W_0.4A": 0.4 * zA + 0.6 * zB,
        "W_0.6A": 0.6 * zA + 0.4 * zB,
        "W_0.8A": 0.8 * zA + 0.2 * zB,
        "PROD_sigmoid": sA * sB,
        "MIN_z": np.minimum(zA, zB),
        "MAX_z": np.maximum(zA, zB),
        "GATE_A_times_B": zA * (1 + sB),
        "STACK_linear": pstack,
    }
    score_of = {name: np.asarray(arr, dtype=float) for name, arr in combos.items()}
    score_of["LEN_words"] = np.array([m["words"] for m in msgs], dtype=float)

    # ---- helper: radius per message for a combo score -------------------
    index = {(m["sample_id"], m["msg_index"]): j for j, m in enumerate(msgs)}
    def radius_map(name):
        arr = score_of[name]
        rmap = {}
        for sid, cm in convs.items():
            raw = {m["msg_index"]: float(arr[index[(sid, m["msg_index"])]]) for m in cm}
            rad = causal(cm, raw, M0)
            for k, v in rad.items():
                rmap[index[(sid, k)]] = v
        return np.array([rmap[j] for j in range(len(msgs))])

    ans = [pr for pr in probes if pr["probe_type"] == "answerable" and pr["evidence_ids"]]
    qtext = {(sid, j): q["question"] for sid, qs in qa.items() for j, q in enumerate(qs)}
    cos_cache = {}
    def cos_vec(sid, pr):
        key = (sid, pr["question_index"])
        if key not in cos_cache:
            cm = convs[sid]
            q = vec.transform([qtext[(sid, int(pr["question_index"]))]])
            Xm = vec.transform([m["text"] for m in cm])
            cos_cache[key] = (Xm @ q.T).toarray().ravel()
        return cos_cache[key]

    def recall(part, B, rad_arr=None, lam=0.0):
        hits = []
        for pr in ans:
            sid = pr["sample_id"]
            if split[sid] != part: continue
            cm = convs[sid]
            c = cos_vec(sid, pr)
            if rad_arr is None:
                sc = c
            else:
                sc = c + lam * np.array([rad_arr[index[(sid, m["msg_index"])]] for m in cm])
            order = sorted(range(len(cm)), key=lambda j: (-sc[j], cm[j]["msg_index"]))
            used = 0; sel = set()
            for j in order:
                if used + cm[j]["words"] > B: break
                used += cm[j]["words"]; sel.add(cm[j]["dia_id"])
            hits.append(int(bool(set(pr["evidence_ids"].split(";")) & sel)))
        return hits

    def mean(h): return sum(h) / len(h)

    def rho_part(part, arr, tgt):
        pool = [j for j, m in enumerate(msgs) if split[m["sample_id"]] == part]
        y = np.array([msgs[j][tgt] for j in pool]); x = arr[pool]
        per = []
        for sid in sorted({msgs[j]["sample_id"] for j in pool}):
            idx = [k for k, j in enumerate(pool) if msgs[j]["sample_id"] == sid]
            per.append(rho(list(x[idx]), list(y[idx])))
        return round(float(rho(list(x), list(y))), 4), round(float(np.nanmedian(per)), 4)

    def partial_A(part, rad):
        pool = [j for j, m in enumerate(msgs) if split[m["sample_id"]] == part]
        r = rad[pool]; y = np.array([msgs[j]["A"] for j in pool])
        w = np.log1p(np.array([msgs[j]["words"] for j in pool], dtype=float))
        A = np.vstack([np.ones_like(w), w]).T
        def res(v):
            b, *_ = np.linalg.lstsq(A, v, rcond=None); return v - A @ b
        return round(float(spearmanr(res(r), res(y)).correlation), 4)

    # ---- DEV sweep -----------------------------------------------------
    dev_rows = {}
    rad_maps = {}
    for name in combos:
        rad = radius_map(name); rad_maps[name] = rad
        rA = rho_part("dev", rad, "A"); rB = rho_part("dev", rad, "B")
        pA_partial = partial_A("dev", rad)
        by_lam = {lam: round(mean(recall("dev", 100, rad, lam)), 4) for lam in LAMS}
        lam_star = max(LAMS, key=lambda l: (by_lam[l], -abs(l - 0.2)))
        dev_rows[name] = {
            "rho_A_pooled": rA[0], "rho_A_per_conv_median": rA[1],
            "rho_B_pooled": rB[0], "rho_B_per_conv_median": rB[1],
            "partial_rho_A_given_loglen": pA_partial,
            "recall100_by_lambda": by_lam, "lambda_star": lam_star,
            "recall100_dev_best": by_lam[lam_star],
        }
    # controls on dev
    flat = round(mean(recall("dev", 100, None, 0.0)), 4)
    length_rad = np.array([m["words"] / max(x["words"] for x in msgs) for m in msgs])
    len_by_lam = {lam: round(mean(recall("dev", 100, length_rad, lam)), 4) for lam in LAMS}
    dev_rows["_control_flat_cosine"] = {"recall100_dev": flat}
    dev_rows["_control_length_only"] = {"recall100_by_lambda": len_by_lam,
                                       "recall100_dev_best": max(len_by_lam.values())}

    # ---- SELECTION (pre-registered rule) ----------------------------------
    cands = [n for n in combos]
    top = max(dev_rows[n]["recall100_dev_best"] for n in cands)
    near = [n for n in cands if top - dev_rows[n]["recall100_dev_best"] <= 0.005]
    winner = max(near, key=lambda n: dev_rows[n]["partial_rho_A_given_loglen"])

    # ---- TEST, once, for winner and fixed baselines ------------------------
    test_rows = {}
    for name in sorted({winner, "A_usefulness", "C_equal_z"}):
        rad = rad_maps[name]; lam = dev_rows[name]["lambda_star"]
        test_rows[name] = {"lambda_from_dev": lam,
                           "recall_any": {B: round(mean(recall("test", B, rad, lam)), 4) for B in [50, 100, 200, 400]}}
    flat_t = {B: round(mean(recall("test", B, None, 0.0)), 4) for B in [50, 100, 200, 400]}
    lam_len = max(LAMS, key=lambda l: len_by_lam[l])
    len_t = {B: round(mean(recall("test", B, length_rad, lam_len)), 4) for B in [50, 100, 200, 400]}
    rng = random.Random(0)
    hw = recall("test", 100, rad_maps[winner], dev_rows[winner]["lambda_star"])
    ha = recall("test", 100, rad_maps["A_usefulness"], dev_rows["A_usefulness"]["lambda_star"])
    hl = recall("test", 100, length_rad, lam_len)
    def boot(a, b):
        n = len(a); d = []
        for _ in range(1000):
            s = [rng.randrange(n) for _ in range(n)]
            d.append(sum(a[i] - b[i] for i in s) / n)
        d.sort(); return [round(d[25], 4), round(d[974], 4)], round((sum(a) - sum(b)) / n, 4)
    out = {
        "rule": "winner = max DEV recall@100 (tie 0.005 -> higher DEV partial rho_A|loglen); test once",
        "winner": winner,
        "dev": dev_rows,
        "test": {"flat_cosine": flat_t, "length_only_control": len_t, **test_rows},
        "paired_test_B100": {"winner_minus_A": boot(hw, ha), "winner_minus_length": boot(hw, hl),
                             "A_minus_length": boot(ha, hl)},
        "n_test_probes": len(hw),
    }
    json.dump(out, open(f"{ROOT}/research/pilot/results_pilot3_sweep.json", "w"), indent=2, default=str)
    print(json.dumps({"winner": winner, "top_dev": top, "near": near}, indent=1))
    for n in cands:
        r = dev_rows[n]
        print(f"{n:24s} devR100={r['recall100_dev_best']:.4f} lam={r['lambda_star']} "
              f"rhoA={r['rho_A_pooled']:.3f}/{r['rho_A_per_conv_median']:.3f} "
              f"rhoB={r['rho_B_pooled']:.3f}/{r['rho_B_per_conv_median']:.3f} partialA={r['partial_rho_A_given_loglen']:.3f}")
    print("controls dev flat", flat, "len best", max(len_by_lam.values()))
    print(json.dumps(out["test"], indent=1, default=str)[:3000])
    print(json.dumps(out["paired_test_B100"], indent=1))

if __name__ == "__main__":
    main()
