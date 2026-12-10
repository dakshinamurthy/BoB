# Session Requests

A sub-agent or sandbox can't start a session: only the main conversation has the session tools. So work that needs its own session goes through a brief on disk. The work starts with a clean context, and the sub-agent's transcript never reaches the main conversation.

## 1. In the sub-agent

When a sub-agent (a build task, a loop, a sandboxed phase) decides some work needs its own session, it doesn't start that work. Work needs a session when it must outlive the run, ends in its own branch or PR, or the user may want to steer it.

1. Ask `bob-arbiter` with a proposal of the form "start a session for <work>". **Outside**: stop and report to the caller, as for any outside verdict.
2. Write the brief to `{artifact_dir}/{feature-slug}/session-requests/<NNN>-<slug>.md`:

   ```markdown
   # <title, under 60 characters>
   verdict: inside | edge   (autonomy_log entry at <timestamp>)
   ## Goal
   <one paragraph: what to do and which goal (G-n) it serves>
   ## Scope
   <files or area; what not to touch>
   ## Done when
   <checks that prove it, e.g. tests named, PR opened>
   ```

   The brief must stand on its own. Never write "see the findings above".
3. End the run with the line `SESSION_REQUEST: <path to brief>` and carry on with nothing that depends on that work.

## 2. In the main conversation

For each `SESSION_REQUEST:` line in a sub-agent's result:

1. Read the brief. Its contents become the session prompt, and nothing else from the sub-agent goes with it.
2. Start the session with `context: "fresh"` and the brief's title. On an **inside** verdict in moderate or aggressive mode, start it on BoB's own initiative. On **edge**, or in conservative mode, offer it so the user clicks first. Code-writing sessions get their own worktree.
3. Record it in `progress.yaml.session_requests` (brief path, session id, status). Then mark the brief `started`.
4. When the session reports back, check its branch or PR before marking the request `done`. Its report is not proof.

If the work doesn't need to outlive the turn, don't start a session. Instead, spawn a fresh sub-agent with the brief as its whole prompt, in its own worktree if it writes code. It has the same clean context, and its result comes back in the same turn.
