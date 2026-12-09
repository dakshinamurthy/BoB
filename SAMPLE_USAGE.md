# A walk through BoB

One feature, from idea to reviewed code, showing what you type at each step and what you get back.

## The example

A recipe app wants **bulk recipe import**: a user uploads a file of up to 50 recipes and gets them all at once, instead of adding them one by one.

## Before you start

- BoB is installed, and `bob.module_path` in your config points at it.
- `.sdlc/config.yaml` exists.
- You're in the project's root folder.

Each step starts by asking for your **definition of done** for that phase (what has to be true for you to accept it) and ends by checking each item with you before you approve. Think about it beforehand; BoB won't write it for you.

## Step by step

### 1. Spec

```text
bob-spec
```

Tell it what you want, for example:

```text
Users should be able to import recipes in bulk from a JSON or CSV file, up to 50 at a time.
If any recipe in the file is invalid, nothing is imported and the user sees which rows failed.
Start with signed-in users on the web app.
```

You get `.sdlc/bulk-recipe-import/feature-spec.md`. Check that the P0 and P1 requirements are clear, the success metric can be measured, and out-of-scope is spelled out.

### 2. Design

```text
bob-design
```

Before writing anything, it grills you on every open decision, one round at a time. Each question comes with a recommended answer, and "yes" accepts it. Keep going until nothing is open, and approve any spec changes it proposes.

You get `.sdlc/bulk-recipe-import/technical-design.md`. Check the data model changes, the API contract for the import, how large files are handled, and what's logged or measured.

### 3. Plan

```text
bob-plan
```

One run writes three files, stopping for your approval after each:

- `user-flows.md`: the main flow (upload, import, see the recipes), plus the others (a file over 50 recipes, a malformed row, leaving halfway). Check every requirement has a flow.
- `test-plan.md`: the cases, in Given/When/Then, each with a priority (P0, P1, P2) and an ID like `TC-001`.
- `tasks.md`: thin slices that each work end to end (the first runs through every layer), small enough for one build run, with their blockers and test cases.

### 4. Build, one task at a time

```text
bob-build
```

It picks the first task whose blockers are done, proposes the seams it will test through, and waits for your OK. Then it builds the task one failing test at a time.

You get the task's tests and code in your project, with the whole suite passing, and the task marked `done` in `tasks.md` with its acceptance criteria ticked. Review and commit it, then run `bob-build` again, ideally in a fresh session, for the next task, until all are done.

### 5. Verify

```text
bob-verify
```

The first time, it asks for the command that starts your app (say `bin/dev`), a URL that answers once it's up, and the base URL, and agrees the smoke-test steps with you. Then it:

- pushes the branch (after asking) and waits for CI to pass;
- starts the app with your command and waits until it's ready;
- runs the smoke test of what you just built, saving a screenshot of each step.

You get `.sdlc/bulk-recipe-import/verify/<run-id>/report.md`, with all three checks green.

### 6. Review

```text
bob-review
```

You get `.sdlc/bulk-recipe-import/review-code.md`, from a different model than the one that wrote the code.

## Or run it all from one place

```text
bob
```

and then say:

```text
Build "bulk recipe import".
```

BoB runs the same phases in order, asking the same questions.

## What you end up with

```text
.sdlc/
  config.yaml
  bulk-recipe-import/
    progress.yaml
    feature-spec.md
    technical-design.md
    user-flows.md
    test-plan.md
    tasks.md
    verify/
    review-code.md
```

## Stopping and starting again

Stop after any phase and run `bob` (or the same skill) later: it reads `progress.yaml` and carries on from the last finished step.

## A good rhythm

Run one phase, read what it wrote, approve it or ask for changes, then move on. Catching a problem in the spec costs minutes; catching it in the code costs days.
