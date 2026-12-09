# E2E Test Case Format

Part of `bob-plan`; steps named here without a file are in `../SKILL.md`.

Every E2E case in Step 4 is written so it maps straight onto a Playwright test (the build phase writes that test as the outermost seam of its task). When the project uses another E2E tool, keep the same structure.

```markdown
### E2E-<NNN>: <Test Case Title>

| Field | Value |
|:------|:------|
| **Priority** | *P0 / P1 / P2* |
| **Preconditions** | *<state that must exist before the test starts>* |
| **Requirement** | *R-<NNN>* |
| **User flow** | *UF-<NNN>* |
| **Test case** | *TC-<NNN>* |
| **Playwright file** | *<filled in by the build phase>* |

**Objective:** *<what this test proves, in one sentence>*

| # | Action | Test data | Expected result |
|---|--------|-----------|-----------------|
| 1 | *<user action or setup>* | *<specific values>* | *<observable result>* |
| 2 | ... | ... | ... |

**Postconditions:** *<state after a successful run>*
```

Rules:

- **Preconditions** are concrete enough for a Playwright `beforeEach` (e.g. "user signed in as Editor in workspace 'Test Workspace' with flag `my_feature` on").
- **Actions** are things a user does (navigate, click, type, select); **expected results** are things they can see (element visible, text shown, URL changed, toast). They map to `page.click()`, `page.fill()`, `expect(locator).toBeVisible()`.
- **Test data** gives real values, selectors or URLs, not descriptions.
- Each case stands alone: no reliance on another case's side effects.
- IDs run `E2E-001` upwards, each mapped to its `TC-` ID.

At the end of the plan, list every case in the **E2E Case Registry** (E2E ID, title, priority, user flow, task, Playwright file); the build phase fills in the file paths, and the optional GitHub issue sync adds issue links.
