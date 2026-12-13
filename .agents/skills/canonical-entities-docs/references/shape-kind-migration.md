# Recording the model kind

Every model document states what it is, for code generation, in `## Shape` immediately after the description. The user asked for this explicitly ("I'm planning on using this verbage for code generation later"), and it now covers every doc in `docs/`.

```markdown
# Digit

One numeral on a telephone keypad, with the mnemonic letters assigned to it, if any.

## Shape

- **Kind:** canonical-primitive
- **Form:** enumeration

## Representation
```

```markdown
# Label

A user-defined label that can be attached to an entity to categorize it.

## Shape

- **Kind:** canonical-entity

## Identity

[ID](/docs/id/id.md)

## Fields
```

- Kind values are exactly `canonical-primitive`, `canonical-struct`, `canonical-entity`. Form is `scalar` or `enumeration`, primitives only; entities and structs get no Form line.
- `## Shape` is the first section of every model doc, before `## Identity` and `## Fields`.
- Kind records what the document *is*, not which skill wrote it. Digit was interviewed with the entity skill and settled as an enumeration; it says `canonical-primitive`.
- Scalars and enumerations keep `## Representation` after the Shape block; nothing else moves.

## The bulk migration (98 docs)

Classification by heading signature, nothing hand-listed:

| headings present | Kind | count |
| --- | --- | --- |
| `## Shape` | canonical-primitive | 10 (9 scalar, 1 enumeration) |
| `## Identity` and `## Fields` | canonical-entity | 62 |
| `## Fields` only | canonical-struct | 26 |

Anything not matching one of those three stops the run — do not guess a kind for a doc with an unexpected shape.

Per file the plan is exactly one replacement:

- primitive: `## Shape\n\n<scalar|enumeration>` → `## Shape\n\n- **Kind:** canonical-primitive\n- **Form:** <form>`
- entity/struct: the first `## Identity` or `## Fields` heading → `## Shape\n\n- **Kind:** canonical-…\n\n` followed by that same heading

Apply as one V4A patch built in Python from a `{path: (raw_bytes, old, new, kind)}` plan (assert `raw.decode().count(old) == 1` first), rather than 98 `write_file` calls or a sed pass. One `mode='patch'` call reported 98 modified files.

Verification that catches collateral damage:

- Re-read each file and assert it equals `original.replace(old, new, 1)` — byte-exact, so any concurrent-writer edit or stray change fails loudly.
- Assert `## Shape` is the first heading and appears once per file, and that the Kind token matches the planned kind; assert Form is present exactly for primitives.
- Re-run `scripts/check_links.py` and compare with the output recorded before the edit; identical output means no link broke.
- `git diff --check` for whitespace damage.

## Naming detail

`Form` was chosen over a second `Shape` line to avoid the echo, and `Kind` over `model_kind` to stay readable in the docs. The user approved both in one round; keep them unless they say otherwise.

Report counts by kind from the verification run (`Counter`), not from the plan — a concurrent writer can add a document mid-task.
