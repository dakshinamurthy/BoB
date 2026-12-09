# Readable Code

Code an agent writes has to be explored and changed by people who didn't write it. These rules keep it **plain**: a newcomer finds where a behaviour lives, follows it, and changes it safely. `bob-build` writes to them, the project's linter enforces the limits, and `bob-review` checks the rest.

## 1. Limits

Defaults, overridable per project in `.sdlc/config.yaml` → `code_limits:`:

| Limit | Default | Linter rule (ESLint example) |
|-------|---------|------------------------------|
| Lines per function | 40 | `max-lines-per-function` |
| Lines per file | 300 | `max-lines` |
| Nesting depth | 3 | `max-depth` |
| Cyclomatic complexity | 10 | `complexity` |
| Parameters per function | 4 | `max-params` |

The first build task configures these in the project's own linter (or the stack's equivalent: RuboCop metrics, Ruff/pylint, golangci-lint) and makes CI run it, so every later change is checked mechanically. Exceeding a limit needs a one-line reason in a comment at the exception (`// limit: <why>`); tests and generated files are exempt.

## 2. Shape

- **Modules match the architecture map.** One concept per module, named for it, with a small public interface and the detail behind it. Prefer a few deep modules over many shallow ones.
- **No indirection without a second use.** No wrapper, base class, factory, interface or config option until a second real caller needs it.
- **Plain control flow.** Early returns over nested branches; explicit loops or named helpers over dense chains; no metaprogramming, reflection or type-level tricks where a plain function works.
- **Names from the glossary.** One term per concept, the product's own words, no abbreviations a newcomer must decode.
- **Comments say why.** Explain a non-obvious reason and link its `D-N` or ADR; don't restate what the code says. Delete commented-out code.
- **Errors are visible.** No swallowed exceptions; every error path either handles the case the design names or surfaces it.

## 3. The trace test

After the build, trace the feature's main user action from entry point to storage and back, as `bob-explain` Step 2 does. The code passes when:

- the path takes **6 hops or fewer** (a hop is a call into another module), and
- every file on it is explained by a module in `docs/architecture.md`.

A longer path or an unmapped file goes back to build for simplification, or the user accepts it with a reason.
