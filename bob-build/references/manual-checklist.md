# The manual test checklist

Part of `bob-build`.

For each case linked to the task whose automation level starts **Manual —**, add a row to `manual-test-checklist.md` in the feature's artifact folder, creating it with the first task that needs it:

```markdown
# Manual tests: <Feature Name>

> Cases a person has to check. Run them before release and fill in the result each time.

| Case | Title | Kind | Why by hand | Steps | Expected | Result | Who | When |
|---|---|---|---|---|---|---|---|---|
| TC-014 | Import screen matches the design | Visual/UX | Needs a person's eye | 1. Open the import page 2. Compare with the design | Layout and spacing match | ☐ Pass ☐ Fail ☐ Blocked | | |
| TC-031 | Import survives a storage outage | External dependency | Needs a real outage | 1. Start an import 2. Take storage offline | A clear error; nothing half-saved | ☐ Pass ☐ Fail ☐ Blocked | | |
```

For a **Semi-automated** case, write a test for the part that can be automated and add a row for the part that can't.
