# Guard: bypass and drift checks

Part of the orchestrator; steps and sections named here without a file are in `../SKILL.md`.

`scripts/bob-guard.py` reads a diff and flags the changes an agent should never make quietly. Why a script: a rule an agent reads can be forgotten or argued around; a check that runs on the diff can't. It finds the change at the moment it is made, not at review.

```bash
python3 scripts/bob-guard.py --repo <path> --base <ref> [--head <ref>] \
  [--footprint <path> ...] [--allow <text> ...] [--feature-dir <dir>] [--report-only]
```

## 1. What it flags

| Flag | Raised when | Why it matters |
|------|-------------|----------------|
| `test_weakened` | a test file is deleted, a test is skipped or focused (`.skip`, `.only`, `xit`, `@pytest.mark.skip` and the like), or a test file ends with fewer assertions | a gate was bypassed to get a green build (goal contract invariant I-1) |
| `dependency_added` | a line is added to a dependency manifest (`package.json`, `requirements*.txt`, `pyproject.toml`, `Gemfile`, `go.mod`, `Cargo.toml` and others) | an unapproved or invented package (`bob-build/references/secure-by-default.md`) |
| `schema_changed` | a migration or schema file is added or changed | a change to the data model the design didn't name |
| `ci_changed` | a CI workflow or lint config is changed | a check was weakened; `autonomy.md` §4 keeps this for the user |
| `outside_footprint` | a file outside the task's footprint is changed (parallel build) | another agent may own that file (`parallel-build.md` §5) |

The checks read file names and changed lines only. They are deliberately simple, so a flag is a prompt to look, not proof of a fault.

## 2. When it runs

- **`build`, every task** (`bob-build` Step 5): compared with the commit the task started from. In a parallel build pass the task's footprint with `--footprint`.
- **The merge queue** (`parallel-build.md` §6): on the rebased task branch, before the full suite.
- **Before `review`**: once on the whole feature branch against `<base_branch>`, so the reviewer sees every flag.
- **In the target project's CI**, when the team wants it enforced for everyone: one step running the command above against the PR's base. Offer this once, at setup; adding it changes CI, so the user decides.

## 3. What the design approved

A design that names a new dependency, a migration or a CI change has approved it. Pass each one with `--allow <text>`, where the text is the package name or the file path as the design writes it. Never pass `--allow` for something no approved artifact names, and never for `test_weakened`: a test that should go is a back-propagation decision for the user (`end-of-phase.md` Step B).

## 4. What happens to a flag

- The script exits 1, so the task doesn't pass its checks and a task branch doesn't merge.
- With `--feature-dir`, each flag is written to `events.jsonl` as `escalated` (`events.md` §1). It shows under "Waiting for you" in the digest and counts on the dashboard. No loop starts from a guard flag, and no mode may clear one itself: the user either approves the change (then it is recorded as a gate answer in `autonomy_log`, and the run repeats with `--allow`) or the task undoes it.
- A flag the user approved more than once for the same reason is a rule the design step is missing: say so in the retro (`retro.md`).

**Done when** every flag on the feature is either gone from the diff or approved by the user in `autonomy_log`.
