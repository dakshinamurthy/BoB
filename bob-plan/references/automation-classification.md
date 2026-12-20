# Classifying the test cases

Part of `bob-plan`, used by the test plan; steps named here without a file are in `../SKILL.md`.

Every case gets four labels: priority, type, layer and automation level.

## Priority

- **P0, smoke**: what must work for the feature to exist at all. The happy path, the basic permission checks, the main rules on records.
- **P1, regression**: important behaviour that mustn't break later. All the role and permission cases, all the rules on records, review and approval steps, the common errors.
- **P2, edge case**: limits, rate limiting, outside services failing, things happening at once, unusual input.

## Type

- **Unit**: one function, class or component on its own, with its collaborators faked.
- **Integration**: two or more parts working together, such as an endpoint and the service behind it.
- **E2E**: the whole flow, from the UI to the database.
- **Manual**: can't be automated, or isn't worth it.

## Layer

**Backend**, **Frontend**, or **Full-stack** when it spans both. In a project with several stacks, also name the stack.

## Automation level

Use these names exactly; the test plan, `manual-checklist.md` and the build phase all rely on them.

| Level | Use it for | Typical tools |
|---|---|---|
| **Automated — Playwright** | A flow the user sees in the browser: navigating, clicking, filling forms, checking what's shown. Becomes an `E2E-` case. | Playwright |
| **Automated — API** | An endpoint's statuses, response shapes and permission checks, with no browser. Faster and steadier than E2E. | the project's request-test tool (pytest with a test client, supertest, RSpec request specs...) |
| **Automated — Unit** | Business logic, validation, data transforms, a component's rendering and interaction. | the project's unit test tool |
| **Automated — Performance** | Response-time budgets, throughput, query counts (N+1), memory limits. | k6, Artillery or a benchmark script |
| **Automated — Accessibility** | What a scanner can find: missing labels, contrast, ARIA roles. | axe-core (through Playwright or the unit runner) |
| **Manual — Visual/UX** | Needs a person's eye: matching the design, animation, layout and spacing. | a person |
| **Manual — Exploratory** | Looking for the unexpected in a new area or a long multi-step workflow. | a person |
| **Manual — Cross-browser** | Behaviour that differs on real browsers or devices beyond what the E2E matrix covers. | real devices or a device cloud |
| **Manual — External dependency** | Needs a real outside service in a particular state that can't be faked well (a real storage outage, a real model reply). | a person and a test environment |
| **Semi-automated** | Part automated (say, setup and teardown) and part judged by a person. Say which part is which. | both |

To choose, ask in order:

```
Is it a flow the user sees in the browser?
  yes → does it need a person to judge how it looks or moves?
          yes → Manual — Visual/UX
          no  → Automated — Playwright
  no  → is it an endpoint's request and response?
          yes → does it need a real browser (for sign-in or cookies)?
                  yes → Automated — Playwright
                  no  → Automated — API
          no  → is it logic you can test on its own?
                  yes → Automated — Unit
                  no  → is it about speed, load or throughput?
                          yes → Automated — Performance
                          no  → is it about accessibility?
                                  yes → can a scanner catch it?
                                          yes → Automated — Accessibility
                                          no  → Manual — Visual/UX (e.g. screen-reader behaviour)
                                  no  → does it need an outside service in a particular state?
                                          yes → Manual — External dependency
                                          no  → Manual — Exploratory
```

## When the tool isn't there

Classify by what the case needs, not by what the project has installed. When the right level needs a tool the project doesn't have (no browser test tool for a Playwright case, say), don't move the case down to a level that can run:

- **Never stand in a test of the source text.** A unit test that reads a script, a stylesheet, the README or the docs as text and looks for strings proves the words are there, not that the behaviour works, and it breaks on harmless edits. The only source-text tests a plan may ask for guard a security or architecture rule that can't be checked another way ("the script never builds markup", "module A imports nothing from module B").
- **Make it a decision for the user.** List the case in the plan's risk table as "needs <tool>, not installed", with two options: add the tool (a new dependency, so it goes into the goal contract) or run the case by hand at verify (`Manual — …`, with the steps). An unattended run doesn't choose for the user: it plans the case as manual and records the open decision.
- Line counts and file sizes are the linter's job, not test cases.

## The automation summary

Once every case is labelled, fill in the test plan's **Automation Summary** (a count and share per level, with the tool) and its **Automation Strategy**:

- **For each manual level with cases**, say whether automating would pay off: visual regression for screens that change often, a wider browser matrix if browser bugs have come up, contract tests or recorded responses when an outside service is on the critical path.
- **The order to automate in**: P0 E2E and P0 API cases during build, then P1 unit cases, accessibility scans (cheap), performance once the feature is stable, and the manual cases revisited from time to time.
