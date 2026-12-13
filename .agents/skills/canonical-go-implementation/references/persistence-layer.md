# Persistence layer: database + repository

Agreed with the user (and recorded in the repo as
`docs/adr/0003-repository-over-models.md`). Use this when adding storage for a
model, not just for label/label-group.

## The split

- `lang/go/database` — dialect-specific SQL only. Table DDL, column types,
  placeholders, quoting, upsert clauses, and one function per operation over
  **models**. It never exposes DTOs and models never import it.
- `lang/go/repository` — the only package clients import. One `Repository` built
  by `New(db *sql.DB, dialect database.Dialect)`. It assigns IDs, validates,
  runs transactions in `database`, resolves references, and owns the
  client-facing sentinels.
- DTOs stay external-only; the storage path is model -> database. IDs cross SQL
  through `driver.Valuer`/`sql.Scanner` (`id.ID` implements both).

Operations (same shape for every model):

```go
database.InsertLabel(ctx, q Querier, d Dialect, value label.Label) error
database.UpdateLabel(...) / UpsertLabel(...) / DeleteLabel(ctx, q, d, id) error
database.GetLabel(ctx, q, d, id) (label.Label, error)
database.FindLabels(ctx, q, d, database.LabelFilter) ([]label.Label, error)
database.CreateLabelTables(ctx, q, d)
```

Repository methods mirror the canonical package tree (ADR 0006): top-level
directory nodes (`Address()`, `Location()`, `Person()`, `Specification()`), then
child nodes or models, e.g. `Repository.Location().Country().Get(ctx, id)`,
`Repository.Person().Name().CategorizedName().Get(...)`,
`Repository.Measurement().Time().DateCategory()`,
`Repository.Specification().ISO().ISO3166()`. A leaf directory named after a
model proxies it (`Location().Country().Save`, plus a self accessor
`Country().Country()`); flat per-model accessors from ADR 0004 are gone. The
nodes live in `repository/hierarchy.go`; each is unexported, lazily built with
one `sync.Once` per child, and shares the Repository's `store`.

Repository methods mirror them on models, not DTOs:
`InsertLabel(ctx, label.Label) (label.Label, error)`, `DeleteLabel(ctx, id.ID)`,
`EnsureTables(ctx)`, `LoadLabels(ctx)`.

## Rules that took a round to settle

- Insert/Upsert assign `id.Random()` when the ID is Nil and return the stored
  model. Update rejects Nil (`ErrInvalidId`). Upsert with a non-Nil missing ID
  inserts with that ID.
- `Update`/`Delete`/`Get` on a missing row return `repository.ErrNotFound`,
  which wraps `database.ErrNotFound`. Delete is not silently idempotent.
- Reads validate the assembled model: failures become
  `repository.ErrInvalidStored` (model error in the chain), distinguishing
  corrupt storage from a bad argument.
- Every write is transactional; child rows (lists, joins, struct fields) are
  deleted and reinserted on update/upsert.
- Reference IDs come out of `database` on read; the repository resolves them
  through its own `Get` (N+1 now, batch later). Repositories are the resolvers:
  `func (r *Repository) Resolve(id.ID) (label.Label, error)` satisfies the model
  package's `Resolver`.
- `Find` takes a per-model query struct of `*query.StringQuery[string]`; a zero
  filter returns everything ordered by `rowid`. Wire membership filters through
  the join table with `EXISTS (... IN (...))`.
- `query` API is `Equals`, `NotEquals`, `Contains` (not `Exact`); build it with
  `q := query.String[string](); q.Build().Equals.Set("x")`.
- `EnsureTables` uses `database.TableExists` and only runs DDL when the table is
  absent, so calling it repeatedly is safe.

## Rowid strategy

No `RETURNING` on MySQL and inconsistent `LastInsertId`: insert the entity row,
then `SELECT "rowid" FROM <table> WHERE "id" = ?` in the same transaction, and
reuse that rowid for every child insert. Same code on all three dialects.

## DDL notes

- SQLite internal key: `"rowid" INTEGER PRIMARY KEY`; PostgreSQL:
  `BIGINT GENERATED ALWAYS AS IDENTITY`; MySQL: `BIGINT AUTO_INCREMENT`.
- Child tables: `owner_rowid ... REFERENCES <owner> ("rowid") ON DELETE CASCADE`;
  join tables add `target_rowid` with no ON DELETE action (references restrict).
- MySQL string columns need `VARCHAR(n)`; SQLite/PostgreSQL use `TEXT`.
- SQLite foreign keys are off by default. `database.Open` appends
  `_pragma=foreign_keys(1)` to the DSN (or uses `file::memory:?_pragma=...`).

## Resolver package removal

The user removed `lang/go/resolver`; each model package now declares its own
`Resolver[K,T]`, `Func[K,T]`, `ErrResolve`, `ErrNoResolver`, and unexported
`resolveOne`/`resolveAll`/`resolveOption`/`resolveOptionAll`. Mechanically:

1. Write a `resolver.go` in every package that imported the old one (same
   template, package line swapped).
2. Rewrite imports/usages: `resolver.Resolver[` -> `Resolver[`,
   `resolver.One(` -> `resolveOne(`, etc.
3. In `_test.go` (external test package) use qualified names: `pkg.Func[...]`,
   `pkg.ErrResolve`; bare `Resolver[` becomes `pkg.Resolver[`.
4. Derive the package name from a NON-test file. A `helpers_test.go` sorting
   first produced a `resolver.go` declaring `package foo_test`, which breaks the
   whole directory with "found packages foo and foo_test".
5. Delete `lang/go/resolver` last, then `go build ./lang/...`.

Cross-package expectations change: a `person` DTO that converts a nested
`length.LengthDto` now returns `length.ErrResolve`, not `person.ErrResolve` when
the unit resolver is nil. Relax those assertions to `assert.Error` rather than
chasing a single shared sentinel.

## Adding a whole subtree (Person worked example)

Person was stored with its full reference closure: 35 entity tables across
specification (13 code sets), measurement (length/mass units, date category,
categorized date), language, country/subdivision, email/mailing address, affix,
name, and person. Each got `database` DDL + CRUD, a repository namespace, an
accessor, and `ensureTables` wiring.

What made it tractable:

- A table driver in `database/ddl.go` (`Column`, `Child`, `createEntityTables`)
  and column helpers (`insertColumns`, `updateColumns`, `upsertColumns`,
  `selectColumns`) cut each model to its schema plus field mapping. The code is
  still explicit Go; nothing is reflective or generic.
- References are `<field>` columns holding the target's `rowid`. Writes pass a
  `ReferenceValue` so the helper emits `(SELECT "rowid" FROM target WHERE id = ?)`.
  Reads must emit `(SELECT "id" FROM target WHERE "rowid" = owner."field")`
  (`selectRefColumns`); selecting the stored column returns the numeric rowid and
  breaks `id.Parse`.
- `joinIds` takes the **unquoted** join table name (it quotes internally).
  Passing an already-quoted name produces `no such table`.
- When several models share a file and a field name (`Prefix.category` /
  `Suffix.category`), post-generation string replacement hits both. Patch by
  model block, not globally.

Owned data: `Person` upserts its owned parts (names + their Names, dates, email
and mailing addresses) inside the same transaction, then upserts the person row;
update reads the previous row and deletes owned rows no longer present.
`CategorizedName` deletes its previous `Name` when the name changes.
Only fixed-ID data sets get `Load` (label, date/name categories, name formatters,
affix JSON). Code sets and `sex.json` assign random IDs at init, so re-running a
Load would duplicate rows; they were left without `Load` rather than inventing a
natural-key upsert.

## Tests

`lang/go/database/dbtest` opens a fresh SQLite file per test (temp dir) and
PostgreSQL/MySQL only when `CANONICAL_POSTGRES_DSN` / `CANONICAL_MYSQL_DSN` are
set. `dbtest.Dialects(t)` returns the dialects to table-drive; `dbtest.Repository`
returns a repository with tables created. Driver deps: `modernc.org/sqlite`
(blank import), `github.com/jackc/pgx/v5/stdlib`, `github.com/go-sql-driver/mysql`.
Cover: CRUD round-trip, child rewrite on update, Nil-ID assignment, not-found on
Get/Update/Delete, every `Find` filter, data-set load idempotency, join
membership, and cascade on delete.

## Docs to write once the architecture settles

The user wants `GLOSSARY.md` (database, repository, data set, model, DTO) and an
ADR under `docs/adr/NNNN-*.md` (hard to reverse, surprising, real trade-off).
The ADR notes that the DTO-storage section of `docs/global-notes/sql.md` is
superseded without editing that note.
