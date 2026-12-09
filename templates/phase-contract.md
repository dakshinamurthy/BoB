# Phase Contract

Rules every BoB phase skill follows, whether the orchestrator runs it or the user calls it directly. A skill points here instead of repeating them; anything a skill says about its own work adds to these rules.

## 1. Definition of done

The user decides when a phase is done. Before any work, follow `templates/definition-of-done.md` §1: use the definition of done the orchestrator passed in, or ask the user for one; never draft its items. Before asking for approval, report every item per §3 (met with evidence, not met, or for the user to check). A skill's own completion criteria are its minimum bar and never count toward the user's definition of done.

## 2. Documents

Every document a phase writes for people follows `templates/doc-standard.md`: TL;DR first, readable in 15–20 minutes by a junior engineer, every decision written down, MVP scope only, diagrams where they explain faster. It outranks any template or step that asks for more length.

## 3. Inputs

Each skill declares what it reads in its `manifest.json` `inputs`; the `bob` skill passes exactly those in. When a skill runs on its own, read the same artifacts from `<artifact_dir>/<feature-slug>/` and `.sdlc/config.yaml`. If a required artifact is missing, say which one and stop; don't invent its content. Artifacts marked "AI features only" are needed only when `feature-spec.md` has `ai_driven: true`.

## 4. Stacks

A project may have several backend and frontend stacks (`progress.yaml.stacks`, normalised by the orchestrator; see `bob/resources/stacks.md`).

- Work only on the stacks in `progress.yaml.stacks_in_scope`; when it's empty, every configured stack is in scope.
- Use each stack's own `language`, `framework`, `test_framework`, `source_dirs` and `test_dir`; never apply one stack's conventions to another.
- Leave alone any repository the orchestrator marked `action: skipped` in `progress.yaml.source_control.repos`, and say so in the output.
- Label anything that spans two stacks `<provider> ↔ <consumer>` (e.g. `api ↔ web`), and build or check the provider side first.

## 5. Knowledge base

When `.sdlc/config.yaml` has a `knowledge_base` section, the knowledge base is the project's memory: style guide, pattern files, a bug-pattern index, documented limits. Project-specific rules live there, not in BoB.

1. **Load what's relevant.** Read the index, then the entries for the code areas this work touches. When `knowledge_base.phase_mapping.<phase>` is set, load exactly those files instead.
2. **Precedence.** Where the knowledge base and conventions you inferred from the code disagree, the knowledge base wins. Security rules (`security-review.md`, BoB's secure-by-default rules) win over both.
3. **Cite.** Name the pattern ID when you follow a documented pattern or deliberately depart from one, and say why for a departure.
4. **Regressions.** For a known bug in the touched area, assert the documented fixed behaviour and put the ticket or pattern ID in the test or finding.
5. **Feed it back.** When you hit a gotcha the knowledge base doesn't document, list it in your output as a suggested knowledge-base update for the user.
