"""Pilot numbers for the ThetaTree radius design (research only, not the public package).

Inputs (not stored in Git):
  - datasets/thetatree-locomo-r-v2/{messages,probes,split}.csv   (labels, on main)
  - /tmp/locomo/locomo10.json  (original LoCoMo text, CC BY-NC, fetched at run time)
Text model: TF-IDF + ridge (pilot proxy; the planned embedder is MiniLM-L6, not available here).
Fitting uses TRAIN only. DEV picks settings. TEST is read once at the end.
"""
import csv, json, math, random, statistics, sys
from collections import defaultdict
import numpy as np
from scipy.stats import spearmanr
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import Ridge

ROOT = "/home/user/ThetaTree"
DS = f"{ROOT}/datasets/thetatree-locomo-r-v2"
LOC = "/tmp/locomo/locomo10.json"
M0 = 10          # min earlier messages before a z-score is used (cold start)
BUDGETS = [50, 100, 200, 400]

def load():
    raw = json.load(open(LOC))
    text = {}
    qa = {}
    for x in raw:
        sid = x["sample_id"]
        qa[sid] = x["qa"]
        for k in x["conversation"]:
            if k.startswith("session_") and not k.endswith("date_time"):
                for t in x["conversation"][k]:
                    text[(sid, t["dia_id"])] = t["text"]
    msgs = list(csv.DictReader(open(f"{DS}/messages.csv")))
    for m in msgs:
        m["text"] = text[(m["sample_id"], m["dia_id"])]
        m["session"] = int(m["session"]); m["msg_index"] = int(m["msg_index"])
        m["A"] = float(m["A2_norm"]); m["Blev"] = float(m["B_level"])
        m["age"] = int(m["age"]); m["words"] = len(m["text"].split())
    probes = list(csv.DictReader(open(f"{DS}/probes.csv")))
    split = {r["sample_id"]: r["split"] for r in csv.DictReader(open(f"{DS}/split.csv"))}
    return msgs, probes, qa, split

def per_conv(msgs):
    out = defaultdict(list)
    for m in msgs:
        out[m["sample_id"]].append(m)
    for v in out.values():
        v.sort(key=lambda m: m["msg_index"])
    return out

def causal_radius(conv_msgs, raw, mode="session_end"):
    """Radius from raw score with the history rule.
    session_end: message in session k uses scores of sessions < k (session 1: earlier msgs in session 1).
    so_far: uses all earlier messages (S-write comparator).
    Cold start: fewer than M0 history messages -> 0.5.
    Returns dict msg_index -> radius in (0,1)."""
    out = {}
    for m in conv_msgs:
        i = m["msg_index"]
        if mode == "so_far":
            hist = [raw[x["msg_index"]] for x in conv_msgs if x["msg_index"] < i]
        else:
            if m["session"] == 1:
                hist = [raw[x["msg_index"]] for x in conv_msgs
                        if x["session"] == 1 and x["msg_index"] < i]
            else:
                hist = [raw[x["msg_index"]] for x in conv_msgs if x["session"] < m["session"]]
        if len(hist) < M0:
            out[i] = 0.5
            continue
        mu = float(np.mean(hist)); sd = max(float(np.std(hist)), 1e-3)
        z = (raw[i] - mu) / sd
        out[i] = 1 / (1 + math.exp(-z))
    return out

def cdf_so_far(conv_msgs, raw):
    """Comparator: within-conversation percentile of raw score among earlier messages (all earlier)."""
    out = {}
    for m in conv_msgs:
        i = m["msg_index"]
        hist = [raw[x["msg_index"]] for x in conv_msgs if x["msg_index"] < i]
        out[i] = 0.5 if len(hist) < M0 else sum(h <= raw[i] for h in hist) / len(hist)
    return out

def within_norm(conv_msgs, key):
    mx = max(m[key] for m in conv_msgs) or 1.0
    return {m["msg_index"]: m[key] / mx for m in conv_msgs}

def rho(a, b):
    if len(a) < 3 or len(set(a)) < 2 or len(set(b)) < 2:
        return float("nan")
    return float(spearmanr(a, b).correlation)

def main():
    msgs, probes, qa, split = load()
    convs = per_conv(msgs)
    train = [m for m in msgs if split[m["sample_id"]] == "train"]
    dev = [m for m in msgs if split[m["sample_id"]] == "dev"]
    test = [m for m in msgs if split[m["sample_id"]] == "test"]
    res = {"n_messages": len(msgs), "n_train": len(train), "n_dev": len(dev), "n_test": len(test)}

    # ---- A. label facts -------------------------------------------------
    for name, part in [("train", train), ("dev", dev), ("test", test)]:
        a = [m["A"] for m in part]; b = [m["Blev"] for m in part]
        res[f"{name}_A_mean"] = round(statistics.mean(a), 4)
        res[f"{name}_A_share_zero"] = round(sum(x == 0 for x in a) / len(a), 4)
        res[f"{name}_Blevel_share_1"] = round(sum(x == 1 for x in b) / len(b), 4)
    # per-conversation normalised overview target
    tgtB = {}
    for sid, cm in convs.items():
        tgtB.update({(sid, k): v for k, v in within_norm(cm, "Blev").items()})
    for m in msgs:
        m["B"] = tgtB[(m["sample_id"], m["msg_index"])]
    res["corr_A_B_pooled_all"] = round(float(spearmanr([m["A"] for m in msgs],
                                                       [m["Blev"] for m in msgs]).correlation), 4)

    # ---- B. text model (train-only fit) ---------------------------------
    vec = TfidfVectorizer(min_df=2, sublinear_tf=True, stop_words="english")
    vec.fit([m["text"] for m in train])
    X = {id(m): None for m in []}
    def feats(part):
        return vec.transform([m["text"] for m in part])
    Xtr, Xdv, Xte = feats(train), feats(dev), feats(test)
    ytrA = np.array([m["A"] for m in train]); ytrB = np.array([m["B"] for m in train])
    best = {}
    for alpha in [0.3, 1.0, 3.0, 10.0]:
        for tgt, ytr in [("A", ytrA), ("B", ytrB)]:
            mdl = Ridge(alpha=alpha).fit(Xtr, ytr)
            p = mdl.predict(Xdv)
            yd = np.array([m[tgt] for m in dev])
            r = rho(list(p), list(yd))
            if tgt not in best or r > best[tgt][1]:
                best[tgt] = (alpha, r)
    res["ridge_alpha_dev"] = {k: v[0] for k, v in best.items()}
    res["ridge_dev_rho_pooled"] = {k: round(v[1], 4) for k, v in best.items()}
    models = {k: Ridge(alpha=best[k][0]).fit(Xtr, ytrA if k == "A" else ytrB) for k in ["A", "B"]}
    train_mse = {k: float(np.mean((models[k].predict(Xtr) - (ytrA if k == "A" else ytrB)) ** 2))
                 for k in ["A", "B"]}
    raw_all = {}
    for part, Xp in [(msgs, None)]:
        pass
    Xall = vec.transform([m["text"] for m in msgs])
    pA = models["A"].predict(Xall); pB = models["B"].predict(Xall)
    idx = {id(m): j for j, m in enumerate(msgs)}
    for j, m in enumerate(msgs):
        m["pA"] = float(pA[j]); m["pB"] = float(pB[j])

    # ---- C. radius rules and relativity (ρ with own-conversation target) -----
    def radius_table(score_key):
        out = {}
        for sid, cm in convs.items():
            raw = {m["msg_index"]: m[score_key] for m in cm}
            out[sid] = {
                "causal_session_end": causal_radius(cm, raw, "session_end"),
                "causal_so_far": causal_radius(cm, raw, "so_far"),
                "cdf_so_far": cdf_so_far(cm, raw),
            }
        return out
    R = {"pA": radius_table("pA"), "pB": radius_table("pB")}
    # global comparator: percentile of raw score among ALL train messages
    trA = np.array([m["pA"] for m in train])
    for m in msgs:
        m["global_pct_pA"] = float((trA <= m["pA"]).mean())

    def rho_split(part_name, key_fn, tgt):
        pool = [m for m in msgs if split[m["sample_id"]] == part_name]
        per = []
        for sid in sorted({m["sample_id"] for m in pool}):
            cm = [m for m in pool if m["sample_id"] == sid]
            per.append(rho([key_fn(m) for m in cm], [m[tgt] for m in cm]))
        allr = rho([key_fn(m) for m in pool], [m[tgt] for m in pool])
        return round(allr, 4), round(float(np.nanmedian(per)), 4), [round(x, 3) for x in per]

    relat = {}
    for part_name in ["dev", "test"]:
        for tgt in ["A", "B"]:
            for rule in ["causal_session_end", "causal_so_far", "cdf_so_far"]:
                key = lambda m, rule=rule, tgt=tgt: R["pA" if tgt == "A" else "pB"][m["sample_id"]][rule][m["msg_index"]]
                pooled, med, per = rho_split(part_name, key, tgt)
                relat[f"{part_name}|target={tgt}|{rule}"] = {"rho_pooled": pooled, "rho_per_conv_median": med, "per_conv": per}
            relat[f"{part_name}|target={tgt}|global_percentile"] = dict(zip(
                ["rho_pooled", "rho_per_conv_median", "per_conv"],
                rho_split(part_name, lambda m: m["global_pct_pA"], tgt)))
            relat[f"{part_name}|target={tgt}|age_control"] = dict(zip(
                ["rho_pooled", "rho_per_conv_median", "per_conv"],
                rho_split(part_name, lambda m: -m["age"], tgt)))
            relat[f"{part_name}|target={tgt}|length_control"] = dict(zip(
                ["rho_pooled", "rho_per_conv_median", "per_conv"],
                rho_split(part_name, lambda m: m["words"], tgt)))
            relat[f"{part_name}|target={tgt}|oracle_full_conv_norm"] = dict(zip(
                ["rho_pooled", "rho_per_conv_median", "per_conv"],
                rho_split(part_name, lambda m: m[tgt], tgt)))
    res["relativity"] = relat

    # ---- D. retrieval (probe pool = whole conversation, budget in words) ----
    qtext = {}
    for sid, qs in qa.items():
        for j, q in enumerate(qs):
            qtext[(sid, j)] = q["question"]
    ans = [p for p in probes if p["probe_type"] == "answerable" and p["evidence_ids"]]
    def budget_recall(scores_fn, part_name, B):
        hits = 0; n = 0; hit_list = []
        for p in ans:
            sid = p["sample_id"]
            if split[sid] != part_name:
                continue
            cm = convs[sid]
            order = scores_fn(sid, p, cm)
            ev = set(p["evidence_ids"].split(";"))
            # evidence ids are dia_ids
            used = 0; sel = set()
            for m in order:
                if used + m["words"] > B:
                    break
                used += m["words"]; sel.add(m["dia_id"])
            ok = len(ev & sel) > 0
            hits += ok; n += 1; hit_list.append(int(ok))
        return (hits / n if n else float("nan")), n, hit_list

    # TF-IDF cosine of query vs message (vectorizer fitted on train)
    def cos_scores(sid, p, cm):
        q = vec.transform([qtext[(sid, int(p["question_index"]))]])
        Xm = vec.transform([m["text"] for m in cm])
        return (Xm @ q.T).toarray().ravel()

    def order_by(score, cm):
        idx_sorted = sorted(range(len(cm)), key=lambda j: (-score[j], cm[j]["msg_index"]))
        return [cm[j] for j in idx_sorted]

    methods = {
        "M0_recency": lambda sid, p, cm: sorted(cm, key=lambda m: -m["msg_index"]),
        "M1_flat_cosine": lambda sid, p, cm: order_by(cos_scores(sid, p, cm), cm),
    }
    # M3: cos + lam * radius (radius from causal session-end rule on pA), lam chosen on dev
    def m3_factory(lam, rkey, rule, oracle=False):
        def f(sid, p, cm):
            c = cos_scores(sid, p, cm)
            if oracle:
                r = np.array([m[rkey] for m in cm])
            else:
                rd = R["pA" if rkey == "A" else "pB"][sid][rule]
                r = np.array([rd[m["msg_index"]] for m in cm])
            return order_by(c + lam * r, cm)
        return f

    dev_scores = {}
    for name, fn in methods.items():
        for B in BUDGETS:
            dev_scores[(name, B)] = budget_recall(fn, "dev", B)[0]
    lam_grid = [0.0, 0.1, 0.2, 0.3, 0.5, 1.0]
    lam_best = {}
    for rule in ["causal_session_end", "cdf_so_far"]:
        for tgt in ["A", "B"]:
            scores = {lam: budget_recall(m3_factory(lam, tgt, rule), "dev", 100)[0] for lam in lam_grid}
            lam_best[f"{rule}|{tgt}"] = max(lam_grid, key=lambda l: scores[l])
            dev_scores[f"M3 {rule} {tgt} dev@100 by lam"] = {str(k): round(v, 4) for k, v in scores.items()}
    res["lambda_dev"] = lam_best

    test_out = {}
    for name, fn in methods.items():
        test_out[name] = {}
        for B in BUDGETS:
            r, n, _ = budget_recall(fn, "test", B)
            test_out[name][B] = round(r, 4)
        res["n_test_answerable_probes"] = n
    for rule in ["causal_session_end", "cdf_so_far"]:
        for tgt in ["A", "B"]:
            key = f"M3 {rule} target={tgt} lam={lam_best[f'{rule}|{tgt}']}"
            test_out[key] = {B: round(budget_recall(m3_factory(lam_best[f"{rule}|{tgt}"], tgt, rule), "test", B)[0], 4)
                             for B in BUDGETS}
    test_out["ORACLE M3 (target as radius, lam=0.3)"] = {
        B: round(budget_recall(m3_factory(0.3, "A", None, oracle=True), "test", B)[0], 4) for B in BUDGETS}
    res["retrieval_test_recall_any"] = test_out
    res["retrieval_dev_recall_any"] = {str(k): v for k, v in dev_scores.items() if isinstance(v, float)}

    # bootstrap CI: M3 (causal, A, chosen lam) minus M1 at B=100 on test
    base = budget_recall(methods["M1_flat_cosine"], "test", 100)[2]
    key_lam = lam_best["causal_session_end|A"]
    m3 = budget_recall(m3_factory(key_lam, "A", "causal_session_end"), "test", 100)[2]
    rng = random.Random(0)
    diffs = []
    n = len(base)
    for _ in range(1000):
        s = [rng.randrange(n) for _ in range(n)]
        diffs.append(sum(m3[i] - base[i] for i in s) / n)
    diffs.sort()
    res["test_B100_M3_minus_M1_diff"] = round((sum(m3) - sum(base)) / n, 4)
    res["test_B100_M3_minus_M1_ci95"] = [round(diffs[25], 4), round(diffs[974], 4)]

    # ---- E. loss-level combination (UW-SO style weights, one temperature T on dev) ----
    yd_A = np.array([m["A"] for m in dev]); yd_B = np.array([m["B"] for m in dev])
    pdA = models["A"].predict(Xdv); pdB = models["B"].predict(Xdv)
    lossA = train_mse["A"]; lossB = train_mse["B"]
    comb = {}
    for T in [0.5, 1.0, 2.0, 5.0]:
        wA = math.exp((1 / lossA) / T); wB = math.exp((1 / lossB) / T)
        s = wA / (wA + wB), wB / (wA + wB)
        comb[T] = {"wA": round(s[0], 4), "wB": round(s[1], 4)}
    res["combined_weights_uwso"] = comb
    res["train_mse"] = {k: round(v, 5) for k, v in train_mse.items()}

    json_path = f"{ROOT}/research/pilot/results_pilot.json"
    json.dump(res, open(json_path, "w"), indent=2, default=str)
    print(json.dumps(res, indent=1, default=str)[:12000])

if __name__ == "__main__":
    main()
