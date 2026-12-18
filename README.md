# BoB

<p align="center"><img src="assets/bob.webp" alt="BoB title over a cartoon builder in a red hard hat holding a wrench and giving a thumbs up on a building site" width="720"></p>

> BoB has never shipped a feature without a definition of done. He once refused to pour concrete until someone wrote down what "dry enough" meant.


## Meet the Crew

BoB doesn't build alone. Every phase has a crew member who takes it far too seriously.

| Phase | Crew member | What they do | Site legend |
|---|---|---|---|
| spec | **Pippa the Surveyor** | Walks the plot with a clipboard before anyone digs | Once sent a spec back because "make it pop" had no acceptance criterion |
| design + grill | **Marge the Mixer** | Keeps churning questions until every decision sets | Asked forty questions about a button. The button now has a decision log |
| security | **Hank the Hard Hat** | Checks every gate, lock and loose cable | Found a prompt injection in the site's suggestion box |
| plan | **Gantt the Crane** | Lifts the work into thin slices and lines them up | Refuses to lift a task labelled "backend, all of it" |
| eval-plan | **Judge Jackhammer** | Scores the AI's work against a rubric, then checks humans agree | Overruled once by a human scorer. Took it gracefully. Mostly |
| build | **Dug the Digger** | Digs one trench at a time: test first, then concrete | Has never poured concrete into a trench without a failing test |
| verify | **Tamp the Roller** | Rolls over the finished road to prove it holds | "Works on my machine" is not a road surface |
| review | **Level the Inspector** | A second pair of eyes that never built the thing | Can spot a 1mm slope and an unhandled null from across the site |
| ship | **Haul the Dump Truck** | Delivers small, tidy loads to GitHub | Never carries more than one task per load. Back trouble |

## Tales from the Site

- **The Great Rewrite of Tuesday.** Dug once built every test for the whole feature before laying a single brick. Half the tests described a building that never existed. Now it's one trench at a time.
- **The Unwritten Decision.** A junior builder asked where the reminder emails were stored. Nobody knew; it had been "obvious" in a meeting. Marge has kept a decision log ever since.
- **The Smoke Test That Wasn't.** The team celebrated a green build. Tamp tried to start the app. It didn't start. Verify now needs the app actually running.
- **The Very Confident Judge.** Judge Jackhammer gave every answer a 5. The humans gave them 2s. Now nobody trusts the judge until people agree with it.

---

BoB (as in Bob the Builder) takes a feature from idea to a reviewed, working MVP: spec, design, security review, tests, task-by-task implementation and PRs, with a human gate and a user-defined definition of done at every phase. Every phase leaves an artifact you can audit and re-run.

This README is the complete guide for first-time setup and day-to-day use.

## Why I built this

AI agents write code fast, and that's the problem: they'll happily build the wrong thing, skip the tests that matter, and approve their own work. BoB is my answer. Every phase leaves an artifact you can read, a person approves each step against their own definition of done, and the code is reviewed by a different model from the one that wrote it.

I'd built an internal version of this approach before. BoB is a ground-up, independent rebuild, written in the open and grounded in Matt Pocock's skills.

— Dakshinamurthy B M

## What's in this repository

This repository holds BoB's **skills** (`bob`, `bob-*`) and shared **templates**. They run in both **Claude Code** and **Codex** (see `bob/resources/platforms.md`).

- It is Markdown skills and templates, plus a few optional Python scripts in `scripts/` (dashboard, monitor, guard and events) that read the records the skills write.
- Runtime behaviour in your application is driven by **`.sdlc/config.yaml`** at the project root, especially **`bob.module_path`**, which must resolve to the folder that contains **`bob/`** (skills and `templates/` load from there).

## Who it's for

- Teams that want every feature to leave the same auditable trail, and a repeatable way to a working MVP.
- Engineers who want agents to write code test-first, with a person approving each step.
- Tech leads who want to trace any test or line of code back to the requirement behind it.

## What you get

BoB is nine phase skills, six companion skills (grill, explain, prototype, fix, merge and arbiter), and one orchestrator. Each skill works on its own; `bob` chains them with your definition of done and an approval gate at every step.

| Phase | Skill | Output |
|---|---|---|
| spec | `bob-spec` | `feature-spec.md` (+ `prompt.md` and a golden dataset for AI features) |
| design | `bob-design` (runs `bob-grill` first) | `technical-design.md` (TL;DR, decision log, MVP scope) |
| security | `bob-security` | `security-review.md` |
| plan | `bob-plan` | `user-flows.md`, `test-plan.md` (Playwright-ready E2E cases), `tasks.md` (vertical slices) |
| eval-plan *(AI features)* | `bob-eval` | `evals/eval-plan.md`, rubric, judge prompt |
| build | `bob-build`, one task per run (or one sub-agent per task in parallel build) | Tests and code in your project |
| verify | `bob-verify` | `verify/<run-id>/report.md`: CI green, app up, smoke flow passing |
| review | `bob-review` | `review-code.md`; in PR mode `review-pr-<n>-<sha>.md` and an optional PR comment |
| ship *(optional)* | `bob-ship` | `pr-plan.md`, `issue-sync.md`, `pr-sync.md` |

| Also | Skill | Use |
|---|---|---|
| Orchestrator | `bob` | Spike a new feature (default) or run or resume the full pipeline; says which skill fits a single job |
| Interview | `bob-grill` | Stress-test any plan (design runs it automatically) |
| Explain | `bob-explain` | Understand code by being questioned on it; saves a how-it-works note |
| Prototype | `bob-prototype` | Click through an HTML version of the feature and sign it off before any code |
| Fix | `bob-fix` | Fix one reported bug: learn the code around it, failing test, fix in the repo's own patterns, prove no side effects |
| Status | `bob-status` | See where a project stands across every worktree and branch, and what to do next |
| Merge | `bob-merge` | Resolve merge conflicts between branches: keep both sides' intent, catch semantic clashes, prove it with the full test suite |
| Arbiter | `bob-arbiter` | Judge a delegated decision against the feature's goal contract: inside, edge or outside |

Each skill's `manifest.json` is its contract: its inputs, outputs, the phase it follows, the model that runs it, and whether it's AI-only.

### Security throughout

Security runs through the pipeline, not just at the end. `spec` raises non-blocking security callouts and flags AI-driven features. `security` reviews the design against OWASP Top 10, CWE Top 25 and the OWASP LLM Top 10. `plan` turns its findings into mandatory security test cases, `build` writes them test-first under secure-by-default rules, and `review` blocks on serious findings. Details live in each skill: [`bob-security/SKILL.md`](bob-security/SKILL.md), [`bob-review/SKILL.md`](bob-review/SKILL.md).

## Layout

| Path | What it is |
|---|---|
| **`bob/`** | Orchestrator; **`resources/config-schema.md`** describes `.sdlc/config.yaml`. |
| **`bob-spec/`** … **`bob-ship/`** | Phase skills: `SKILL.md`, `manifest.json` (the contract), `references/` and `templates/` where needed. |
| **`bob-grill/`** | Interview skill (adapted from Matt Pocock's MIT-licensed `grilling`). |
| **`bob-explain/`** | Code-understanding skill: questions you on an area of code and saves a cited note. |
| **`bob-prototype/`** | Prototype skill: a self-contained HTML mock in the project's look, revised in feedback rounds until you sign off. |
| **`bob-fix/`** | Bug-fix skill: learns the code first, fixes one bug test-first, proves no side effects. |
| **`bob-status/`** | Status skill: rebuilds a ranked next-steps page from every feature record, worktree, branch, PR and issue (`scripts/bob-status.py`). |
| **`bob-merge/`** | Merge-conflict skill: maps conflicts without touching a checkout, keeps both branches' intent, proves the merge with the full suite. |
| **`bob-arbiter/`** | Judges delegated decisions against `templates/goal-contract.yaml`, on a different model from the worker. |
| **`scripts/check-skills.py`** | Structural checks for the skills; CI runs it on every push. |
| **`scripts/bob-events.py`** | Collects CI events into `events.jsonl` and writes the digest. |
| **`scripts/bob-dashboard.py`** | Writes the project dashboard, with a scorecard per feature ([dashboard.md](bob/resources/dashboard.md)). |
| **`scripts/bob-guard.py`** | Flags bypasses and drift in a diff: weakened tests, new dependencies, schema or CI changes, files outside a task's footprint ([guard.md](bob/resources/guard.md)). |
| **`templates/`** | Shared design template(s); paths in config are relative to **`bob.module_path`**. |
| **`SAMPLE_USAGE.md`** | A walk through one feature: what to type at each step and what comes back. |

## What you need


- **Claude Code** or **Codex** with skills enabled.
- The **application repository** you'll build in. Code goes into it, and BoB's records go in its **`.sdlc/`** folder.
- **`.sdlc/config.yaml`** populated for your stack (copy from [Configuration](#configuration)).

## Installing

BoB is a folder of skills. It doesn't have to sit inside your project; your project's config just needs its path.

### Beside your project (best for teams)

```bash
# next to your project, e.g. in ~/code/
git clone https://github.com/dakshinamurthy/BoB.git

# then in your project's .sdlc/config.yaml:
#   bob:
#     module_path: ../BoB            # or an absolute path
```

### Inside your project

```bash
# from your project's root
cp -r /path/to/BoB ./bob

# then in .sdlc/config.yaml:
#   bob:
#     module_path: ./bob
```

## Configuration

Put `.sdlc/config.yaml` in your project's root. The least it needs:

```yaml
project:
  name: recipes
  artifact_dir: .sdlc

bob:
  module_path: ../BoB             # absolute, or relative to the project root

stack:
  backend:
    language: python
    framework: fastapi
    test_framework: pytest
    source_dirs: [server/]
    test_dir: server/tests/

models:                           # use whatever your runtime offers
  thinking: <strongest model>
  generation: <fast coding model>
  review: <a different model from generation>
```

Every other key is optional: frontends and multi-stack workspaces, the design template, GitHub shipping (`github`, `pr`), Playwright E2E (`e2e`), the knowledge base, `verify.launch`, `autonomy`, `phase_policy`, `build.parallel` and more. The full schema, with defaults, is in [`bob/resources/config-schema.md`](bob/resources/config-schema.md). Stack rules are in [`bob/resources/stacks.md`](bob/resources/stacks.md) and knowledge-base rules in [`bob/resources/knowledge-base.md`](bob/resources/knowledge-base.md).

## Spike Lane

A new feature starts as a **spike** unless you ask for the full pipeline: an HTML prototype you sign off, a thin build straight in the app, then you try it against your one definition of done and say **keep** or **throw away**. A kept spike can be promoted to the full pipeline. Set `exposure: personal` for an app only you use, and security is skipped unless you ask. Rules: [`bob/resources/spike.md`](bob/resources/spike.md) and [`bob/resources/economy.md`](bob/resources/economy.md).

## Your first feature

1. Point `bob.module_path` in `.sdlc/config.yaml` at this folder.
2. Run `bob` and describe the feature ("start a feature: bulk recipe import"). It starts a spike (see [Spike Lane](#spike-lane)); say "full pipeline" to run every phase instead.
3. In the full pipeline, for each phase, BoB asks for your definition of done, runs the skill, checks your definition of done item by item, and waits for your approval.
4. Design grills you on every open decision before writing; build goes one task at a time, or in parallel waves when you turn on `build.parallel`: one sub-agent per task in its own worktree, task PRs merged one at a time into the feature branch, and one PR to `main` with your sign-off; verify needs CI green, the app up with your launch command, and a passing smoke flow.
5. When review is approved, run `bob-ship` if you want PRs (and optional GitHub issues).

## Running it

**Whole feature:** run `bob` (or say "start a feature" / "resume the feature"). A new feature starts as a spike; say "full pipeline" or "promote" a kept spike to run the phases in order. Both resume from `progress.yaml`.

**One job:** call the skill directly; each reads what it needs from the feature folder:

| To… | Run |
|---|---|
| Try a feature fast, keep or throw away | `bob` (spike lane, the default) |
| Prototype screens in HTML | `bob-prototype` |
| Turn an idea into a spec | `bob-spec` |
| Design it (with the grill) | `bob-design` |
| Security-review a design | `bob-security` |
| Map flows, plan tests, split tasks | `bob-plan` |
| Plan, run or calibrate evals | `bob-eval` |
| Build the next task test-first | `bob-build` |
| Prove a build works | `bob-verify` |
| Review a branch | `bob-review` |
| Review an open PR, or what changed since the last review | `bob-review` (PR mode) |
| See and try a feature before any code | `bob-prototype` |
| Fix a reported bug (no side effects) | `bob-fix` |
| Come back to a project after a break, or see what several agents left | `bob-status` |
| Bring a branch up to date, or resolve merge conflicts | `bob-merge` |
| Build independent tasks side by side | `bob`, on by default; `build.parallel.enabled: false` turns it off ([parallel-build.md](bob/resources/parallel-build.md)) |
| Let agents decide inside the feature's goals | `bob-arbiter` + `goal-contract.yaml` |
| Open PRs (and GitHub issues) | `bob-ship` |
| Stress-test any plan | `bob-grill` |
| Understand code an agent wrote | `bob-explain` |


## Outputs

Each feature's artifacts live under `<artifact_dir>/<feature-slug>/`: `progress.yaml`, the phase documents from the table above, and folders such as `verify/<run-id>/`, `evals/` and `fixes/`. Tests and source go into your project's own `test_dir` and `source_dirs`. Paths: [`bob/resources/paths.md`](bob/resources/paths.md).

## How the Pipeline Works

Each topic below has one owner doc. The README only points to it.

- **Your definition of done.** You write it for every phase, not the agent, and **Approve** is offered only once each item is met, confirmed or waived by you. Protocol: [`templates/definition-of-done.md`](templates/definition-of-done.md).
- **Design grill.** `bob-design` runs [`bob-grill`](bob-grill/SKILL.md) to settle every open decision before it writes anything.
- **Prototype.** [`bob-prototype`](bob-prototype/SKILL.md) builds a clickable HTML version you revise and sign off before any real code.
- **Deferrable phases.** Before `security`, `eval-plan`, `verify` and `review`, BoB asks whether to run, defer or skip. Rules: [`bob/resources/deferrable-phases.md`](bob/resources/deferrable-phases.md).
- **Verify.** A build counts as working only when CI is green, the app starts with your launch command and a smoke flow passes. Rules: [`bob-verify/SKILL.md`](bob-verify/SKILL.md).
- **Evals for AI features.** Features marked `ai_driven: true` are built eval first, with a judge checked against human scores. Rules: [`bob-eval/SKILL.md`](bob-eval/SKILL.md).
- **Parallel build.** With `build.parallel` on, independent tasks build side by side, one sub-agent per task in its own worktree, merged one at a time into the feature branch. Rules: [`bob/resources/parallel-build.md`](bob/resources/parallel-build.md).
- **Readable code and architecture records.** Code limits and the trace test: [`templates/readable-code.md`](templates/readable-code.md). ADRs and the architecture map: [`templates/architecture-records.md`](templates/architecture-records.md).

### Phase boundaries and resume

Every phase ends with a back-propagation check: did this phase change anything upstream? Upstream edits are proposed as diffs and never applied silently. Then BoB shows its plan for the next phase and waits for you. `progress.yaml` records each phase's state, so a later session resumes from the first phase not completed and finishes any check left open. Rules: [`bob/resources/end-of-phase.md`](bob/resources/end-of-phase.md) and [`bob/SKILL.md`](bob/SKILL.md) Setup step 8.

### Autonomy modes

`autonomy.mode` sets how often BoB stops for you: **conservative** (the default, you answer every gate), **moderate** or **aggressive**. Every call BoB makes for you is recorded with its evidence, and some gates are never delegated. Rules: [`bob/resources/autonomy.md`](bob/resources/autonomy.md).

### Letting the agents run the loops

In moderate or aggressive mode, with a goal contract written, BoB can hand work on without you: a red check starts a fix, a fix gets a review. [`bob-arbiter`](bob-arbiter/SKILL.md) checks each hop against [`goal-contract.yaml`](templates/goal-contract.yaml) first, and pushing still waits for you. Rules: [`bob/resources/loops.md`](bob/resources/loops.md) and [`bob/resources/events.md`](bob/resources/events.md).

## After the Build

- **PR reviews.** `bob-review` in PR mode reviews an open PR, or only what changed since its last review. Rules: [`bob-review/references/pr-mode.md`](bob-review/references/pr-mode.md).
- **Bug fixes.** `bob-fix` fixes one reported bug test-first and proves nothing else changed. Rules: [`bob-fix/SKILL.md`](bob-fix/SKILL.md).
- **Shipping.** `bob-ship` plans small PRs, optionally publishes GitHub issues, and opens the PRs with your OK. Details: [`bob-ship/SKILL.md`](bob-ship/SKILL.md).
- **Dashboard, monitor and retros.** [`bob/resources/dashboard.md`](bob/resources/dashboard.md), [`bob/resources/monitor.md`](bob/resources/monitor.md), [`bob/resources/retro.md`](bob/resources/retro.md).

## When something's wrong

- **No artifacts are generated.** Check that `.sdlc/config.yaml` is valid YAML, `bob.module_path` points at the folder holding the `bob-*` skills, `project.artifact_dir` is writable, and the phase's inputs exist.
- **Skills or templates not found.** Run `ls <bob.module_path>/bob/`. A relative path is read from the target project root.
- **Files land in the wrong directory.** Check each stack's `source_dirs` and `test_dir`, and the "Stacks in Scope" table in `technical-design.md`.
- **Review uses the wrong model.** Set `models.review` and check your runtime supports per-phase models.

## FAQ

- **Can I use only part of the pipeline?** Yes. Run any skill directly; quality is best when upstream artifacts exist.
- **Is it tied to a language stack?** No. It is driven by `config.yaml`.
- **Do I need an issue tracker?** No. Run `bob-ship` when you want the work on GitHub.
- **How do I build a knowledge base?** See [`bob/resources/knowledge-base.md`](bob/resources/knowledge-base.md).

## License

BoB is released under the [MIT License](LICENSE). `bob-grill/` is adapted from Matt Pocock's MIT-licensed `grilling` skill and keeps its own notice in [`bob-grill/LICENSE`](bob-grill/LICENSE).
