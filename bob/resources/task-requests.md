# Task Requests

BoB runs follow-on work as **sub-agents, not new sessions**. A sub-agent is autonomous: it starts with a clean context and runs to a result without the user opening anything, and its report comes back to the orchestrator in the same run. A sub-agent can't spawn its own sub-agents, so work it finds goes back to the main conversation as a brief on disk.

## 1. In the sub-agent

When a sub-agent (a build task, a loop, a sandboxed phase) finds follow-on work outside its own task, it doesn't do that work.

1. In moderate or aggressive mode, ask `bob-arbiter` with a proposal of the form "run a sub-agent for <work>". **Outside**: stop and report to the caller, as for any outside verdict. In conservative mode, skip the arbiter and write `verdict: none`, since the user decides every request.
2. Write the brief to `{artifact_dir}/{feature-slug}/task-requests/<NNN>-<slug>.md`:

   ```markdown
   # <title>
   verdict: inside | edge | none   (autonomy_log entry at <timestamp>)
   ## Goal
   <one paragraph: what to do and which goal (G-n) it serves>
   ## Scope
   <files or area; what not to touch>
   ## Done when
   <checks that prove it, e.g. tests named, branch pushed>
   ```

   The brief must stand on its own. Never write "see the findings above".
3. End the run with the line `TASK_REQUEST: <path to brief>`. Then carry on with nothing that depends on that work.

## 2. In the main conversation

For each `TASK_REQUEST:` line in a sub-agent's result:

1. Read the brief. Its contents become the sub-agent's whole prompt, and nothing else from the sub-agent that wrote it goes with it.
2. Spawn a fresh sub-agent with that prompt. Run it in its own worktree and branch if it writes code. Branch it from the feature branch and merge its work back into the feature branch, never into `main` (as in [parallel-build.md](parallel-build.md)). On **inside** in moderate or aggressive mode, spawn it without asking. On **edge**, spawn it and list it in the phase summary. In conservative mode, ask first.
3. Record it in `progress.yaml.task_requests` (brief path, branch, depth, status).
4. When the sub-agent returns, check its branch, tests or diff against the brief's "Done when" before marking the request `done`. Its report is not proof. A new `TASK_REQUEST:` in its result goes through these same steps, up to `budgets.task_request_depth` levels deep (default 2). A deeper request is **outside**: show it to the user.

Start a separate session only when the user asks for one.
