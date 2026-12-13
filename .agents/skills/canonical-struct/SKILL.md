---
name: canonical-struct
description: Interview the user and write the markdown document for a Canonical Struct, a concept made of several named fields with no identity of its own (an address, a date range, a temperature, a line item). Use when the user wants to create, define, or specify a canonical struct, record, or struct-like type.
---

# Canonical Struct

A **Canonical Struct** is a concept made up of several named fields, with no identity of its own, such as a record or struct in code. Its fields can change independently. Unless its document says otherwise, two structs are equal when all their fields are equal. Each struct is described in its own language-neutral markdown document. Code models in any language are built from these documents.

A **Canonical Primitive** is a single value (an id, a code, a token, or an enumeration), written by the `canonical-primitive` skill. Structs use primitives as field types.

The **base types** are `string`, `integer`, `float`, and `bool`.

This skill only writes markdown. It never writes implementation code.

## Before starting

1. Read the project's `AGENTS.md` / `CLAUDE.md` (if present) and follow its workflow wherever it says more than this skill.
2. Work out a recommended **output folder**: the location the project documents for these documents, otherwise the folder existing structs are already in, otherwise `docs/canonical-structs/`. Ask the user to confirm it as the first question of the first round; never write anywhere they haven't confirmed.
3. Find the Canonical Primitives folder: the documented location, otherwise where existing primitives are. If neither exists, ask for it in the same first round, recommending `docs/canonical-primitives/`.
4. Read the project's `GLOSSARY.md` and list the existing structs and primitives, so you can link to them, reuse their names, and spot clashes.
5. If the document already exists, follow **Editing an existing document** below instead of starting from scratch.

## The interview

Interview the user in **rounds** until every part of the document is settled. In each round, ask every question you can ask *now* without guessing at answers you haven't heard yet. Number each question and give your recommended answer, worded so that "yes" accepts it:

```
❓ **Q1** - **<question title>**: <question body>

➡️ <your recommended answer>

---

❓ **Q2** - ...
```

Wait for the answers, then ask the next round. Look facts up yourself (existing structs and primitives, glossary terms, folders); only put **decisions** to the user. Never assume an answer the user hasn't given.

Only use what is in the project's current files and what the user tells you. Don't read git history (`git log`, `git show`, old commits or deleted files), other branches, or other projects, and don't mention earlier or deleted versions of a document. If a document doesn't exist in the current files, treat it as new.

Work through these steps in order:

1. **Name and description.** The name is a singular Title Case phrase ("Temperature", not "Temperatures"). The description is one paragraph. Warn if the name clashes with the glossary or an existing document.
2. **Folder.** Documents are grouped by concept in lower kebab-case folders, and the file name is the name in lower kebab-case: `weather/temperature.md`. If it's clear which folder it belongs in, recommend it. If it's ambiguous, ask.
3. **Fields.** For each field, ask:
    - **Name**: a Title Case phrase like the struct name ("Release Date"). A field whose type is a `List` has a plural name ("Tracks"). Every other field has a singular name.
    - **Type**: one of
        - a base type: `string`, `integer`, `float`, `bool`
        - `List <type>`
        - a link to a Canonical Primitive or another Canonical Struct
    - **Required**: yes or no. Always stated, never implied.
    - **Description**: one or two sentences.
    - **Validation**: rules written with the phrasings below.
4. **Cross-field rules.** Rules that involve more than one field ("End must be after Start"). Field rules never appear here.
5. **Equality.** Recommend the default: equal when all fields are equal. If the user wants otherwise (e.g. "equal when Amount and Unit are equal, ignoring Measured At"), record it in `## Equality`. Leave that section out when the default applies.
6. **Representation** (optional). Only if the struct has a standard single-string written form (e.g. `21.5 °C`): its **Format** and **Validation**, as for a primitive. Input is strict: anything not in the exact format is invalid.
7. **Operations** (optional). For each: name, inputs, outputs, description, e.g. Temperature's Convert.
8. **Notes.** References (standards, links) and Implementation hints, each hint starting with the language name.
9. **Glossary entry.** A one- or two-sentence definition of what the concept *is*, plus any words to avoid.
10. **Review.** Show the full document. Write it only once the user approves.

## Editing an existing document

Show the current document, ask which parts are changing, and interview only those parts, in the same rounds. Before the review, list every **breaking change**: removing a field, changing a field's type, making an optional field required, tightening validation, adding a cross-field rule, changing equality, or changing the representation's format. Ask the user to confirm each one.

## Validation phrasings

Use these phrasings so documents read the same and code generators can rely on them:

- `length >= N and <= M` (string length counts characters, not bytes)
- `>= N`, `<= M`
- `if present, at least N elements`
- `each element: <rule>`
- `matches <regex>`
- `one of: A, B, C`

If a rule doesn't fit any of them, write it in plain words and add `(review: non-standard rule)` after it. Don't write "call the validation on X": a linked type's own validation is always applied.

## Links

Write links from the project root (`[Temperature Unit](/docs/canonical-primitives/temperature/temperature-unit.md)`), except for documents in the same folder (`[Reading](reading.md)`).

If a linked document doesn't exist yet, still link to where it will live (ask where if it's unclear). Don't create it. At the end, list every missing document and the skill to run for each (`canonical-struct` or `canonical-primitive`).

## Document layout

Sections in order. Leave out `## Equality` when the default applies, `## Representation` and `## Operations` when there are none, and `## Notes` and its subsections when they're empty. Keep `## Validation` even when there are no cross-field rules. Structs have no examples.

```markdown
# Temperature

How hot or cold something is, as an amount in a [Temperature Unit](/docs/canonical-primitives/temperature/temperature-unit.md).

## Fields

### Amount

- **Type:** float
- **Required:** yes
- **Description:** How hot or cold, in the given unit.

### Unit

- **Type:** [Temperature Unit](/docs/canonical-primitives/temperature/temperature-unit.md)
- **Required:** yes
- **Description:** The unit the amount is measured in.

### Measured At

- **Type:** string
- **Required:** no
- **Description:** Where the temperature was taken, e.g. "kitchen".
- **Validation:**
    - length >= 1 and <= 50

## Validation

- All required fields must be present.

## Equality

Equal when Amount and Unit are equal; Measured At is ignored.

## Representation

- **Format:** the amount, one space, then the unit's symbol, e.g. `21.5 °C`
- **Validation:**
    - matches `^-?[0-9]+(\.[0-9]+)? °[CF]$`

## Operations

### Convert

- **Inputs:** [Temperature Unit](/docs/canonical-primitives/temperature/temperature-unit.md)
- **Outputs:** [Temperature](temperature.md)
- **Description:** Returns the same temperature in the given unit.

## Notes

### References

- <standard or link>

### Implementation hints

- <language>: <hint>
```

## Finishing

1. Write the document to `<output folder>/<concept>/<name>.md`.
2. Add the glossary entry to the project's `GLOSSARY.md`, creating the file if it's missing. Keep it free of implementation details.
3. List any missing linked documents and the skill to run for each.
4. Stop. Don't commit; the user commits when ready.
