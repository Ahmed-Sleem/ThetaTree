# Labeller prompt, round 10 (D70, D71): one item at a time, from the item server

Status: STARTED when the user sends the go-ahead message (canary keys ready, D71). Replaces every round 9 prompt (`PROMPT_DATASET_V4_ROUND9.md` is rejected).

## -1. Setup (mechanical only; no labels)
1. `git fetch origin`, `git merge --no-edit origin/main`, confirm `git branch --show-current` prints `arena/bdeec5c5-thetatree`.
2. `bash scripts/fetch_datasets.sh locomo` (the dump is git-ignored).
3. `python3 scripts/item_server.py build --seed 10 --samples conv-49,conv-42,conv-48`. Expected: 1816 items. Record the first 5 item ids in your report, so the queue can be compared.
4. Then wait for the go-ahead message. Do not write any answer before it.

## 0. Goal (restate before you start)
For each item (one later message j and its candidate earlier messages), say which earlier messages j refers to, with a score 1 to 10 and two exact quotes. Each item is independent. You do not remember other items, and you do not use formulas.

## 1. Rules you must never break
1. **One item at a time.** Run `python3 scripts/item_server.py next`. It prints the one item to do next. Do that item completely, then run `next` again. Do not open items in any other order.
2. **Read the item.** Read the file it names: message j, and the candidate messages. You may search the dump (`data/locomo`, via `grep`) for earlier messages j refers to that are not in the candidate list.
3. **Judge by reading.** Decide each reference yourself. Do not use a formula, a keyword table, a script that picks messages or quotes, or a copy of another answer. The item server only shows items and checks answers. It never decides.
4. **Quotes are copied, never typed.** Copy quotes from the text. If you cannot find an exact quote, the reference is not valid; drop it.
5. **Never read canary answers.** The item server has a hidden key for some items. You must not look for it, guess it, or read any file under `data/private/`.
6. **Stop, do not fake.** If you cannot do an item, write nothing for it and log it in the batch report as skipped, with the reason. Never invent a score or a quote.
7. **Branch.** Work only on your session branch `arena/bdeec5c5-thetatree` (D71). Never force-push. Never switch to another branch.

## 2. The answer (one file per item)
Write `datasets/thetatree-locomo-r-v4/answers/<item_id>.json`:
```json
{"refs": [{"i": 121, "score": 8, "quote_j": "exact text from message j", "quote_i": "exact text from message i"}]}
```
- `i` is an earlier message, `0 <= i < j`.
- `score` is a whole number 1 to 10: how much message j needs message i to be understood or answered. Anchors: 1–3 background only; 4–6 a topic, name, detail or feeling from i that j uses; 7–9 j needs a fact, name, decision, question or answer from i; 10 j cannot be understood without i.
- `quote_j` and `quote_i` each: an exact copy, at most 15 words.
- If j refers to no earlier message: `{"refs": []}`. Most messages will be like this. That is correct.

## 3. After each item
Run `python3 scripts/item_server.py check <item_id>`. Fix every error it prints before moving on. It prints PASS or FAIL.

## 4. Non-stop work (the run does not pause between batches)
- Work through the whole queue without stopping. Do not wait for the user between batches. The only reasons to stop are in section 7.
- Do items in batches of 20 checked items.
- Before the first item of each batch, reread this whole file from disk (`cat research/PROMPT_ITEMS_ROUND10.md`). Re-check that you still follow sections 1, 2 and 5. This is how you refresh your memory between batches.

## 5. Self-audit after each batch (before the next batch)
1. Pick 3 answers from the batch yourself, at random (choose by hand; do not script the choice). For each one, reopen the item file and the dump, and check that each ref is real, each `quote_j` and `quote_i` is an exact copy, and each score fits the anchors in section 2.
2. If you find a wrong ref, a wrong score, or a quote that does not match, fix the answer file, run `check` again, and log the correction in the batch report (item id, what was wrong, what you changed).
3. If 2 of the 3 sampled answers are wrong, re-audit the whole batch before going on. Log that you did so.
4. Commit the answer files for the batch, with a message giving the batch number, and push with `git push origin HEAD:arena/bdeec5c5-thetatree`.
5. Write the batch report in plain words: batch number, item ids done, number of refs, items left, skipped items and why, corrections made in the self-audit. Post it, then go on to the next batch without waiting.

## 6. What the server measures (you do not see it)
Some items are canaries, with answers the assistant read by hand. The server scores your answers on them as recall and precision. If precision or recall drops, the assistant will stop the run. Do not try to detect canaries.

## 7. Stop at once if
- `next` keeps returning the same item, or an item file is missing.
- Any answer fails `check` three times in a row on the same item.
- You feel you are recognising patterns across items instead of reading each item. Stop and report.
- The queue is empty (`next` says so). Then do a final self-audit of 10 random answers, push, and send the final report.
