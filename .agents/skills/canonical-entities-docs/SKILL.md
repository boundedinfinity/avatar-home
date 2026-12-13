---
name: canonical-entities-docs
description: Use when authoring or migrating canonical-entities docs. Repo conventions, entity-vs-struct calls, glossary, source deletion, verification.
---

# Canonical Entities Docs

Repo-level workflow for `/home/bbabb/Projects/canonical-entities`. The interview skills (`canonical-entity`, `canonical-struct`, `canonical-primitive` in the Home Repo, `~/Projects/avatar-home`) define a document's shape; this skill carries the conventions the repo actually uses and the migration loop that works. The Go side of these models lives in the `canonical-go` skill.

## Start

1. `cd ~/Projects/canonical-entities`; list `docs/<concept>/` and the glossary. Resolve the absolute target path before any write — never write to a path you have not listed.
2. The user usually passes a legacy source, e.g. `~/Projects/canonical-go/domain-model/measurement/time/<name>.md`, plus "remove source after". Check that the path exists before reading: sessions have been handed paths that did not (`business/part.md` is really `appliance/part.md`, `applicance.md` is `appliance.md`, `person/affix/name-formatter.md` lives at `person/name/name-formatter.md`). If it is missing, say so up front and migrate the nearest real document only after the user confirms it is the intended one. Names may change in the move.
   - No source at all — the instruction is just a concept name ("Password Credentials"): search `docs/`, `GLOSSARY.md` and `~/Projects/canonical-go` for the term, say in one line that nothing exists, then interview from scratch. Don't infer fields from the name; propose a minimal set and let the round cut it. A field the user adds mid-round ("also add a Backup Email property") gets its own Type, Required, Owned and Description call and joins the draft before round two.
3. Interview in rounds: numbered questions, each with a ➡️ recommendation, closing "Reply 'yes' to accept all, or name the numbers you'd change." A bare "yes" accepts that round. Two rounds is the working shape: round one settles folder, name, description, fields (including owned vs referenced links) and identity; round two settles representation, operations, references/hints and the glossary entry. Then show the finished document and write only after approval. The second round is where the user catches design they never asked for (operations, a representation, an extra field), which is cheaper than a rewrite.
   - In a plain terminal, use plain numbered questions and recommendations without literal bold markers; indent the full Markdown draft for review. A bare "yes" to a design round accepts the design, not a draft the user has not seen.
   - Pre-approval ("yes, and approve") means write without another confirmation, but still show the full document in the same reply. Fill only the parts the user never saw by mirroring the sibling documents, and say in the report which parts you filled in.
   - If your displayed draft arrives truncated or mangled — the message itself cut off mid-document — do not write it. Write the design confirmed in the questions and open the reply by saying the draft was garbled.
   - A concept that mirrors an already-approved sibling (Passkey after the key pairs, API key after Username Password) can settle in one round that also carries references, hints and the glossary entry; this user answers "yes for rest" to that. The draft still precedes the write.

## Conventions that hold across docs

- Every model document has `## Shape` immediately after the description. The first entry is `- **Kind:**` with exactly `canonical-primitive`, `canonical-struct`, or `canonical-entity` as its value. For primitives only, follow it with `- **Form:** scalar` or `- **Form:** enumeration`. This format overrides the generic skill templates in this repo and is intended for code generation; Kind describes the model, not which skill was invoked.
- File names are lower-kebab even though AGENTS.md says snake_case (`day-of-week-collection.md`, `date-time-range.md`). An explicit user-confirmed nested path wins over the flat sibling default; use that exact path in incoming links and recalculate outgoing relative links.
- Title is singular Title Case: "Day of Week Collection", "Date Time Range".
- Entity identity is `[ID](/docs/id/id.md)` with capital ID, and is never repeated as a field.
- Keep `- All required fields must be present.` in `## Validation` even when nothing is required.
- List fields: Required yes, "May be empty" in the description, `each element unique (review: non-standard rule)` when duplicates are banned. No "at least 1 element" when empty is allowed.
- Operations have no `error` output; say "Fails if ..." in the description, mirroring `Parse` in `date-range.md`.
- Keep each source's operation set instead of harmonising across documents: Month Collection had `Contains`, the Day of Week, Hour of Day, Year and Year Quarter collections did not. Adding or dropping an operation for symmetry is an unrequested change.
- `## Notes` holds only `### References` (standards, sibling JSON) and `### Implementation hints`; every hint starts `All languages:`, `Go:` or `Java:`. Fold loose source notes into the description or hints instead of adding plain bullets under Notes.
- Cite the current revision of a standard, with its URL looked up when writing rather than remembered. A round approves the standard's name, not a URL you recall: NIST SP 800-63B is SP 800-63B-4 (2025) at `https://pages.nist.gov/800-63-4/sp800-63b.html`, not the older 800-63-3 page; WebAuthn is Level 3 (W3C Recommendation, 25 August 2026) at `https://www.w3.org/TR/webauthn-3/`, not Level 2.
- Glossary entry is `**Name**:`, one sentence, `_Avoid_: a, b, c`, inserted alphabetically (the file tail is append-ordered, so near-alphabetical insertion is fine).
- The entity interview asks, for every field whose type links to another entity or struct, whether the entity **owns** it (lifecycle and storage belong to this entity) or only **references** one that exists independently. Record the answer as `- **Owned:** yes`/`no` between `**Type:**` and `**Required:**`; struct-typed fields are owned, entity-typed ones referenced unless the concept is plainly part of the whole. Documents written before this rule lack the bullet: add it when the document is being designed anyway, not as a drive-by edit.
- Rules owned by a linked value stay in that value's document; don't restate them in every user doc.

## Entity, struct, or value

- Legacy docs label nearly everything "Entity"; that label is unreliable. Collections (Day of Week Collection, Hour of Day Collection) become entities with UUID identity.
- Ranges (Date Range, Year Range, Date Time Range) become structs with no identity, even when the source says Entity.
- A fixed set of codes with fixed member metadata can be an enumeration even when the source type is a struct and the user invoked the entity skill. A list of those values is a separate identity-less Sequence struct when order and repetitions matter, not a named Collection entity. Confirm emptiness, order, repetitions, length limits, and any representation; inherit element validation via the linked type. See `references/enumerations-and-sequences.md`.
- A natural key (Age's Name) is not the identity: use `[ID]`, keep Name required, and state uniqueness as a data-set fact in a hint.
- Rename when the bare noun is ambiguous in the concept tree: Age → Historical Age, keeping "Age" free for elapsed time. But the name is the user's call: `Carrier` was proposed as Mobile Carrier and came back as bare `Carrier`, with the ambiguity handled by the glossary's `_Avoid_` instead. Propose the rename in the round, then take their answer.
- A name that pairs an acronym with a noun ("Personal Identifier (PIN) Code") is a naming question, not a shape question. Offer the expansions in the round ("PIN Code" vs the long form "Personal Identification Number"); when the user picks the long form, the title and file are the expansion (`personal-identification-number.md`) and the acronym plus the redundant spellings go in `_Avoid_` (precedent: Uniform Resource Identifier, avoiding URI). Don't keep both in the title, and drop a trailing noun the expansion already carries ("Number Code").
- Decide by shape, not by the legacy name or label. A set that gains and loses members is a Collection entity (`Month Range` was one: its own description said "a set of months", so it became `month-collection.md`, and "month range" went into its `_Avoid_`). A closed span of two boundaries is a Range struct. An open span is a struct with optional ends (`year-range.md`).
- When name and shape disagree, put it to the user as options (rename to match the shape / keep the name / reshape the concept), recommend the shape-consistent one, and add the old name to `_Avoid_` so it stops spreading.
- The invoked skill is not evidence of shape either. `canonical-struct` was invoked for `month-range`, `year-collection` and `year-quarter-collection`, and each settled as an entity once the mismatch was stated as a one-line option in Q1 ("Entity with `[ID]`, matching the other collections; the alternative is a struct with a single list field"). State it, recommend it, move on; do not re-interview the shape every batch.

## Code assignments and reference data

- A bare code string is a scalar value. An assignment that carries metadata (such as the name of the facility it was assigned to) may be an entity with `[ID]`; the external code stays a required field. Decide the scope and confirm the entity shape in the interview, rather than inferring it from a previously unresolved link.
- Separate the issuing authority from the source of the redistributable JSON. Cite both in References; record the snapshot date or revision, coverage, and exclusions. A partial snapshot is not a validity whitelist unless the user explicitly wants membership validation.
- Audit the source before proposing counts: use its documented assignment column, filter to the agreed scope, and check malformed values, missing names, and duplicate keys. Do not silently normalize a code or choose a winner among conflicting rows. Generate sorted sibling JSON deterministically and read it back against the same source; verify all incoming and outgoing links. If reference rows have no IDs, assign and persist an ID when first creating the entity, not on each load.
- See `references/reference-data-imports.md` for the tested IATA/ICAO and Commonwealth Sport examples, the Wikipedia revision parsing rules, and the scope of directory-stub removal.

### Credential entities and their algorithm catalogues

- The key-pair credentials (Secure Shell, Pretty Good Privacy) come as a package: the entity with `[ID]`, the algorithm catalogue entry it references (`Owned: no`), and a sibling JSON of the common algorithms with fixed UUID v4 rows. "Follow same rules as for the SSH entity" means repeat the whole package, not just the prose. Single-secret credentials (Username Password, Personal Identification Number, Passkey, Application Programming Interface Key) stay one document: no catalogue entity, no JSON, and no algorithm field unless the user asks for one.
- Token families (Access Token, Bearer Token, Refresh Token) repeat their shared fields in each document rather than behind a shared `Token` struct: this library has no inheritance, and a wrapper struct buys nothing for code generation. Only Access Token adds Scopes. "Find the common properties for each of these" asks you to name that repeated set, not to factor it into one doc.
- X.509 Certificate stores the PEM block plus URL, Description and Labels only. Subject, Issuer, serial number and validity already live inside the certificate; separate fields would duplicate data that can drift. The certificate is public information — the private key paired with it is the secret.
- Key pairs validate the public half only (a one-line regex, or prose armour rules with `(review: non-standard rule)` when multi-line) and never regex the private half. Two cross-field rules carry the design: the algorithm matches the key material, and the public key is the one derived from the private key.
- Algorithm entities keep Code as a required field (the natural key, not the identity) beside an optional Name and Description. SSH's Code is the key-type token; OpenPGP's is the IANA numeric identifier — check the `one of:` list against the IANA registry and the RFC, not memory.
- `references/credential-entities.md` holds the field sets, the JSON row checks, and the challenge-data/struct pair.

### Biometric entities

- Fingerprint and faceprint are the same document written twice: `docs/biometric/fingerprint.md` titled "Biometric Fingerprint" and `docs/biometric/faceprint.md` titled "Biometric Faceprint". The prefix stays in the title and drops from the file name — the opposite of the `credential/` long-file-name convention, so decide the title-to-file mapping in the round rather than assuming.
- Both take the same four fields: Template (string, required, `length >= 1` and no regex — the stored template is opaque and its format belongs to the matcher, even though ISO/IEC 19794 describes interchange), Person (`[Person](/docs/person/person.md)`, `Owned: no`, optional — a template can exist before it is bound to a person), Description, and Labels (`Owned: no`).
- References are the ISO/IEC 19794 parts: Part 2 finger minutiae `https://www.iso.org/standard/50864.html` and Part 5 face image data `https://www.iso.org/standard/50867.html`. Both get the same two hints: the template is sensitive biometric data, never log it; keep it opaque.
- Glossary order is case-insensitive, so Faceprint sorts before Fingerprint; both sit before Body Measurement.
- `references/biometric-entities.md` carries the field blocks, the ownership calls and the glossary wording.

### Building out a link a previous pass deferred

- "Create both unresolved documents as entities" means: reuse the exact paths already linked from the parent doc (here `docs/specifications/iata/airport-code.md`, `docs/specifications/icao/location-indicator.md`), not new folder names. Read the parent's link targets first and echo them back in Q1.
- Presentation and operations were settled and omitted in the earlier pass: don't re-open them. Ask about fields, identity, snapshot scope and glossary in one round, then show both full drafts and get approval.
- When the user extends the domain ("add this as an optional property to `docs/location/country/country.md`"), an additive optional field is not a breaking change: say so, show the field block, and keep the existing fields and `## Validation` untouched. On an entity whose field list is also its discriminator (Country: "At least one field must be present"), a new optional field is still additive. A field added after the document is written still gets its own ownership call: a one-question round is enough, recommending `Owned: yes` when the data is the entity's own (a credential's challenge questions) and `no` when it is a reference to a record with its own life (the credential's Backup Email).
- Re-locate the parent before patching it. A concurrent writer moves docs into concept folders mid-session (`docs/location/country.md` became `docs/location/country/country.md`, and `docs/location/airport.md` became `docs/location/airport/airport.md`); patching the old path creates a second divergent file.

### Wikipedia list pages as the data source

- A list article is an acceptable snapshot when the authority's own register is paid or non-redistributable (ICAO Doc 7910, IATA coding databases). Pair it with the authority's site in References and label the JSON a snapshot, not a register or a validation whitelist.
- Cite the pinned revision (`https://en.wikipedia.org/w/index.php?title=<Page>&oldid=<id>`), not the live page, so the count can be re-derived. The 1353774329 revision of List of Commonwealth Sport country codes yielded 74 current CGAs for `^[A-Z]{3}$` codes and `code`/`name` rows.
- Parse the extracted markdown (its cache path is printed by `web_extract`) rather than the live HTML: split on the section heading, take the table rows with `^\| ([A-Z]{3}) \| ([^|]+) \|`, and take the label of the first non-image link in the cell. Flag images are `![`-prefixed links, and endnote links (`#endnote_N`) plus trailing second links (`[Swaziland](…/Swaziland_at_…) (now [Eswatini](…))`) break a naive `\[(.+?)\]\(` match — assert exactly one primary label per row instead of assuming one link.
- Keep the source's primary label verbatim even when it looks outdated (`SWZ` → `Swaziland`) and record the newer name in a hint, rather than silently substituting `Eswatini`. Same rule as the IATA/ICAO batch: never normalize a code or pick a winner between conflicting rows.
- Verify before writing: total rows, unique codes, regex full match, name length and `name == name.strip()`, plus two spot checks (`ENG` → England, one known oddity). Re-run the projection on later loads instead of trusting the printed total.

## Range documents

- Every range gets an ISO 8601 interval in `## Representation` and a `Parse` operation: `<start>/<end>`, with `..` for an open end only when ends may be missing. The user accepted this for all six ranges in one batch; do not skip it because the legacy doc had no written form.
- Ends are required in `date-time-range`, `time-range`, `quarter-range` and `year-quarter-range`; optional in `year-range` (a historical period can be open-ended).
- Build the interval regex from the component's own regex: copy the sibling's pattern, strip its `^`/`$`, join the two with `/`. Never retype the component pattern from memory — the fraction, leap-second and offset groups are easy to lose.
- Ordering follows the component: instant for Date Time and Time (place both on one day, apply each offset, never wrap), ISO number for Quarter, Month, Day of Week, and Year Quarter's `Compare` for year quarters.
- Every closed range carries `Start and End equal means the range is a single <unit> (review: non-standard rule)`.
- "Does not wrap" is description text with a link to the wider span (quarter → year quarter range; time or day → date time range), not a validation rule.
- Representation is strict about case (`Q`, `T`, `Z` uppercase) even when the component's `Parse` reads lowercase ("in any case, e.g. `q1/q4`"). Keep that split and mirror it in the description; do not loosen the regex to accept `2026-q2`.
- Wrap is a property of collections, not of ranges. `Add Range` wraps for repeating units (hours past midnight, days past Sunday, months past December) and fails for years and year quarters, which never repeat. Every `<unit> range` struct is closed and rejects a start after its end, pointing at the wider span that carries the year or date.
- Test the regex with `python3` against the doc's own valid and invalid examples before reporting, including a `..` or otherwise rejected case.

## Conditional and patterned documents

- A field whose type changes with a subtype ("Prefix Category for a Prefix Formatter, Suffix Category for a Suffix Formatter") becomes a discriminator field here: `Kind`, `one of: prefix, suffix`, with the Type line reading "List [Prefix Category](prefix-category.md) when Kind is prefix, List [Suffix Category](suffix-category.md) when Kind is suffix", plus a cross-field rule that Categories must match Kind. This library has no inheritance; never leave a field type dependent on a subtype doc that does not exist.
- A pattern is not a Representation unless it writes the whole value. Affix Formatter's `{prefix.abbr:Common}` omits Name, Description and Separator, so its grammar stays in the `Pattern` and `Parse Pattern` operation descriptions and the document has no `## Representation`.
- When the grammar is large (Name Formatter: placeholders, counts, controls, three regular expressions), split it into a separate Canonical Value document, link it from the field, and list it as missing instead of writing it in the same pass.
- Rename placeholders to match the new field names when the concept changes (`{first}` becomes `{given}`, `{last}` becomes `{family}`), and update any ported JSON in the same pass; the IDs stay fixed and only names, descriptions and patterns change.
- An operation may build a new entity (Email on a name formatter returns a new formatter with a fresh ID); that is acceptable and needs no separate factory concept.

## Legacy stubs

- Several legacy docs are copy-paste stubs: Business, Appliance and Appliance Part all describe the ID as "the unique identifier of the country", and Name is `<= 100` in the field but `<= 20` in `## Validation`. Take the field's own bound, say in the round that the validation line contradicts it, and keep the document to the stub's real fields instead of inventing a model.
- A stub field with no `optional:` marker is still a decision: put Required to the user rather than inferring it (Model on Appliance became optional).
- A tiny stub can grow later; say so in the report (Business has no contact fields, Appliance has no Parts) rather than adding fields nobody asked for.

## Sources that are code, not documents

- The user sometimes points at a Go file or package instead of a markdown doc (`z_idiomatic/phone/cellular/band.go`, `.../duplex.go`, `z_idiomatic/phone/number/north-american-numbering-plan.go`, `z_idiomatic/phone/carrier/`, which held only `type Carrier interface{}`). Read the struct's fields and accessor methods: accessors are aliases, not fields (NANP's `Npa`/`AreaCode`/`Nxx`/`LineNumber`/`Last4Digits` all return existing fields).
- An empty package is not a source. Say so, interview the concept from scratch, and never invent fields from the name alone.
- A fixed value set in Go (`DuplexModes{FDD, TDD, SDL, SDO}`) becomes a sibling JSON data file. When the user asks for entity plus ID plus JSON from code: mint a fresh UUID v4 per row, keep the source's order, and check `uuid.UUID(...).version == 4` and `variant == uuid.RFC_4122`. Correct obvious source bugs (SDL was written `FMSD` / "Frequency Modulation Supplemental Downlink") and name the correction in the report.
- Rename misleading fields in the port when the Go type reveals the meaning: `UplinkSpeed`/`DownlinkSpeed` were `UpperLowerRange` frequencies, so they became Uplink/Downlink Frequency Ranges. State the rename in the round; do not carry a wrong name silently.
- Deleting code is not deleting markdown: remove only the named file, leave sibling files unless the folder was requested explicitly, and report dangling imports (`z_idiomatic/phone/phone.go` still imported the carrier package by a path that never matched).
- `references/go-source-migration.md` records these cases and the JSON-minting checks.

## Reorganizing into concept folders

- A concept that outgrows one document gets a folder named after the concept: `docs/location/country.md` → `docs/location/country/country.md`, then `country-subdivision.md` joins it; likewise `geographic-coordinate/`, `url/`, `phone/cellular/`, `phone/carrier/`. Keep the file's own name when moving it.
- When asked to rename a concept directory, inventory it, check that the destination does not exist, and move the directory as a unit. Keep document and data filenames unchanged unless asked. Relative sibling links (`country.md`, `duplex-mode.json`) keep resolving because the files move together.
- Rewrite every root-anchored reference to the moved document across `docs/`: `search_files` for the escaped old path first (`location/url\.md`), then patch each hit. A newly written document usually has no inbound links, so "no references" is a normal and common result.
- Run the link audit after every move. Pre-existing missing targets should stay exactly as they were; if the count grows, the move broke a link.
- When the instruction is a bare folder path with no `.md`, inventory the folder and ask which document it means if more than one concept lives there.

### Moving a family of documents into a subfolder

- "Move the affix*, prefix* and suffix* into an affix directory" means the whole glob, data files included: `affix-formatter.md`, `prefix.md`, `prefix-category.md`, `prefix.json`, `prefix-category.json`, and the suffix equivalents into `docs/person/affix/`. Glob the folder, list the matches, and move them together so relative sibling links (`prefix-category.md`, `prefix.json`) keep resolving. Plain `mv -n` leaves the working tree as ` D` old paths plus `??` new ones, matching the repo's other moves; `git mv` would stage them.
- Moving a second family into its own subfolder is a separate round with its own link pass. `name.md`, `name-category.md`, `name-category.json`, `name-formatter.md`, `name-formatter.json` went into `docs/person/name/`, and `categorized-name.md` followed on request because it belongs to the same concept even though its name doesn't match the glob — move what the user names, then offer the obvious remainder rather than silently adding it.
- Links crossing the new boundary break in both directions, and only the audit finds them. Documents left behind need the folder prefix (`person.md`: `[Names](categorized-name.md)` → `[Names](name/categorized-name.md)`); a document that moves needs `../` for what it used to reach (`name/name.md`: `affix/prefix.md` → `../affix/prefix.md`). Inside a moved set, keep the bare sibling link — do not rewrite `name.md` to `name/name.md` for a file that moved with it.
- A doc that moved into `name/` while still linking `affix/...` is the failure to expect: after the first move `name.md` linked `affix/prefix.md` and resolved; after the second move the same text resolved against `docs/person/name/` and the audit reported four missing targets. Fix the links after each move instead of batching the moves and auditing once.
- Enumerate every link in the folder after a move with one Python pass (`re.findall(r'\]\((?!https?://|#)([^)]+)\)', text)` resolved against the file's parent) rather than eyeballing the diffs; the audit script alone names the broken target but not every file that needs the fix.
- After any `cd` inside the terminal session, relative paths in `search_files` and `patch` resolve against that cwd. A patch call with `docs/person/name.md` then landed at `.../docs/person/docs/person/name.md` and failed. Use absolute paths for repo edits, or `cd` back to the repo root first.

### Renaming a concept document

- A rename ("rename password-credential to Username Password") touches the file, the H1 and the glossary slot. Pre-check inbound links first: `grep -rn 'password-credential' docs GLOSSARY.md`; a document from the current uncommitted batch usually has none, and "no references" is the expected, reportable result.
- Move with plain `mv` while the concept folder is untracked (`?? docs/credential/`): `git mv` refuses untracked paths, and this repo's moves are unstaged anyway. Re-derive the lower-kebab file from the new title (`password-credential.md` → `username-password.md`).
- Patch the H1 only; description, fields and Notes stay byte-identical. An uncommitted rename has no compatibility cost — say so if breaking changes come up.
- Glossary takes two patches: delete the old entry (heading, description and `_Avoid_` lines, plus the trailing blank), then insert the renamed entry at its new alphabetical slot (`URL` → `Username Password` → `Voltage`). The old name joins the new `_Avoid_` so it stops spreading.
- Verify: `grep -rn '<old-file-name>' docs GLOSSARY.md` returns nothing (the old concept name may remain only inside `_Avoid_`), `check_links.py` output is unchanged, and the glossary has exactly one `**<New Name>**:` heading.

### Bulk edits across many documents

- Recording the model kind touched all 98 model docs at once; a repo-wide change like that is one scripted edit plus a byte-exact verification, never 98 hand edits. See `references/shape-kind-migration.md` for the Kind/Form format and the failing checks.
- Classify by the `- **Kind:**` bullet, not by heading signature: since the shape-kind migration every model doc has `## Shape`, so "`## Shape` → primitive" reports all 98 docs as primitive. Read `- **Kind:**` into a `{path: kind}` map once and look targets up in it. The old heading rule (`## Shape` → primitive, `## Identity`/`## Fields` → entity, `## Fields` alone → struct) only worked before that migration and still fits only docs with no Kind bullet. Stop on any document that matches none of them instead of guessing.
- Per file, define exactly one `(old, new)` pair, assert `text.count(old) == 1`, then hand the whole plan to a single `mode='patch'` V4A patch built in Python. Then re-read every file and assert it equals `original.replace(old, new, 1)` — byte-exact, so a concurrent writer or a stray edit surfaces immediately.
- Record the skill's `scripts/check_links.py` output (full path relative to `~/Projects/avatar-home/.agents/skills/canonical-entities-docs/`, repo root as its argument) before the edit and compare afterwards; identical output is the proof the bulk edit broke no links, and also that pre-existing missing targets stayed put.

### Ownership bullet sweep

- The `- **Owned:**` bullet belongs between `**Type:**` and `**Required:**` for every field whose type links to another entity or struct: struct target → `Owned: yes`; entity target → `Owned: no` unless the concept is plainly part of the whole. One bullet per field even when the Type line carries two discriminator links (Affix Formatter's Categories). A field with only primitive links (Description, URL, Date, Date Time, Time, Digit, a planned Name Formatter Pattern) gets no bullet.
- The skill's "add it when the document is being designed anyway, not as a drive-by edit" caution yields to an explicit user request ("update the entities with the new ownership information"): then sweep the whole set, scripted, after one round. The round asks scope (entity docs only vs struct docs too; recommend entities only — the rule is the entity interview's), the struct-yes/entity-no defaults, the composition carve-outs, and the unwritten-target calls.
- Composition carve-outs in this repo: Person.Names and Person.Dates (Categorized Name / Categorized Date), Person.Email Addresses, Person.Mailing Addresses, and Categorized Name.Name are `Owned: yes`. Everything else entity-typed is `no` — Labels (shared taxonomy, even on Label Group and Person), Country/Subdivision, spec-registry entries (ISO 3166, ISO 639, HL7, OMB, CDC, ONS, IEEE 260.1, UCUM, NIST, UK W&M, IATA/ICAO codes), Sex, Ethnicity, Language, the Category entities, Name Prefixes/Suffixes, Meeting persons, Cellular Band countries.
- A missing target still gets a decision from its planned kind: Cellular Band's Uplink/Downlink point at a not-yet-written Frequency Range → `yes` (ranges are structs); Name Formatter Pattern is planned as a Canonical Value → no bullet. Pre-existing missing targets stay in the audit output.
- Worked numbers from the 2026-12-07 sweep and the inventory script: `references/ownership-backfill.md`.

## Migrating and removing the source

1. Write `<output folder>/<concept>/<name>.md`.
2. Add the glossary entry.
3. If a sibling JSON is ported, copy it and reference it the way `date-category.md` does (References line plus a "load from the JSON" hint).
4. Verify the replacement and glossary before deleting the source. If an outgoing link is intentionally deferred, confirm it is one of the approved missing targets.
5. Remove only the confirmed source paths in `canonical-go`, as unstaged working-tree deletions. For a directory request, inventory the actual contents (including untracked files), enumerate the files for approval, and recheck for changes immediately before deleting. Remove the directory with `rmdir` only after it is empty; leave neighboring packages untouched. Verify with `git status --short <paths>`: ` D` is unstaged and `D ` is staged.

## Concurrent writers

The user often has a second agent working in the same folder at the same time. It creates the same documents, adds glossary entries, and can replace a file you just wrote with a different design.

- Before writing, record `git status --short` and `ls -la` of the target folder (size and time). Untracked files appearing mid-task are that other writer, not you.
- After writing, re-read the file (or at least `ls -la`) and confirm your content is the one on disk. The patch tool's "modified since you last read" warning is this, not noise.
- If your write was replaced, STOP. Present both designs to the user (fields, cross-field rules, operations) and ask which stands. Rewriting in a loop turns it into a last-writer-wins race and leaves `GLOSSARY.md` saying the opposite of the document.
- Once the user picks a design, fix the pair in one pass: the document and its glossary entry must agree before you report.

## Verify before reporting

- Run the skill's own audit against the repo root: `python3 ~/Projects/avatar-home/.agents/skills/canonical-entities-docs/scripts/check_links.py .` (dangling links, LF endings, BOM). The repo has no `scripts/` directory, so `python3 scripts/check_links.py` fails with "can't open file"; the script takes the repo root as its optional argument and defaults to the current directory.
- Heading inventory: `grep -n '^#' <doc>`. Check the order and that every section appears exactly once — a duplicated `## Operations` is a real failure mode of long single-call writes.
- Every field block reads Type, Required, Description, Validation in that order (Type, Owned, Required, Description, Validation when the type links to another entity or struct), and every `List` field has a plural name.
- No leftovers from drafting: `grep -n 'Placeholder\|TODO\|Verification\|^```' <doc>` should print nothing.
- Read `git diff GLOSSARY.md` and inspect the hunk, not just the entry. A patch anchored on a neighbouring entry's `_Avoid_` line has rewritten that neighbour's words before.
- Test any new regex against valid and invalid examples taken from the doc.
- `ls` the files you created and removed (a missing path is the expected output for a deletion).
- Report only paths confirmed by a command; do not echo names from earlier turns without re-checking.

## Committing

- Never commit unless asked. A batch usually ends with "git command and write commit notes for me to approve": produce the commands and the message text, run neither, and wait for the pick.
- When the user does say to add ("git add and git commit, create the commit message and let me approve"), staging is fine and the commit still waits: `git add docs` — scoped, not `-A`, when only docs changed — then report `git diff --cached --shortstat` and present the message. Run the commit only after they pick.
- Message style comes from AGENTS.md: short, lowercase, listing what was added by folder (`add measurement/angle, measurement/area`). No `Co-Authored-By`, model names or "generated with" lines. The repo's examples never list `GLOSSARY.md`, so keep it out of the message.
- For a large batch offer two shapes: a folder-level subject with the document names in a second `-m`, and a single subject of `folder/name` pairs. Recommend the folder-level one; a pair list for a 25-document batch runs to roughly 600 characters.
- Commands are `git add docs` then `git commit -m "<subject>" -m "<body>"`. Stage the scoped path (`docs`, or the exact files) rather than `-A`: `-A` also stages the concurrent writer's untracked documents, so one commit bundles both workstreams unless the user splits it.
- Report `git status --short` and `git diff --stat` from that turn's run, not from earlier output.

## Pitfalls

- Inventing a target path. A write once went to `/home/example/...` with invented content and failed on permissions; if the path is not on disk, stop and resolve it. Check that `resolved_path` in each `write_file` result starts with the repo root before treating the write as done.
- Deleting anything the user did not point at: only the named file, plus its ported JSON.
- Claiming a deletion you did not perform; check `git status` in canonical-go and say what it actually shows.
- Hand-typing a whole document into one write call corrupts it in ways the eye misses: a duplicated `## Operations`, a stray closing fence, a `## Verification` placeholder, a field bullet out of order, a dropped operation. Write it, then run the heading inventory before telling the user it exists.
- Showing a draft in chat by retyping it instead of pasting the file's own text: a retyped draft once printed mangled (duplicated bullets, no operations) and the user approved that broken text by mistake. Paste what you are about to write.
- Question numbering: a round once carried two questions labelled "2" (name and folder), and the answer "q2: long form" had to be disambiguated. Number every question exactly once; when a late question needs a slot, renumber the rest or refer to it by name, never by a reused number.
- Glossary patch anchors: include only the next entry's `**Name**:` heading in `old_string`, never the previous entry's `_Avoid_` line; that line once lost `UOM` (Mass Unit) to a careless anchor. Always read the returned diff.
- Glossary order is case-insensitive alphabetical: `HL7 Language` before `Hour of Day`, `Quarter Collection` before `Quarter Range`. Insert between the two neighbours, then `grep -n '^\*\*<Name>' GLOSSARY.md` for exactly one hit.
- "Insert between the two neighbours" assumes that block is sorted. The file tail is append-ordered, so anchoring on the next `**Name**:` heading can land inside an unsorted run: X.509 Certificate went between Year Quarter Collection and Year Quarter Range and had to be moved before Year (X sorts before Y, but the Y entries are not themselves in order). Compute the sort key, read the actual neighbours, and re-read the file after inserting.
- Name-clash checks need data files as well as documents: "Quarter" is also a 28-pound mass unit inside `specifications/uk/uk-weights-and-measures-act-1985.json`. Name the homonym when it exists, then let the user keep the concept name.
- Counting `- **Owned:**` lines: the literal line is `- **Owned:** yes`, so the grep pattern must carry the closing `**` (`grep -rh -- '- \*\*Owned:\*\* yes' docs | wc -l`). `grep 'Owned: yes'` matches nothing and prints a confident 0.
- Shell: a pattern containing backticks must be single-quoted (`grep -n '^#' ...`), or bash fails with "unexpected EOF while looking for matching ```". A mistyped `cd` prints "No such file or directory" — confirm with `ls` on the real path before concluding a repo vanished.
- Stray bullets inside operations: a hand-typed block once carried `- **Inputs note:** none`. Run `grep -n '^- \*\*' <doc>` and keep only Type, Required, Description, Validation, Inputs and Outputs.
- The closing report is where inventions surface: one summary misnamed the new files and the glossary entry in the same paragraph. Build the list from `ls`, `grep` and `git status` output, state it once, and never narrate a self-correction inside the report.
- A tool call with the wrong path and missing `old_string`/`new_string` fails harmlessly but costs a turn; re-read the target, retry once, then confirm with `git status` instead of assuming either outcome.
- The invented-path failure recurs: a write went to `/home/hermes/workspace/...` because the path was composed from memory rather than copied from `ls`/`find` output in the same turn. Build the absolute path from a command's printed result and confirm `resolved_path` starts with `/home/bbabb/Projects/canonical-entities` before trusting the write.
- Glossary insertion: a V4A hunk that only repeats an existing entry is refused ("no changes" / "hunk not found"). Insert with `mode='replace'`, `old_string` = the next entry's `**Name**:` heading plus its first description line, `new_string` = new entry + that same text; never touch the previous entry's `_Avoid_`.
- Expected-heading assertions written from memory fail on files a concurrent writer has restructured (Country gained `## Identity`; `### References` is a third-level heading there). Assert the section order you care about, and read the file's actual heading list first when adding a field to an existing doc.
- Rewriting approved notes while patching: once a round approves References and hints, paste those sentences verbatim. A follow-up patch reworded an approved hint and typed a wrong JSON link (`secure-shell-key-angleithm.json`) in the same edit; the byte diff and `check_links.py`, run after every link-touching patch rather than only after bulk sweeps, were what caught it.
- A round that proposes a struct-typed field without its `Owned: yes` line forces the write to add text nobody approved. Challenge Data's `Questions` was proposed bare, and the draft then had to gain the bullet from the repo rule and disclose it in the report. Put `Owned:` in every linked-field proposal, struct-typed ones included.

## Supporting files pointer for drafting failures

`references/write-integrity.md` collects the concrete corruption cases from this repo's migration batches and the checks that caught them.

## Supporting files

- `references/migration-cases.md` — per-document decisions and phrasings from the measurement/time migration batch.
- `references/go-source-migration.md` — Go-file and Go-package sources: field/alias reading, JSON minting, code deletion and dangling imports.
- `references/write-integrity.md` — corruption cases from long single-call writes, glossary collateral edits, and concurrent-writer clashes, with the checks that caught each.
- `references/enumerations-and-sequences.md` — fixed enumerations from legacy lookup tables, and ordered Sequence structs that reuse them.
- `references/shape-kind-migration.md` — the `## Shape` Kind/Form block for every model doc, and the scripted 98-document migration with its verification.
- `references/ownership-backfill.md` — the entity-wide `Owned: yes/no` bullet sweep: inventory script, field decisions, missing-target calls.
- `references/new-entity-no-source.md` — authoring an entity from a bare concept name: inventory checks, the two-round split, the Username Password field set.
- `references/credential-entities.md` — the credential family: password, PIN, SSH and PGP key pairs with their algorithm catalogues and sibling JSON, challenge data, passkey, API key, the Access/Bearer/Refresh token trio and the X.509 certificate.
- `references/biometric-entities.md` — the fingerprint/faceprint pair: field set, `Owned` calls, ISO/IEC 19794 references, glossary wording.
- `scripts/check_links.py` — link and encoding audit for `docs/`.
