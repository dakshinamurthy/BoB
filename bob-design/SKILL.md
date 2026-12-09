---
name: bob-design
description: Writes technical-design.md from an approved feature spec - grills the user on every open decision first (bob-grill), then records a short, decision-complete design for a working MVP, grounded in the project's real code and readable in 15–20 minutes. Use when creating a technical design, writing an engineering spec, or planning implementation architecture.
---

# Technical Design

Writes `technical-design.md`: the design a junior engineer can build the MVP from without guessing. It follows `templates/doc-standard.md` in BoB: TL;DR first, about 3,000 words at most, every decision that shapes the code written down, and nothing beyond what a working MVP needs. Every downstream phase reads it.

## Phase Contract

Follow `templates/phase-contract.md` in BoB: the user's definition of done, the documentation standard, inputs, stacks and the knowledge base.

## Inputs

- `feature-spec.md` (approved), `.sdlc/config.yaml`, and the normalised `stacks`
- From the orchestrator: `proposed_branch_name`, `base_branch` and `repositories[]` for the Source Control section. These are inputs only: this phase never runs `git` (branches are created before `build`; see `bob/resources/source-control.md`)
- AI features only: `prompt.md`, `golden-data.{md,json}`

## Steps

### Step 1: Read the context

Read the approved spec, `.sdlc/config.yaml`, and the design template: the path in `templates.design` (relative to `bob.module_path`) when set, otherwise [templates/technical-design.md](templates/technical-design.md). Whatever the layout, keep the default template's **Source Control** and **Stacks in Scope** sections; the orchestrator reads them back.

**Done when** you know the template you're filling and every P0 requirement you're designing for.

### Step 2: Research the codebase

Read the project's architecture records first (`templates/architecture-records.md` in BoB): `docs/architecture.md` and every accepted ADR. Then find two or three existing features like this one and read them; find the modules, data models and components the feature will connect to; read one or two existing tests to see how this code is tested.

**Done when** you've listed the accepted ADRs and map modules this feature touches (or noted that the records don't exist yet), and each area the feature touches has a real file path and the pattern it follows written down. Every later claim about the codebase cites one of them.

### Step 3: Challenge the spec

Hold the spec against what the code actually does:

- **Feasibility**: for each P0 requirement, can the current architecture do it? If not: "The spec assumes X, but the code does Y; this needs Z. Was that considered?"
- **Scope**: when the code already has a simpler pattern that meets most of the goal for much less work, propose it.
- **Performance claims**: check stated loads or response times against what the code and its benchmarks show.

**Done when** each challenge is either answered by the user or recorded as an open question with an owner.

### Step 4: Grill, then record every decision

Before recording any decision, run `bob-grill` with the user (invoke the skill; where skills can't be invoked, read and follow `bob-grill/SKILL.md`). Seed its design tree from [references/grill-seeds.md](references/grill-seeds.md) and the open questions from Step 3. Bring a recommended answer to every question, choosing what gets a correct, secure MVP working soonest and preferring patterns the codebase already uses (cite the file or pattern ID). Look up facts yourself; only decisions go to the user. The grill needs the user turn by turn, so it runs in the main conversation. The user can skip it only by saying so; record that and why.

When a recommended answer would contradict an accepted ADR, say so in the question and offer two answers: keep the ADR, or supersede it (and why). Then record every settled decision in the **Decision Log** (chosen, rejected alternative, why), including the "obvious" ones. Anything still undecided becomes an open question with an owner. When an answer changes the spec, propose the edit to `feature-spec.md` as a diff for the user's approval. Log each grill round (questions and verbatim answers) as a `grill` entry in `conversation-design.md` when conversation capture is on.

**Done when** the grill's frontier is empty and the user confirmed shared understanding (or explicitly skipped it), every decision the implementation depends on is in the Decision Log, a junior engineer could build the MVP without making an unwritten decision, every open question names its owner and the task it blocks, and any spec changes were approved.

### Step 5: Write the technical design

Write `<artifact_dir>/<feature-slug>/technical-design.md`, most important first: TL;DR and MVP Scope; Decision Log and open questions; How It Works (one paragraph, the system-context and primary sequence diagrams); Changes by Layer (data model with types, defaults and migration; API contracts with request, response, errors and what the UI shows for each; backend and frontend changes citing the files they touch or copy); Architecture Changes (the diff to `docs/architecture.md` and the ADRs this design will add or supersede); Security, Reliability, Performance at MVP depth; Testing Approach; Rollout.

Keep it MVP-sized. Add no service, dependency, analytics event, dashboard, alert, cache, queue or vendor unless the spec needs it for the MVP; use the project's existing logging and metrics; put the rest under "Deferred". Give numbers only where MVP correctness depends on them (an input limit, a timeout). Security is never deferred: authentication, authorisation, input validation and data protection are always in the MVP. Past about 3,000 words, cut detail rather than decisions, moving long schemas to an appendix.

**Done when** the document opens with its TL;DR and reads in 15–20 minutes; the data model has names, types and defaults; every contract has its errors and their UI; every new input has validation and every new action an authorisation check; nothing in the MVP lacks a spec requirement behind it; and the diagrams (context, primary sequence, data model, and states if any) are small and captioned.

### Step 6: Refine the golden dataset (AI features only)

Lock the output contract, add the cases this design creates, and check every data shape is covered, per [references/golden-refinement.md](references/golden-refinement.md).

**Done when** no `"TBD — design phase"` contract remains, every request, response and stored shape has a happy and an edge `GD-NNN`, and `golden-data.md` and `.json` agree.

### Step 7: Record the source-control plan

Fill the **Source Control** section from the orchestrator's `proposed_branch_name`, `base_branch` and `repositories[]`. Use the branch name verbatim; if it looks wrong, ask with a `subagent_question` rather than changing it. Give each repository a one-line reason from Step 5 (e.g. "backend API + specs"), leave **Pre-Implement Action** as `pending` and **Created At** as the literal `pending — set by orchestrator` (the orchestrator searches for that string). Never run `git`. If `repositories[]` is empty, ask the user to set `stack.*.source_dirs` or `conventions.repos` instead of writing an empty table.

**Done when** the branch and base match the orchestrator's values exactly and every repository has a row with a reason. This section binds the rest of the pipeline.

### Step 8: Declare the stacks in scope

For each configured stack, it's in scope when a change in Step 5 lands in its `source_dirs`. Fill **Stacks in Scope** with one row per in-scope stack (name, role, language and framework, why) and list the rest in one line with a reason. If no stack is in scope, ask whether the design is incomplete or the stack configuration is missing something.

**Done when** at least one stack is in scope and every name matches a configured stack's `name:` exactly; the orchestrator copies these names to `progress.yaml.stacks_in_scope`.

### Step 9: Promote lasting decisions to ADRs

Once the user approves the design, write an ADR in `docs/adr/` for each Decision Log entry that earns one under the rules in `templates/architecture-records.md` (the stack, storage, module boundaries, data formats, external dependencies, security stances), linking back to its `D-N`. Mark any ADR this design supersedes. Create `docs/architecture.md` from the template's outline if it doesn't exist yet, describing the system as the design leaves it; otherwise leave the map alone, since build applies the **Architecture Changes** diff as the code lands.

**Done when** every lasting decision has an accepted ADR that links to its `D-N`, every superseded ADR says so, the user has seen the list, and `docs/architecture.md` exists.

