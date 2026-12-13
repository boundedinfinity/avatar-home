# Person subtree closure (worked example)

Rebuilt in one session from `../canonical-entities/docs/person/`. Use as the
seed for the next subtree rebuild.

## Dependency order actually used

1. Standard code sets (all canonical-entity, generated IDs, embedded JSON):
   - `specification/hl7/hl7-administrative-gender`
   - `specification/hl7/hl7-language`
   - `specification/iso/iso-iec-5218`
   - `specification/iso/iso-639` (~7900 rows)
   - `specification/omb/omb-spd-15` (Name + Definition)
   - `specification/cdc/cdc-race-and-ethnicity` (ParentCode optional)
   - `specification/uk/ons-ethnic-group-2021` (int codes)
   - `specification/commonwealth-sport/country-code` (snapshot; codes outside it
     are still valid)
   - `specification/ieee/ieee-260-1` (no JSON exists — model only)
   - `specification/nist/nist-handbook-44`, `specification/ucum`,
     `specification/uk/uk-weights-and-measures-act-1985`
   - `specification/iso/iso-3166-2` (reuses natural-key `iso3166.CountryCode`;
     Country is Alpha-2 in the DTO)
2. `measurement/length` and `measurement/mass`: struct + unit entity; units are
   built from the NIST/UCUM lists filtered by Quantity, UCUM entries deduped by
   symbol; sizes compared as `*big.Rat` (SI Value as decimal, SI Ratio as
   fraction). Length/Mass serialize as `"1.8 m"` / `"70.5 kg"`.
3. `language`, `measurement/time` date category + categorized date,
   `address/email-address`, `location/country` + CountrySubdivision,
   `address/mailing-address`.
4. `person/name` family: Name (Given/Middle/Family + Prefixes/Suffixes/Labels),
   NameCategory, CategorizedName, NameFormatter.
5. `person`: Sex, Ethnicity, BodyMeasurement, Person + DTOs.

## Contracts worth remembering

- `person.Sex{Id, Name?, Description?, ISOIEC5218?, HL7AdministrativeGender?}`;
  at least one field. Built from `sex.json` by resolving codes against the two
  standard packages.
- `person.Ethnicity{Name?, Description?, OMBSPD15?, CDCRaceAndEthnicity?,
  ONSEthnicGroup2021?}`; at least one field. No data file.
- `person.BodyMeasurement` has 17 optional measurements; each present Amount
  must be > 0. Length fields are `length.Length`, Weight is `mass.Mass`.
- `person.Person` holds `Names []name.CategorizedName` (required), Preferred*
  indexes, Dates, BodyMeasurement, Languages, Email/Mailing Addresses,
  Description, Labels. Cross rules: preferred index < len(list) and requires
  the list; at most one Birth and one Death date; every list unique by ID.
- Name pattern grammar implemented from the visible examples:
  `{given}`, `{middle}`, `{family}`, `{all}`, count `[n]`/`[-n]` selecting words
  of the given/family string or elements of the middle list, controls `lower`,
  `upper`, `title`, `truncate[n]`, `normalize[n]`. `NewEmailFormatter` uses
  `{given[1]:normalize[n],lower}.{family[-1]:normalize[n],lower}@domain`.

## Data JSON shapes

- With ids: `person/name/name-category.json`, `name-formatter.json`,
  `measurement/time/date-category.json`, affix files — decode through the DTO.
- Without ids: every specification JSON, `person/sex.json` — decode a row struct
  and assign `id.Random()` at load. OMB rows are only `{name, definition}`.
- `iso-3166-2.json` rows are `{code, country, name, reference}`; resolve country
  by Alpha-2 and parents by Code during load.
- `mailing-address.json` is per-country formatting reference, not model data —
  no Go data file was created for it.

## Deleted as stale

`name-range*.go`, `race*.go`, `ethnicity-data.go` (+ test), old `person`/`name`
models and their tests, `country-data.go`, `country-list.go` and tests, the
`iso-3166` external-data drift test.

## Open spec defects

- `docs/person/name/name-formatter-pattern.md` is linked but does not exist.
- `docs/specifications/ieee/ieee-260-1.json` is linked but does not exist
  (`ieee-260-1.go` carries a TODO and no data-equality rule).
