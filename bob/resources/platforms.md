# Platforms: Claude Code and Codex

Part of the orchestrator; steps and sections named here without a file are in `../SKILL.md`.

BoB's skills say what to do, not which tool to call. This table maps each intent to the tools on each platform. Use the first option the current platform has; when neither is available, use the fallback.

| Intent | Claude Code | Codex | Fallback |
|--------|-------------|-------|----------|
| Run a phase in isolation (fresh context, only its inputs) | A subagent (Agent/Task tool), on the phase's model | A sub-agent where the Codex version supports one; otherwise a fresh `codex` session given the phase's prompt | Run it in the current session with only the declared inputs, and say so |
| Run a reviewer read-only | A subagent limited to read tools | A session started with a read-only sandbox (`--sandbox read-only`) | Tell the reviewer it may not edit files, and check the diff is unchanged afterwards |
| Invoke another BoB skill | The Skill tool | Mention the skill by name (`$bob-grill`) | Read and follow its `SKILL.md` |
| Ask the user a structured question | The question tool, when present | Ask in chat | Ask in chat with numbered options |
| Plan checkpoint before a phase | Present the plan in chat and wait | Same | Same |
| Shell and git | The shell tool | The shell tool | — |
| GitHub (issues, PRs) | `gh` CLI | `gh` CLI | `gh` CLI |
| Choose a model per phase | Subagent `model` setting | `-m <model>` or the session's model setting | Use the session's model and record which one ran |

## Installing the skills

- **Claude Code**: put each `bob*` folder where Claude Code loads skills (a project's `.claude/skills/` or `~/.claude/skills/`).
- **Codex**: put each `bob*` folder in Codex's skills folder (`~/.codex/skills/` by default; check your Codex version). Each skill carries `agents/openai.yaml` with the name and short description Codex shows.

Both read the same `SKILL.md` files; nothing is platform-specific inside them.
