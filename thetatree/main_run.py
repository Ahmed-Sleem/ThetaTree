"""Run the whole grouped evaluation: baselines M0-M2, M3, controls, statistics (§13)."""
from thetatree import analysis, m3, evaluate
from thetatree.locomo import FOLDS


def run_folds(ctx, on_fold=None):
    """Run the five outer folds. on_fold(name, output) is called after each one."""
    outs = []
    for name, pair in FOLDS:
        fo = m3.run_fold(ctx, name, pair, None)
        outs.append(fo)
        if on_fold:
            on_fold(name, fo)
    return outs


def summarise(ctx, baseline_rows, fold_outputs):
    """All pooled numbers and pass marks from the baselines and the five folds."""
    n_probes = len(ctx["probes"])
    table = analysis.recall_table(ctx, baseline_rows, fold_outputs)
    boot = analysis.boot_indices(n_probes)
    pooled = analysis.pooled_stats(ctx, table, boot)
    msgs = [m for fo in fold_outputs for m in fo["messages"]]
    sids = [sid for _, pair in FOLDS for sid in pair]
    boot_msg = analysis.boot_indices(len(msgs))
    return {
        "n_probes": n_probes,
        "n_messages_heldout": len(msgs),
        "pooled": pooled,
        "per_fold": {name: {m: {B: analysis.fold_recall(ctx, table, m, B, name) for B in analysis.BUDGETS}
                            for m in list(table)} for name, _ in FOLDS},
        "budget_comparisons": analysis.budget_comparisons(table, pooled, boot),
        "T1_T3": analysis.t1_t3(ctx, table, pooled, boot),
        "T2": analysis.t2_radius(msgs, boot_msg),
        "T2b": analysis.t2b_per_conversation(msgs, sids),
        "G1": analysis.g1_dev(fold_outputs),
        "T4": {"status": "not run",
               "reason": "the length head is deterministic (closed-form ridge): two seeds would give identical "
                         "numbers, so no seed variation exists to measure in this model"},
    }
