# Writing the code

Part of `bob-build`, used in each green step of the TDD loop (`tdd-loop.md`).

Before writing a file, read two or three like it in the project and match them. What follows is what each kind of code needs before the task counts as done.

## Backend

Change or add the files the task needs (`tasks.md` suggests some; check them against the code).

- **Models and data**: the fields, the migration the design calls for, and the validations and relationships the design names, including ones the tests don't reach.
- **Services and business logic**: all the behaviour the design and acceptance criteria describe, not only the paths the tests take. Handle every error the design names and return the shapes its API contracts give.
- **Endpoints**: register the routes wherever the project does, check the request against the contract, and return the documented responses and status codes.

## Frontend

- **Components**: the props the design and tests expect, and every state the flows describe: loading, empty, error, success. Wire the events and API calls end to end, not only the ones the tests simulate. Follow the knowledge base's accessibility patterns (keyboard, roles, focus).
- **Hooks and stores**: the shape the tests read, and the state and side effects the design describes.
- **Helpers**: the signatures the tests call and the behaviour the design gives.

## The standard

- Write the real logic: no stubs, no values hardcoded to satisfy a test, no `TODO: implement`.
- Take the simplest route that meets the contracts. No abstractions, options or extras the task, its tests and the design don't ask for.
- Keep it plain, as `templates/readable-code.md` in BoB describes: its limits, module shape, plain control flow, glossary names and comments that say why.
- A `TODO` is allowed only for what you can't check or decide (an unconfirmed dependency or API, a secret someone has to provision, a product question the documents leave open), and each one goes in the implementation report.
