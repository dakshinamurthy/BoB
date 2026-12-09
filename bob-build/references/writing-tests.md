# Writing the tests

Part of `bob-build`, used in each red step of the TDD loop (`tdd-loop.md`).

First copy what the project's own tests already do: their folders, naming, fixtures and helpers. The patterns below are for when the project has no example to follow. Whatever the framework, each test:

- carries its case ID (`TC-NNN`, `E2E-NNN`) in its name or a comment beside it, so a failure maps straight back to the test plan;
- follows the case's Given/When/Then, setting up, acting and checking in that order;
- checks the exact expected result from the plan (a value, a status code, a message), never just "no error";
- stands alone, with no state carried over from another test.

## End-to-end tests with Playwright

When `e2e.framework: playwright`, each `E2E-NNN` case linked to the task becomes a Playwright test, in `<e2e.test_dir>/<feature-slug>/`: one spec file for the feature, plus a setup file for shared fixtures if it needs one.

```typescript
// e2e/tests/bulk-recipe-import/bulk-recipe-import.spec.ts
import { test, expect } from '@playwright/test';

test.describe('Bulk recipe import', () => {
  test.beforeEach(async ({ page }) => {
    await signInAs(page, 'member');
    await page.goto('/recipes/import');
  });

  // E2E-001 · R-001 · UF-001
  test('imports a file of 3 recipes', async ({ page }) => {
    await page.getByLabel('Recipe file').setInputFiles('fixtures/three-recipes.json');
    await page.getByRole('button', { name: 'Import' }).click();

    await expect(page.getByRole('status')).toContainText('3 recipes imported');
    await expect(page).toHaveURL(/\/recipes$/);
  });
});
```

Turning a case into a test:

- **Each step's expected result is an assertion.** Use web-first assertions that wait on their own (`toBeVisible`, `toContainText`, `toHaveURL`, `toBeDisabled`), never fixed sleeps.
- **Find elements the way a user would**: `getByRole`, `getByLabel`, `getByText`, `getByPlaceholder`. Fall back to CSS selectors or test IDs only when nothing accessible fits.
- **Take values from the case's Test data column**: inputs, URLs, the text to expect.
- **Use relative URLs.** `e2e.base_url` is the Playwright config's `baseURL`.
- **Put shared preconditions in `beforeEach`**: signing in as a role (a shared `signInAs` fixture), turning a flag on (through the project's API or config), opening the page. Clean up anything a test creates in `afterEach`.
- **Group tests** with `test.describe`, by feature area or user flow.
- **To check an API call** the page makes, wait for it with `page.waitForResponse` and assert on its status.

Once the files are written, fill in each case's **Playwright file** in the test plan's E2E Case Registry.

## Backend tests

One test per case, named for the behaviour, grouped by the unit or endpoint under test. In Python with pytest:

```python
# server/tests/imports/test_import_limits.py

# TC-012: rejects an import over the limit
def test_import_over_limit_is_rejected_before_any_work(client, member, recipe_store):
    # Given a file with 51 recipes
    payload = recipes_file(count=51)

    # When a member imports it
    response = client.as_user(member).post("/api/imports", files={"file": payload})

    # Then it's refused with the limit named, and nothing is stored
    assert response.status_code == 422
    assert response.json()["error"] == "TOO_MANY_RECIPES"
    assert recipe_store.count() == 0
```

- Endpoints get at least a success case and the failure cases the plan lists (bad input, not signed in, not allowed, not found).
- Models and services get their validation rules, relationships and business logic.
- Shared setup goes in fixtures (pytest), `let` or `before` blocks (RSpec), or the framework's equivalent, never copied between tests.
- Outside services are replaced with fakes at the seam the design names.

## Frontend tests

Test components through what the user sees and does, with Testing Library or the framework's equivalent:

```typescript
// web/tests/ImportForm.test.tsx
import { render, screen } from '@testing-library/svelte';
import userEvent from '@testing-library/user-event';
import ImportForm from '../src/ImportForm.svelte';

// TC-020: shows the server's reason when an import is refused
it('shows why an import was refused', async () => {
  mockImportApi.refuseWith('TOO_MANY_RECIPES');
  render(ImportForm);

  await userEvent.upload(screen.getByLabelText('Recipe file'), bigFile);
  await userEvent.click(screen.getByRole('button', { name: 'Import' }));

  expect(await screen.findByRole('alert')).toHaveTextContent('at most 50 recipes');
});
```

- Query by role, label or text, not test IDs or class names.
- Mock the API and other outside calls; test rendering and interaction both.
- Test hooks or stores through a small component that uses them, or the framework's own helper for that.
