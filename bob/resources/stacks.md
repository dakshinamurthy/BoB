# Stacks

Part of the orchestrator; steps named here without a file are in `../SKILL.md`.

A project may have one backend and one frontend, or a workspace of several services and apps in different languages. Config allows both forms (`config-schema.md`, Stacks). At Setup the orchestrator turns either into the same shape, a list of named stacks, so no skill ever has to care which form the config used.

### Building the list (once, at Setup)

From `stack:` in `.sdlc/config.yaml`:

1. **Backends.** `stack.backends` is used as written. `stack.backend` becomes a one-item list named `backend`. Neither means no backend, which is fine for a frontend-only project.
2. **Frontends.** The same, with `frontend` and `frontends`.
3. **Stop and ask the user to fix the config** if both forms are set for one role, if two stacks in a role share a name, or if a stack lacks any of `language`, `framework`, `test_framework`, `source_dirs` or `test_dir`.
4. **Save the list** to `progress.yaml.stacks`. Every phase reads stacks from here, never from the config:

   ```yaml
   stacks:
     backends:
       - name: api
         language: python
         framework: fastapi
         test_framework: pytest
         source_dirs: [server/]
         test_dir: server/tests/
     frontends:
       - name: web
         language: typescript
         framework: svelte
         test_framework: vitest
         source_dirs: [web/src/]
         test_dir: web/tests/
   ```

5. **Tell the user what was found**, for example: "2 backends (api, worker) and 1 frontend (web)."

### Which repository each stack lives in

Each stack's `source_dirs` and `test_dir` sit inside some git repository. `source-control.md` Stage 1 finds it by walking up from each folder to the nearest `.git`, and records the stack's name under `progress.yaml.source_control.repos[<root>].stacks`. Stage 2 uses that to branch each repository, and to drop a repository's stacks when the user skips it.

### Which stacks a feature touches

A feature rarely touches every stack. `design` gets the full list, decides which ones this feature changes, and the orchestrator saves their names to `progress.yaml.stacks_in_scope`. If design leaves it empty, every stack counts as in scope, which is what a one-stack project needs anyway.

From then on, phases work only on the stacks in scope and create no files for the others:

| Phase | Per stack in scope |
|---|---|
| `plan` (test plan) | A set of test layers for that stack. |
| `build` | For each task, tests in the stack's `test_dir` using its `test_framework`, and code in its `source_dirs`. |
| `review` | Findings grouped by stack, each naming its stack. |

Each skill reads the stacks from `progress.yaml.stacks`, filtered by `stacks_in_scope`; its **Multi-Stack Iteration** notes say how it loops over them.

### Older configs

A config with only `stack.backend` and `stack.frontend` keeps working unchanged: it simply becomes two one-item lists named `backend` and `frontend`. Older examples that read `stack.backend.*` still describe the config file correctly, but inside a run, stacks always come from `progress.yaml.stacks`.
