---
name: canonical-go
description: Use when changing canonical-go's repository or database.
---

# Canonical Go

The Go implementation of the canonical model in `~/Projects/canonical-go`: `lang/go/canonical/<concept>/` model packages (the pre-migration tree had them directly under `lang/go/`; paths without `canonical/` are stale), `lang/go/database/` (dialect SQL and schema), `lang/go/database/dbtest/` (the test harness), `lang/go/repository/` (the client-facing persistence layer), `docs/adr/` (0001–0004) and `GLOSSARY.md`. The markdown models live in `~/Projects/canonical-entities`; the code embeds the specifications' JSON and never links back to the docs repo.

## Repository API (ADR 0004)

- `repository.New(db, dialect)` returns one `*Repository`. Each model's operations sit behind an accessor named after the model: `repo.Label().Get(ctx, id)`, `repo.LabelGroup().Find(ctx, repository.LabelGroupQuery{})`.
- The accessor returns an unexported per-model type (`labelRepository`) built lazily on first call and cached behind one `sync.Once` per accessor. Do not export the namespace types: callers reach a model only through the Repository and cannot name the type in their own signatures.
- Methods inside a namespace drop the model prefix: `Get`, `Save`, `Delete`, `Find`, `Load`. `Save` is the only exported write (ADR 0004); `insert`/`update` stay unexported inside the namespace. Query types keep their names (`LabelQuery`, `LabelGroupQuery`).
- `Resolve` lives on the model's namespace (`repo.Label().Resolve`) and satisfies that model's `Resolver` interface; assert it with `var _ label.Resolver[id.ID, label.Label] = (*labelRepository)(nil)`.
- `Init(ctx)` is the only exported table creation on `Repository`; it calls an unexported `ensureTables` that creates each model's tables only when they are missing, so it may be called more than once. Model operations assume it has run.
- A namespace checks references through the `database` package inside its own transaction and never calls another namespace. Shared lookups are package-level functions (`readLabel`).
- Repositories are hand-written. A generic CRUD base was considered and rejected (ADR 0004): the per-model differences become function seams. The generator planned in ADR 0003 remains the path for emitting this shape.

## Changing the API

- Design before code: an API or storage change gets a new ADR in `docs/adr/` (next number). Mirror the existing shape — intro paragraphs explaining the pressure and what the decision supersedes, `## Decision` bullets, `## Consequences` bullets — and read the neighbouring ADRs first (`0003-repository-over-models.md`, `0004-repository-accessors-per-model.md`).
- Interview in rounds before the ADR (the `grilling` skill): accessor methods vs struct fields, exported vs unexported namespace types, lazy vs eager construction, method names, back-compat, generics, where `Resolve` and `EnsureTables` land. Settled for this repo: accessor methods over unexported types, lazy construction with `sync.Once`, prefix-dropped methods, `Resolve` on the namespace, `EnsureTables` top level, no generic base.
- When the user says "we can use generics if it's better", give the concrete generic surface (embedding `namespace[T, Q]` with method seams) beside the hand-written one and recommend one; do not leave the question open.
- Back-compat: the user removes the old shape outright rather than keeping deprecated wrappers; `dbtest` and the tests move in the same change. An uncommitted tree has no compatibility cost — say so.

## Working in the repo

- Tests: `database/dbtest.Repository(t, dialect)` opens a fresh database with the tables; `dbtest.Dialects(t)` fans a suite over the dialects.
- Verify with `gofmt -l lang/go`, `go vet ./lang/go/repository/...`, `go test ./lang/go/repository/...`; `go build ./lang/go/...` covers the implementation packages.
- The tree is often uncommitted and shared with concurrent sessions: check `git status --short` before and after, use absolute paths, and never stage or commit unless asked.
- Both `canonical-entities` and `canonical-go` carry an `AGENTS.md` (plus a legacy copy in `canonical-go-old-idiomatic`). When asked to change "the agents file" for a named term, grep `~/Projects` first — the file containing it is often the sibling repo, not the one you are in. Search with `grep -rIl <term> ~/Projects --exclude-dir=.git --exclude-dir=node_modules`.
