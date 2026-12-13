# Entity from a bare concept name: Password Credential

2026-12-07. The instruction was only `Password Credentials` with the `canonical-entity` skill: no legacy markdown, no Go package, no glossary term. `docs/`, `GLOSSARY.md` and `~/Projects/canonical-go` were searched and had nothing. Say that in one line and interview from scratch; do not keep hunting for a source or infer fields from the name.

## What the rounds settled

- Shape: one record, singular "Password Credential"; the user's plural went to `_Avoid_` with Login and Password. A set of credentials would have been a separate Collection entity.
- Folder: new `docs/credential/`, so a future API Key or token entity can join it. Alternatives offered: `person/` and `security/`.
- Identity: `[ID](/docs/id/id.md)`; a credential has no real-world unique code.
- Fields, in this order:

    Username — string, required, `length >= 1 and <= 254`
    Password — string, required, `length >= 1 and <= 1024`; kept a base type because it has no written form of its own
    Backup Email — [Email Address](/docs/address/email-address.md), optional, `Owned: no`
    URL — [URL](/docs/location/url/url.md), optional, primitive so no Owned bullet
    Description — [Description](/docs/util/description.md), optional, no bullet
    Labels — List [Label](/docs/label/label.md), optional, `Owned: no`

- The user extended the field list inside the approval reply ("q5: yes, and also add a Backup Email property"). Treat the addition as a new field question — Type, Required, Owned, Description — carried into round two; it is not a reason to redo round one.
- Round two also settled: no operations, no representation, NIST SP 800-63B-4 plus the OWASP Authentication Cheat Sheet in References, and three hints (never log Password; don't trim it, trim Username instead; length counts characters, not bytes). Glossary wording approved verbatim.
- Write order: the document, then the glossary entry between Partial Time and Person, anchored on `**Person**:` plus its first description line.

## Verification that ran

- `grep -n '^#'` — every section once, in order.
- `grep -n '^- \*\*'` — Type, Owned (only on the Email Address and Label fields), Required, Description, Validation.
- Single trailing LF via `tail -c 5 file | od -c`.
- `check_links.py` identical to the pre-write run: all five link targets existed, so no new missing links.
- `git status --short`: `M GLOSSARY.md`, `?? docs/credential/`.

## Reference pinning

The round named "NIST SP 800-63B" without a URL. The current revision is SP 800-63B-4 (2025, `https://pages.nist.gov/800-63-4/sp800-63b.html`); the 800-63-3 page is the older revision. Look the revision up when writing References and say in the draft note which revision was pinned.

## Second case: Personal Identification Number (PIN)

The same session's next instruction was `Personal Itentifier (PIN) Code` with `canonical-entity`. A typo in the concept phrase is not a design decision: say in one line that PIN expands to Personal Identification Number (or Identifier, if that was meant) and keep going.

- Shape went in Q1 as an explicit fork: A) an entity record with `[ID]`, Code, Description and Labels; B) a Canonical Value holding the numeric code, which would move to the canonical-primitive skill. A bare code is a scalar value; the user picked A.
- Name: the user answered "long form" to the abbreviation-vs-expansion question, so the title and file became `Personal Identification Number` / `personal-identification-number.md`, "Code" was dropped as redundant, and `_Avoid_` took PIN, PIN code, PIN number and passcode. Same folder as the password record, `docs/credential/`.
- Fields: Code — string, required, `matches ^[0-9]{4,12}$` (ISO 9564-1 allows 4 to 12 digits); Description — [Description](/docs/util/description.md), optional, no bullet; Labels — List [Label](/docs/label/label.md), optional, `Owned: no`. No owner or service field: a PIN record that needs to say what it unlocks gets that field by name, not by inference.
- References pinned by lookup, not recall: ISO 9564-1:2017 at `https://www.iso.org/standard/68669.html`. The iTeh preview PDF omits the body of section 8.1 (PIN length), so confirm the 4-12 bound against the PCI Information Supplement on ISO format-4 PIN blocks ("ISO standards permit this to be up to 12 digits") rather than quoting the standard's text.
- Regex tested before reporting: `1234`, `0123` (leading zero keeps its meaning) and `123456789012` valid; `123`, `1234567890123`, `123a` and empty invalid.
- Glossary entry went between Person and Quarter, anchored on `**Quarter**:` plus its first description line; `git status --short` showed `M GLOSSARY.md` and `?? docs/credential/`, and the link audit was unchanged with no missing linked documents.

## Later changes in the same session

- `password-credential.md` was renamed to `username-password.md`, titled **Username Password** (the user's wording, not "Username and Password"); description and fields stayed byte-identical, and the glossary entry moved from between Partial Time and Person to the URL → Username Password → Voltage slot with the old name added to `_Avoid_`. See "Renaming a concept document" in the skill.
- An optional Challenge Data field (`challenge-data.md`, `Owned: yes`, required no) was added between Password and Backup Email in a one-question ownership round: the credential's own second factor, against Backup Email's `Owned: no` reference.
