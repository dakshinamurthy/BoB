# Feature branches

Part of the orchestrator; steps named here without a file are in `../SKILL.md`.

A feature gets one branch, with the same name in every repository it changes. The orchestrator settles the name early, in **Stage 1** at the start of `design`, and creates the branches late, in **Stage 2** just before `build`. Only the orchestrator runs `git` for this; the design sandbox gets the plan as input and never touches a branch.

### Stage 1: pick the name, base and repositories (start of `design`)

Work these out before launching the design sandbox.

**Name.** With a GitHub issue for the feature (`github.parent_issue` in config, or `progress.yaml.phases.ship.issues.parent` once issues exist), use `feature/<issue-number>-<feature-slug>`; without one, `feature/<feature-slug>`. Make it safe for git: lowercase it, turn anything outside `[a-z0-9._/-]` into `-`, squeeze repeated `-` into one, and strip `-`, `.` and `/` from both ends. Then run `git check-ref-format --branch <name>`. If git rejects it, stop and ask the user for a different feature slug.

**Base.** `conventions.base_branch` from `.sdlc/config.yaml`, or `main` when it's not set.

**Repositories.** Start from the stack list in `progress.yaml.stacks` (see `stacks.md`). For each backend and frontend stack, take its `source_dirs` and `test_dir`, plus `e2e.test_dir` when set, and walk up from each until you reach a folder with `.git` (a directory, or a file pointing at a worktree). That folder is a repository root. Add every path in `conventions.repos`, then drop duplicates by absolute path. For each root, note which stacks live in it under `progress.yaml.source_control.repos[<root>].stacks`; skipping a repository later skips those stacks too. If no repository turns up, the config is wrong: stop and ask the user to fill in a stack's directories or `conventions.repos`.

Save the plan and hand it to the design sandbox:

```yaml
source_control:
  branch: <name>
  base_branch: <base>
  determined_at: <ISO timestamp>
  created_at: null
  repos: {}            # filled in during Stage 2
```

The sandbox receives `proposed_branch_name`, `base_branch` and `repositories[]` and writes them into the **Source Control** section of `technical-design.md` (`bob-design` Step 7). It doesn't run `git` or change the name.

If the user asks for a different name during design's end-of-phase review (`end-of-phase.md` Step B), update `source_control.branch`, check the new name with `git check-ref-format` again, and correct the Source Control section in place. Stage 2 always uses the name saved at the moment it runs.

### Stage 2: create the branches (before the first `build` task)

Run this once the user has confirmed the plan checkpoint for `plan` (tasks), and before any `build` sandbox starts. It's a hard gate: no code is written until every repository is on the feature branch or the user chose to skip it.

Take the repositories in a fixed order. For each repository `R`:

1. **Look for local changes.** If `git -C <R> status --porcelain` prints anything, show the user up to 50 lines of it and offer the choices below.
2. **Fetch the base.** `git -C <R> fetch origin <base_branch>`. If there's no `origin`, or it has no such branch, ask the user with the same choices rather than quietly using a local base.
3. **See whether the branch exists.** Locally: `git -C <R> rev-parse --verify --quiet refs/heads/<branch>`. If not, on the remote: `git -C <R> ls-remote --exit-code --heads origin <branch>`. If it exists in either place, ask the user with the same choices.
4. **Create or switch.**

   | Situation | Command | Recorded action |
   |---|---|---|
   | Branch is new | `git -C <R> checkout -b <branch> origin/<base_branch>` | `created` |
   | Exists locally, user chose **C** | `git -C <R> checkout <branch>` | `checked_out` |
   | Exists only on the remote, user chose **C** | `git -C <R> fetch origin <branch>:<branch>`, then `checkout <branch>` | `checked_out` |
   | User chose **R** and the new name is free | `git -C <R> checkout -b <new-name> origin/<base_branch>` | `renamed` |
   | User chose **S** | nothing | `skipped` |

   Never use `checkout -B` on an existing branch: it resets the branch to the base and loses its commits.
5. **Record it** under `progress.yaml.source_control.repos`:

   ```yaml
   /abs/path/to/R:
     action: created | checked_out | renamed | skipped
     branch: <the name used in this repository>
     base_ref: <base_branch>@<sha from git rev-parse HEAD>
     created_at: <ISO timestamp>
   ```

   Copy the action into the **Pre-Implement Action** column of the Repositories Touched table in `technical-design.md`. After the first repository succeeds, replace `pending — set by orchestrator` in the Created At field with its timestamp; later repositories leave that field alone.

The choices offered whenever a repository needs a decision:

```
<what was found in R>

  [C] Continue: use the existing branch (or create it) and keep what's there.
  [R] Rename: use a different branch name in this repository only.
  [S] Skip: leave this repository alone; build won't write to it.
  [A] Abort: stop here so I can sort it out myself.
```

- **A** stops the pipeline; `progress.yaml` keeps everything done so far.
- **R** asks for a name, checks it with `git check-ref-format --branch`, and repeats step 3 with it. The new name is saved for this repository only; `source_control.branch` keeps the name the other repositories use, and the Repositories Touched table shows the difference.
- **S** marks the repository `skipped`. `build` and `review` must not write under it. If every repository ends up skipped, stop: there's nothing to build.

### What later phases rely on

- **`build`** writes only to repositories that weren't skipped, on the branch Stage 2 left them on. It doesn't commit on the user's behalf; the user reviews and commits at each task's gate.
- **`review`** reads only the feature branch's changes in each repository, for example `git -C <R> diff origin/<base_branch>...<branch>`.
- **`ship` (issues)** quotes `source_control.branch`, and any per-repository renames, in `issue-sync.md`, so a reader can follow a task to its branch and PR.

### Safe git work

These rules hold whenever the orchestrator or a loop uses git: in loops (`loops.md`), in a parallel build (`parallel-build.md`), and in `bob-merge`, whose Step 2 repeats them for when it runs on its own.

- **No stash.** Every worktree of a repository shares one stash list, so another session can pop or drop your entry. Set work aside with a commit on its own branch, titled `WIP: <what it is>, untested`, after checking it holds no secrets or build output. Work that isn't BoB's gets a WIP commit only when the user says yes.
- **Don't disturb the user's checkout.** No switching its branch, resetting it or stashing in it. Work that needs another branch gets its own worktree.
- **No rewriting shared branches.** Never force-push the feature branch or `<base_branch>`. Rebase only a branch nobody else uses, such as a parallel task branch in its own worktree.
- **Tidy up after yourself.** Remove the worktrees and branches BoB created once their work is merged or dropped, and nothing else.

### Task branches in a parallel build

In a parallel build the feature branch collects the tasks. Each task gets its own branch, `<branch>--T-NNN`, cut from the feature branch in its own worktree and deleted once it's merged back (`parallel-build.md` §5–6). A task branch never targets `<base_branch>`.

### Resuming

If a session resumes with `source_control.branch` set but `source_control.repos` empty, Stage 1 finished and Stage 2 didn't: run Stage 2 again from the start. Keep the saved name; Stage 1 never runs twice for the same feature.
