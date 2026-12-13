---
name: canonical-primitive
description: Interview the user and write the markdown document for a Canonical Primitive, a single value with no identity of its own (an id, a code, a token, or an enumeration). Use when the user wants to create, define, or specify a canonical primitive, identifier, code, or enumeration. Not for concepts made of several named fields.
---

# Canonical Primitive

A **Canonical Primitive** is a single value with no identity of its own that never changes and is equal to any other primitive with the same contents. It comes in one of two **shapes**:

- **scalar**: one base type with an exact format, e.g. Session Token (32 hex characters) or Currency Code (`USD`)
- **enumeration**: a fixed set of members, e.g. Temperature Unit or Payment Method

The **base types** are `string`, `integer`, `float`, and `bool`.

A **generated primitive** has a `## Generation` section (like Session Token): a new one can be created from nothing. A **supplied primitive** has none (like Currency Code): it always comes from outside.

Input is strict: anything not in the exact format is invalid. Normalizing input (e.g. accepting `usd` as `USD`) is never part of the definition; at most it is an Implementation hint.

This skill only writes markdown. It never writes implementation code.

## Before starting

1. Read the project's `AGENTS.md` / `CLAUDE.md` (if present) and follow its workflow wherever it says more than this skill.
2. Work out a recommended **output folder**: the location the project documents for these documents, otherwise the folder existing primitives are already in, otherwise `docs/canonical-primitives/`. Ask the user to confirm it as the first question of the first round; never write anywhere they haven't confirmed.
3. Read the project's `GLOSSARY.md` and list the existing primitives, so you can link to them, reuse their names, and spot clashes.
4. If the document already exists, follow **Editing an existing document** below instead of starting from scratch.

## The interview

Interview the user in **rounds** until every part of the document is settled. In each round, ask every question you can ask *now* without guessing at answers you haven't heard yet. Number each question and give your recommended answer, worded so that "yes" accepts it:

```
❓ **Q1** - **<question title>**: <question body>

➡️ <your recommended answer>

---

❓ **Q2** - ...
```

Wait for the answers, then ask the next round. Look facts up yourself (existing primitives, glossary terms, folders, the text of a cited standard); only put **decisions** to the user. Never assume an answer the user hasn't given.

Only use what is in the project's current files and what the user tells you. Don't read git history (`git log`, `git show`, old commits or deleted files), other branches, or other projects, and don't mention earlier or deleted versions of a document. If a document doesn't exist in the current files, treat it as new.

Work through these steps in order:

1. **Name and description.** The name is a singular Title Case phrase ("Temperature Unit"). The description is one paragraph. Warn if the name clashes with the glossary or an existing primitive.
2. **Shape.** scalar or enumeration.
3. **Folder.** Primitives are grouped by concept in lower kebab-case folders, and the file name is the name in lower kebab-case: `temperature/temperature-unit.md`. If it's clear which folder the primitive belongs in, recommend it. If it's ambiguous, ask.
4. **Representation.**
    - **Type**: the base type it's stored as.
    - **Format**: the exact written form, e.g. "32 lowercase hex characters".
    - **Validation**: rules written with the phrasings below. For an enumeration this is `one of: <member codes>`.

    One primitive has one format. A different format is a different primitive (e.g. a base64 "Session Token" would be its own primitive, separate from the hex one).
5. **Members** (enumeration only). Each member has a required **Code** (its exact written form, e.g. `celsius`), a description, and any extra properties (such as a symbol). Hand-picked sets go inline, one `### Member` each. Sets copied from a standard, or longer than about 20 entries, go in a `<name>.json` file next to the document, linked from `## Members`, with its source and version under References.
6. **Examples.** At least one valid and one invalid example. Each invalid example says why it fails.
7. **Generation.** Can a new primitive be created from nothing (e.g. random bytes)? If yes, describe how. If no, leave the section out; the primitive is supplied.
8. **Operations** (optional). For each: name, inputs, outputs, description, e.g. Currency Code's Minor Units.
9. **Notes.** References (standards, RFCs, links) and Implementation hints, each hint starting with the language name.
10. **Glossary entry.** A one- or two-sentence definition of what the primitive *is*, plus any words to avoid.
11. **Review.** Show the full document. Write it only once the user approves.

## Editing an existing document

Show the current document, ask which parts are changing, and interview only those parts, in the same rounds. Before the review, list every **breaking change**, i.e. one that makes previously valid primitives invalid: removing a member, changing a member's code, changing the type or format, or tightening validation. Ask the user to confirm each one.

## Validation phrasings

Use these phrasings so documents read the same and code generators can rely on them:

- `length >= N and <= M` (string length counts characters, not bytes)
- `>= N`, `<= M`
- `matches <regex>`
- `one of: A, B, C`

If a rule doesn't fit any of them, write it in plain words and add `(review: non-standard rule)` after it.

## Links

Write links from the project root (`[Temperature Unit](/docs/canonical-primitives/temperature/temperature-unit.md)`), except for documents in the same folder (`[Temperature Unit](temperature-unit.md)`).

If a linked primitive doesn't exist yet, still link to where it will live (ask where if it's unclear). Don't create it. At the end, list every missing primitive so the user can run `canonical-primitive` for each.

## Document layout

Sections in order. Leave out the ones that don't apply: `## Members` (enumeration only), `## Generation`, `## Operations`, and empty `## Notes` subsections. `## Examples` is always required.

### Scalar

```markdown
# Session Token

A random, unguessable token that identifies one session, written as 32 lowercase hex characters.

## Shape

scalar

## Representation

- **Type:** string
- **Format:** 16 random bytes as 32 lowercase hex characters, e.g. `9f86d081884c7d659a2feaa0c55ad015`
- **Validation:**
    - matches `^[0-9a-f]{32}$`

## Examples

- Valid: `9f86d081884c7d659a2feaa0c55ad015`
- Invalid: `9F86D081884C7D659A2FEAA0C55AD015` (uppercase)
- Invalid: `9f86d081` (too short)

## Generation

A new primitive is 16 bytes from a cryptographically secure random source, hex encoded.

## Notes

### References

- Randomness requirements for security, RFC 4086: https://www.rfc-editor.org/rfc/rfc4086

### Implementation hints

- Python: use `secrets.token_hex(16)`.
```

### Enumeration

```markdown
## Representation

- **Type:** string
- **Format:** the member's code
- **Validation:**
    - one of: celsius, fahrenheit

## Members

### Celsius

- **Code:** `celsius`
- **Description:** Degrees Celsius; water freezes at 0 °C at standard pressure.
- **Symbol:** °C

### Fahrenheit

- **Code:** `fahrenheit`
- **Description:** Degrees Fahrenheit; °F = °C × 9/5 + 32.
- **Symbol:** °F
```

or, for a data file:

```markdown
## Members

The members are in [currency-code.json](currency-code.json).
```

### Operations

```markdown
## Operations

### Minor Units

- **Inputs:** none
- **Outputs:** integer
- **Description:** Returns how many decimal places the currency uses, e.g. `USD` → 2, `JPY` → 0.
```

## Finishing

1. Write the document (and any data file) to `<output folder>/<concept>/<name>.md`.
2. Add the glossary entry to the project's `GLOSSARY.md`, creating the file if it's missing. Keep it free of implementation details.
3. List any missing linked primitives.
4. Stop. Don't commit; the user commits when ready.
