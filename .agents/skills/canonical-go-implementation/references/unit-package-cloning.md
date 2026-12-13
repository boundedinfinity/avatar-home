# Cloning a sibling quantity/unit package

Angle, area, electric-current, voltage and volume share one shape and were built
from `lang/go/measurement/length` / `voltage`. When a new quantity package is
needed, clone the nearest existing one instead of writing it from scratch.

## Checklist after a copy

1. **Package clause and file names** — `package voltage` → `package electriccurrent`;
   `voltage.go` → `electric-current.go`, and same for `-unit`, `-dto`, `-test`.
   Directory keeps hyphens, package name drops them.
- **Type and constructor names** — `Voltage` → `ElectricCurrent`, `VoltageUnit` →
  `ElectricCurrentUnit`, `NewVoltage` → `NewElectricCurrent`.
- **Representation regex**: symbols and their prefixes (`V|mV|kV` → `A|mA|kA`),
  and the unit regex used by each unit entity.
- **Unit table.** The unit list is filtered from UCUM/NIST by the spec's quantity
  string; `"voltage"` must become `"electric-current"`, not a substring of the
  package name.
- **Size accessor.** e.g. `Volts()` → `Amperes()`, plus the SI conversion ratio and
  `Symbol()` fallback.

## Trap: blind text replacement rewrites import paths

A naive `s/voltage/current/g` turns the test import
`.../measurement/voltage` into `.../measurement/current`, which does not exist.
The failure is `[setup failed]` and looks like a compile error in the package.

Order the substitutions so the import path is re-set explicitly afterwards:

```python
s = s.replace('measurement/voltage"', 'measurement/electric-current"')
s = s.replace('voltage.', 'electriccurrent.')      # test package qualifier
```

Then run `go test` with the test file's own import line checked by eye; adapt the
fixture values (symbols, unit symbol lookups) to the new quantity too — a copied
test that still asserts `230 V` passes compilation and fails meaningfully.

## Trap: the copied tests keep the old quantity's symbols

Symbols hide in places a word-level rename does not touch. After cloning
voltage → electric-current, all of these were still voltage-shaped:

- quoted parse inputs: `MustParseVoltage("1 µV")` → `"1 µA"`;
- the expected-symbols slice (`[]string{"V", "mV", "kV", "MV"}`) — it must be
  rebuilt from the new quantity's UCUM rows, and a prefixed unit that does not
  exist for the new quantity (`MV` for current) must be dropped;
- micro signs: UCUM data says `μ` (Greek mu), the spec/`Symbol()` normalize to
  `µ` (micro sign). Keep the normalization and assert the normalized form;
- property/quantity strings compared against the unit table (`"voltage"` →
  `"electric-current"`), which a package-name rename turns into `"current"`.

Verify by parsing the full symbol set from the package's own unit list
(`for _, u := range XUnits { u.Symbol() }`) rather than trusting the copied
literal list.

## Verification

`go build`, `go test` and `gofmt -l` on the new package, plus
`go build ./lang/...` because DTOs pull `id.ID` and resolver signatures that
other packages compile against.