# `.sdlc/config.yaml`

One file per project tells BoB how the project is built, tested and shipped. Only `stack` is needed to start; everything else is optional and has a default. The orchestrator creates the file with the user on the first run (`../SKILL.md`, Setup) and checks it against this page.

## Project and BoB

```yaml
project:
  name: string              # shown in artifact headers
  artifact_dir: string      # where feature folders go; default .sdlc

bob:
  module_path: string       # folder that holds bob/ and the bob-* skills, absolute or relative to the project root
                            # (/Users/me/tools/bob, ../bob, ./bob). Needed when BoB lives outside the project;
                            # skill and template paths resolve from here. Unset: BoB looks in the working directory.
```

## Stacks

A project with one backend and one frontend can use the short form:

```yaml
stack:
  backend:
    language: string        # python, go, java, ruby, ...
    framework: string       # django, express, spring, rails, ...
    test_framework: string  # pytest, jest, junit, rspec, ...
    source_dirs: string[]
    test_dir: string
  frontend:
    language: string        # typescript, javascript, ...
    framework: string       # react, vue, svelte, ...
    test_framework: string  # vitest, jest, ...
    source_dirs: string[]
    test_dir: string
```

A workspace with several services or apps lists them, each with its own name:

```yaml
stack:
  backends:
    - name: string          # required and unique among backends: api, worker, search, ...
      language: string
      framework: string
      test_framework: string
      source_dirs: string[]
      test_dir: string
  frontends:
    - name: string          # required and unique among frontends: web, admin, mobile, ...
      language: string
      framework: string
      test_framework: string
      source_dirs: string[]
      test_dir: string
```

Use one form per role: `backend` or `backends`, `frontend` or `frontends`, never both for the same role. Mixing across roles is fine (one backend, several frontends). BoB turns the short form into a one-item list named `backend` or `frontend`, so every skill sees lists. A stack's `name` is how `progress.yaml.stacks_in_scope`, the Source Control table in `technical-design.md` and per-stack artifact paths refer to it.

## How careful to be

```yaml
exposure: shared            # who can reach the app: personal (just you) | shared (people you invite) | public.
                            # personal skips the security phase and threat model unless asked; cheap guards
                            # (user content shown as text, lint limits, CI) still run. Default shared, so
                            # leaving it out never drops security by accident.

autonomy:
  mode: conservative        # who answers the human gates (autonomy.md): conservative (the user, always) |
                            # moderate (the agent when the answer is clear) | aggressive (the agent decides)

phase_policy:               # per deferrable phase: ask (default) | run | defer
  security: ask
  eval-plan: ask
  verify: ask
  review: ask

code_limits:                # overrides the defaults in templates/readable-code.md §1
  function_lines: 40
  file_lines: 300
  nesting: 3
  complexity: 10
  params: 4

architecture:               # project-wide records (templates/architecture-records.md)
  adr_dir: string           # default docs/adr/
  map: string               # default docs/architecture.md

definition_of_done:         # team defaults written by people, never generated. Keyed by phase id; shown at
                            # that phase's plan checkpoint, where the user's edited version is what counts.
  spec:
    - "Scope and out-of-scope agreed with the product owner"
  build:                    # applies to every task; older configs call this implement:
    - "Lint and type check pass"
```

## Templates and conversation logs

```yaml
templates:
  design: string            # your own design template, relative to bob.module_path;
                            # default bob-design/templates/technical-design.md
  spec_evaluation: boolean  # score the spec for completeness

conversation_capture:
  enabled: boolean          # default false
```

With `conversation_capture.enabled: true`, each phase keeps a `conversation-<phase>.md` log in the feature folder: the orchestrator creates it from `templates/conversation.md` and records its own events, and each sandbox is told to record its questions, the user's answers and its summary. `progress.yaml` then gains a `conversation_artifact:` key per phase. It's off by default because it costs tokens on every exchange and no phase reads the logs; turn it on for an audit trail or to study a run. With it off there are no log files, no extra instruction in sandbox prompts and no `conversation_artifact:` keys. The format is in `conversation-capture.md` and `templates/conversation-protocol.md`.

## Source control and CI

```yaml
conventions:
  feature_flags: string     # launchdarkly, unleash, flipper, env, none
  ci: string                # github-actions, gitlab-ci, circleci, jenkins, ...
  branching: string         # feature-branch, trunk-based, gitflow
  base_branch: string       # branch features are cut from; default main. BoB fetches origin/<base_branch>
                            # before creating the feature branch (source-control.md).
  repos:                    # extra repositories to branch, beyond those found from the stacks' source_dirs,
    - string                # test_dir and e2e.test_dir (a shared infra or docs repo, say). Absolute, or relative
                            # to the folder holding .sdlc/config.yaml.

e2e:
  framework: string         # playwright, cypress, none (default none)
  test_dir: string          # e.g. e2e/tests/
  base_url: string          # e.g. http://localhost:3000
```

## Shipping on GitHub

All GitHub work goes through the `gh` CLI, which must be installed and signed in (`gh auth status`).

```yaml
github:                     # issues for the feature and its tasks (ship, issues)
  repo: string              # owner/name; default read from the first repository's origin
  parent_issue: integer     # an existing feature issue; unset, BoB creates "Feature: <name>"
  milestone: string
  labels: string[]          # default [bob]
  project: integer          # a GitHub Project to add the issues to
  test_case_issues: boolean # also one issue per E2E case, labelled test-case (default false)
  comment_on_issues: boolean # comment each PR's URL on the issues it closes (default false; "Closes #N" in
                            # the PR body already links them)

pr:                         # leave out to skip planning and opening PRs
  provider: github          # the only supported value; anything else stops ship (open PRs) before it starts.
                            # An mcp_server key from an older config is ignored.
  max_loc_per_pr: integer   # most added plus deleted lines in one PR (git diff --numstat); default 400. A single
                            # file over the limit gets a PR of its own, with a warning.
  max_files_per_pr: integer # most files in one PR; default 8. With max_loc_per_pr, aims at a 30-minute review.
  title_template: string    # tokens {summary}, {task_ids}, {issues}; {issues} is the task issue numbers when
                            # issues exist, the T-NNN IDs otherwise. Default "{summary} ({issues})".
  draft_by_default: boolean # open every PR as a draft; default false
  target_branch: string     # what every PR targets; default conventions.base_branch. Each PR gets its own
                            # branch cut from origin/<target_branch>, not from the feature branch, so PRs
                            # merge independently.
  commit_strategy: string   # checkout-restore (default): one commit per PR | cherry-pick: replay the feature
                            # branch's commits that touch the PR's files
```

## Models

```yaml
models:
  thinking: string          # spec, design, plan and PR planning; default the session's model
  generation: string        # build, verify and status; default claude-sonnet-5-5 at medium effort. Sonnet 5.5
                            # leads Opus 5.5 on agentic coding benchmarks at half the price (user, 2026-12-19);
                            # trial it on the next feature before trusting it.
  review: string            # security, review, meta-review and eval judge; default claude-opus-5-5. Must differ
                            # from generation unless the user waives that in words (review-phases.md).
```

## Verifying the prototype

Every value here comes from the user. BoB runs the launch command exactly as given and never writes one itself.

```yaml
verify:
  launch:
    command: string         # e.g. "docker compose up web" or "bin/dev"
    cwd: string             # default the project root
    ready_check: string     # a URL that returns 2xx, or a log line to wait for
    timeout_seconds: number # default 120
    stop_command: string    # unset: BoB stops the process it started
  base_url: string          # local or a test environment the user named, never production
  smoke:
    path: string            # default <e2e test dir>/smoke/<feature-slug>
    command: string         # default the project's E2E runner on that path
  ci:
    provider: string        # github_actions (default) | other
    status_command: string  # for other: a command that prints the status of a commit's checks
    required_checks: string[] # default every check on the commit
    timeout_minutes: number # default 30
    auto_push: boolean      # let BoB push the feature branch to start CI without asking; default false
  per_task: boolean         # verify after each approved task too, not only at the end; default false
```

## Parallel build

```yaml
build:
  parallel:                 # parallel-build.md; full pipeline only
    enabled: boolean        # one sub-agent per task in each wave of tasks.md; default true. Set false to
                            # build one task at a time; the user can also decline at the build plan checkpoint
    max_agents: integer     # most task agents at once; default 3
    worktrees_dir: string   # outside the user's checkout; default ../<repo-name>-worktrees
```

## Evals for AI features

Team defaults written by people. `eval-plan` shows them to the user, and the values the user confirms in the eval plan are the ones used.

```yaml
evals:
  judged_min_mean: number          # e.g. 4.0 on a 1-5 scale
  deterministic_min_pass: number   # e.g. 1.0 for contract and safety checks
  max_drop_from_baseline: number   # e.g. 0.2
  min_agreement_within_one: number # judge against people, e.g. 0.9
  min_kappa: number                # e.g. 0.6, once 30 or more cases are scored
  holdout_share: number            # e.g. 0.3
  hitl_sample_share: number        # passing cases people re-score each run, e.g. 0.15
```

## Knowledge base

```yaml
knowledge_base:
  dir: string               # e.g. knowledge_base/
  index: string             # e.g. knowledge_base/kb_index.json
  style_guide: string       # e.g. knowledge_base/style_guide.md
  repo_structure: string    # e.g. knowledge_base/repo_tree.md
  patterns:
    - string                # e.g. knowledge_base/patterns_backend.md
  phase_mapping:            # pin exact files for a phase instead of loading through the index. Keys are phase
    spec:                   # ids: spec, design, security, plan, eval-plan, build, verify, review, ship. Older keys
      - string              # still work: groom is spec; user_flows, test_plan and task_breakdown are plan;
    build:                  # implement, scaffold and tdd are build; code_review is review.
      - string
```

Without `phase_mapping`, each phase loads the index, the style guide and the pattern files the index links to the code it touches (`templates/phase-contract.md` §5).

Put in the knowledge base only what the code, linters and config can't tell an agent: unwritten conventions, why things are the way they are, traps, past bugs and their fixes, and known limits. A copy of something an agent can look up for itself, such as a file tree or rules a linter already enforces, goes out of date and misleads.

## Feature folders and `progress.yaml`

Each skill's `manifest.json` lists what its phase writes under `outputs`. The `progress.yaml` format is described once, in [progress-and-costs.md](progress-and-costs.md).
