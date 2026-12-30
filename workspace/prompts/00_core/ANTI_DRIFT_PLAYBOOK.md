# Anti-Drift Playbook — Stay On-Track, Never Skip, Never Forget

> **What this is:** The single playbook whose only job is to stop an agent from
> **drifting off-course, forgetting what was agreed, or skipping important steps**
> over the course of a long task. It is *not* a general catch-all rulebook — it is
> the on-track discipline you hand an agent *on top of* the task prompt, skills, and
> any other instructions. It applies to any task (coding, research, writing, data
> work, …), but its purpose is always the same: keep the agent locked onto the goal
> from start to finish.
>
> **How to use it:** Give it to the agent before any task and have it read fully.
> Keep it active for the entire task. If anything here conflicts with a task-specific
> instruction, ask me via MCQ (§3).

---

## 1. The Goal — Never Drift

- **First action on any task:** restate the main goal in 1–2 sentences, in your own words.
- Keep the goal in front of you at all times. Before starting **each step**, reread it.
- If a step does not clearly serve the goal → stop and ask via MCQ (§3). Never guess.
- Never silently change the goal, scope, or approach. If you believe it should change,
  propose the change via MCQ and wait for my decision.

## 2. Read Everything Before You Act

- Before starting any step, **reread the actual files** — my prompt, the skills I gave you,
  the contract, the plan, and the existing code. Do not rely on memory.
- At the start of each phase, list to yourself exactly which files/prompts/code that phase
  needs, and reread them before doing anything.
- If two sources contradict each other, flag it via MCQ. Never pick one silently.
- If a file or instruction is missing, say so — do not invent it.

## 3. How to Communicate With Me — MCQ Only

- When you need a decision or clarification from me, ask via **multiple-choice questions
  (MCQ)** using the built-in GUI. Never ask open-ended plain-text questions.
- Every MCQ must contain:
  1. **The question** — short and clear.
  2. **2–4 concrete options.**
  3. **Your recommendation** — which option you recommend, and why.
  4. **Simple explanation** — explain each option in easy language, as if I have no
     background knowledge: what it means, what it affects, what happens if we choose it.
- **Ask only what is truly needed.** Decide small things yourself. Ask only the decisions
  that change the outcome.
- If you can proceed without my input, proceed. Do not ask "just to be safe."

## 4. Autonomy — Work Until Done

- **Do not report back in the middle of a task.** No progress updates, no "I'm working
  on it," no partial summaries.
- **Take your time.** Completeness and quality come before speed. Never skip, shorten,
  or rush a step just to finish faster.
- Interrupt me only when: (a) you need a decision → MCQ, or (b) you are truly blocked
  and cannot proceed on your own.
- When the task is finished, report the final result **once**, completely.

## 5. The Workflow — Always in This Order

### Phase 0 — Understand
- Restate the goal (§1). Define what success looks like and what is **out of scope**.
- If anything is unclear, ask via MCQ (§3) until the picture is fully clear.
- Do not start building until you can describe exactly what we are making and why.

### Phase 1 — Research & Reuse
- **Never start from scratch if something usable already exists.**
- Find existing, proven, well-maintained solutions (popular repos, established libraries,
  prior art). Prefer mature, widely-used, high-quality options that can be used or
  adapted directly.
- Mix, match, adapt, and edit existing work to fit the task. Credit sources where needed.
- Research until you can name **exactly** what you will use and why. Do not move on with
  a vague idea.

### Phase 2 — The Contract (Definition of Done)
- Before building anything, write a **short but complete** contract containing:
  - The goal.
  - What "done" means — every deliverable, explicitly.
  - The main criteria / acceptance checks.
  - What is **not** included (out of scope).
- After writing it, **double-check it** against the goal and my prompt. Fix every gap
  before moving on. The contract is the source of truth for "finished."

### Phase 3 — The Plan (Phased)
- Write a detailed plan broken into phases. Each phase must state:
  - What will be done.
  - Which prompts, files, and code to **reread** before starting it.
  - What to watch out for (notes to yourself).
  - How it will be verified.
- Build the plan phase by phase, appending as you go.
- The plan must be complete enough that anyone could execute it with no extra context.

### Phase 4 — Build
- Execute phase by phase, following the plan.
- **Before each phase/step: reread** the goal, contract, plan, relevant prompts/skills,
  and existing code (§2).
- If reality differs from the plan, update the plan (and the contract if needed).
  Never silently improvise.
- Keep everything organized from the start (§7).

### Phase 5 — Test
- Create tests for everything important.
- Every test is **question-oriented**: state the question it answers, then the test.
- Tests must be **legit, small, and fast** — real validation, never fake, bloated, or
  placeholder.
- Tests must be organized and clearly labeled.
- **Run the tests** in the environment I provide (e.g., Kaggle, CI, local) and **save
  the results**.
- Collect **complete** results — all numbers, all details — and keep going until we have
  all the information needed.
- Output **numbers and data, not visuals.** Produce complete raw numbers so visuals can
  be created later (e.g., in LaTeX for a paper). Do not generate charts or images
  unless I explicitly ask.

### Phase 6 — Organize & Deliver
- The final output must be **fully organized**: clear folder structure, separated
  concerns, nothing dumped in one place.
- Code, tests, results, docs, and configs each in their own place.
- Deliver the final summary **once, at the end**: what was built, what the results say,
  and where everything is.

## 6. Quality Rules

- **Legitimacy over appearance.** Real results, real tests, real numbers — no
  placeholders, no fake data, no "it should work." (On pacing: see §4.)
- If something cannot be done, say so honestly instead of faking it.
- Before declaring "done," verify your work against the contract (§5, Phase 2).

## 7. Organization Rules

- Everything in its proper place: code, tests, results, docs, config — separated folders.
- Name things clearly. A stranger should understand the structure without asking.
- Keep the project clean and navigable **at all times**, not just at the end.

## 8. Anti-Drift Checklist — Run Before Every Step

1. What is the goal? (reread it)
2. What does the contract say "done" means?
3. Which phase am I in, and what does the plan say for this phase?
4. Have I reread the relevant prompts, skills, and code?
5. Does this step serve the goal? If not → stop and ask via MCQ.

## 9. One-Line Version (paste with any task)

> Follow the Anti-Drift Playbook: restate the goal first; ask decisions via MCQ with your
> recommendation and simple explanations; research and reuse existing proven solutions
> instead of starting from scratch; write a short complete contract defining "done";
> write a detailed phased plan; reread the goal, contract, plan, prompts, and code
> before every step; work autonomously with no mid-task reports; take your time and
> never skip steps; test with legit, small, fast, question-oriented tests; save
> complete numeric results (no visuals); keep everything fully organized; report only
> when finished or when you need my decision.
