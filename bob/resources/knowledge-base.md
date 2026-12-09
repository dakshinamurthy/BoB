# Knowledge Base Context

Part of the orchestrator; steps and sections named here without a file are in `../SKILL.md`.

When `knowledge_base` is configured in `.sdlc/config.yaml`, the orchestrator picks the KB files that matter for each phase and names them in the sandbox prompt. This gives each phase access to established patterns, coding standards, and domain knowledge.

### How to Resolve KB Files for a Phase

1. If `knowledge_base.phase_mapping.<phase>` is set, use exactly those files.
2. Otherwise read the `index` and `style_guide`, then use the index to pick the pattern files and bug-pattern entries for the code areas this phase's work touches (from `technical-design.md` and `tasks.md`; for spec, the areas the user named).
3. List each resolved file's path in the sandbox prompt under a `## Knowledge Base Context` section, after the skill instructions and artifacts, and tell the subagent to read them. Pass paths, not the files' text (`sandboxes.md`). How the phase uses them is set by `templates/phase-contract.md` §5.

The skill's own instructions take priority for structure; the KB informs the substance.

