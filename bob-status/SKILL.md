---
name: bob-status
description: Publishes where a project stands and what to do next - reads every worktree, unmerged branch, feature record, open PR and issue, and writes one ranked "next steps" page. Use when coming back to a project after a break, when several BoB agents have been working at once, when the user asks "where was I", "what's the status", "what should I do next", or at the start of a session before resuming a feature.
---

# Status

**Goal:** after a break, the user reads one page and knows what is waiting on them, what is ready to land, what is half-done and where, and which step to take first.

The page is **derived, never written**: `scripts/bob-status.py` rebuilds it from the records each run. No agent keeps a status file, so any number of agents can work at once without one of them holding, or conflicting over, the project's status.

```mermaid
flowchart LR
    A1[Orchestrator A, worktree 1] -- writes --> R1[".sdlc/feature-a/ on branch a"]
    A2[Orchestrator B, worktree 2] -- writes --> R2[".sdlc/feature-b/ on branch b"]
    R1 --> S[bob-status reads all branches, git, GitHub]
    R2 --> S
    S --> P[status page: next steps]
```

*Caption: each orchestrator writes only its own feature's record; status reads them all.*

## Who writes what

- **Every orchestrator** (one per feature, `economy.md` §4) keeps its feature's `progress.yaml` current and, before a session ends for any reason (a phase approved, a compaction hand-off, a stop), writes a `handoff` block in the user's terms:

  ```yaml
  handoff:
    at: 2026-12-09T11:40Z
    session: <session id>
    next: "Answer D-3 (index layout), then run plan"
    left_open: ["uncommitted e2e fixture in e2e/search.spec.ts"]
  ```

  This is the only status an agent writes, and only for its own feature, on its own branch.
- **bob-status** reads, and writes nothing but the page. The orchestrator runs it at the start of a session (Setup step 0) and the user can run it any time.

## Steps

### Step 1: Build the page

```bash
python3 <bob.module_path>/scripts/bob-status.py --project <project> [--base main] [--markdown] [--out .sdlc/status.md]
```

It fetches first (after a break the remote has moved on, and merged work would look unmerged), then reads:

- **Every worktree** (`git worktree list`), including uncommitted changes, and **every unmerged branch** no worktree has checked out.
- **Each feature's record** on the base branch, and on any branch whose own commits changed it. A branch that is only behind the base holds older records and is ignored for that feature.
- **Open PRs and issues** with `gh`, when it is signed in; otherwise the page says GitHub wasn't read. `--no-github` and `--no-fetch` skip those.

It prints the page in the terminal as plain-ASCII tables drawn by `tabulate` (`pip install tabulate`, alongside PyYAML); `--markdown` prints markdown instead. `--out` always writes markdown, and is a generated file: keep it out of git (add it to `.gitignore`), since every branch would otherwise commit its own copy.

**Done when** the page printed without a git error, and any "GitHub not read" or fetch warning is passed on to the user.

### Step 2: Present it

Open with the first three **Next steps**, in the page's order. The order is the rule: what only the user can unblock (waiting phases and unanswered gates), then what is ready to land (open PRs), then tidying (uncommitted changes, worktrees whose branch is already merged, branches with no PR for a week), then resuming features (with their hand-off note), then open bugs.

Then the **In flight** table (each worktree and branch: last commit, ahead and behind, uncommitted files, PR) and the **features** not finished or moving on a branch. A feature changed on two branches at once is two agents on one feature: say so, since one of them will conflict.

Offer to publish the page as an artifact when the user wants to read it elsewhere or share it.

**Done when** the user has the next steps and has picked one, or said to stop.

### Step 3: Hand over

Start the step the user picked with the skill that owns it: `bob` to resume a feature, `bob-merge` for a conflicting PR, `bob-fix` for a bug, `bob-review` for a PR to review. Tidying steps that delete (a worktree, a branch) are the user's call: name exactly what goes and ask first.

**Done when** the picked step has started under its skill, or the user said yes or no to each tidying step offered.

## Rules

- **Read-only.** The script changes nothing in the project except `--out`; cleanup happens only after the user says yes.
- **Records over memory.** A next step comes from a record, git or GitHub, never from what a conversation remembers. If the page is wrong, fix the record it came from.
- **One writer per feature.** Status scales because no two agents write the same file; never add a shared status file that several agents update.
