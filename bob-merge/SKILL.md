---
name: bob-merge
description: Resolves merge conflicts between branches the way a careful teammate would - finds every conflict without touching anyone's checkout, works out what each branch meant to do, keeps both sides' intent, catches the overlaps git doesn't flag (two branches adding the same column, route or menu item differently), proves the result with the full test suite, and reports each resolution. Use whenever a branch or PR conflicts with main or another branch, GitHub says "This branch has conflicts", a merge or rebase stopped with conflict markers, or the user asks to bring a feature branch up to date, merge one branch into another, or "fix the conflicts", even if they never say "merge conflict".
---

# Merge

**Goal:** the branch contains everything the other branch added, every conflict is resolved so that both sides still do what they were built to do, and the full test suite says so. Nothing a teammate wrote is silently dropped.

A team works on features in parallel, so conflicts are normal, and they are rarely a question of "mine or theirs". Two people usually changed the same place for two different, valid reasons. The job is to understand both reasons and write the version that serves both, the way the authors would if they sat down together. Where the two reasons truly contradict each other, that is a product decision, and it goes to the user.

## Inputs

- The two branches: the **target** (the branch being updated, usually the feature branch) and the **source** (what comes in, usually `origin/main`). If the user names only one, the other is the repo's default branch.
- What each side was for: PR titles and descriptions (`gh pr view`), commit messages, and the feature folders (`<artifact_dir>/<feature-slug>/`: `feature-spec.md`, `technical-design.md`, `tasks.md`) when BoB built them.
- The repo's rules: `CLAUDE.md` / `AGENTS.md`, `docs/architecture.md`, accepted ADRs, linter configs, and `.sdlc/config.yaml` for test commands.

## Steps

### Step 1: Map the conflict without touching anything

Fetch, then work out what a merge would do *before* changing any checkout. Someone may have work in progress in the current one.

- `git fetch origin`
- How far apart: `git rev-list --count <source>..<target>` and the reverse.
- The textual conflicts: `git merge-tree --write-tree --name-only <target> <source>` lists every conflicting file and its kind (content, add/add, modify/delete, rename) without a merge.
- The other side's story: `git log --oneline <merge-base>..<source>` and the PRs merged in it.

**Done when** you can say: how many commits each side has, which files conflict and how, and which features or PRs on the other side caused them.

### Step 2: Choose where and how to merge

- **Where:** a new worktree on a scratch branch cut from the target (`git worktree add <path> -b <target>-merge <target>`). The user's checkout stays usable while you work, and a merge that goes wrong never leaves it half-merged. Never switch or stash the user's own checkout to make room. The scratch branch is only a workspace: Step 6 lands the result on the target branch itself, since that is what the user asked to update.
- **How:** merge (`git merge <source>`), not rebase, unless the user asks for a rebase. A merge keeps the commits a reviewer already saw and is safe on a pushed or shared branch; a rebase rewrites them and forces everyone else on the branch to recover.
- **Uncommitted work:** if the target has uncommitted changes (someone back from leave, work not yet tested), protect it before anything else. Show the user what is uncommitted (`git status --short`, `git diff --stat`) and offer a work-in-progress commit on the target branch: `git -C <checkout> add -A` and `git commit -m "WIP: <what it is>, untested"`, after checking that nothing in it is a secret or a build artifact. Make it only with the user's yes, which may already be in their request. The merge then includes their work, and the report says the WIP commit is untested, so they can amend or squash it later. If they say no, stop. Never stash: the stash stack is shared with every other worktree and is easy to lose.

**Done when** the merge is running in a checkout that holds nobody's unsaved work, and the user knows which one.

### Step 3: Understand both sides of each conflict

For every conflicting file, before editing it:

1. Read the three versions: the merge base, ours and theirs (`git show :1:<path>`, `:2:`, `:3:`), not just the hunk with markers. A hunk shows where text collided, not what each side meant.
2. Write one sentence per side: *what this side changed here, and why* (from its commit, PR or design).
3. Classify the conflict using [references/conflict-kinds.md](references/conflict-kinds.md). The kind decides the resolution: two additions to one list keep both; a rename on one side and an edit on the other apply the edit to the new name; a deletion on one side means the other side's change moves to wherever that code went.

Then look past the markers for **semantic conflicts**: changes that merge cleanly as text but clash in meaning. Both sides adding the same database column, route, config key, enum value, menu item or test fixture with different meanings are the common ones. Search the merged tree for every new name each side introduced. These are the conflicts that pass review and break in production, so they get the same care as the marked ones.

**Done when** every conflicting file and every semantic clash has the two intent sentences and a kind.

### Step 4: Resolve, keeping both intents

Write each resolution so both sentences from Step 3 stay true. Follow the codebase's own patterns: the resolved code should look as if one person wrote it, not like two versions glued together.

- **Keep both** when the changes are independent (two imports, two routes, two menu items, two test cases). Order them as the file's own convention does, and update anything that counts them (a test expecting three items now expects four).
- **Combine** when both changed the same thing compatibly (one added a parameter, the other a check). Write the combined version once.
- **Move** when one side deleted or moved code the other changed: port the change to where the code now lives, in the new code's patterns. A file deleted because of a redesign (for example storage moving behind a server) means rewriting the other side's change against the new design, not reviving the old file.
- **Lockfiles and generated files:** never hand-merge them. Take the source's version, then regenerate (`npm install`, `bundle install`, the codegen command) so they reflect both sides' manifests.
- **Migrations and schema:** two branches adding the same column or table becomes one definition that serves both uses. Two branches adding migrations with clashing numbers or timestamps keep both migrations in a valid order. Never edit a migration that has already run on a shared environment; add a new one.

**Try for a version that serves both before asking.** Two branches defining the same thing differently (a column one side makes nullable and the other never-null, a default, a return shape) is usually resolvable: pick the definition that is the looser of the two, adapt the other side's code to it, and keep both sides' tests passing unchanged. Check it: every test from both sides passes, and a new test exercises both uses together. If so, resolve it and name the choice in the report so a reviewer can disagree; asking here only stalls the merge.

**Stop and ask the user** only when no such version exists: one side's tests can't pass without breaking the other's. Typical cases are a value set to two different numbers for two different reasons, the same behaviour changed two incompatible ways, or a feature one side removed that the other side extended. Show both sentences, the options, and your recommendation. Guessing here silently overrules a teammate.

Run the linter and type checker as you go; they catch half-merged code quickly.

**Done when** no file has conflict markers (`git diff --check`, and a search for `<<<<<<<`, `=======`, `>>>>>>>`), every resolution keeps both intents or carries the user's decision, and lint and type checks pass.

### Step 5: Prove it

Run every check the project's CI runs: lint, type check, unit tests, and the full end-to-end suite, not just the tests near the conflicts. A merge breaks things far from the conflicting lines (a renamed helper, a changed default). Where both sides added tests, both sets must run and pass.

When something fails, find out which side's intent the merge broke and fix the resolution. Don't weaken or skip a test to get green: the test is one side's statement of what must stay true.

For each semantic clash from Step 3, add or point to a test that exercises both uses together (for example: a draft with imported tags and a screenshot with suggested tags both read back correctly). That's the evidence the clash is resolved, not just compiled.

**Done when** every check passes, with counts recorded, and every semantic clash has a test.

### Step 6: Commit, report and hand back

1. Commit the merge with a message that lists each conflict and how it was resolved.
2. **Land it on the target branch.** The user asked for *their* branch to be up to date, so a merge left on the scratch branch is unfinished work. Fast-forward the target to the merge commit: in the user's checkout when it is on the target and clean (`git -C <checkout> merge --ff-only <target>-merge`), otherwise `git branch -f <target> <target>-merge` when the target isn't checked out anywhere. If the checkout has uncommitted changes, don't touch it: leave the result on the scratch branch and tell the user the one command that lands it. Then remove the scratch worktree and branch, so nothing stale is left behind.
   When Step 4 stopped for a decision, don't land anything: keep the partly resolved merge in the scratch worktree, so the work done so far isn't lost, and say exactly which files are resolved and which wait on the answer.
3. Report to the user, in this shape:
   - **Where:** the branch the merge landed on (or the scratch worktree, if it's waiting), and the merge commit.
   - **Why it conflicted:** the other side's features or PRs, in one line each.
   - **Each conflict:** file, kind, and the resolution in plain words.
   - **Semantic clashes:** what clashed, how it was resolved, and the test that proves it.
   - **Decisions taken by the user**, with their words.
   - **Checks:** each command and its counts.
   - **Left for later:** anything noticed but not part of the merge.
4. When the merge belongs to a BoB feature, write `<artifact_dir>/<feature-slug>/merges/<date>-<source>.md` with the same content and add `progress.yaml.merges.<date>: {source, commit, conflicts, checks}`.
5. **Leaving the machine** needs the user's go-ahead: pushing, opening or updating a PR, and above all merging into the default branch. Merging a PR is the user's call, not this skill's, even when everything is green.

**Done when** the merge commit is on the target branch (or the user has the one command that lands it), the scratch worktree is gone, the user has the report, and anything pushed was pushed with their yes.

## Autonomy

In moderate or aggressive mode (`bob/resources/autonomy.md`) the agent may resolve **keep both**, **combine**, lockfile and import conflicts itself and report them afterwards. These always go to the user:
- contradicting intents that no version serves (Step 4's stop-and-ask);
- editing a migration that has already run on a shared environment;
- a test that had to change its expectations beyond a count;
- anything that leaves the machine.

A **move**, a schema clash resolved to the looser definition, or a renumbered migration is resolved and then called out in the report, in every mode. The report is where a reviewer checks it; stopping for it only leaves the branch half-merged.

## Several branches

To land several feature branches, merge them one at a time into the target, each in full through Step 5. Start with the one that touches shared foundations (schema, store, routing), since the others will need to adapt to it. One merge with many sources hides which branch broke what.
