# Go sources in canonical-entities migrations

Sessions have been handed Go paths under `canonical-go/z_idiomatic/` (and `canonical-go-old-idiomatic/`) rather than markdown documents. What worked.

## Reading the source

| Source | Useful content | Result |
| - | - | - |
| `phone/cellular/band.go` | `Band{Name, Alias, Frequency, UplinkSpeed, DownlinkSpeed, Regions}` where speeds are `mather.UpperLowerRange[float32]` | `Cellular Band` entity; speeds became Uplink/Downlink Frequency Range structs, `Frequency` dropped as redundant, `Regions` became Countries |
| `phone/cellular/duplex.go` | `DuplexMode{Abbr, Name}` plus `DuplexModes{FDD, TDD, SDL, SDO}` | `Duplex Mode` entity with `[ID]` + `duplex-mode.json`, one UUID v4 per mode |
| `phone/number/north-american-numbering-plan.go` | `NorthAmericanNumberingPlan{CountryCode, NumberingPlanArea, CentralOfficeCode, SubscriberNumber}` plus alias accessors | `NANP Number` struct, E.164 representation |
| `phone/carrier/` | `package carrier` + `type Carrier interface{}` and an empty `pkg.go` | Nothing; concept interviewed from scratch |

Accessor methods (`Npa`, `AreaCode`, `Nxx`, `ExchangeCode`, `LineNumber`, `Ln`, `Sn`, `Last4Digits`) are alternate names for fields already present. Do not turn them into fields or operations; at most one hint says they return the same value.

## Minting the sibling JSON

- One object per value in the source's order, with `id`, then the source's own property names in lower camelCase (`abbreviation`, `name`).
- Fresh UUID v4 per row, generated once and then frozen; validate with `uuid.UUID(...).version == 4` and `variant == uuid.RFC_4122`.
- Verify every JSON name and abbreviation also appears in the document's `one of:` lists, so the data and the validation cannot drift.

## Deleting the Go source

- Plain `rm` of the named file; `git status --short <path>` shows ` D` for the working-tree deletion.
- Do not `rmdir` a package directory that still holds files.
- Check who imports the package before deleting, and report it: `z_idiomatic/phone/phone.go` kept `carrier.Carrier` and an import path (`canonical-go/idiomatic/...`) that never matched its own tree, so the deletion changed nothing that compiled, but a revived tree would need a real type.
- The user may name one file in a batch (`band.go`) and leave the rest; migrating only that file is correct, and `duplex.go`/`reference.md` stay put.
