# canonical-go's Label and Label Group persistence surface

Answer to [issue #2](https://github.com/boundedinfinity/avatar-home/issues/2). Read against `canonical-go` at `c0d706a` (2026-12-13) and `avatar` at `4937e4c`. Every claim cites the file that owns it; paths under `canonical-go/` are relative to that repo, so `lang/go/repository/label.go:33` means `~/Projects/canonical-go/lang/go/repository/label.go`, line 33.

The shape in one sentence: `repository` validates models, assigns IDs, owns transactions and resolves references; `database` holds the hand-written SQL and the DDL; `canonical/label` holds the models and their DTOs, and the DTO is the only thing that knows about `resolve.Resolver`.

## 1. Reaching the two namespaces

`Repository` has one accessor per *directory* of the canonical package tree, not one per model (ADR 0006). `Label()` returns an unexported `*labelNode`:

```go
// lang/go/repository/repository.go:118-125
func (this *Repository) Label() *labelNode {
```

`labelNode` then exposes both `Label()` and `LabelGroup()`:

```go
// lang/go/repository/hierarchy.go:283-312
var _ resolve.Resolver[id.ID, label.Label] = (*labelNode)(nil)

type labelNode struct {
	store

	labelGroupOnce sync.Once
	labelGroup     *labelGroupRepository

	labelOnce sync.Once
	label     *labelRepository
}

// LabelGroup returns the LabelGroup operations.
func (this *labelNode) LabelGroup() *labelGroupRepository

// Label returns the Label operations.
func (this *labelNode) Label() *labelRepository
```

So the real call sites are `repo.Label().Get(ctx, id)` and `repo.Label().LabelGroup().Get(ctx, id)`. **There is no `Repository.LabelGroup()`**, despite ADR 0004 describing one (`docs/adr/0004-repository-accessors-per-model.md:15-17`); the code split the node one level deeper than the ADR records. `labelNode` also proxies the Label verbs — `Save`, `Get`, `Delete`, `Resolve`, `Find`, `Load` (`hierarchy.go:314-342`) — so `repo.Label().Save(...)` and `repo.Label().Label().Save(...)` are the same call. Nothing else on `Repository` touches labels.

Both accessors build their value lazily behind a `sync.Once` and share the one `store{db *sql.DB; dialect database.Dialect}` (`repository.go:34-39`, `118-125`, `hierarchy.go:297-312`).

## 2. Label operations

Signatures verbatim, all on `*labelRepository`:

| Operation | Signature | File:line |
|---|---|---|
| Save | `func (this *labelRepository) Save(ctx context.Context, value label.Label) (label.Label, error)` | `lang/go/repository/label.go:33` |
| Get | `func (this *labelRepository) Get(ctx context.Context, key id.ID) (label.Label, error)` | `lang/go/repository/label.go:94` |
| Delete | `func (this *labelRepository) Delete(ctx context.Context, key id.ID) error` | `lang/go/repository/label.go:99` |
| Find | `func (this *labelRepository) Find(ctx context.Context, filter LabelQuery) ([]label.Label, error)` | `lang/go/repository/label.go:112` |
| Load | `func (this *labelRepository) Load(ctx context.Context) error` | `lang/go/repository/label.go:137` |
| Resolve | `func (this *labelRepository) Resolve(key id.ID) (label.Label, error)` | `lang/go/repository/label.go:149` |

`insert` and `update` are unexported seams of `Save` (`label.go:48`, `label.go:69`).

**Save** is upsert-by-model: a zero `Id` goes straight to `insert`; otherwise it updates, and an update that reports `ErrNotFound` falls back to `insert` (`label.go:33-45`). **`insert` assigns the ID before validating**, so the caller gets the generated ID back inside the returned model:

```go
// lang/go/repository/label.go:48-55
func (this *labelRepository) insert(ctx context.Context, value label.Label) (label.Label, error) {
	if value.Id.IsZero() {
		value.Id = id.Random()
	}

	if err := value.Validate(); err != nil {
```

`id.Random()` returns a fresh UUIDv4 and never the Nil UUID (`lang/go/canonical/id/id.go:115-118`); the Nil UUID means "not assigned yet" (`id.go:24-25`). A caller-supplied ID is kept as given — `Save` never rewrites one — and because `id.ID.Validate()` accepts the Nil UUID (`id.go:42-48`), a zero-ID model passes validation and is only ever rejected by the `requireId` guard inside `database` (`lang/go/database/database.go:105-116`), which the repository has already bypassed by assigning.

**update** rejects a zero ID explicitly with `ErrInvalidId` (`label.go:70-72`), then validates and calls `database.UpdateLabel`; `database.ErrNotFound` becomes `ErrNotFound` (`label.go:82-84`).

**Get** delegates to the shared read path, which is also what a Label Group uses to resolve its references:

```go
// lang/go/repository/label.go:93-96, 153-171
func (this *labelRepository) Get(ctx context.Context, key id.ID) (label.Label, error) {
	return readLabel(ctx, this.db, this.dialect, key)
}

func readLabel(ctx context.Context, q database.Querier, d database.Dialect, key id.ID) (label.Label, error)
```

`database.GetLabel` returns `database.ErrNotFound` on `sql.ErrNoRows` (`lang/go/database/label.go:262-264`); `readLabel` maps that to `ErrNotFound` and runs `Validate` on the stored model, mapping a failure to `ErrInvalidStored` (`label.go:158-168`). **Every read validates**, so a row written by an older rule surfaces as `ErrInvalidStored` rather than being returned.

**Delete** is a plain delete inside a transaction; zero rows affected is `ErrNotFound` (`label.go:99-109`, `database/label.go:299-314`).

**Find** is the query operation — the ticket's "Query" is named `Find`, and its argument is a per-model query struct:

```go
// lang/go/repository/label.go:24-29
type LabelQuery struct {
	Name        *query.StringQuery[string]
	Acronym     *query.StringQuery[string]
	Description *query.StringQuery[string]
}
```

A nil field or empty query matches everything (`label.go:24`). `stringFilter` translates only `Equals`, `NotEquals` and `Contains` into `database.StringFilter` (`label.go:195-223`); **`query.StringQuery`'s `CaseSensitive` and `Ordered` are silently dropped** (`lang/go/query/string.go:17-23` is the full struct, `label.go:204-222` what survives). `Contains` becomes `LIKE '%v%'` (`database/label.go:634-638`), which is ASCII case-insensitive in SQLite and case-sensitive in PostgreSQL — matching is not normalised anywhere. Results come back `ORDER BY "rowid"`, i.e. insertion order, not by name (`database/label.go:379`), and each row is revalidated into `ErrInvalidStored` (`label.go:125-131`).

**Load** writes the embedded starter set and never deletes:

```go
// lang/go/repository/label.go:136-145
func (this *labelRepository) Load(ctx context.Context) error {
	for _, value := range label.LabelsData {
		if _, err := this.Save(ctx, value); err != nil {
```

`LabelsData` is the embedded `label.json`, six rows, parsed without validation so package init cannot depend on the validators (`lang/go/canonical/label/data.go:16-25`). Running `Load` twice leaves the same six rows, because each row carries its own ID and `Save` updates it (`lang/go/repository/label_test.go:141-160`).

### Error sentinels

```go
// lang/go/repository/repository.go:20-32
ErrNotFound      = errorer.New("not found")
ErrInvalidStored = errorer.New("invalid stored model")
ErrInvalidId     = errorer.New("invalid id")

errNotFoundFn      = errorer.Func(ErrNotFound, database.ErrNotFound)
errInvalidStoredFn = errorer.Func(ErrInvalidStored)
errInvalidIdFn     = errorer.Func(ErrInvalidId)
```

Three facts follow from that construction:

- `ErrNotFound` wraps `database.ErrNotFound`, so `errors.Is(err, repository.ErrNotFound)` and `errors.Is(err, database.ErrNotFound)` are both true for a missing row. The tests assert the repository sentinel (`label_test.go:56`, `59`, `228`, `301`).
- `ErrInvalidStored` always wraps the model's validation error, so `errors.Is(err, repository.ErrInvalidStored)` *and* `errors.Is(err, label.ErrInvalid)` both hold for a bad stored row (`label.go:127`, `167`).
- Validation errors on the way *in* are returned raw: `Save` hands back whatever `value.Validate()` produced, so `errors.Is(err, label.ErrInvalid)` is the check (`label_test.go:71`, `88`). Nothing wraps a write-side validation failure in a repository sentinel.

## 3. Label Group operations

Same six-verb shape minus two, on `*labelGroupRepository`:

| Operation | Signature | File:line |
|---|---|---|
| Save | `func (this *labelGroupRepository) Save(ctx context.Context, value label.LabelGroup) (label.LabelGroup, error)` | `lang/go/repository/label-group.go:33` |
| Get | `func (this *labelGroupRepository) Get(ctx context.Context, key id.ID) (label.LabelGroup, error)` | `lang/go/repository/label-group.go:104` |
| Delete | `func (this *labelGroupRepository) Delete(ctx context.Context, key id.ID) error` | `lang/go/repository/label-group.go:119` |
| Find | `func (this *labelGroupRepository) Find(ctx context.Context, filter LabelGroupQuery) ([]label.LabelGroup, error)` | `lang/go/repository/label-group.go:133` |

**There is no `Load` and no `Resolve` on the group namespace.** No starter data set exists for groups.

The query struct adds a reference filter:

```go
// lang/go/repository/label-group.go:24-28
type LabelGroupQuery struct {
	Name    *query.StringQuery[string]
	Acronym *query.StringQuery[string]
	Labels  optioner.Option[[]id.ID]
}
```

`Labels` matches groups containing *any* of the given IDs (`label-group.go:22-23`, implemented as `IN (...)` over the join table at `database/label-group.go:395-413`).

**Save** has the same upsert shape but with a referential check inside the transaction:

```go
// lang/go/repository/label-group.go:47-71
func (this *labelGroupRepository) insert(ctx context.Context, value label.LabelGroup) (label.LabelGroup, error) {
	if value.Id.IsZero() {
		value.Id = id.Random()
	}

	if err := value.Validate(); err != nil {
		return label.LabelGroup{}, err
	}

	err := this.withTx(ctx, func(q database.Querier) error {
		if err := this.requireLabels(ctx, q, value); err != nil {
			return err
		}

		return database.InsertLabelGroup(ctx, q, this.dialect, value)
	})
```

`requireLabels` reads every referenced Label with `database.GetLabel` and reports the first miss as `ErrNotFound("label %s")` (`label-group.go:193-209`). This is why a group pointing at an unstored Label fails with `repository.ErrNotFound`, not a validation error (`label_test.go:221-228`). Only then does `database.InsertLabelGroup` write the row, the acronyms and the joins (`database/label-group.go:133-151`); `replaceLabelGroupLabels` inserts each join with a subselect on `label.rowid` (`database/label-group.go:643-651`), and the join column is a real foreign key to `label` (`database/label-group.go:103`, `118-121`).

One consequence worth knowing: **`Save` cannot distinguish "group row missing" from "referenced label missing"**. A group with a non-zero ID and a missing label fails the update path with `ErrNotFound` (`label-group.go:91-93`), retries as an insert, fails `requireLabels` again with `ErrNotFound` (`label-group.go:59-61`), and reports a missing *label* as though the *group* were absent. Callers cannot tell which from the sentinel alone.

**Get** reads the row then rebuilds the model, resolving each label ID through `readLabel` in the caller's context:

```go
// lang/go/repository/label-group.go:161-191
func (this *labelGroupRepository) labelGroupFromRow(ctx context.Context, row database.LabelGroupRow) (label.LabelGroup, error)
```

`Labels` is `optioner.None` when the join table had no rows, `optioner.Some` otherwise (`label-group.go:174-184`), and the rebuilt group is validated into `ErrInvalidStored` (`label-group.go:186-188`). `database.GetLabelGroup` already returns the IDs, not the models (`database/label-group.go:253-304`, `LabelGroupRow` at `18-26`).

**Delete** removes the group; children cascade by foreign key (`database/label-group.go:306-338`). In SQLite that only holds because the connection sets `foreign_keys` on (see §5).

**Find** resolves labels for every matching row, one row at a time — `labelGroupFromRow` per result (`label-group.go:146-158`), itself `readLabel` per label. That is N+1 per group on top of the base query.

## 4. The models

```go
// lang/go/canonical/label/label.go:42-47
type Label struct {
	Id          id.ID                                    `json:"id"`
	Name        string                                   `json:"name"`
	Acronyms    optioner.Option[[]string]                `json:"acronyms,omitzero"`
	Description optioner.Option[description.Description] `json:"description,omitzero"`
}
```

Rules, all run from `Validate()` (`label.go:51-87`) and joined with `errorer.Join` so every failure is reported:

- `Id` — `id.ErrInvalid`, through `errIdFn` (`label.go:54-56`).
- `Name` — `validation.String[string]("name").Min(1).Max(20)` (`label.go:18`), sentinel `ErrName`.
- `Acronyms` — only when present: `validation.Slice[string]("acronyms").Min(1).Each(...Min(2).Max(10))` (`label.go:19-20`), plus a uniqueness loop, sentinel `ErrAcronyms` (`label.go:62-78`).
- `Description` — only when present: the `description.Description` type's own `Validate` (`label.go:80-84`), sentinel `ErrDescription`.

Sentinels are declared together and all wrap `ErrInvalid`:

```go
// lang/go/canonical/label/label.go:23-38
ErrInvalid     = errorer.New("invalid label")
ErrId          = id.ErrInvalid
ErrName        = errorer.New("name")
ErrAcronyms    = errorer.New("acronyms")
ErrAcronym     = errorer.New("acronym")
ErrDescription = errorer.New("description")
ErrLabels      = errorer.New("labels")
```

`ErrAcronym` is declared and never used; `ErrLabels` is used by `LabelGroup` and by other models that hold labels, not by `Label`. `ErrId` is an alias for `id.ErrInvalid`, so `errors.Is(err, label.ErrId)` and `errors.Is(err, id.ErrInvalid)` agree.

**The description maximum is 250, not the 120 in `label.go:21`.** `labelDescriptionValidation = validation.String[string]("description").Min(1).Max(120)` is declared and never referenced; `Validate` calls `this.Description.Get().Validate()` (`label.go:81`), and `description.Description` enforces `Min(1).Max(250)` in runes (`lang/go/canonical/util/description/description.go:20-24`). Avatar's `engine.LabelDescriptionMax = 250` (`app/engine/label.go:50`) is therefore correct, and the dead 120 should not be copied into a spec.

```go
// lang/go/canonical/label/label.go:119-134
func New(name string, acronyms []string, desc string) (Label, error)
```

`New` assigns `id.Random()`, builds `Acronyms` with `optioner.OfSlice` (an empty slice becomes `None`, so "no acronyms" is absent rather than empty) and `Description` with `optioner.OfZero(strings.TrimSpace(desc))` (blank becomes `None`), then validates (`label.go:121-133`). `MustNew` panics instead (`label.go:136-145`).

```go
// lang/go/canonical/label/label-group.go:35-41
type LabelGroup struct {
	Id          id.ID                                    `json:"id"`
	Name        string                                   `json:"name"`
	Acronyms    optioner.Option[[]string]                `json:"acronyms,omitzero"`
	Description optioner.Option[description.Description] `json:"description,omitzero"`
	Labels      optioner.Option[[]Label]                 `json:"labels,omitzero"`
}
```

`LabelGroup.Validate` repeats the name, acronyms and description rules and adds the labels rule (`label-group.go:46-104`): present `Labels` must have `Min(1)` elements (`label-group.go:20`), each element must validate, and elements must be unique by `Id` (`label-group.go:81-101`). Sentinels are `ErrInvalidLabelGroup` wrapping `id.ErrInvalid`, `ErrName`, `ErrAcronyms`, `ErrDescription` and `ErrLabels` (`label-group.go:22-30`); the field sentinels are the same variables `Label` uses, so `errors.Is(err, label.ErrName)` matches a group's name failure too.

`Labels` being optional is the sharp edge: a group with no `Labels` at all passes validation, while `Some([]Label{})` fails with `ErrLabels` (`label_test.go:103`). So "a group must have at least one label" is only true for groups that mention labels.

```go
// lang/go/canonical/label/label-group.go:136-152
func NewLabelGroup(name string, acronyms []string, desc string, labels []Label) (LabelGroup, error)
```

Same construction as `New`, with `optioner.OfSlice(labels)`; `MustNewLabelGroup` panics (`label-group.go:154-164`).

Both models validate on `UnmarshalJSON` and leave the receiver untouched on error or JSON `null` (`label.go:95-117`, `label-group.go:112-134`), which is why the engine can rely on `json.Unmarshal` alone to accept a Label event (`app/engine/engine.go:256-260`).

## 5. The DTOs

`LabelDto` is byte-for-byte the model's field set, because a Label references nothing:

```go
// lang/go/canonical/label/label-dto.go:14-26
type LabelDto struct {
	Id          id.ID                                    `json:"id"`
	Name        string                                   `json:"name"`
	Acronyms    optioner.Option[[]string]                `json:"acronyms,omitzero"`
	Description optioner.Option[description.Description] `json:"description,omitzero"`
}

func (this LabelDto) Validate() error {
	return Label(this).Validate()
}
```

Conversions take no resolver at either end:

```go
// lang/go/canonical/label/label-dto.go:58-72
func (this LabelDto) ToModel() (Label, error)
func (this Label) ToDto() LabelDto
```

`LabelGroupDto` is the one with references, held as IDs:

```go
// lang/go/canonical/label/label-group-dto.go:20-28
type LabelGroupDto struct {
	Id          id.ID                                    `json:"id"`
	Name        string                                   `json:"name"`
	Acronyms    optioner.Option[[]string]                `json:"acronyms,omitzero"`
	Description optioner.Option[description.Description] `json:"description,omitzero"`
	Labels      optioner.Option[[]id.ID]                 `json:"labels,omitzero"`
}
```

`Validate` is written out in full rather than reusing the model (`label-group-dto.go:30-89`), because the element rules differ: `validation.Slice[id.ID]("labels").Min(1)` (`label-group-dto.go:18`), each ID `Validate`d, and duplicates rejected by ID (`label-group-dto.go:66-86`). Sentinels are the same set the model uses.

`ToModel` takes exactly one resolver — **a single `resolve.Resolver[id.ID, Label]`, not one per element and not a list**:

```go
// lang/go/canonical/label/label-group-dto.go:121-147
func (this LabelGroupDto) ToModel(labels resolve.Resolver[id.ID, Label]) (LabelGroup, error) {
	if err := this.Validate(); err != nil {
		return LabelGroup{}, err
	}

	resolved, err := resolve.OptionAll(labels, this.Labels)
```

It validates the DTO first, resolves with `resolve.OptionAll`, wraps a resolve failure as `fmt.Errorf("labels %w", err)`, rebuilds the group, and validates it. `ToModel` therefore validates twice (DTO rules, then model rules) and can call the resolver only when `Labels` is present (`label-group-dto.go:121-122`, `resolve/resolve.go:98-110`).

`ToDto` drops the label records back to IDs:

```go
// lang/go/canonical/label/label-group-dto.go:149-168
func (this LabelGroup) ToDto() LabelGroupDto
func labelIds(labels []Label) []id.ID
```

So the DTO is lossy in one direction only: `LabelGroup → LabelGroupDto` keeps every field, `LabelGroupDto → LabelGroup` needs a data source.

## 6. `repository.New`, `Init`, and what gets created

```go
// lang/go/repository/repository.go:78-89
func New(db *sql.DB, dialect database.Dialect) (*Repository, error) {
	if db == nil {
		return nil, fmt.Errorf("repository: nil database")
	}

	if _, err := dialect.DriverName(); err != nil {
		return nil, err
	}

	return &Repository{store: store{db: db, dialect: dialect}}, nil
}
```

`New` takes an already-open `*sql.DB` and the dialect; it does not open anything, does not ping, and creates no schema. A nil `db` or an unknown dialect is the only failure (`repository_test` covers both at `label_test.go:312-322`). The caller owns the `*sql.DB` and closes it.

```go
// lang/go/repository/repository.go:182-186
func (this *Repository) Init(ctx context.Context) error {
	return this.ensureTables(ctx)
}
```

**`Init` is global, not per-model.** `ensureTables` walks a fixed list of 52 `database.TableExists` checks and creates each missing model's tables — `label` and `label_group` first, then `hl7_administrative_gender`, `iso_3166`, `country`, `person`, `phone_number`, `secure_shell_key_pair` and the rest (`repository.go:188-814`). There is no `InitLabel()`; every repository instance creates the whole schema, whatever the application intends to use. It is safe to call repeatedly (`repository.go:182-183`, `label_test.go:162-172`), and the accessors never init — the ADR is explicit that model operations assume `Init` has run (`docs/adr/0004-repository-accessors-per-model.md:30-33`).

For the two reference models it creates five tables:

- `label` — `"rowid" INTEGER PRIMARY KEY`, `"id" TEXT UNIQUE NOT NULL`, `"name" TEXT NOT NULL`, `"description" TEXT` (`database/label.go:92-96`).
- `label__acronyms` — `"rowid"`, `"owner_rowid" REFERENCES label("rowid") ON DELETE CASCADE`, `"position"`, `"value"`, unique on `(owner_rowid, position)` (`database/label.go:97-100`, owner DDL at `database/dialect.go:184-198`).
- `label_group`, `label_group__acronyms`, `label_group__labels` — the join adds `"target_rowid" REFERENCES label("rowid")`, unique on `(owner_rowid, position)` (`database/label-group.go:109-122`, target DDL at `database/dialect.go:200-215`).

All DDL is `CREATE TABLE IF NOT EXISTS`, so `Init` is belt-and-braces on top of the existence check.

## 7. Dialect, driver, and how the tests open a database

```go
// lang/go/database/dialect.go:13-20
type Dialect string

const (
	SQLite     Dialect = "sqlite"
	PostgreSQL Dialect = "postgresql"
	MySQL      Dialect = "mysql"
)
```

Exactly three values, and anything else is `ErrInvalidDialect` from `DriverName`, `Placeholder`, `Quote`, the type helpers and the upsert clause (`dialect.go:23-35`, `40-49`, `52-67`, `89-100`, `219-242`). `Dialect` is a plain string type, so `database.Dialect("nope")` compiles and fails at `repository.New` (`label_test.go:317-318`).

Driver names (`dialect.go:25-37`): `sqlite` → `"sqlite"`, `postgresql` → `"pgx"`, `mysql` → `"mysql"`. `"sqlite"` is registered by `modernc.org/sqlite` (pure Go), not `mattn/go-sqlite3`; it is imported for its side effect in the test helper (`lang/go/database/dbtest/dbtest.go:14-16`) and pinned with `pgx/v5` and `go-sql-driver/mysql` (`go.mod:7-11`).

SQLite specifics that matter to a caller:

- IDs are `TEXT` (`dialect.go:90-92`); `id.ID` implements `driver.Valuer`/`sql.Scanner` as the lowercase string (`lang/go/canonical/id/id.go:55-80`).
- Foreign keys are **off by default in SQLite**, so `Open` rewrites the DSN to turn them on, and it special-cases a bare in-memory DSN:

```go
// lang/go/database/database.go:57-70
func withSQLiteForeignKeys(dsn string) string {
	if strings.Contains(dsn, "_pragma=foreign_keys") {
		return dsn
	}

	switch {
	case strings.Contains(dsn, "?"):
		return dsn + "&_pragma=foreign_keys(1)"
	case dsn == ":memory:":
		return "file::memory:?_pragma=foreign_keys(1)"
	default:
		return dsn + "?_pragma=foreign_keys(1)"
	}
}
```

- `Open` is the intended entry point: it resolves the driver, applies the pragma, `sql.Open`s and `PingContext`s with a 10s timeout (`database.go:27-55`).

**The repository tests do not use an in-memory database.** `dbtest.Open` gives each test a fresh *file* under `t.TempDir()`, with `t.Cleanup` closing it:

```go
// lang/go/database/dbtest/dbtest.go:42-50, 67-75
func Open(t *testing.T, dialect database.Dialect) *sql.DB {
	...
	case database.SQLite:
		path := filepath.Join(t.TempDir(), "canonical.db")
		dsn = "file:" + path
```

and `dbtest.Repository` wires `database.Open` → `repository.New` → `repo.Init` (`dbtest.go:78-96`). `dbtest.Dialects` always returns SQLite and appends PostgreSQL/MySQL only when `CANONICAL_POSTGRES_DSN` / `CANONICAL_MYSQL_DSN` are set (`dbtest.go:22-38`); the non-SQLite cases `t.Skip` in `Open` when the DSN is empty (`dbtest.go:51-62`). Every repository test is therefore a table over `dbtest.Dialects(t)` and runs on SQLite by default (`label_test.go:28-30` and every test after it).

In-memory does work, but only through `database.Open(database.SQLite, ":memory:")`, and the rewrite does not add `cache=shared` (`database.go:65-66`). A bare `file::memory:` database is private per connection, so a pooled `*sql.DB` can hand a later query a different, empty database. `database/sql` will do that as soon as two connections are open. For a single-connection test, `db.SetMaxOpenConns(1)` is the usual guard; the repo's own tests avoid the question entirely by using files. A caller who wants in-memory should set that, or use a temp file the way `dbtest` does.

## 8. What `LabelGroupDto → LabelGroup` costs, and whether the repository resolves

`ToModel` takes one `resolve.Resolver[id.ID, Label]` and hands it to `resolve.OptionAll` (`label-group-dto.go:123-132`), which walks the IDs one at a time:

```go
// lang/go/resolve/resolve.go:98-110
func OptionAll[K any, T any](resolver Resolver[K, T], keys optioner.Option[[]K]) (optioner.Option[[]T], error) {
	if keys.Empty() {
		return optioner.Option[[]T]{}, nil
	}

	values, err := All(resolver, keys.Get())
```

`All` calls `One` per key, sequentially, collecting failures by index (`resolve.go:58-79`), and `One` calls `resolver.Resolve(key)` (`resolve.go:41-56`). There is no batch call, no `IN (...)` and no transaction — **the cost is one resolver call per label ID**, and with the repository behind it that is a database round trip per label.

`labelRepository.Resolve` is where the context goes missing:

```go
// lang/go/repository/label.go:147-151
func (this *labelRepository) Resolve(key id.ID) (label.Label, error) {
	return this.Get(context.Background(), key)
}
```

The `Resolver` interface has no context parameter (`resolve.go:29-31`), so every resolution runs on `context.Background()`: a cancelled or deadline-bound caller cannot stop it, and an N-label conversion is N uncancellable queries. Each one runs `database.GetLabel` — the label row, then a second query for its acronyms (`database/label.go:257-283`, `274`) — plus a full `Validate` on the result (`label.go:166-168`). So an N-label group costs `2N` queries and `N` validations, then one more `Validate` of the whole group (`label-group-dto.go:142-144`).

Failures are triple-wrapped: `resolve.One` gives `"resolve <id>: <err>: resolve"`, `All` prefixes the index, and `ToModel` prefixes `"labels "` (`resolve.go:52`, `resolve.go:66-68`, `label-group-dto.go:130-132`). `errors.Is` still reaches `repository.ErrNotFound`, `resolve.ErrResolve` and (if the repository is nil) `resolve.ErrNoResolver` (`resolve.go:45-47`).

**The repository does satisfy `resolve.Resolver[id.ID, label.Label]`, twice over, and the compiler enforces it:**

```go
// lang/go/repository/label.go:22
var _ resolve.Resolver[id.ID, label.Label] = (*labelRepository)(nil)

// lang/go/repository/hierarchy.go:284
var _ resolve.Resolver[id.ID, label.Label] = (*labelNode)(nil)
```

So `dto.ToModel(repo.Label())` and `dto.ToModel(repo.Label().Label())` both compile and behave identically. This matters for the ADR's claim that namespaces, not the Repository, implement the resolver (`docs/adr/0004-repository-accessors-per-model.md:27-29`): true, and the node proxy means the shorter call site works too.

Nothing implements `resolve.Resolver` for `LabelGroup` — `labelGroupRepository` has no `Resolve`, and no model holds a `[]LabelGroup` today. A DTO that referenced groups would need one written.

Two cheaper paths already exist if a spec wants them: `labelGroupRepository.Get`/`Find` resolve through `readLabel` in the caller's context, without the resolver indirection, but with the same `2N` query cost and the same N+1 over rows (`label-group.go:161-191`); and the join table already stores the IDs, so a batch `IN` read would be a new function in `database`, not a change to any model.

## 9. Where avatar stands today

Avatar does not touch this surface at all. There is no import of `canonical-go/lang/go/repository` or `.../database` anywhere in `~/Projects/avatar` (grep over the tree: no matches). Labels live in a map in the engine:

```go
// app/engine/label.go:15-31
type labelStore struct {
	byId map[id.ID]label.Label
}
```

populated from the `label` event handler and lost on exit (`app/engine/engine.go:44-47`, `95`, `136-141`, `256-267`). The GUI keeps its own second copy, fed from `avatar.label.complete` (`app/gui/labels.go:68-105`), and the TUI a third (`app/tui/labels.go:29-30`, `55-69`). `label.New` is called on create in both front ends (`app/gui/labels.go:173`, `app/tui/labels.go:195`), and edit assigns the existing ID onto the fresh model (`app/tui/labels.go:209-211`), which is exactly the `Save` contract — but no `Save` is called.

So adopting persistence is new wiring, not a swap: open a `*sql.DB` with `database.Open`, `repository.New`, `Init`, `Label().Load` at startup, and route `handleLabel` through `Save`. Nothing in avatar's current design has to be unlearned, but nothing is reusable either.

## 10. Corrections to the ticket's assumptions

1. **`Repository.LabelGroup()` does not exist.** The group namespace hangs off the Label node: `repo.Label().LabelGroup()`. ADR 0004 still says `repo.LabelGroup()`, so the ADR, the ticket and the code disagree and the code wins (`repository.go:44-76` has only `label *labelNode`; `hierarchy.go:296-303`).
2. **"Query" is `Find`**, taking `LabelQuery` / `LabelGroupQuery`; there is no method called `Query` on either namespace.
3. **The tests do not open an in-memory database.** They use a fresh file in `t.TempDir()` per test (`dbtest.go:48-50`). In-memory is possible via `database.Open(dialect, ":memory:")`, but the pragma rewrite omits `cache=shared`, so it needs `SetMaxOpenConns(1)` to be a single database (`database.go:65-66`).
4. **`Init` is one global call**, checking 52 model tables and creating whatever is missing, not a per-model schema step, and it is the only exported way to create schema (`repository.go:182-186`, `188-814`).
5. **The Label description limit is 250, and the 120-character validator is dead code** (`label.go:21` unused; `description.go:20` governs). The `LabelGroup` description follows the same type, and the group name limit is 20, not longer.
6. **`LabelGroup.Labels` is optional.** A group with no labels validates; only a present-but-empty list fails (`label-group.go:81-86`, `label_test.go:103`).
7. **`Save` reports a missing referenced Label as `ErrNotFound`**, indistinguishable from a missing group, because the update path's `ErrNotFound` triggers an insert that fails the same way (`label-group.go:40-42`, `91-93`, `193-209`).
8. **Write-side validation errors are not wrapped in a repository sentinel**; only read-side ones are (`label.go:53-55` vs `label.go:166-168`).
9. **`StringQuery.CaseSensitive` and `Ordered` are ignored** by the repository's filter translation, and `Contains` is a raw `LIKE` whose case behaviour differs per dialect (`label.go:195-223`, `query/string.go:17-23`, `database/label.go:634-638`).
10. **Avatar has no persistence layer to migrate** — labels are an in-memory map tripled across engine, GUI and TUI (`app/engine/label.go:17-31`, `app/gui/labels.go:72-75`, `app/tui/labels.go:55-69`).
