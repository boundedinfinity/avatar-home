# What canonical-go provides today

Read against `canonical-go` at commit `21dcf0c`; nothing there was modified. Line numbers refer
to that commit. Where the code falls short of what a spec author would assume, it is recorded
as a gap, not a judgement.

## 1. The repository layer

`repository` is the client-facing persistence layer: it validates models, assigns IDs, runs
transactions and resolves references, calling `database` for dialect-specific SQL. Its header
names the design: "Accessors mirror the canonical package hierarchy"
(`lang/go/repository/repository.go:1-8`, ADR 0006).

**Accessors.** Ten top-level, each a `sync.Once` field: `Address()` (`repository.go:92`),
`Credential()` (`:101`), `Identity()` (`:110`), `Label()` (`:119`), `Language()` (`:129`),
`Location()` (`:138`), `Measurement()` (`:147`), `Person()` (`:156`), `Phone()` (`:165`),
`Specification()` (`:174`). Below them sit 33 `*Node struct` types (`hierarchy.go`) that only
group child accessors, and 48 store-backed types with a `Save`. `hierarchy.go` is 1340 lines
of delegation: `repo.Label().LabelGroup().Save(...)` (`hierarchy.go:297`). A node also proxies
the leaf model's methods, so `repo.Label().Save(...)` works too (`hierarchy.go:314-342`).

**Save is an insert-or-update dispatch, not an upsert statement** (`label.go:33-45`): branch
on `value.Id.IsZero()` to `insert`; otherwise `update`, and on `ErrNotFound` fall back to
`insert`. The update path detects not-found via `RowsAffected() == 0`
(`database/label.go:172-174`). `Person` is the exception — it calls a real `ON CONFLICT ... DO
UPDATE` (`person-person.go:35-55`, `database/person-person.go:150-152`,
`database/dialect.go:219-241`).

**IDs are assigned before validation** — `if value.Id.IsZero() { value.Id = id.Random() }`
then `value.Validate()` (`label.go:47-55`). So `Validate` may assume a non-zero `Id`, and a
caller receives an ID for a model that was never stored. The update path requires an ID first
and returns `ErrInvalidId` without one (`label.go:69-76`). `Get` validates what it read and
wraps failure in `ErrInvalidStored`: a stored row that no longer satisfies the model is an
error, not a zero value (`label.go:155-171`).

**Get** reads by ID and, for a model with references, resolves them — `labelGroupRepository.Get`
reads the row, walks `row.LabelIds`, calls `readLabel` on each
(`label-group.go:104-116`, `161-191`). **Delete** deletes by ID only; nothing checks inbound
references, so a delete can orphan a referrer (`label.go:98-109`).

**`Find` exists for exactly two models — Label (`label.go:112`) and Label Group
(`label-group.go:133`), plus the `labelNode` proxy (`hierarchy.go:335`).** Every other model is
write-and-read-by-ID only: no `List`, no pagination, no ordering control. `Find` returns
everything the filter matches in primary-key order, with no `LIMIT`
(`database/label-group.go:421`).

**References are checked inside the write transaction, after validation, before the write** —
existence only, one `Get` per reference. The one-reference case is `requireLabels`: loop over
`value.Labels.Get()` calling `database.GetLabel(ctx, q, this.dialect, referenced.Id)`
(`label-group.go:193-209`), called from both `insert` (`:59`) and `update` (`:84`). It never
compares the stored label's fields to the one passed in, so a correct ID with a wrong name
still writes. `personRepository` does the same as `requireReferences`, one branch per
reference kind, each calling the model's own `readX` so the target is re-validated
(`person-person.go:323-357`). No delete-time reference check exists anywhere.

## 2. The query package

`lang/go/query` declares one interface that nothing in `repository` implements —
`type Querier[T any, Q any] interface { Query(Q) ([]T, error) }` (`query/querier.go:3-5`). The
real contract is a per-package `*Query` struct on each repository that has a `Find`.

`StringQuery[T ~string]` carries `Equals`, `NotEquals`, `Contains`, `CaseSensitive` and
`Ordered` (`query/string.go:17-23`). The translation is one function, `stringFilter`
(`label.go:195-223`), mapping the first three to `=`, `<>` and `LIKE '%v%'` — and **the last
two are never read**. `CaseSensitive` and `Ordered` are accepted by the type, checked by
`StringQuery.Validate` (which only rejects `Equals == NotEquals`), then silently dropped: a
caller who sets them gets a filter behaving as though they had not. `Contains` interpolates
without escaping `%` or `_` (`database/label.go:635`), so a search for a literal `%` matches
everything.

The only two query structs:

```go
type LabelQuery struct {        // label.go:25-29
	Name, Acronym, Description *query.StringQuery[string]
}
type LabelGroupQuery struct {   // label-group.go:24-28
	Name, Acronym *query.StringQuery[string]
	Labels       optioner.Option[[]id.ID]
}
```

`Labels` is the only non-string and only list criterion: "contains **any** of these label
IDs", as one `EXISTS (... IN (...))` (`database/label-group.go:395-411`). No "contains all".
A nil field or empty query matches every row (`label.go:24`), so `Find(ctx, LabelQuery{})` is
a full table read. `IntegerQuery` and `FloatQuery` exist with `Exact`/`OneOf`/`NoneOf`
(`query/integer.go:17-21`, `query/float.go:17-21`) and are used by no repository.

## 3. The Kind / Kinds draft

`canonical/credential/digital/digital-credential/digital-credential-dto.go:14-35`:

```go
type Kind string
type kinds struct { AccessToken, ApplicationProgrammingInterface, BearerToken, /* …10 more */ Kind }
var Kinds = kinds{
	AccessToken:                     "canonical.credential.digital.access-token",
	ApplicationProgrammingInterface: "canonical.credential.digital.application-programming-interface",
}
```

A `Kind` is a *namespaced dotted string*, not the short hyphenated variant name. `kinds` is
private, with one `Kind` field per variant; `Kinds` is the one package-level value. Every field
is typed `Kind`, so a half-filled literal compiles with empty strings and nothing catches it.

**13 fields declared, 2 values filled** — the other 11 are empty strings.
**`DigitalCredentialDto` has 13 variant fields** (`:41-56`), each `optioner.Option[id.ID]`.
**The DTO does not use `Kinds`:** `Variant` is a plain `string` (`:42`) compared against the
short untyped constants in `digital-credential.go:35-46` (`VariantAccessToken =
"access-token"`, …). `Kinds` appears nowhere outside its own declaration:

```
$ grep -rn "Kinds" lang/go --include=*.go
digital-credential-dto.go:32:var Kinds = kinds{
```

`Resolvers` is keyed by that same short name — `map[string]func(id.ID) (any, error)`
(`digital-credential-resolvers.go:18`) — and so is the registry `Name`
(`digital-credential-registry.go:34-37`). The wire value, the registry key and the resolver
key are all the hyphenated short form, while the dotted `Kind` is a third naming scheme that
nothing selects.

**Separately, `canonical/person/affix/affix-formatter.go:18` declares its own
`type Kind string`** with `KindPrefix`/`KindSuffix` (`:20-22`). Unrelated — different package,
meaning "which affixes a formatter writes", not convertible without a cast.

## 4. Package naming

Counted at `21dcf0c` under `lang/go`: **39 directories** with a hyphen in the name, **319
import lines** spelling a hyphenated `canonical-go` path, and **111 distinct package names**
containing an underscore across **233 files** — Go forbids a hyphen in an identifier, so every
hyphenated directory is `package <snake_case>` (`address/email-address` →
`package email_address`; `specification/hl7/hl7-administrative-gender` →
`hl7_administrative_gender`).

The alias tax is plainest in the registry, 13 consecutive aliased imports
(`digital-credential-registry.go:15-27`), each spelled
`access_token "…/canonical/credential/digital/access-token"` — the alias repeating what the
package clause already says.

**What a rename to lower snake case touches.** Package clauses are already snake case, so no
Go identifier changes — but an import path is a string literal. The work is 39 directory
renames (`git mv`) plus hyphenated file names like `repository/label-group.go`, then 319
import paths, after which every alias becomes redundant and can be dropped — a second, larger
edit. The **module path** `github.com/boundedinfinity/canonical-go` (`go.mod:1`) is itself
hyphenated, so renaming it changes every consumer, `avatar` included, and a directory-only
rename leaves the root inconsistent. SQL table names, `*_rowid` columns and `docs/` references
are hyphenated or underscored too. Nothing enforces the current scheme — no lint rule, no
naming test.

## 5. DTO shapes for three cases

Every DTO holds the **ID** of a reference where the model holds the **record**
(`docs/global-notes/dto.md`, quoted in each file).

**One reference — Label Group** (`canonical/label/label-group-dto.go:22-28`) has a single
`Labels optioner.Option[[]id.ID]`, and `ToModel` takes **one resolver**:
`func (this LabelGroupDto) ToModel(labels resolve.Resolver[id.ID, Label]) (LabelGroup, error)`
(`:123`), calling `resolve.OptionAll(labels, this.Labels)` (`:128`).

**Many references — Person** (`canonical/person/person-dto.go:38-55`) has `Names []id.ID`,
`Sex`, `Ethnicity`, `Dates`, `Languages`, `EmailAddresses`, `MailingAddresses`, `Labels`, and
a nested `BodyMeasurementDto` — the one non-ID reference, because the model owns it. `ToModel`
takes **ten positional resolvers**, one per reference type in struct order
(`person-dto.go:291-302`). Adding a reference field changes the signature and every call site —
exactly the shape the union's `Resolvers` map exists to avoid
(`digital-credential-resolvers.go:15-20`).

**A union — Digital Credential** (`digital-credential-dto.go:41-56`) has one `Variant string`
and 13 `Option[id.ID]` fields, and `ToModel` takes **one map** with no switching of its own:
`variantByName(this.Variant)` for the entry, `variant.Key(this)` to read the field,
`variant.Resolve(resolvers, key)` to resolve (`:265-283`; entries at
`digital-credential-registry.go:34-45`). So a union is the cheapest shape to convert and the
most work per new variant: one registry entry, one DTO field, one `Kinds` field, one
constant, one `resolvers.Add` at the call site.

The union is a sealed interface of wrapper types (`AccessTokenVariant`, …), not a struct of 13
optional fields (`digital-credential-registry.go:48-491`), and **it has no persistence**: no
repository, no table — grep for `digital_credential` in `lang/go/repository` and
`lang/go/database` returns nothing. Each variant has its own table and repository.

## 6. Startup

Three calls, in order — `database.Open`, `repository.New`, `repository.Init`
(`database/dbtest/dbtest.go:67,84-96`).

**`database.Open(dialect, dsn)`** (`database/database.go:29-55`) asks the dialect for its
driver name, fails on an unknown dialect, and for SQLite appends `_pragma=foreign_keys(1)` to
the DSN, handling `:memory:` and an existing `?` (`:57-69`) — load-bearing, since SQLite
defaults foreign keys off. It then opens and pings with a 10-second timeout.

It does **not** import a driver; the caller must blank-import one — the only place in the repo
that does is the test helper (`_ "modernc.org/sqlite"`, plus `pgx/v5/stdlib` and
`go-sql-driver/mysql`, `dbtest.go:14-16`). `go.mod` requires `modernc.org/sqlite v1.64.0`
(`go.mod:11`), pure Go with no cgo; MySQL, PostgreSQL and `tursodatabase/go-libsql` are also
required (`go.mod:7-11`) though no code in `lang/go` imports libsql.

**`repository.New(db, dialect)`** (`repository.go:79-91`) rejects a nil `db` and a dialect that
cannot name a driver, stores both in `store`, and does nothing else — no connection, no ping, no
tables.

**`repository.Init(ctx)`** (`repository.go:184-186`) calls `ensureTables`, which for each of
**52** table sets does `TableExists(...)` then `Create*Tables(...)` if missing
(`repository.go:188-206`). Idempotent but **not transactional and not versioned**: no
migrations, no schema-version table, no `ALTER`. A field added to a model after a database
exists is simply absent from it; the only remedy in the tree is `dbtest.DropLabelTables`
(`dbtest.go:100-115`).

**A dialect abstraction exists and is real, not a stub.** `database/dialect.go:14-19` defines
`type Dialect string` with `SQLite`, `PostgreSQL`, `MySQL`, and methods for the three places
the SQL differs: `DriverName()` → `sqlite`/`pgx`/`mysql` (`:26`), `Placeholder(n)` → `?`/`$n`
(`:40`), `Quote(name)` → `"x"`/`` `x` `` (`:52`), `upsertClause(...)` → `ON CONFLICT`/`ON
DUPLICATE KEY` (`:219`). Every `database.*` function takes a `Dialect`. Only SQLite is
exercised by default: `dbtest.Dialects` returns `[]Dialect{SQLite}` and adds the others only
when `CANONICAL_POSTGRES_DSN`/`CANONICAL_MYSQL_DSN` is set (`dbtest.go:24-38`). Transactions
are plain `db.BeginTx` (`repository.go:816-830`); `database.Querier` is the small interface
both `*sql.DB` and `*sql.Tx` satisfy (`database/database.go:21-25`).

## What this means for the Avatar spec set

- **Persistence is 48 write-and-read-by-ID models, and search is a two-model exception.** A
  spec assuming "list all X" or "find X by any field" has no implementation to write against
  except Label and Label Group. Every other listing must be designed, not assumed.
- **`Save` is the only write verb and is an upsert by effect.** No `Create`/`Update` split, no
  optimistic concurrency — last write wins and a lost race reports nothing.
- **Validation runs after ID assignment, so an ID is not evidence of a stored row.** Only a
  subsequent `Get` proves persistence.
- **References are existence checks at write time and nothing more.** Nothing is enforced on
  delete, and no field agreement is checked between the reference passed in and the record
  stored — a spec assuming a denormalised copy stays consistent, or that deletes cascade, is
  assuming behaviour the layer does not have.
- **The query surface is four string fields and one ID-list membership test.** `Equals`,
  `NotEquals`, `Contains` work; `CaseSensitive` and `Ordered` are accepted and silently
  dropped, so case-insensitive or ordered matching is unspecified work.
- **`Kind` is a draft, not a contract.** 13 fields, 2 values, `Variant` still a plain string on
  the short hyphenated names, the dotted form used nowhere, and an unrelated second `Kind` in
  `affix-formatter.go`. A spec should pick one naming scheme rather than cite the code as
  having decided.
- **The union is conversant but not persistable.** Digital Credential has a DTO and a
  `Resolvers` map but no repository and no table; storing one means storing the concrete
  variant, and the spec must say which.
- **Package naming is kebab case in 39 directories and 319 import lines, with a hyphenated
  module path**, so a rename to lower snake case is whole-tree and changes every consumer.
  Sequence it before new packages are added, or accept kebab.
- **Startup is three calls with no migration story:** `database.Open` needs the caller to
  blank-import the driver (`modernc.org/sqlite`, pure Go), `repository.New` needs a non-nil
  `*sql.DB` and a known dialect, and `repository.Init` creates 52 table sets idempotently and
  never alters an existing one.
