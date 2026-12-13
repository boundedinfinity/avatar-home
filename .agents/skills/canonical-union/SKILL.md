---
name: canonical-union
description: Interview the user and write the markdown document for a Canonical Union, a value that is exactly one of several named variants, each holding a different type — a union type or tagged union, such as something that may be a driver's license or a passport. Use when the user wants to create, define, or specify a canonical union or tagged union. Not for concepts with all fields present at once.
---

# Canonical Union

A **Canonical Union** is a value that is exactly **one** of several named **variants**, each holding a different type. It is the canonical form of a union type or a tagged union: a driver's license *or* a passport, a username-and-password *or* a passkey. Exactly one variant is present at a time; every other variant is absent.

A union has **no identity of its own**. Two unions are equal when they select the same variant and that variant's value is equal. Its variants are chosen by a **discriminator** field, `Variant`, which names the selected variant.

A variant's value is one of the other three shapes — a Canonical Entity, a Canonical Struct, or a Canonical Primitive — held **either singly or as a `List`**. The variant's name is the **bare file name (without `.md`) of the type it holds**: a variant holding `passkey.md` is named `passkey`, and the discriminator carries that string. Variant names are unique within one union.

This skill only writes markdown. It never writes implementation code.

## Before starting

1. Read the project's `AGENTS.md` / `CLAUDE.md` (if present) and follow its workflow wherever it says more than this skill.
2. Work out a recommended **output folder**: the location the project documents for these documents, otherwise the folder existing unions are already in, otherwise the folder of the types being unioned, otherwise `docs/canonical-unions/`. Ask the user to confirm it as the first question of the first round; never write anywhere they haven't confirmed.
3. Read the project's `GLOSSARY.md` and list the existing entities, structs, primitives and unions, so you can link to them, reuse their names, and spot clashes. Note that union documents carry `- **Kind:** canonical-union` in their `## Shape`.
4. If the document already exists, follow **Editing an existing document** below instead of starting from scratch.

## The interview

Interview the user in **rounds** until every part of the document is settled. In each round, ask every question you can ask *now* without guessing at answers you haven't heard yet. Number each question and give your recommended answer, worded so that "yes" accepts it:

```
❓ **Q1** - **<question title>**: <question body>

➡️ <your recommended answer>

---

❓ **Q2** - ...
```

Wait for the answers, then ask the next round. Look facts up yourself (existing types and their file names, glossary terms, folders); only put **decisions** to the user. Never assume an answer the user hasn't given.

Only use what is in the project's current files and what the user tells you. Don't read git history (`git log`, `git show`, old commits or deleted files), other branches, or other projects, and don't mention earlier or deleted versions of a document. If a document doesn't exist in the current files, treat it as new.

Work through these steps in order:

1. **Name and description.** The name is a singular Title Case phrase ("Physical ID", not "Physical IDs"). The description is one paragraph saying what the union represents and, ideally, naming the variants. Warn if the name clashes with the glossary or an existing document.
2. **Folder.** Documents are grouped by concept in lower kebab-case folders, and the file name is the name in lower kebab-case: `identity/physical-id.md`. If it's clear which folder it belongs in, recommend it. If it's ambiguous, ask.
3. **Variants.** For each variant, ask:
    - **Target type**: which existing Canonical Entity, Struct or Primitive it holds. Read its file name; the variant **name** is that file name without `.md`. Never retype the name from memory — take it from the target's path. If the target doesn't exist yet, still link to where it will live and take the planned file name as the variant name.
    - **Single or `List`**: whether the variant holds one value or a `List` of them. A `List` variant must hold at least one element when present (an empty list is invalid, not "present").
    - **Required, per variant**: always `no`. A variant is present only when it is the selected one.
    - **Owned**: `no` when the target is a Canonical Entity (it exists independently); `yes` when the target is a Canonical Struct or Primitive (the union holds it). State it in the same round as the variant.
    - **Description**: says what the variant holds and that it is present only when `Variant` names it.
    List every variant already found in the tree so the user can choose the set; never invent a variant.
4. **Variant-name uniqueness.** Confirm no two variants share a name within this union. If they would (e.g. a `credential/digital/passkey` and a future `credential/biometric/passkey` both deriving `passkey`), stop and put the collision to the user: the discriminator carries the bare file name, so colliding types cannot both join one union. Do not silently qualify a name with its folder.
5. **Cross-field rules.** Recommend the one standing rule: **exactly one variant is present, and it matches `Variant`.** No other variant is present. This rule lives in the document's `## Validation` and is enforced by the generated `Validate()` — not only by the constructor — because decoding is a second entrance that can always carry a mismatched union in raw bytes (see step 6). An absent discriminator (no `Variant`, or a variant key present but `null`) is the "no variant present" case and must fail with the same rule. The match test must not presume `Variant` names a declared variant: an unknown value reaches this check too, so the failure message must read correctly whether the discriminator is a valid-but-wrong variant or a value outside the `one of:` list (e.g. "does not select X, which is present", never "names passport"). If the user wants an additional rule (e.g. at least two variants must be possible), record it; otherwise this is the whole `## Validation` beyond the required-fields line.
6. **Construction.** State, as a requirement of the shape, that a union is always in a coherent state: the discriminant and the value cannot disagree. How that is met depends on the language's type system, and the document should say so in its implementation hints:
    - **Go**: the union is an interface with a sealed marker method (an unexported method), and each variant is its own concrete type implementing it. The concrete type *is* the discriminant — there is no separate discriminator field to fall out of sync, so a mismatch is unrepresentable by construction, not merely rejected. The seal is compile-time and structural.
    - **TypeScript**: the idiom is a discriminated union of object types keyed by a literal discriminant — `type X = { variant: 'a'; a: A } | { variant: 'b'; b: B }` — so the `Variant` stays a real field rather than becoming a class hierarchy; a sealed marker would be unidiomatic and buys nothing TS checks. Because TS types are erased at runtime, `Validate()` is the *only* enforcement on decode, so the wire `variant` must be re-checked against the populated key every time.
    - **Languages without sum types or discriminated unions**: the union is a record with a `Variant` field plus one optional value per variant, built through one constructor that sets the discriminant and value together.
    In every form the `Validate()` decode guard from step 5 still runs, because decoding is a second entrance that can carry a mismatched union in raw bytes regardless of the typed API. Record the form under `## Notes` → `### Implementation hints` with the language prefix (`Go:`, `TypeScript:`).
7. **Examples.** Required. At least one valid example, and the four invalid examples below, each with the reason it fails. **When the union has more than a few variants, give one valid example per variant** — otherwise variants ship with no example and a test table only proves the count rule, never the per-variant decode. These are the assertions every implementation inherits; do not omit the invalid cases (especially the last two).
8. **Representation** (optional). Only if the union has a standard single-string or single-object written form the user wants fixed (e.g. a JSON object with a tag key). Describe its format and validation as for a primitive. Most unions have none; leave the section out.
    - **JSON wire form is always flat and fixed, whether or not `## Representation` is present.** Every field maps to a kebab-case key, and every variant is its own field, so a union writes as `{"variant":"passkey","passkey":{…}}` — the discriminator key `variant` is required, and each variant key is omitted when that variant is absent. Never nest the payload under a `value` key: the layout has no such field. An absent variant key and an explicit `null` payload mean the **same thing — no value** — so a union with exactly one populated key plus `null` others is one variant, not several.
    - **Decode map is keyed off the variant list, not a parallel struct.** In languages where an interface or generic value cannot unmarshal itself (Go), decode into a `map[string]json.RawMessage` and look each declared variant up **by its name from the single registry/list**, so the list of variant names has exactly one home. Do not hand-maintain a second wire struct or a name switch beside the registry: when the two lists drift, a legitimate new variant is reported as a confusing "no variant present" rather than recognized, and an unknown key is silently dropped instead of rejected. Adding a variant must be one entry in the registry, not an entry plus a struct field plus a switch arm.
    - **No `## Representation` ⇒ no text or SQL methods.** When the document has no `## Representation`, the type gets no `Parse`/`String`/`MarshalText`/`Valuer`/`Scanner`; persistence treats the union like a struct — the discriminator as a column and each variant as its own child table or reference column, per the project's SQL rules. A `## Representation` is what opts a union into a text form (and, with it, the text and SQL methods).
    - **DTO: entity variants are referenced, not copied.** A union whose variants are Canonical Entities gets its own `<name>-dto.go`: each variant is stored as an `id.ID` and resolved back through one resolver per entity variant (in Go, the shared `resolve.Resolver[K, T]`, one per variant in field order). A union whose variants are all Canonical Structs or Primitives needs no DTO — they are copied as-is (a struct/primitive has no identity to reference). A union with mixed variants gets a DTO, with the entity variants referenced and the struct/value variants copied as-is.
9. **Notes.** References (standards, links) and Implementation hints, each hint starting with the language name. The coherence hint from step 6 always goes here.
10. **Glossary entry.** A one- or two-sentence definition of what the union *is*, plus any words to avoid.
11. **Review.** Show the full document. Write it only once the user approves.

## Editing an existing document

Show the current document, ask which parts are changing, and interview only those parts, in the same rounds. Before the review, list every **breaking change**: removing a variant, renaming a variant (which changes the discriminator string and breaks stored data), changing a variant's target type or single/`List` shape, making a variant newly reachable, or tightening the cross-field rule. Ask the user to confirm each one.

## Validation phrasings

Use these phrasings so documents read the same and code generators can rely on them:

- `one of: <variant names>` — the discriminator's allowed values
- `length >= N and <= M` (string length counts characters, not bytes)
- `>= N`, `<= M`
- `if present, at least N elements`
- `each element: <rule>`
- `matches <regex>`

If a rule doesn't fit any of them, write it in plain words and add `(review: non-standard rule)` after it. Don't write "call the validation on X": a linked type's own validation is always applied.

## Links

Write links from the project root (`[Passkey](/docs/credential/digital/passkey.md)`), except for documents in the same folder (`[Passkey](passkey.md)`).

If a linked document doesn't exist yet, still link to where it will live (ask where if it's unclear). Don't create it. At the end, list every missing document and the skill to run for each (`canonical-entity`, `canonical-struct`, or `canonical-primitive`).

## Document layout

Sections in order. Leave out `## Representation` when there is none, and `## Notes` and its subsections when they're empty. Keep `## Validation` even when the only rule is the required-fields line. `## Examples` is always required. There is **no `## Identity`** section — a union has no identity.

The discriminator field is always named **`Variant`** (never `Kind`, which already means the shape kind in `## Shape`, and never `Type`, which is the field-type bullet). Each variant is its own `### Field` whose name is the Title Case form of the variant name, holding the target type.

```markdown
# Physical ID

A physical identification document that is exactly one of several kinds, such as a driver's license or a passport.

## Shape

- **Kind:** canonical-union

## Fields

### Variant

- **Type:** string
- **Required:** yes
- **Description:** Which variant the document is, written as the variant's name.
- **Validation:**
    - one of: driver-license, passport

### Driver License

- **Type:** [Driver License](driver-license.md)
- **Owned:** no
- **Required:** no
- **Description:** The driver's license, present only when Variant is driver-license.
- **Validation:** none

### Passport

- **Type:** [Passport](passport.md)
- **Owned:** no
- **Required:** no
- **Description:** The passport, present only when Variant is passport.
- **Validation:** none

## Validation

- All required fields must be present.
- Exactly one variant is present, and it matches Variant; every other variant is absent (review: non-standard rule).

## Examples

- Valid: `Variant` is `passport` and Passport is set, Driver License absent.
- Invalid: no variant present — either Variant names a variant but no variant field is filled, or the discriminator key is missing (a variant key present with `Variant` absent or `null` is the same case).
- Invalid: two variants present (both Driver License and Passport set).
- Invalid: Variant is `passport` while Driver License is set (discriminator and payload disagree).
- Invalid: Variant is `id-card`, which is not one of the declared variants.

## Notes

### Implementation hints

- All languages: a union is always in a coherent state; the discriminant and the value can never disagree. How that is guaranteed depends on the language (see the Go hint below for the interface form).
- All languages: decoding is a second entrance, so Validate still checks that exactly one variant is present and that it matches Variant on every decode; a typed constructor or sealed interface is an extra gate, not the only one.
- All languages: a List variant that is present must hold at least one element; an empty list is not a valid selection.
- All languages: the JSON form is flat — `{"variant":"passport","passport":{…}}` — with `variant` required and each absent variant's key omitted; there is no nested `value` key. An absent variant key and an explicit `null` payload both mean no value.
- Go: Physical ID is an interface with a sealed marker method (an unexported method); Driver License and Passport are concrete types implementing it, so the concrete type is the discriminant and a discriminator/payload mismatch cannot be built. Decode into a `map[string]json.RawMessage` and look each variant up by name from the one `Variants` registry — never a parallel wire struct or name switch — then dispatch to the variant's type; an unknown key is rejected, and UnmarshalJSON validates the decoded union and leaves the receiver untouched on error.
- TypeScript: a discriminated union of object types keyed by a literal `variant` field — `{ variant: 'passport'; passport: Passport } | { variant: 'driver-license'; driverLicense: DriverLicense }` — so the discriminant stays a field. TS types are erased at runtime, so `Validate()` is the only decode guard and must re-check `variant` against the populated key every time.
```

For a `List` variant, the Type line reads `List [Passkey](passkey.md)` and the Validation reads `- if present, at least 1 element`.

## Finishing

1. Write the document to `<output folder>/<concept>/<name>.md`.
2. Add the glossary entry to the project's `GLOSSARY.md`, creating the file if it's missing. Keep it free of implementation details.
3. List any missing linked documents and the skill to run for each.
4. Stop. Don't commit; the user commits when ready.
