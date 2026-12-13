# Domain Docs

How the engineering skills consume this project's domain documentation.

## The domain model is not here

This repo holds no `GLOSSARY.md`. The domain model lives in the repos it points at, in one chain:

- **Vocabulary and models** — `~/Projects/canonical-entities/GLOSSARY.md` and `docs/<concept>/<name>.md`. This is the source of truth. A term used in an issue, a spec or a ticket should match it.
- **Go implementation decisions** — `~/Projects/canonical-go/docs/adr/0001`–`0007` and its `AGENTS.md`.
- **Program-level specs** — `~/Projects/avatar/design/specs/`.

Read the glossary of `canonical-entities` before naming a domain concept in anything you write here. If the concept isn't in it, either you're inventing language the project doesn't use, or there's a real gap in the model: note it for `/domain-modeling` rather than coining a term.

## This repo's ADRs are management decisions

`docs/adr/` here records how the work is managed: where skills live, how the commit rule is enforced, where issues go, what this repo holds. Read them before changing any of that. They are never about the data model — a decision about canonical-go's code is an ADR in `canonical-go`, and a decision about a model's shape is a document in `canonical-entities`.

## Flag ADR conflicts

If what you write contradicts an ADR here, or one in canonical-go, surface it explicitly rather than silently overriding:

> _Contradicts ADR 0003 (issues live where their subject lives), but worth reopening because…_

## Where new docs go

A glossary belongs in the repo whose concepts it names, not here. Same for model ADRs. This repo keeps management docs — plans, research write-ups, decisions about the setup — and creates `docs/adr/` entries only when a management decision passes the ADR bar.
