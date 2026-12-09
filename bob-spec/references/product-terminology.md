# Product Terminology Validation

Part of `bob-spec`; steps named here without a file are in `../SKILL.md`.

A spec should use the words the product and the code already use, so the design, tests and code all name things the same way. Find the project's vocabulary, in this order:

1. `GLOSSARY.md` or a terminology section in the knowledge base's style guide;
2. the names in the codebase (models, routes, UI labels) for the objects the feature touches;
3. the user, when neither settles it.

Then scan the spec:

- replace generic or synonym terms with the product's term (if the product says "workspace", don't write "folder");
- use one term per concept throughout; flag a term that means two different things;
- check that each product concept is used the way the product actually works (look at the code when unsure);
- when the feature introduces a new concept, define it once in the spec and suggest adding it to the glossary.

List each correction you made, so the user can see the changes.
