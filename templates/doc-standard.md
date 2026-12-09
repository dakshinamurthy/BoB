# Documentation Standard

Every document a BoB phase writes for people (feature spec, technical design, user flows, test plan, tasks, security review, reviews, PR plan) follows these rules. They outrank any template or skill step that asks for more length or more sections.

## Reader and time budget

Write for a **junior engineer** who will build the feature and has **15–20 minutes** to read the whole document: about **3,000 words** at most, tables and diagrams included. If a document runs longer, cut detail before cutting decisions; move bulky material (full schemas, long case lists) into a sibling file or appendix the reader can skip, and say so in one line.

## Shape

1. **TL;DR first**: at most 5 bullets: what is being built, the MVP boundary, the key decisions, and what the reader must do or decide. Someone who reads only the TL;DR should know what to build.
2. **Then the sections**, each starting with its most important sentence.
3. Prefer diagrams, tables and lists to paragraphs (see **Show it, don't only say it**). One idea per bullet. No restating what another artifact already says: link to it.
4. Leave out empty sections. Write "None" only where the absence is itself information (no data migration, no new endpoints).

## Show it, don't only say it

Wherever a picture explains faster than prose, draw it. Use **Mermaid** in a fenced block, so the diagram renders on GitHub, diffs line by line, and stays auditable with the rest of the document.

| When the document describes… | Draw a… |
|---|---|
| How the feature fits the system | `flowchart` of components and the calls between them |
| A request or user action end to end | `sequenceDiagram` |
| Something with states (draft → sent → expired) | `stateDiagram-v2` |
| New or changed data | `erDiagram` |
| A user journey with branches and errors | `flowchart` with decision nodes |
| Work order or dependencies (tasks, PRs) | `graph LR` of blockers |
| Where trust changes (security) | `flowchart` with a subgraph per trust zone |
| Comparisons and options | a table, not a diagram |

Rules:

- **Every diagram earns its place.** It replaces prose rather than repeating it; a reader who sees only the diagram and its caption should get the point.
- **Small.** About 12 nodes or fewer. Split a bigger picture into an overview plus one diagram per sub-flow.
- **Domain words.** Label nodes with the names used in the code and the spec (`DraftReminderJob`, not "background worker").
- **Caption it.** One line under the diagram saying what it shows.
- **Truthful.** A diagram shows the design as decided; label anything proposed or deferred as such.

## Decisions are explicit

A junior engineer can't infer decisions nobody wrote down. Record every decision that affects how the code is written, including the "obvious" ones:

- defaults and limits (page size, max length, timeouts, retention);
- naming (endpoints, tables, events, flags);
- error behaviour (what the user sees, what is logged, what is retried);
- data (where it lives, who owns it, what happens to existing records);
- what is reused versus built new, and why.

Each decision states **what was chosen**, **the alternative rejected**, and **why**, in one or two lines. If a decision is still open, list it as an open question with an owner; don't leave it implicit.

## MVP first

The goal is a **working MVP** of the feature. For every requirement, integration and NFR, ask: does the MVP fail without it?

- **In the MVP**: only what the core user flow needs to work correctly and securely.
- **Deferred**: everything else goes in a short "Deferred (not in MVP)" list, one line each, so it is visible but not built.
- **No unnecessary integrations**: don't add a new service, dependency, analytics event, dashboard, alert or vendor unless the feature spec requires it for the MVP. Reuse what the project already has (its logging, metrics, flags) before adding anything.
- Security is never deferred: authentication, authorisation, input validation and the security review's mitigations are always in the MVP.
