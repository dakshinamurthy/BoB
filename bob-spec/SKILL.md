---
name: bob-spec
description: Turns a raw feature idea, spec or ticket into an MVP-scoped feature spec through a challenging interview - work type, business justification, impact on existing behaviour, AI-driven detection, golden dataset and non-blocking security callouts. Use when spec a feature, writing or evaluating a feature spec, or classifying a feature as AI-driven.
---

# Feature Spec

Transforms raw feature input into a structured, scored feature specification. Validates business justification, proactively identifies conflicts with existing behavior, policies, and workflows, classifies the feature as AI-driven (or not), and surfaces early security callouts. Spec is intentionally **non-blocking** on security findings — concerns are recorded as hand-off notes and resolved in the formal `security` Security Review.

## Phase Contract

Follow `templates/phase-contract.md` in BoB: the user's definition of done, the documentation standard, inputs, stacks and the knowledge base.

## Checkpoints

Spec is step-gated on every platform. At each **[CHECKPOINT]**, say in one or two sentences what happens next and ask `Proceed? [Y = yes / N = stop / C = change direction]`. Silence isn't approval. Before writing a file, name its path and what goes in it.

## Steps

### Step 1: Classify the work [CHECKPOINT]

Ask which kind of work this is (new feature, enhancement, bug fix, tech debt, engineering refactoring) using the menu in [references/work-types.md](references/work-types.md), and confirm it back in your own words. For anything but a new feature, get the location of the existing code (a path, module or description you can search). The work type sets how deep Steps 2 and 5 go.

**Done when** the user confirmed the work type (recorded in the spec's `Work Type` field) and, for existing code, you have a location to search or an open question saying it's unknown.

### Step 2: Interview [CHECKPOINT]

When a signed-off prototype exists (`progress.yaml.phases.prototype`), read its `index.html` and `feedback.md` first: its flows are the MVP user journey, each P0 requirement with a screen cites it, every feedback item marked **requirement** becomes a requirement or an open question, and the interview covers only what the prototype left open. With a sparse idea, interview the user in rounds; with an existing spec or ticket, score it against the completeness scorecard first and interview only on the gaps. Draw questions from [references/interview.md](references/interview.md): the problem and users, requirements and scope, success metrics and constraints, the MVP boundary, the business justification, and the adversarial checks (evidence for each claim, the cost of doing nothing, hidden assumptions, scope creep). Ask a few questions per round, each with your recommended answer; look facts up in the code yourself instead of asking. Propose at least one alternative the user hasn't considered. Don't suggest instrumentation or integrations the user didn't ask for; anything not needed for the MVP goes under "Deferred".

**Done when**:
- the problem is specific, the target users have role, need and frequency, and at least one success metric has a number, a measurement method and a timeframe;
- every P0 requirement has a testable Given/When/Then criterion, in-scope, out-of-scope and Deferred are explicit, and Must Not lists at least two `N-` rules the user confirmed, each with how it is checked (or the user's one-line reason there are none);
- the business justification has a verdict (Strong / Adequate / Weak) with evidence, and a Weak one was challenged and either strengthened or explicitly accepted;
- at least two claims were challenged for evidence and every challenge is answered or acknowledged as a risk;
- security, failure behaviour and the limits MVP correctness depends on are stated for this feature, not as boilerplate.

### Step 3: Product terminology

Check the spec's words against the product's own vocabulary per [references/product-terminology.md](references/product-terminology.md).

**Done when** every concept uses the product's term, one term per concept, and each correction is listed.

### Step 4: Impact on existing behaviour [CHECKPOINT]

Compare the feature with current behaviour, rules and data per [references/impact-analysis.md](references/impact-analysis.md), at the depth the work type sets.

**Done when** every conflict or behaviour change is marked intentional or unintentional with a file reference, and every unintentional one is a blocking open question.

### Step 5: AI-driven detection

Decide whether the feature is AI-driven, per [references/ai-detection.md](references/ai-detection.md).

**Done when** `ai_driven` is true or false with the reasoning written down; if true, the AI Surface Profile is filled in and `prompt.md` is drafted.

### Step 6: Golden dataset (AI features only)

Draft `golden-data.md` and `golden-data.json` per [references/golden-dataset.md](references/golden-dataset.md). Ask the user for a reference output for the main happy cases, in their words; never write reference outputs yourself.

**Done when** every category (happy, edge, negative, adversarial, regression) has a case or a one-line reason it doesn't apply; every case has a stable `GD-NNN`, linked requirements, inputs matching `prompt.md`'s placeholders, and a concrete output contract or `"status": "TBD — design phase"`; and the two files agree.

### Step 7: Security callouts (non-blocking)

Triage each security category and record callouts for `security` per [references/security-callouts.md](references/security-callouts.md). Spec continues even with High callouts; `security` resolves them.

**Done when** every traditional category (and every LLM category for an AI feature) is marked N/A, No Concern or Callout, and every callout has an `SC-NNN` ID, category, severity hint, suggested direction and a "For `security`" flag.

### Step 8: Write the spec [CHECKPOINT]

Name the files you're about to write (`feature-spec.md`, and for AI features `prompt.md` and `golden-data.{md,json}`) with their main sections, and wait for the user's go-ahead. Then write `<artifact_dir>/<feature-slug>/feature-spec.md` from [templates/feature-spec.md](templates/feature-spec.md).

**Done when** the spec opens with its TL;DR and the MVP user-journey diagram (main path and main error path); it has the MVP Scope with Deferred list, NFRs at MVP depth, the business-justification verdict, every conflict from Step 4, the filled completeness scorecard, open questions, the AI-Driven Profile (or the one-line "no AI surface" statement), and the Security Callouts section (or "No security callouts surfaced during spec. `security` Security Review still runs."); when evaluating an existing spec, it notes which gaps spec filled.

### Step 9: Present for approval

Lead with the definition-of-done report, then: what was produced, the completeness score, the justification verdict, conflicts found, MVP scope and Deferred list, challenges and how they were resolved, AI-driven status (with surface kind, provider and the path to `prompt.md`), the golden dataset summary (counts by category, TBD cases, and that design and security review will refine it), and the security callouts summary (counts, and that `security` owns the verdict).

**Done when** the user has everything they need to approve or request changes.
