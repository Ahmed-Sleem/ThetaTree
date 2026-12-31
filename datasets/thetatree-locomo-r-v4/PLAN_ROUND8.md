# PLAN — ThetaTree dataset v4, round 8 (redo from scratch, strict discipline)

Read `RULES_ROUND8.md` first; it is the rulebook. This plan is the sequence of work.

## Phase 0 — Reset

1. Confirm branch `arena/9a495d0e-thetatree`, clean tree, on top of the merged main
   `391e422`. (Done: commits `2840e6a` setup, `68e0fa5` old conv-26 — the old conv-26
   labels are now superseded and will be rebuilt.)
2. Delete the old conv-26 round-8 label files (scores, changes, changes_map, recheck,
   worklog, trajectory) — they carry the over-retention defect. The redo rebuilds them
   with the strict discipline.
3. Confirm message counts vs `datasets/thetatree-locomo-r/messages.csv`
   (`sample_id` column) for all 10 conversations:
   conv-26 419, conv-42 629, conv-43 680, conv-48 681, conv-49 509, conv-50 568,
   conv-30 369, conv-44 675, conv-41 663, conv-47 689.
4. Confirm `data/locomo/data/locomo10.json` is present (LoCoMo text).

## Phase 1 — Per-conversation labelling loop (do one conversation at a time, in order)

Order: conv-26 (419), conv-42 (629), conv-43 (680), conv-48 (681), conv-49 (509),
conv-50 (568), conv-30 (369), conv-44 (675), conv-41 (663), conv-47 (689).

For each conversation `S` with N messages:

1. **Read the conversation in 50-message chunks** (print messages via
   `load_locomo_text`), reading enough to judge each step.
2. **Write the scores file in 50-line chunks**, appending. Line `t` = `t<TAB>` + scores
   for messages `0..t` judged by reading `t+1` under the strict scale (Rules §3):
   only what `t+1` uses is non-zero; everything else 0.
   - Start line 0 from the last-step rule (message 0, own-topic follow-up).
   - Carry-forward from line `t-1`; change only on a reason from `t+1`.
3. **After each 50-step chunk:**
   a. Run `awk` count check (line `t` has `t+1` values).
   b. Spread check (Rules §7): >60% same value in the chunk's changed values → re-judge
      the chunk; twice in the same chunk → STOP and report.
   c. Run `python3 scripts/check_r_v4.py S --partial` (missing-changes-row FAILs are
      expected until the CSV is built; fix any structural errors).
   d. **Periodic direction recheck (Rules §8.1):** every ~2 chunks (~100 steps), pick
      ≈5 finished steps, re-judge blind (second answers to
      `/tmp/recheck_S_<chunk>.txt` BEFORE opening the score file), compare direction.
      If systematic disagreement, re-judge the affected chunk now — do not let it
      compound.
4. **After all N lines are written:** build `S_changes.csv` mechanically from the scores
   (Rules §10): one ARRIVAL per step + one CHANGE per differing earlier message, with
   specific code+note (≤10 words, no commas). Verify CSV ↔ scores consistency.
5. **End-of-conversation recheck (Rules §8.2):** `random.sample(range(N),10)`; re-judge
   each sampled line blind; write `S_recheck.csv`. Report agreement. <90% → re-judge
   suspect steps and report.
6. **Write `S_worklog.md`:** per 50-step chunk the range, spread count, and a per-step
   refer/continue/drop line.
7. **Final checks:** `check_r_v4.py S` must print PASS. Only then `--write-gz`.
8. **Update CHANGELOG** with the entry (N, up/down/other, arrival, recheck agreement,
   spread stops, problems).
9. **Commit + push** to `arena/9a495d0e-thetatree` (labels, trajectory, worklog,
   recheck; CHANGELOG).

## Phase 2 — Final report (after all 10)

Per conversation: N, changes by code, OTHER count, spread stops, recheck agreement,
PASS/FAIL, commit id. List every stop/problem. Explicit statement if any conversation
was judged by a method other than reading (it should be: none).

## Hard invariants (check before every commit)

- Every value judged by reading `t+1` only; strict drop discipline; no background at
  5–8 when `t+1` does not use it.
- Scores file: N lines, line `t` = `t+1` values in 0–10.
- Changes CSV matches scores exactly; codes valid; directions match; notes ≤10 words,
  no commas, specific; OTHER has a note.
- Recheck files written blind; first answer stays.
- `--write-gz` only after a PASS.
- Push only to `arena/9a495d0e-thetatree`; never force-push.
