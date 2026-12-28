# LoCoMo data issues found during scoring prep (rule R1-E)

Checked on `data/locomo/data/locomo10.json`, 2026-12-27. The raw file is not changed; these rules are applied when tallying evidence.

| Conv | Raw value | Issue | Rule |
|---|---|---|---|
| conv-26 | `"D8:6; D9:17"` | Two ids in one string | Split on `;` → 2 ids |
| conv-43 | `"D:11:26"` | Typo | Fix to `D11:26` (logged) |
| conv-49 | three space-separated groups (11 ids) | Space-separated | Split on spaces |
| conv-42 | `"D"` | Bare token, no number | Drop (do not guess `D1:16`) |
| conv-42 | `D10:19` | Not in the conversation (session 10 ends at D10:16) | Drop, log |
| conv-47 | `D4:36` | Not in the conversation (session 4 ends at D4:25) | Drop, log |
| conv-50 | `D30:05` | Zero-padded typo; **correction 2026-12-28: `D30:5` does exist** (Dave's vintage-camera message), so the earlier "not in the conversation" premise was wrong | Repair to `D30:5` (logged), same treatment as conv-43's `D:11:26` |

Counts:
- List elements as stored: **2,815**
- After split, typo fix, bare-token drop, and per-question dedup: **2,822**
- After dropping the unresolved ids: **2,819** (this was the expected evidence total until the conv-50 correction below)
- **Correction 2026-12-28:** `D30:05` was wrongly recorded as unresolved — `D30:5` exists, so it is repaired rather than dropped. conv-50 therefore counts **269** references instead of 268: the token contributes its citation to `D30:5` (which already had one) and is no longer discarded. The expected evidence total is **2,821**, not 2,819. Arithmetic is in `data/derived/r_labels/worksheets/conv-50_A.md`.
- **Correction 2026-12-28 (auditor):** conv-50's worksheet counted `D4:5` twice inside question q6 ("What are Dave's dreams?"). Rule R1-E counts each id once per question. The conv-50 total is therefore **268** (not 269), and the grand expected total is **2,820** (not 2,821). The `A_raw` of `D4:5` is corrected from 2,020 to 1,515 and its `A_norm` from 0.7495 to 0.5622 (max unchanged at 2,695).

