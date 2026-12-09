# Economy Rules (both lanes)

Part of the orchestrator; steps and sections named here without a file are in `../SKILL.md`.

These rules hold in the spike lane (`spike.md`) and the full pipeline. Why: on a small personal app, re-run test suites, screenshots, long reports and extra build targets cost more tokens than the features themselves, and caught little that CI wouldn't.

## 1. Tests

- While building, run only the test files the change affects, on one project or browser. Run the full suite once, before pushing; CI runs it again anyway. Say in the report which narrower run you did. One exception: a parallel build's merge queue runs the full suite after each rebase, because that is where tasks first meet (`parallel-build.md` §6).
- End-to-end tests check a whole flow. Find elements by role and label, or by a stable test id, so renaming a button or reshaping a layout changes one place, not many test files. Don't assert exact visible wording unless the wording is the requirement.

## 2. Evidence

- Prefer page text, DOM or a small script's output as evidence. Take screenshots only when the user asks.
- Evidence is one line per task (full pipeline) or per feature (spike), not a paragraph.
- Reports say what changed and what failed. They don't re-explain earlier work.

## 3. Scope

Default to one build target. Before adding another (a single-file demo build, extra test projects or browsers), ask the user whether it earns its cost.

## 4. Sessions

Every model call re-reads the whole conversation so far, so a long session pays for its history on every call. On one project, four long sessions held 61% of all tokens and 97% of the total was this re-reading. Keep sessions short:

- **One feature per session.** Never start a second feature in a session that worked on another.
- **A new session at each phase of the full pipeline.** When a phase's gate is approved, record it in `progress.yaml`, then tell the user to start a new session and say "resume the feature". A spike stays in one session unless the next rule applies.
- **Hand off at the first compaction.** When the conversation has been summarised to make room, finish the task in hand, record where things stand in `progress.yaml`'s `handoff` block (`bob-status/SKILL.md`), and stop with the same instruction. Don't start the next task or phase in that session. A headless run just ends there; the next run is a new session.
- **Build with task agents.** A task done by a sub-agent with a short brief costs far less than the same task late in a long session. Give each agent one task (`parallel-build.md` does this for waves; it pays off for serial tasks too).
- **Fewer, larger commands.** Chain related shell steps into one call; each call is another re-read.

Every session that ends, for any reason, writes that `handoff` block for its own feature: `next` in the user's terms and anything `left_open`. `bob-status` reads it to tell the user where to pick up. The feature folder (`progress.yaml`, prototype, notes) is the hand-off: the next session reads it, and nothing that matters may live only in the conversation.
