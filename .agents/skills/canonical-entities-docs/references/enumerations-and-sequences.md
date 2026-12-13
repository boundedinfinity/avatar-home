# Fixed enumerations and ordered sequences

## Read behavior, not just declarations

When migrating a fixed lookup from code, inspect the companion table, parser and error messages. If they disagree, show the conflict and ask whether to preserve legacy behavior or follow the cited standard. A symbol mentioned in an error message is not proof that the lookup supports it. Do not turn derived member metadata into caller-editable fields or add UUIDs just because the legacy declaration is a struct.

Digit is the worked example: `docs/phone/digit/digit.md` defines the ten telephone keypad numerals. Sibling `digit.json` holds `code` and `mnemonics`. The legacy table omitted `0` and `1`, assigned the wrong letters to `6` and `7`, and mentioned `+`, `#`, and `,` only in an error message. The approved ITU-T E.161 mapping uses `MNO` and `PQRS`, includes `0` and `1` with empty mnemonic lists, and excludes symbols. The canonical form is one ASCII numeral; `Parse` also accepts exactly one ASCII letter in either case. Test canonical representation separately from Parse acceptance (e.g. `q` is not a canonical code but parses to `7`; `23`, `#`, and whitespace fail). Verify member data for exact code coverage and each code's expected metadata, not only the total counts.

## Reuse rather than redefine

`docs/phone/digit/digit-sequence.md` is a separate struct with one required `Digits` field of type `List [Digit](digit.md)`. Required presence does not mean nonempty: this sequence allows an empty list, has no length limit, and preserves order, repeats and leading zeroes. Equality is the default field equality (same elements in the same order). It has no identity, string representation, or operations. Link to the existing value instead of rewriting its digit validation, and do not broaden a general sequence into a phone number.
