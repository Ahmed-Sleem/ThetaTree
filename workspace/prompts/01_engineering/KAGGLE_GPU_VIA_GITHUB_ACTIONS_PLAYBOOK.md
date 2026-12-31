# Playbook: run code on Kaggle GPUs through GitHub Actions, and read the results back

Version: 1.0 · Written: 2026-12-23 · Status: tested end-to-end once (GPU smoke test). Parts marked **UNTESTED** have not been run yet.

This playbook is for any agent. Follow it in order. It does not depend on any person, account name or project. Replace every `<PLACEHOLDER>` with your own values.

---

## 0. What this gives you

A repo on GitHub can:

1. Push a job to the user's Kaggle account.
2. Kaggle runs the job on a free GPU (two NVIDIA T4s on the standard free tier).
3. The job ends by itself.
4. A GitHub Action downloads the output and commits a result file back to the branch.
5. The agent reads that file with `git pull`.

The agent does not need the user after the one-time setup (section 3). The user must still watch the Kaggle weekly GPU quota and revoke the token if needed.

Plain words:
- **Kaggle kernel**: a notebook or script stored on Kaggle that can run on Kaggle's machines.
- **Kaggle API token**: a secret key that lets the Kaggle command-line tool act as the user. It starts with `KGAT_`.
- **GitHub secret**: a value stored in the repo's settings. GitHub hides it from everyone, including the agent. Only workflows can read it.
- **GitHub Action / workflow**: a script GitHub runs for you on its own machines when a trigger happens.

---

## 1. Ground rules (read first, never break)

1. **Never print, log, paste or store a token.** Not in code, docs, commits, chat or logs. Check every file you write for the token string before committing.
2. **Never ask the user to paste a token into chat.** The user puts it into GitHub secrets themselves (section 3).
3. **Never read secret values.** You can only use a secret inside a workflow. If something needs the value to debug, stop and ask the user to check the Kaggle settings page.
4. **Every Kaggle run has a hard time cap** (`-t <seconds>`) and the workflow has its own timeout. Keep both short.
5. **Do not spend GPU hours without need.** If a test runs on CPU, run it on CPU (GitHub's free runners). Use Kaggle GPU only for work that needs it.
6. **Public repos publish their logs and committed result files.** Do not put personal data, emails or private account details in code, metadata or results.
7. **One branch at a time.** Commit results only to the branch you were given. Do not force-push.
8. **Do not claim a result you did not read.** Read the result file, then report it.

---

## 2. What the agent can and cannot do

| Can do | Cannot do (or not verified) |
|---|---|
| Push code and workflow files to the branch | See the Kaggle website or its session list |
| Start a workflow (by pushing, or manually if the workflow is on the default branch) | Read full GitHub Action logs or artifacts from its own sandbox (the storage host is often blocked) |
| Read result files that the workflow commits back | Cancel a Kaggle run after it started (the cap is the safety net) |
| Read the status lines the workflow writes | Read the user's quota or verification status directly |

**Consequence:** the workflow must write everything the agent needs into files under `results/` and commit them. Do not rely on logs.

---

## 3. One-time setup (done by the user, once per repo)

Ask the user to do exactly these steps. Do not do them for the user.

1. **Kaggle account.** Create one if needed. Verify the phone number under the account settings ("Phone verification"). GPU access normally needs it.
2. **Kaggle token.** On the Kaggle settings page, section **API**, click **Generate New Token**. Copy it once. It starts with `KGAT_`.
   - Legacy `kaggle.json` also works, but the token is the current way. Do not use `kaggle.json` in CI.
3. **GitHub secret.** In the repo: **Settings → Secrets and variables → Actions → New repository secret**.
   - Name: `KAGGLE_API_TOKEN`
   - Value: the token.
4. **GitHub variable.** Same page, tab **Variables**, **New repository variable**.
   - Name: `KAGGLE_USERNAME`, value: the Kaggle username (not secret).
   - Name: `KAGGLE_KERNEL_SLUG`, value: a short name, lowercase with dashes, for example `<project>-gpu-run`. It must be unique on that Kaggle account.
5. **Actions enabled.** **Settings → Actions → General**: allow actions for this repo. Set **Workflow permissions** to *Read and write* (needed to commit results back). If the branch is protected, allow the workflow to push or use a different branch.
6. **Repo visibility.** Public repos get free Action minutes. Private repos may use the free quota instead.

Tell the user: "I cannot see the secret. Please confirm the name is exactly `KAGGLE_API_TOKEN`."

---

## 4. Preflight checks (the agent does these before any run)

Run and confirm each one. Stop and report if one fails.

- [ ] The branch exists on the remote and the agent is on it.
- [ ] `.github/workflows/<name>.yml` exists in the branch.
- [ ] The kernel folder exists and contains a `code_file` (named in the metadata).
- [ ] The metadata file is valid JSON (`python3 -m json.tool < kernel-metadata.json`).
- [ ] No token string appears in any file you are about to commit (search for `KGAT_`).
- [ ] The run has a time cap (`-t`), and the workflow has `timeout-minutes`.
- [ ] You know what result file the run will write, and where.

---

## 5. The kernel folder

Folder: `kaggle/run/` (any name works). Contents:

**`kaggle/run/kernel-metadata.json`**: written by the workflow at run time (section 6), so the slug always matches the variables. You may keep a template copy with placeholders for reading:

```json
{
  "id": "<KAGGLE_USERNAME>/<KAGGLE_KERNEL_SLUG>",
  "title": "<KAGGLE_KERNEL_SLUG>",
  "code_file": "run.py",
  "language": "python",
  "kernel_type": "script",
  "is_private": true,
  "enable_gpu": true,
  "enable_internet": false
}
```

Rules:
- `kernel_type` = `script` for one-shot runs (one push, one result). Use `notebook` only if the user needs a notebook.
- `is_private` = `true` unless the user asks otherwise.
- `enable_internet` = `false` by default. The GPU run must not depend on internet. Put packages and data in the kernel's attached data (section 8).
- `id` must be `username/slug`. The `title` is the slug with spaces and capitals converted (lowercase, dashes).

**`kaggle/run/run.py`**: the code to run. It must:
- print clear progress lines with `flush=True`;
- print `RUN_OK` (or your own success marker) at the end only if the checks passed;
- write any result file to `/kaggle/working/` (the only folder that is kept);
- exit with a non-zero code on error (do not hide errors).

Minimal template:

```python
import subprocess, sys
print("python", sys.version.split()[0], flush=True)
subprocess.run(["nvidia-smi"], check=False)
import torch  # preinstalled on Kaggle GPU images
print("cuda", torch.cuda.is_available(), flush=True)
print("gpu", torch.cuda.get_device_name(0), flush=True)
# ... your work ...
print("RUN_OK", flush=True)
```

---

## 6. The workflow (copy, then change only the marked lines)

File: `.github/workflows/kaggle-run.yml`

```yaml
name: kaggle-gpu-run

on:
  workflow_dispatch:
  push:
    branches: [<BRANCH_NAME>]          # <-- change: the branch that triggers runs
    paths: [".github/workflows/kaggle-run.yml", "kaggle/run/**"]  # <-- change if your folder differs

permissions:
  contents: write                      # needed to commit results back

jobs:
  run:
    runs-on: ubuntu-latest
    timeout-minutes: 40                # hard stop for the whole job
    env:
      KAGGLE_API_TOKEN: ${{ secrets.KAGGLE_API_TOKEN }}
      KAGGLE_USERNAME: ${{ vars.KAGGLE_USERNAME }}
      KERNEL_SLUG: ${{ vars.KAGGLE_KERNEL_SLUG }}
      KERNEL_DIR: kaggle/run           # <-- change if your folder differs
      MAX_RUN_SECONDS: "900"           # <-- change: hard cap for the Kaggle run
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: Install Kaggle CLI
        run: pip install -U kaggle

      - name: Check settings are present (values are never printed)
        run: |
          for v in KAGGLE_API_TOKEN KAGGLE_USERNAME KERNEL_SLUG; do
            if [ -z "${!v}" ]; then echo "missing: $v"; exit 1; fi
          done
          echo "settings present"

      - name: Write kernel metadata from the variables
        run: |
          jq -n --arg id "$KAGGLE_USERNAME/$KERNEL_SLUG" --arg title "$KERNEL_SLUG" \
            '{id:$id, title:$title, code_file:"run.py", language:"python",
              kernel_type:"script", is_private:true, enable_gpu:true, enable_internet:false}' \
            > "$KERNEL_DIR/kernel-metadata.json"
          cat "$KERNEL_DIR/kernel-metadata.json"

      - name: Push kernel to Kaggle (GPU, hard cap)
        run: kaggle kernels push -p "$KERNEL_DIR" --accelerator NvidiaTeslaT4 -t "$MAX_RUN_SECONDS"

      - name: Wait until the run finishes
        run: |
          mkdir -p results/kaggle-run
          : > results/kaggle-run/status.txt
          for i in $(seq 1 50); do
            st=$(kaggle kernels status "$KAGGLE_USERNAME/$KERNEL_SLUG" 2>&1 || true)
            echo "$(date -u +%T) $st" | tee -a results/kaggle-run/status.txt
            if echo "$st" | grep -qiE 'complete|error|cancel'; then break; fi
            sleep 30
          done

      - name: Download output and write the result file
        run: |
          mkdir -p out
          kaggle kernels output "$KAGGLE_USERNAME/$KERNEL_SLUG" -p out -o || true
          {
            echo "# Kaggle run (workflow run ${GITHUB_RUN_ID})"
            echo "## status lines"; cat results/kaggle-run/status.txt
            echo "## output files"; ls -la out
            for f in out/*; do echo "### $f"; cat "$f"; echo; done
          } > results/kaggle-run/latest.md
          if grep -q RUN_OK results/kaggle-run/latest.md; then
            echo "RESULT: RUN_OK" | tee -a results/kaggle-run/latest.md
          else
            echo "RESULT: FAILED" | tee -a results/kaggle-run/latest.md; exit 1
          fi

      - name: Commit the result file back to the branch
        if: always()
        run: |
          git config user.name "results-bot"
          git config user.email "results-bot@users.noreply.github.com"
          git add results/kaggle-run
          git commit -m "Kaggle run result (workflow run ${GITHUB_RUN_ID})" || echo "nothing to commit"
          git push origin HEAD:"${GITHUB_REF_NAME}" || echo "push failed"
```

Notes on the template:
- The "Download output" step can fail if the run did not start. The `RUN_OK` check then reports FAILED. Read the status lines in the file first.
- The commit step pushes with the workflow token. Pushes made with that token do not start another workflow, so there is no loop.
- The run status check uses the words `complete`, `error` or `cancel`. Kaggle's status text looks like `KernelWorkerStatus.COMPLETE`.
- The `-t` cap ends the Kaggle run even if the workflow step times out. The workflow timeout is the second cap.

Which parts were tested: the same flow ran successfully once on this kind of GPU (two T4s, CUDA available). The template version above, with the variables, is **UNTESTED** as written. Test it with a short run first and read the result file.

---

## 7. Running and reading results (the agent's loop)

1. **Start:** change the code, then commit and push to the branch. The push starts the workflow when `paths` match. To start it by hand, use `gh workflow run kaggle-run.yml --ref <BRANCH_NAME>` (works only when the workflow file is on the default branch).
2. **Wait for the run:** find the run id with `gh run list --branch <BRANCH_NAME> --limit 1`, then `gh run watch <RUN_ID> --interval 30`.
3. **Check the job:** `gh run view <RUN_ID> --json status,conclusion`. A `failure` conclusion means the job failed (read section 10).
4. **Read the result:** `git pull --rebase origin <BRANCH_NAME>`, then open `results/kaggle-run/latest.md` and `status.txt`.
5. **Report:** quote the result line (`RUN_OK` or `FAILED`), the GPU name printed by the run, and the status lines (queued, running, complete). Do not report anything you did not read.
6. **Repeat** only when there is a reason. Each run costs GPU time.

Useful commands (agent's own shell):
- `gh auth status` (check login; do not print the token)
- `gh run list --branch <BRANCH_NAME> --limit 3`
- `gh run view <RUN_ID> --json status,conclusion --jq '.status+" "+(.conclusion//"")'`

Note: the agent's sandbox may be unable to download Action logs or artifacts (storage host blocked). Use the committed result file instead.

---

## 8. Passing data and packages in (no internet)

Because `enable_internet` is `false`, the run cannot download data or install packages at run time. Choose one:

- **Small code and data in the repo (simplest):** include the code in the kernel folder, or write the code into the kernel folder from the workflow (for example copy the package folder into `kaggle/run/`). Keep it small. The Kaggle run must then import only from its own folder. **Tested:** a single-file script. **UNTESTED:** multi-file packages copied into the kernel folder.
- **Kaggle dataset attached to the run (for larger data):** create a Kaggle dataset from a folder (needs a `dataset-metadata.json` and `kaggle datasets create`), then add its id to the kernel metadata as `dataset_sources: ["<username>/<dataset-slug>"]`. The data then appears under `/kaggle/input/<dataset-slug>/`. **UNTESTED.**
- **Pre-installed packages only.** Kaggle's GPU image already has torch, numpy, scikit-learn and others. Check the import in the first step of `run.py`. Do not depend on `pip install`.

Confirm which option you chose in the result file's notes, so the next agent knows.

---

## 9. Closing sessions and controlling cost

- **Script runs close themselves** when the script ends. A `COMPLETE` status means it is over. A `RUNNING` status past your expected time means the cap should end it soon (`-t`).
- **Never** leave an interactive notebook session open. Prefer `kernel_type: script`.
- **Caps at three levels:** the `-t` value (Kaggle side), `timeout-minutes` (GitHub side), and the poll limit in the wait step. Keep all three.
- **Quota:** the free GPU quota was shown as 30 hours per week (it may be higher). A two-GPU hour uses one hour of quota. Check the quota on the Kaggle settings page if a run fails with a quota message.
- **Stop the cost early:** if the first run fails, fix it before running again. Do not loop on failing runs.
- **After the task:** make sure the last status is `COMPLETE` or `ERROR`. Write the final status in the report.

---

## 10. Failure table (what we saw, and what to do)

| Symptom | Likely cause | What to do |
|---|---|---|
| Workflow step: `missing: KAGGLE_API_TOKEN` | Secret not set, or wrong name | Ask the user to check the name exactly (section 3) |
| `kaggle` command not found | CLI not installed | Keep the install step; use Python 3.11 |
| Push fails with an authentication message | Token wrong, expired, or a legacy key was used | Ask the user to generate a new token and replace the secret |
| Push works but GPU is not used | Accelerator not applied, or account not verified | Read the run's first lines (`nvidia-smi`). If no GPU, check phone verification |
| Status shows `QUEUED` for a long time | Kaggle queue is busy | Wait; the `-t` cap and the poll limit apply. Do not start more runs |
| `status` command returns server errors | Kaggle status endpoint is flaky (reported by other users; we did not see it) | Use `kernels output` as the final check |
| `output` downloads an empty folder | Run still going, or it did not start | Check the status lines. Empty output is not a pass |
| Run succeeds but the result file says FAILED | The marker was not printed | Read the output file. Fix the code, not the check |
| Commit step: `push failed` | Branch protected, or workflow lacks write permission | Ask the user to allow write for workflows or unprotect the branch |
| Commit step: `nothing to commit` | No new result file (run never reached the output step) | Read the workflow log summary and the status lines |
| Job cancelled at the timeout | Run longer than the cap | Reduce work, or raise the caps within the quota |
| `pip install` fails inside the run | Internet is off | Use pre-installed packages or attached data (section 8) |

Rules for failures:
- Read the status lines and the output before changing code.
- Change one thing per run.
- Never switch off a safety cap to get a result.

---

## 11. Done checklist (for the agent, before reporting success)

- [ ] The workflow ran on the intended branch and commit (check the commit id in the result file or `gh run list`).
- [ ] The result file exists under `results/kaggle-run/` and was read after `git pull`.
- [ ] The result file shows the GPU name and the success marker.
- [ ] The status lines end in `COMPLETE` (or the reason it did not).
- [ ] No token or personal data is in any committed file (`grep -r "KGAT_" .` returns nothing).
- [ ] The report says what was tested and what was not.

---

## 12. Quick reference (plain words)

- Put the token in GitHub as a secret. Never in the code or chat.
- Put the username and slug in GitHub as variables.
- Run `kaggle kernels push` with `--accelerator NvidiaTeslaT4` and a time cap.
- Poll `kaggle kernels status` until it is COMPLETE.
- Download with `kaggle kernels output`. Write a result file. Commit it.
- Read the file with `git pull`. Report only what you read.

## 13. Known facts and sources (verify before relying on them)

- Kaggle CLI 1.8 or newer reads `KAGGLE_API_TOKEN` (a `KGAT_` token). Legacy `kaggle.json` still works.
- Official CLI docs describe `kaggle kernels push` with `--accelerator`, `-t`, and `--no-run`; `kaggle kernels status` and `kaggle kernels output` with `-p`.
- Kaggle's free GPU tier: two T4 GPUs (the old P100 was retired in September 2026). Weekly quota about 30 GPU hours. Notebooks run for up to 12 hours.
- Phone verification is needed for GPU and internet access, according to Kaggle staff and community reports. Check the account page.
- Some users report that API pushes ignore `enable_internet` or accelerator settings. Our run showed the T4 accelerator was honored. Check the first output of each new setup.
