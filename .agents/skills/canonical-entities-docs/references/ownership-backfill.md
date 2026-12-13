# Ownership bullet backfill

Session 2026-12-07: user asked to "update the entities with the new ownership information from the skill". First sweep of the `- **Owned:**` bullet over the existing model docs. The per-document rule already lived in SKILL.md; this file records how the whole-set sweep was scoped, classified and decided.

## Inventory

| item | count |
| --- | --- |
| model docs | 98 |
| entity docs | 62 |
| entity docs with entity/struct-typed fields | 36 |
| field blocks with an entity/struct link (candidates) | 80 |
| bullets issued | 79 |
| `Owned: yes` | 20 |
| `Owned: no` | 59 |
| skipped (planned value only) | 1 |

Existing bullet count before the sweep: 0.

## Scope decision

The rule is the *entity interview's* question, so the sweep stops at entity documents. Struct docs also carry entity/struct links (Body Measurement's 17 `[Length]`/`[Mass]` fields, the measurement measurement docs' `Unit` links, Date Range's `[Date]`), but a struct's fields are embedded by definition. Put this as Q1 with "entities only" recommended; offer struct docs as the alternative.

## Classification script

Every doc now has `## Shape`, so read the kind from the bullet instead of heading signatures:

```python
kind = {}
for p in docs:
    t = open(p).read()
    m = re.search(r'^- \*\*Kind:\*\* (\S+)', t, re.M)
    kind[p] = m.group(1) if m else '?'

for p in docs:
    if kind[p] != 'canonical-entity':
        continue
    for block in open(p).read().split('\n### ')[1:]:
        field = block.split('\n', 1)[0].strip()
        m = re.search(r'^- \*\*Type:\*\* (.+)$', block, re.M)
        for label, target in re.findall(r'\[([^\]]*)\]\(([^)]+)\)', m.group(1)):
            tp = os.path.normpath(os.path.join(os.path.dirname(p), target)) \
                 if not target.startswith('/') else root + target
            print(field, tp, kind.get(tp, 'MISSING'))
```

- Split on `'\n### '` rather than parsing headings; the `### ` prefix is consumed by the split.
- Root-anchored targets (`/docs/label/label.md`) resolve against the repo root; sibling targets against the doc's own folder.
- A field whose links are all `canonical-primitive` gets no bullet. That excludes Description, URL, Date, Date Time, Time, Digit and the planned Name Formatter Pattern.
- One bullet per field, even for Affix Formatter's Categories whose Type names two possible links (Prefix Category / Suffix Category).

## Decisions

`Owned: yes` — struct targets everywhere: Day of Week / Hour of Day / Month / Quarter / Year / Year Quarter element lists, Hour of Day Range Start and End, Insurance Period, Historical Age Range, Meeting Time, Airport Geographic Coordinate, Person Body Measurement. Missing-target `yes`: Cellular Band Uplink and Downlink (Frequency Range, not yet written).

`Owned: yes` — composition (entity target plainly part of the whole):

- `docs/person/person.md`: Names (Categorized Name), Dates (Categorized Date), Email Addresses, Mailing Addresses
- `docs/person/name/categorized-name.md`: Name

`Owned: no` — everything else entity-typed:

- Labels: Email Address, Mailing Address, Label Group (its own description says a label can belong to more than one group), Name, Person
- Location / registry: Country, Country Subdivision, ISO 3166-1, ISO 3166-2 (including its self-link `Parent`), Commonwealth Sport Country Code, IATA Airport Code, ICAO Location Indicator
- Specification entries: ISO 639, HL7 Language, ISO/IEC 5218, HL7 Administrative Gender, OMB SPD 15, CDC Race and Ethnicity, ONS Ethnic Group 2021, IEEE 260.1, UCUM, NIST Handbook 44, UK Weights and Measures Act 1985
- Taxonomies: Sex, Ethnicity, Language, Prefix/Suffix Category, Name Category, Date Category, Prefix/Suffix `Category`
- Affix Formatter Categories, Name Prefixes/Suffixes, Meeting Organizers/Attendees/Interested Parties, Cellular Band Countries

No bullet: `docs/person/name/name-formatter.md` Pattern → `name-formatter-pattern.md` is planned as a Canonical Value.

## Verification

- Same checks as any bulk edit: per-field `(old, new)` pair, `text.count(old) == 1`, one V4A patch built in Python, then assert every file equals `original.replace(old, new, 1)`.
- Field-block order must read Type, Owned, Required, Description, Validation.
- The skill's `check_links.py` (run as `python3 ~/Projects/avatar-home/.agents/skills/canonical-entities-docs/scripts/check_links.py .`; the repo has no `scripts/` dir) output identical before and after; the three pre-existing missing targets (`docs/specifications/ieee/ieee-260-1.json`, reported once per citing line, `docs/person/name/name-formatter-pattern.md`, `docs/measurement/frequency/frequency-range.md`) stay exactly as they were.
- `grep -rh -- '- \*\*Owned:\*\* yes' docs | wc -l` should read 20 and the `no` count 59 (79 issued from 80 candidate field blocks; one skipped as a planned Canonical Value). The pattern needs the closing `**` — a bare `grep 'Owned: yes'` matches nothing. Struct docs should still read 0.
