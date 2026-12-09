# Firming up the golden dataset

Part of `bob-design`; steps named here without a file are in `../SKILL.md`. AI features only: when `ai_driven: false`, skip this.

The spec phase often leaves a golden case's expected output as `"status": "TBD — design phase"`, because what the model must return isn't settled until the design picks how input is split, whether replies stream, where results are stored and so on. Now that the design has settled these, fill in `<artifact_dir>/<feature-slug>/golden-data.json` and `golden-data.md`. Security adds attack cases next, and by the test plan every case must be complete enough for a test to use.

## 1: Pin down the expected output

For each `GD-NNN` still marked `"TBD — design phase"`:

1. Replace it with structural rules taken from this design's API contracts and data model: required fields, allowed ranges, text that must never appear.
2. Point at the exact place in the design, e.g. `"schema_ref": "technical-design.md#api-contracts/POST-/imports"`.
3. Make each `expected_assertions` entry something a snapshot test can check.

## 2: Add the cases the design creates

The design's choices bring cases the spec couldn't foresee. For each that applies, add at least one:

- **Splitting input**: content that crosses a split, input exactly the size of a piece, one token over.
- **Streaming**: a reply cut off halfway, the provider disconnecting, the first part arriving after the time limit.
- **Caching**: a hit returns the same output, a miss goes to the provider, a stale entry is served while refreshing.
- **Keeping accounts apart**: a request crafted to read another account's data, expecting nothing or a 403.
- **Tools** (if the design adds any): a normal call and a call with arguments that break the schema, for each tool.

## 3: Check every shape is covered

Go through the data model and API contracts. Every request, response and stored record needs at least one happy and one edge case. List any gaps and fill them before the phase ends.

## 4: Keep both files the same

The JSON and Markdown files hold the same cases; change both together. When you edit the JSON, add `"refined_in_phase": "design"` and raise `schema_version`.

## 5: Write one if there isn't one

If the feature was marked AI-driven after its spec was written and has no golden dataset, write one now, as `bob-spec/references/golden-dataset.md` describes. Plan, build and review all expect it.
