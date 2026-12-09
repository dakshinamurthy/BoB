# Planning Details

Part of `bob-ship`; steps named here without a file are in `../SKILL.md`.

## Which PR needs which (Step 5)

1. For each file in a slice `P`, find what it imports, with a simple pattern per language (best effort): `import ... from '...'` and `require('...')` in TypeScript and JavaScript, `import ...` and `from ... import ...` in Python, `require` and `require_relative` in Ruby, the `import` block in Go.
2. Turn each import into a path in the same repository. If that path is in another slice `Q`, record that `P` depends on `Q`.
3. Ignore imports of anything outside this plan: code already merged, or outside libraries.

## What each PR records (Step 6)

Each PR in `pr-plan.md` has these fields; the names are used by `open-prs.md` and `pr-sync.md`, so keep them:

- **PR ID**: `PR-01`, `PR-02` and so on, numbered across all repositories.
- **Repository**: its path, from `source_control.repos`.
- **Target branch**: `pr_config.target_branch`.
- **Sub-branch name**: `<the repository's feature branch>/pr-<NN>`, e.g. `feature/12-bulk-recipe-import/pr-01`.
- **Files** (how many) and **Estimated LOC** (lines added and removed).
- **Task**: the task the slice delivers, or `misc`.
- **Stack**: the stack's name if every file is in one stack, otherwise `mixed`.
- **Related tasks** and **Related test cases**: every task ID and test case ID across the slice's files, separated by commas.
- **Depends on**: the PR IDs from Step 5, or `(none)`.
- **Suggested title**: `pr_config.title_template`, with `{task_ids}` as the related tasks and `{summary}` as the first related task's title (or "Supporting changes" for a `misc` slice).
- **Body template**: `templates/pr-body.md`; ship fills it in when it opens the PR.
- **Files in this slice**: the paths, alphabetically.
