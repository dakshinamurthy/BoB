# Path Resolution

Part of the orchestrator; steps and sections named here without a file are in `../SKILL.md`.

BoB can sit inside the project, beside it, or in a shared tools folder. `bob.module_path` in the config says where.

| What | Where it's read from |
|---|---|
| Skills (`bob-*/SKILL.md`) | `{bob.module_path}/bob-<phase>/SKILL.md` |
| Shared templates | `{bob.module_path}/templates/` |
| The config reference | `{bob.module_path}/bob/resources/config-schema.md` |
| Knowledge base | the project's root, not BoB's folder |
| Artifacts and `progress.yaml` | the project's root, under `artifact_dir` |
| Code and tests | the project's root, under each stack's `source_dirs` and `test_dir` (`resources/stacks.md`): `stack.backend` and `stack.frontend` in the short form, each entry of `stack.backends[]` and `stack.frontends[]` in the long one |

Three common setups:

```
# beside the project (the usual one)
~/code/BoB/                  ← bob.module_path: ../BoB
~/code/recipes/              ← the project, with .sdlc/config.yaml

# inside the project
~/code/recipes/bob/          ← bob.module_path: ./bob

# in a shared tools folder
/opt/tools/BoB/              ← bob.module_path: /opt/tools/BoB
```
