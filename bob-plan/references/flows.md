# Mapping the user flows

Part of `bob-plan`; steps named here without a file are in `../SKILL.md`.

Every way a user can move through the feature, each drawn as a diagram and tied to the requirements it serves.

## Inputs

- `feature-spec.md` and `technical-design.md`, both approved.
- The abuse and failure flows in `security-review.md`'s hand-off notes, and any designs the user has (a design-tool link or screenshots).

## Steps

### Step 1: Read what's there

From the spec, every requirement (P0, P1, P2) and every persona. From the design, the endpoints, components and sequence diagrams. Then the template, [templates/user-flows.md](../templates/user-flows.md).

**Done when** you know every requirement, the security review's abuse and failure flows, and whether designs exist.

### Step 2: Find every flow

For each persona, look for:

- **Primary flows**: the main way they reach each goal; one per major use.
- **Alternative flows**: other valid routes to the same result (a shortcut instead of a menu), and how the flow differs by role or permission.
- **Error flows**: invalid input, a failed call, not allowed, a timeout or lost connection.
- **Edge cases**: nothing there yet (first use), limits (most items, longest text, unusual characters), two people changing the same thing, leaving halfway through.

**Done when** every P0 requirement has a flow, and there's at least one error flow and one edge-case flow.

### Step 3: Write each flow

Following the template, each flow gets:

1. its ID, name, type, how it starts, what must be true first, and its requirements;
2. a table of numbered steps: who acts, what they do, how the system responds, what changes;
3. a Mermaid diagram, `flowchart TD` for a simple path or `sequenceDiagram` when several parts of the system take part, with a diamond at every choice;
4. the choices along the way, with what decides each;
5. every way it can end: success, cancelled, failed.

**Done when** every flow has a diagram and at least a success end and a failure end.

### Step 4: Check against the designs

**When there are designs.** Ask the user for them ("Are there designs or mockups for this? A link or screenshots?"). Compare each flow with them: does the starting point match what the design shows, do the steps match its screens, is there a screen with no flow (a gap in the flows), or a flow with no screen (it needs design)? Record what you find:

| Gap | Kind | Flow | Design | What's missing | Effect |
|---|---|---|---|---|---|
| G-001 | Not designed | UF-003, error path | none | No design for the error state | Needs design before build |
| G-002 | Not in the spec | none | Screen 4, empty state | Designed but not specified | Add a flow |

**When there are none.** Say so plainly ("No designs were provided; these flows come from the spec and design only"), note which screens and states would need design before frontend work, and list the flows that need design before the test plan.

**When the feature has no UI.** Say so ("Backend only; no screens to check") and skip the comparison.

**Done when** the check is written down (the gap table, or the note that there are no designs or no UI) along with the screens that still need design.

### Step 5: Trace requirements to flows

Map each requirement to the flows that cover it. Every P0 needs at least one primary flow; every P1 should have a flow. List any requirement without one as a gap.

**Done when** the table is complete and the gaps are listed. Then write `<artifact_dir>/<feature-slug>/user-flows.md`.
