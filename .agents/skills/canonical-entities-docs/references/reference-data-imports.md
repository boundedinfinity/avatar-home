# Importing code-assignment reference data

## Airport example

- The approved Airport path was `docs/location/airport/airport.md`, not the flat default. The two follow-up assignment entities used the paths already linked from Airport: `docs/specifications/iata/airport-code.md` and `docs/specifications/icao/location-indicator.md`, each with a same-stem JSON file.
- Shape: generated `[ID](/docs/id/id.md)` as identity; required `Code` (`^[A-Z]{3}$` for IATA, `^[A-Z]{4}$` for ICAO) and `Airport Name` (1-100 characters). A code outside the snapshot can still be valid. JSON is a sorted array of `code` and `name` rows without generated IDs; `LHR` and `EGLL` both resolve to London Heathrow Airport in the audited source.
- Authorities: [IATA code search](https://www.iata.org/en/publications/directories/code-search/) and [ICAO Doc 7910 overview](https://www.icao.int/operational-safety/Designators-and-indicators). Doc 7910 also covers non-airport locations; the entity intentionally does not. Neither JSON is an official register.
- Redistributable source: [OurAirports data and terms](https://ourairports.com/data/), [data dictionary](https://ourairports.com/help/data-dictionary.html), [airports.csv](https://davidmegginson.github.io/ourairports-data/airports.csv). Use `iata_code` and `icao_code`, never `ident`, `gps_code`, or `local_code`. Inspect actual `type` values (closed facilities are `closed`). Keep the `name` as published.
- Audited 2026-12-07 UTC snapshot: 9,054 IATA and 10,761 ICAO rows, all unique and matching their regexes. Recompute on refresh; never treat these as permanent totals.

## Commonwealth Sport example

- Follow-up on an existing topic: after Airport, the user asked for the unresolved links to become entities, then for a Wikipedia code list ("create a data file for the values from the reference page"). Path: `docs/specifications/commonwealth-sport/country-code.md` plus `country-code.json`.
- Same shape as IATA/ICAO: `[ID](/docs/id/id.md)`, required `Code` (`^[A-Z]{3}$`) and `Name` (1-100), no representation, no operations. The entry models a code assigned to a Commonwealth Games Association, so ENG/SCO/WAL/NIR stay separate rather than collapsing into the United Kingdom.
- Source: the pinned revision of `List_of_Commonwealth_Sport_country_codes` used in this run was oldid 1353774329, retrieved 2026-12-07, section `## Current CGAs`: 74 codes, all unique and three uppercase letters. Quote the real oldid from the run rather than reusing this number. The governing body's own site is often a JavaScript shell, so it can confirm scope but not supply rows.
- Parsing the saved extract: split on the section heading, match rows with `re.findall(r'^\| ([A-Z]{3}) \| (.+?) \|', section, re.M)`, then take the label of the first link in the cell that is not an image (`![`) and not an endnote (`#endnote_`). Some cells carry a second "(now …)" link; the first label is the published one. Assert exactly one primary label per row rather than assuming.
- Keep the source's label verbatim even when outdated (`SWZ` is "Swaziland") and record the newer name in an implementation hint. Same rule as IATA/ICAO: never normalize a code or pick a winner between conflicting rows.
- Domain follow-through: the user added an optional `### Commonwealth Sport Country Code` field to `docs/location/country/country.md`, typed to the new entity. Additive, not breaking; patch the file where it now lives (it moved into `docs/location/country/`).

## Directory stubs

A named legacy directory may be only package stubs, not a model to transcribe. Inspect the approved source tree; if it contains no fields, say so and interview for the new model instead of implying the design came from the stub. Carry over useful source references. For Airport, only `z_idiomatic/location/airport/airports.go` and `pkg.go` were approved for deletion; the separate IATA and ICAO specification packages were outside scope.

## Verification script pattern

1. Re-derive records from the cached source (CSV with `csv.DictReader`, or the cached markdown extract for a table).
2. Assert count, code uniqueness, full regex match, non-empty name, and `name == name.strip()`.
3. Write only when the target JSON is absent, so a re-run verifies instead of overwriting.
4. Read the JSON back and compare it to the in-memory projection.
5. Check the doc heading list, field-bullet order, and its link to the JSON.
6. Check the glossary entry and any host-entity field added for the new type.

A stray line appended to such a script (an accidental `open('/root/...', 'w')`) is worth grepping for before running; write the whole script in one `write_file` and read it back rather than appending across edits.

## check_links.py

- `MISSING` lines cover the whole tree, including pre-existing misses from other workstreams (`ieee-260-1.json`, `name-formatter-pattern.md`, `frequency-range.md`). Diff the set before and after a batch; do not aim for an empty output.
- The earlier `encoding and None` placeholder meant dangling links could not fail the run; it now collects them and exits 1 when any exist.
- Run `python3 scripts/check_links.py` from the repo root (docs/ only).
- Verify the fix after editing it against a known missing link and a known clean one.
