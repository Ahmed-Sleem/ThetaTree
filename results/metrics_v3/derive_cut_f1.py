"""Derive recall/precision/F1 at the prevalence cut from numbers already saved in
results/ALL_NUMBERS.md section 13.1. At the cut, #predicted positives = #true positives,
so precision = recall = F1 = TPR. Two equations (accuracy, balanced accuracy) solve for TPR and TNR.
acc = p*TPR + (1-p)*TNR ; BA = (TPR+TNR)/2 ; p = prevalence of 'cited >= 1' (1 - 0.7569)."""
p = 1 - 0.7569
rows = {
 "length_only":   (0.7402, 0.6471),
 "ridge_A2":      (0.7698, 0.6873),
 "mlp_A2":        (0.7570, 0.6698),
 "mlp_A2_wtd":    (0.7537, 0.6654),
 "mlp_bce_wtd":   (0.7591, 0.6727),
 "gru_A2_wtd":    (0.6526, 0.5280),
}
print(f"prevalence p = {p:.4f}")
print(f"{'arm':14s} {'acc':>6s} {'BA':>6s} {'TPR=rec=prec=F1':>16s} {'TNR':>6s} {'chk_acc':>8s}")
for arm, (acc, ba) in rows.items():
    T = (acc - 2*(1-p)*ba) / (2*p - 1)
    N = 2*ba - T
    chk = p*T + (1-p)*N
    print(f"{arm:14s} {acc:6.4f} {ba:6.4f} {T:16.4f} {N:6.4f} {chk:8.4f}")
