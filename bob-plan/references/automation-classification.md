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

## The automation summary

Once every case is labelled, fill in the test plan's **Automation Summary** (a count and share per level, with the tool) and its **Automation Strategy**:

- **For each manual level with cases**, say whether automating would pay off: visual regression for screens that change often, a wider browser matrix if browser bugs have come up, contract tests or recorded responses when an outside service is on the critical path.
- **The order to automate in**: P0 E2E and P0 API cases during build, then P1 unit cases, accessibility scans (cheap), performance once the feature is stable, and the manual cases revisited from time to time.
