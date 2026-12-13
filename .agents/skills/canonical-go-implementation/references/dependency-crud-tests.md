# CRUD tests for a dependency closure

When a subtree is implemented with storage, its dependencies need their own
round-trip tests. Indirect coverage through the aggregate (Person) hides broken
child-table reads and join order. This is the harness used for the 33
dependency-model subtests in `lang/go/repository/dependency_models_test.go`.

## Shape

One table of cases plus one runner. Closures take `any` because every model has
its own namespace type; the casts live in the case, not the runner.

```go
type dependencyCase struct {
	name    string
	setup   func(context.Context, *repository.Repository) error
	sample  func() any
	updated func(id.ID) any // same row, different valid values
	save    func(context.Context, *repository.Repository, any) (any, error)
	get     func(context.Context, *repository.Repository, id.ID) (any, error)
	delete  func(context.Context, *repository.Repository, id.ID) error
	idOf    func(any) id.ID
}
```

Runner, per dialect from `dbtest.Dialects(t)` and per case with a fresh
`dbtest.Repository(t, dialect)`:

1. `setup` (prerequisites), then `save(sample)` — a zero ID gets one assigned.
2. `get` must equal the saved model (catches lost optional fields and child rows).
3. `save(updated(key))`, then `get` must equal it (update path + child rewrite).
4. `delete`, then `get` → `repository.ErrNotFound`, then `delete` again → same.

## Samples and updates

- For data-backed models, take `PackageData[0]` and `PackageData[1]`, overwrite
the second one's `Id` with the row's ID, and save it as the update. Both entries
are valid by construction and keep code/name data-equality rules satisfied.
- Guard the slice lengths with `require.GreaterOrEqual(t, len(data), 2)`; the
  failure message then points at upstream data, not the harness.
- Models with no data file (IEEE 260.1, LengthUnit, MassUnit, Language, Country,
  EmailAddress, Sex, Ethnicity) use hand-built valid values (e.g.
  `IEEE2601{Name: "metre", Symbol: "m", Quantity: "length"}`).
- Never mutate only a data-checked field. ISO 3166-2 rejects a changed `Name`
  (`"..." is not the iso-3166-2.json name for "AD-02"`); assert create/get/delete
  there instead. Same trap for any "must equal the entry in <file>.json" rule.

## Prerequisites (setup closures)

Capture the prerequisite value outside the closures so `setup`, `sample`, and
`updated` all use the same ID:

- `CountrySubdivision` and `MailingAddress` need a saved `country.Country`.
- `ISO31662.Country` is `iso3166.ISO3166` (not `country.Country`); save that row
  first. `iso31662.ISOs` is an `ISO31662List`, so iterate `ISOs.All()`; pick an
  entry whose `Parent` is empty so no parent row is needed.
- `Prefix`/`Suffix` need a saved category; `AffixFormatter` needs the category
  slice it was built from; `CategorizedName` needs `Name` + `NameCategory`;
  `CategorizedDate` needs `DateCategory`.

## Foreign keys

A dependent row restricts deletion of its target. Assert it before cleaning up:
`assert.Error(t, repo.Location().Country().Delete(ctx, country.Id))` while a
subdivision or mailing address still references it, then delete dependents and the
country successfully.

## Runner hygiene

- One `dbtest.Repository` per case keeps fixed-ID data sets from colliding.
- Keep helper names unique across the test package (`sampleLabel` already exists
  in `label_test.go`).
- Verify with `go test -count=1 ./lang/go/repository/`; `-count=1` matters because
  the suite is otherwise cached.
