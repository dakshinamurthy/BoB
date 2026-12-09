# Smoke Flow — <Feature Name>

> The short, repeatable check that the workflow just built works in the running app. Written once, extended each run. The user confirms the steps match the workflow they expect.

| Field | Value |
|-------|-------|
| Source flow | *UF-001 from `user-flows.md`* |
| Tasks covered | *T-001, T-002* |
| Tool | *Playwright / HTTP calls in the project's test language* |
| Location in repo | *`e2e/smoke/<feature-slug>.spec.ts`* |
| Test data | *How the flow gets its data (seed command, fixture user), never production data* |

## Steps

Each step is one thing a user does and one thing they can see afterwards. Keep it to 3–8 steps: this proves the workflow, it doesn't replace the test suite.

| # | User action | Visible check |
|---|-------------|---------------|
| 1 | *Sign in as the fixture user* | *Home page shows their name* |
| 2 | *Go to the new feature's entry point* | *The new button or page is visible* |
| 3 | *Do the main action of the workflow* | *The result the user expects is shown* |
| 4 | *Reload the page* | *The result is still there (it was saved)* |

## Rules for the script

- Use the base URL from `verify.base_url`; no hardcoded hosts.
- Wait for visible conditions, never fixed sleeps.
- Take a screenshot (UI) or save the response (API) after each step.
- Leave the environment as it found it, or use data that's safe to leave behind.
