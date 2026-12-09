# Impact analysis

Part of `bob-spec`; steps named here without a file are in `../SKILL.md`.

Before the spec can be approved, find out what the feature changes in what already exists. A spec that misses a change to existing behaviour is the most expensive kind of mistake, because it surfaces after the code is written.

> **Checkpoint.** Before searching, say where you'll look and what you'll try to answer, for example: "I'll read `server/recipes/`, the permission checks in `server/auth/policy.py`, and the export job." Then ask: `Go ahead with the impact analysis? [Y / N / C]`

## Start from known trouble spots

If a knowledge base is loaded, look up its bug patterns for the code areas the feature touches (through the index's code-area and category lists, see `bob/resources/knowledge-base.md`). Each match is a known fragile spot: note the pattern ID, its cause and fix, list it as **Known fragility** in the analysis, and flag the regression risk if the feature changes code near it.

## Questions to answer from the code

Answer each from the code itself, citing files, not from memory or the request.

1. **Existing records and behaviour.** Which entities, models or screens does the feature touch? If it changes how something is created, changed, shown or removed, what exactly changes and what stays the same?
2. **Permissions.** Does it add actions or change existing ones? Do the current roles still make sense? Does any role need "own records only" handling? What must be added to the permission checks?
3. **Rules and workflows already in place.** Does it change how existing rules apply (required fields, validation, retention, limits) or any review or approval step? Could something valid today become invalid?
4. **Contracts other code relies on.** Does it change any API, event, file format or table that other code or other teams use? Is the change backward compatible? Who has to update?
5. **Copies of data elsewhere.** If data is synced, exported, cached or shared to other places, does the feature still work there, and do new fields reach those copies?
6. **Feature flags.** Does it interact with flags already in use? Could turning it on break things for users who have a related flag off?

## For every impact found

- Describe today's behaviour, with the file and line.
- Describe what the feature would change.
- Say whether the change looks intended or accidental.
- Ask the user to confirm each intended one: "This would change <behaviour>. Is that intended? If so, what happens to existing users and data?"

Record the results in the spec's §7, and anything still unresolved in §12 as a blocking question.
