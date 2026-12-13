---
name: canonical-go-implementation
description: Use when rebuilding canonical-go models from specs.
---

# Canonical Go implementation

`github.com/boundedinfinity/canonical-go` implements the models specified in
`../canonical-entities/docs/`. Use this when a spec changes, when a package still
names the deleted `domain-model/` tree as its source, or when a spec subtree is
being rebuilt end to end.

## Hard rules (user-established)

- **Copy data into the package.** Every JSON data file a spec links is copied
  into the Go package directory, committed, and embedded with `go:embed`.
- **No links back to the entities repo.** No `//go:generate cp ...canonical-entities...`
  and no test that reads `../../…/canonical-entities/...`. A plain doc comment
  naming the source spec (`// Source of truth: canonical-entities/docs/...`) is
  allowed and expected.
- Delete stale model files, data loaders, and tests the current spec no longer
  describes rather than leaving them behind.
- **"Implement" includes storage.** When the user says implement a docs subtree,
  deliver the model packages, the `database` DDL/CRUD, and the `repository`
  namespaces — not models alone. Repository accessors mirror the package tree
  (ADR 0006): `Repository.Location().Country().Get(...)`,
  `Repository.Person().Name().CategorizedName()`,
  `Repository.Measurement().Time().CategorizedDate()`. A directory named after a
  model proxies that model and also exposes a self accessor; flat per-model
  accessors (`Repository.ISO639()`) are removed, never reintroduced as aliases.
- Never edit the `canonical-entities` repo or this repo's `AGENTS.md` from here.

## Ground first

Read `AGENTS.md`, the relevant `docs/global-notes/*.md` (json, dto, validation,
natural-key), and the freshest reference packages before writing:

- `lang/go/canonical/person/affix` — entity + reference + data set (the current shape)
- `lang/go/canonical/util/description` — canonical primitive
- `lang/go/canonical/label` — simple entity
- `lang/go/canonical/person/name` — several entities and a DTO with references at depth
- `lang/go/canonical/measurement/length` — canonical-struct with a unit entity and a DTO
- `lang/go/database` + `lang/go/repository` — persistence over models; see
  `references/persistence-layer.md`

Mapping: `docs/<path>/<name>.md` → `lang/go/canonical/<path>/<name>.go` plus
`<name>_test.go`. Model packages live under `lang/go/canonical/`; a path without
`canonical/` (e.g. `lang/go/person/affix`) is the pre-migration tree and is stale. The package is the last directory segment with hyphens removed
(`omb-spd-15` → `ombspd15`, `country-code` → `countrycode`); the import path
keeps the hyphens. Several docs can share one package directory (`person/sex.go`,
`person/person.go`, `measurement/time/date-category.go`).

## Audit the drift first

Two independent checks, both cheap:

- **Stale code**: `grep -rn 'Source of truth: domain-model\|domain-model/' --include='*.go' lang/go`.
  Any hit is a file written from the deleted tree and needs a rebuild.
- **Missing models**: every `docs/**/*.md` should have a Go file. Resolve the mapping
  through the variants (`<path>/<name>.go`, `<path>/<name>/<name>.go`, and
  `specifications/` → `specification/`); a naive path join reports false misses.
  `scripts/audit-spec-coverage.py` prints stale / missing / current lists and the
  Go files with no matching spec; run it before planning a sweep.
- **Cross-check by declared source.** Extract every
  `Source of truth: canonical-entities/docs/<path>.md` comment from the Go tree and
  diff that set against the docs tree. It catches naming variants a path join
  misses (`label_group.md` ↔ `label-group.go`) and confirms which docs were never
  implemented, in one short script.

Do the audit before dispatching anything: the scope is usually much larger than the
subtree the user named, and it changes the dependency order.

## Check whether the subtree is already built

The repo is shared with concurrent sessions and its whole `lang/go/canonical/`
tree is often untracked, so "implement the docs/<subtree> entities" can name work
that a parallel session finished minutes ago. Before writing anything:

- `git status --short -- lang/go/canonical/<subtree>` and `ls -l` the package.
  Recent untracked files with complete `-dto.go` and `_test.go` siblings mean it
  is already implemented; verify instead of rewriting (rewriting duplicates work
  and fights the other session).
- Map specs to code by declared source: `grep -rn 'Source of truth' lang/go/canonical/<subtree>`
  and diff that set against `find ../canonical-entities/docs/<subtree> -name '*.md'`.
- `cmp` every embedded JSON against its `docs/` original; the copy must be
  byte-identical (no `go:embed` of the entities repo, no `go:generate`).
- Run `go build ./lang/...`, `go vet ./lang/...`, `gofmt -l lang`, and
  `go test -count=1 ./lang/go/canonical/<subtree>/...` to force fresh tests.
- Report DTO-test coverage carefully: many packages repo-wide have no
  `<model>-dto_test.go` (label, length, email-address, person, ...). Missing DTO
  tests are the baseline, not a gap in the subtree, unless the subtree's siblings
  all have them.

Example (Dec 2026): `docs/person` was fully built — 13 specs mapped, 72 test
functions, all green — so the answer was a verification report plus the one
upstream defect (`name-formatter-pattern.md` still missing), not new code.

## Work bottom-up by dependency

1. Standards and code sets (embedded JSON, generated IDs, data-equality
   validation).
2. Unit/measurement structs and their unit entities (`Length`/`Mass` + unit
   entities built from the NIST/UCUM lists).
3. Small domain entities and reference structs (language, date category,
   categorized date, email address, country, country subdivision, mailing
   address).
4. The remaining person models: sex, ethnicity, body measurement, name family.
5. The aggregate (`person`), then its DTO.

Build and test each layer before starting the next; the tree won't compile until
the dependencies exist.

## Entity shape

File order: `var` block (validators, errors), type, methods, constructors.

- type X struct { Id id.ID; ... }. Optional scalar/reference: optioner.Option[T]
  with json:"key,omitzero" (never omitempty). Optional list: optioner.Option[[]T]
  built with optioner.OfSlice. Required list: plain []T with Min(1).
- Validation: one inline method, every field, optional ones only when Defined(),
  element loops inline, errorer.Join(errs...). No helper functions.
  Package validators: validation.String/Integer/Float/Slice(...).
- Sentinels: ErrInvalidX plus one per field; errXFieldFn = errorer.Func(...).
- Constructors: NewX/MustNewX, or type-prefixed names when several types share
  a package (NewSex, NewCategorizedDate, NewDateCategory).
- JSON through an alias type; null leaves the receiver unchanged.
- DTO: XxxDto in -dto.go; references at any depth become IDs (or the natural
  key's type). Validate mirrors the model; ToModel takes resolvers in field
  order, reports all failures (resolver.ErrResolve), then validates the model;
  ToDto maps references back to IDs. No-reference DTOs delegate Validate to the
  model.

## Data-backed packages

- Copy JSON in, embed as exported XJSON, load package-level Xs at init.
- JSON without ids (most standards, person/sex): decode an unexported row struct
  mirroring the file keys, assign id.Random() while loading. JSON with ids
  (name/date categories, affix): decode through the DTO.
- "must equal the entry in <file>.json" rules use package-level lookup maps built
  from the embedded data.
- Embedded-data tests check validity and unique keys only; never read the
  external repo.

## Pitfalls

- A constructor parameter named `id` shadows the package: use `identifier`.
- Two types in one package collide on New/MustNew; prefix the constructor names.
- optioner.OfSlice makes an empty slice None; a JSON [] decodes present-but-empty
  and must fail Min(1).
- id.Zero() (Nil UUID) is valid; tests asserting ErrId on zero are stale.
- Test helpers that call id.Random() make "duplicate" cases distinct; build the
  value once and reuse it.
- After bulk-removing doc-drift tests, prune unused imports yourself: gopls
  imports does not fix a package that still fails to typecheck, and a bare
  import of a hyphenated package can be misread as unused.
- Don't fan out many long codegen subagents on one provider key; they can die on
  rate limits. Partial files remain on disk — keep what passes, finish
  sequentially, cap concurrency at 2–3.
- **Subagents leave duplicate packages.** A half-finished batch can recreate a
  package under a variant directory: `lang/go/specifications/` beside
  `lang/go/specification/`, `measurement/electriccurrent/` beside
  `measurement/electric-current/`. Both build and test green, so nothing flags
  it. Before staging, list the directories your sweep touched and diff same-named
  packages (`ls lang/go/measurement`, `git diff --cached --name-only | cut -d/ -f1-3
  | sort -u`); delete the stray copy and re-run tests. `git add -A` cannot catch
  this for you.
- **Initialization cycles in data loaders.** If `var Xs = loadXs()` decodes through
  the DTO, and `XxxDto.UnmarshalJSON` calls `Validate`, which reads a package-level
  lookup map built from `Xs`, the compiler reports an initialization cycle
  (`ToModel refers to Validate`, `Validate refers to xsByName`). Loaders must decode
  an unexported row struct (no validation, no DTO) and build membership sets from the
  raw JSON; validate the loaded slice only in tests. The same rule covers plain
  init-order panics: `data.go` sorts before `label.go`, so a loader that calls
  `Label.Validate()` in package init hits the not-yet-initialized package
  validators and dies with a nil-pointer dereference inside `Validate`. Parse an
  unexported row struct with no validation and let the repository validate on
  write.
- **Shared-type renames ripple.** Renaming an entity consumed by other packages
  (`iso3166.CountryCode` → `ISO3166`, `Alpha2` → `Alpha2Code`) breaks dependents and
  their tests, including embedded JSON expectations now carrying `id`. Grep every
  import of the package and update models, DTO resolvers, data loaders and test
  literals together, then `go build ./lang/...`.
- **errorer + vet.** Do not wrap `errorer.New` in your own `fmt`-style helper; vet
  flags `%w` as unsupported by the wrapper. Use the established
  `ErrFoo = errorer.New(...)` plus `errFooFn = errorer.Func(ErrFoo)` pattern.
- **Self-recursive `UnmarshalJSON` in a DTO.** `var decoded XxxDto; json.Unmarshal(data, &decoded)`
  calls the same method again and dies with `fatal error: stack overflow` (the test
  binary crashes with no useful frame). Declare `type alias XxxDto` inside the method
  and decode into that, then convert back: `dto := XxxDto(decoded)`.
- **optioner/resolver API names.** `optioner.Option[T]` uses `Defined()` / `Get()`,
  not `IsSome()` / `MustGet()`. `lang/go/resolver` no longer exists: each model
  package declares its own `Resolver[K,T]`, `Func`, `ErrResolve`, and unexported
  `resolveOne`/`resolveAll`/`resolveOption`/`resolveOptionAll`. DTOs call the
  local helpers; external tests must qualify (`label.Func[...]`,
  `label.ErrResolve`). A nil nested resolver now surfaces the *inner* package's
  `ErrResolve`, so cross-package `ErrorIs` expectations must be relaxed to
  `assert.Error`. Migration recipe: `references/persistence-layer.md`.
  `query.StringQuery` uses `Equals`/`NotEquals`/`Contains` (no `Exact`), built via
  `q := query.String[string](); q.Build().Equals.Set(...)`.
- **Before deleting a JSON that looks stale, grep for its embed.** A model may be a
  rebuild (`historical-age`) while still using the old file name (`age.json`)
  through `//go:embed`. Delete only data no loader references; if you delete one by
  accident, copy the file back from `canonical-entities/docs/...`.
- **Ranges with no end are invalid.** A `DateRange`/`DateTimeRange` needs at least
  one bound; `Some(None, None)` panics in `MustNew*` — give tests a start or end.
- Build intentionally invalid values in tests with struct literals: `MustNew*`
  validates and panics instead of returning the zero value.
- Missing linked files are a real spec defect (seen: name-formatter-pattern.md,
  ieee-260-1.json, measurement/frequency/frequency-range.md). Implement what is
  specified, leave a TODO, report it — never invent the missing spec.
- **A reference column stores the target's `rowid`, not its ID.** Writes go through
  a `ReferenceValue` so SQL emits `(SELECT "rowid" FROM target WHERE id = ?)`. On
  read, select the target id with a subquery (`selectRefColumns`); scanning the
  stored column hands you the numeric rowid and `id.Parse` fails. `joinIds` takes
  the unquoted join table name because it quotes internally.
- **Data-equality models are immutable field by field.** When validation says a
  field "must equal the entry in <file>.json" (ISO 3166-2, most code sets), do not
  update one field and expect it to pass. For a CRUD test, use a second data entry
  with the row's ID; for ISO 3166-2's code/name pair, assert create/get/delete
  only.
- **Random-ID data sets get no repository `Load`.** Code sets and `sex.json`
  assign `id.Random()` while loading, so re-running `Save` would duplicate rows.
  Only fixed-ID data sets (label, date/name categories, name formatter, affix
  JSON) get a `Load`; say this in the report instead of inventing a natural-key
  upsert.

## Persistence layer (database + repository)

Storage is split in two: `lang/go/database` owns dialect SQL and functions over
**models** (DDL, insert/update/upsert/get/delete/find, `TableExists`), and
`lang/go/repository` is the only client-facing package (one `Repository` built
from `db` + `Dialect`; assigns IDs, validates, runs transactions, resolves
references, `EnsureTables`, data-set loaders). DTOs are external-only and never
cross the storage path; `id.ID` implements `driver.Valuer`/`sql.Scanner`.
Missing rows return `repository.ErrNotFound`; stored rows that fail validation
return `repository.ErrInvalidStored`. Rowids come from insert-then-select in the
same transaction (portable across SQLite/PostgreSQL/MySQL).

Repository accessors mirror the package directories (ADR 0006): the top-level
nodes are `Address()`, `Label()`, `Language()`, `Location()`, `Measurement()`,
`Person()`, `Specification()`, then child directories or models. A leaf directory
whose name matches a model proxies that model's `Save`/`Get`/`Delete`/`Resolve`
(plus `Load`/`Find` where present) and also offers a self accessor
(`Language().Language()`, `Label().Label()`); sibling models sit beside the proxy
(`Location().Country().CountrySubdivision()`). Nodes live in
`repository/hierarchy.go`: unexported, sharing the Repository's `store`, built
lazily with one `sync.Once` per child.

Full contract, DDL rules, resolver-removal recipe, the hierarchy rules, and the
`dbtest` harness: `references/persistence-layer.md`. The table-driven CRUD tests
used for the dependency closure are described in
`references/dependency-crud-tests.md`. When the design interview settles one of
these decisions, write `GLOSSARY.md` and an ADR under `docs/adr/` rather than
leaving it in chat.

## Committing

The user stages and approves the message themselves; never commit unprompted.

1. `git add -A`, then report `git status --porcelain | awk '{print $1}' | sort |
   uniq -c` and `git diff --cached --shortstat` (e.g. "426 files: 228 A, 104 D,
   88 M, 6 R").
2. Write the message to a file and show it for approval — subject line plus
   bullets by subtree, the verification commands, and a short `Known gaps:`
   paragraph for missing upstream specs. Wait for "approve".
3. `git commit -F <file>`, then check `git show --stat HEAD | head` for stray
   files. If a duplicate package slipped in, remove it, re-run `go test
   ./lang/...`, and `git commit --amend --no-edit`; say what the amend changed.

## Verify

`go build ./lang/...`, `go vet ./lang/...`, `gofmt -l lang` (empty), and
`go test` for every rebuilt package plus its dependents. Repo-wide tests may
still fail in packages you did not touch (commonly stale zero-ID expectations from
the id migration); separate those from regressions and say which are pre-existing.

Worked dependency map and contracts: `references/person-closure.md`.
Re-runnable drift audit: `scripts/audit-spec-coverage.py` (run it from inside
the canonical-go checkout; it finds the sibling `../canonical-entities/docs`
and defaults `--go` to `lang/go/canonical`).
Cloning a sibling quantity/unit package: `references/unit-package-cloning.md`.
