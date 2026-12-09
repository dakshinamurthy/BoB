# Architecture Records

Two project-wide documents outlive any one feature: the **ADRs** (why the system is the way it is) and the **architecture map** (what the system is). Feature artifacts in `.sdlc/` describe one change; these describe the whole, and every feature reads them before changing it.

Both live in the target project, in version control: `docs/adr/` and `docs/architecture.md` (override with `architecture.adr_dir` and `architecture.map` in `.sdlc/config.yaml`). If they don't exist, the first feature's design creates them.

```mermaid
flowchart LR
    D[design] -- reads, flags conflicts --> R[(docs/adr + architecture.md)]
    D -- promotes decisions, proposes map diff --> R
    B[build] -- applies the approved map diff --> R
    V[review] -- checks code against map, ADRs --> R
    E[bob-explain] -- reads --> R
```

*Caption: who reads and writes the project-wide records.*

## ADRs

One file per lasting decision: `docs/adr/NNNN-short-title.md`, numbered in order, never renumbered or deleted.

```markdown
# NNNN. <Decision as a statement>

- Status: accepted | superseded by NNNN | deprecated
- Date: <YYYY-MM-DD>
- Feature: <feature-slug> (technical-design.md, Decision Log D-N)

## Context
<The forces at play, in two to four sentences.>

## Decision
<What was chosen.>

## Rejected
<Each alternative and why not, one line each.>

## Consequences
<What this makes easy, what it makes hard, and what code carries it out (paths).>
```

**What earns an ADR.** A decision that a later feature could unknowingly contradict: the stack, storage, a module boundary, a data format, an external dependency, a security or privacy stance. Decisions local to one feature (a label, a timeout inside one handler) stay in that feature's Decision Log only.

**Changing your mind.** Never edit an accepted ADR's decision. Write a new ADR, and set the old one's status to `superseded by NNNN`. A design that contradicts an accepted ADR without superseding it is incomplete.

## Architecture map

`docs/architecture.md` is short (a 5-minute read) and current:

1. **TL;DR**: what the system is, in three sentences.
2. **Modules**: one row each: name, path, what it owns (data or behaviour), and the ADRs behind it.
3. **Allowed dependencies**: which module may import or call which; anything unlisted is not allowed. Where the project has a tool that can enforce these (a dependency linter, import rules), the rules go there too and CI runs it.
4. **Data flow**: a Mermaid diagram of the main path from user action to storage and back.
5. **Data stores**: what is stored where, and who may write it.
6. **External boundaries**: services, browser APIs, files and user input the system trusts or doesn't.

**Keeping it live.** Design proposes the map change a feature needs, as a diff in `technical-design.md` (**Architecture Changes**). Build applies exactly that diff when the code it describes lands. Review fails any code that adds a module, a dependency or a data store the map doesn't show, and any map edit the design didn't propose.
