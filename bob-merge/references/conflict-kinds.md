# Conflict kinds

Part of `bob-merge`; steps named here are in `../SKILL.md`.

Classify each conflict before resolving it. The kind decides the resolution. *Ours* is the target branch (the one being updated), *theirs* is the source coming in.

| Kind | What git shows | Typical cause in a team | Resolution |
|------|----------------|-------------------------|------------|
| **Parallel additions** | Content conflict where both sides added lines at the same spot: imports, exports, routes, list items, enum values, CSS rules, test cases | Two features each register something in a shared list | Keep both, in the file's own order. Update anything that counts or orders them (tests, snapshots, docs). |
| **Same edit, compatible** | Both sides changed one function or block, in ways that don't contradict | One added a parameter, the other a guard or log line | Write the combined version once, in the codebase's style. |
| **Same edit, contradicting** | Both sides changed the same behaviour or value differently | Two people fixing one bug two ways; a limit set to 10 and to 50 | **Stop and ask.** Show both intents, the options and a recommendation. |
| **Modify / delete** | `CONFLICT (modify/delete)` | One side removed or replaced a file (a refactor or redesign); the other kept editing it | Find where the code went (`git log --follow`, the deleting commit, its design note). Port the edit there, in the new design. Don't restore the deleted file. If the deletion removed a feature the other side extended, stop and ask. |
| **Rename / edit** | Rename detected, or edits landing in a path that no longer exists | One side moved or renamed a file or symbol; the other edited the old one | Apply the edit to the new name, and update any new callers of the old name. |
| **Add / add** | `CONFLICT (add/add)`: both sides created the same path | Two features each added a shared helper, fixture or config with the same name | Merge into one file that serves both callers. If they're really different things, rename one and update its callers. |
| **Lockfiles and generated files** | Conflicts in `package-lock.json`, `yarn.lock`, `Gemfile.lock`, `poetry.lock`, generated clients, snapshots, build output | Both sides added dependencies or regenerated output | Never hand-merge. Take theirs, re-run the generator or install so both sides' manifests are reflected, and commit the result. |
| **Migrations and schema** | Clashing migration numbers or timestamps; two `ALTER`s for one table; two definitions of one column | Two features changed the data model | One definition per column or table that serves both uses; migrations in a valid order; never edit one that already ran on a shared environment. Treat it as a design decision when the two uses differ. |
| **Config and feature flags** | Conflicts in `.env.example`, CI workflows, `tsconfig`, linter configs, flag registries | Two features each needed a setting | Keep both settings. When the same key has two values, stop and ask. |
| **Docs and records** | Conflicts in `README`, `docs/architecture.md`, ADR numbers, changelogs | Both features documented themselves | Keep both sides' content. Renumber a clashing ADR on the branch being updated, and fix its links. |
| **Whitespace and formatting** | Conflicts caused by a formatter run or line-ending change on one side | One side reformatted the file | Take the reformatted side, re-apply the other side's real change, and run the formatter. |
| **Binary files** | `CONFLICT (content)` on images, fonts or other binaries | Both sides replaced an asset | Can't be merged. Ask which version to keep, or keep both under different names. |

## Semantic conflicts (no markers)

These merge cleanly as text and still break. Search for them in Step 3 by listing every new name each side introduced (`git diff <merge-base>..<side> | grep '^+'` for declarations, routes, columns, keys and flags) and checking whether the other side introduced or changed the same name.

| Clash | Example | Check |
|-------|---------|-------|
| Same column or table, two meanings | Both add `draft.tags`: one for imported tags with a default of `[]`, one for suggested tags allowing null | One definition; reading code handles both (null as empty); a test covers both uses |
| Same route, key or event name | Both add `POST /items/import` with different bodies | Rename one, or merge the handlers deliberately |
| A changed contract | One side changes a function's return shape; the other adds a new caller expecting the old one | Type check, then the new caller's tests |
| A changed default or invariant | One side makes a field optional; the other assumes it's always set | Search the other side's new code for the field |
| Prefix, naming or tag conventions | One side reserves `category:` tags; the other side's generator can emit them | A test that the generator can't produce the reserved form |
| Counted or ordered UI | Two features each add a menu item; a test expects a fixed count | Update the count and order once |
| Duplicate helpers | Both add a `formatDate` with different behaviour | Keep one, and move callers onto it if their needs match; otherwise give each a name that says how it differs |
