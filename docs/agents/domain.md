# Domain Docs

How the engineering skills consume this project's domain documentation.

## This repo has no domain model of its own

The Home Repo holds no `GLOSSARY.md` and no `docs/adr/`. The domain model lives in the repos it points at, in one chain:

- **Vocabulary and models** — `~/Projects/canonical-entities/GLOSSARY.md` and `docs/<concept>/<name>.md`. This is the source of truth. A term used in an issue, a spec or a ticket should match it.
- **Go implementation decisions** — `~/Projects/canonical-go/docs/adr/0001`–`0007` and its `AGENTS.md`.
- **Program-level specs** — `~/Projects/avatar/design/specs/`.

Read the glossary of `canonical-entities` before naming a domain concept in anything you write here. If the concept isn't in it, either you're inventing language the project doesn't use, or there's a real gap in the model: note it for `/domain-modeling` rather than coining a term.

## Flag ADR conflicts

If what you write contradicts an ADR in canonical-go or a spec in avatar, surface it explicitly rather than silently overriding:

> _Contradicts canonical-go ADR 0006 (repository mirrors package layout), but worth reopening because…_

## Where new docs go

A glossary belongs in the repo whose concepts it names, not here. Same for ADRs: a decision about canonical-go's code is an ADR in `canonical-go`. This repo keeps only cross-repo decisions, and it creates `docs/adr/` when the first one actually lands — never up front.
