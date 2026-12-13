# Credential entities

Family created in `docs/credential/` on 2026-12-07; all are `canonical-entity` unless noted.

## The documents

- `username-password.md` — titled **Username Password** (renamed from Password Credential on request; the user's wording, not "Username and Password"). Username (1–254), Password (base string 1–1024, never a value doc), Challenge Data (`challenge-data.md`, Owned: yes, required no — the credential's own second factor), Backup Email (`[Email Address](/docs/address/email-address.md)`, Owned: no — a reference, the contrast case), URL, Description, Labels (Owned: no). Hints: never log the password; don't trim it but trim the username; lengths count characters.
- `personal-identification-number.md` — Code (`^[0-9]{4,12}$`, ISO 9564-1), Description, Labels. Title from the long-form answer; file `personal-identification-number.md`; "PIN" and "PIN number" in `_Avoid_`.
- `secure-shell-key-pair.md` + `secure-shell-key-algorithm.md` + `.json`
- `pretty-good-privacy-key-pair.md` + `pretty-good-privacy-key-algorithm.md` + `.json`
- `challenge-data.md` + `challenge-question.md` (canonical-struct)
- `passkey.md`
- `application-programming-interface-key.md`

## Key pair shape (SSH and PGP alike)

Fields, in order: Algorithm, Public Key, Private Key, Description, Labels.

- Algorithm: link to the algorithm entity, `Owned: no`, required yes.
- Public Key / Private Key: base strings, required yes.
- Labels: `Owned: no`. The Description primitive gets no bullet.
- Cross-field rules: the algorithm matches the key material; the public key is the one derived from the private key. Both `(review: non-standard rule)`.
- Validation: the SSH public key uses the one-line OpenSSH regex `^(ssh-[a-z0-9-]+|ecdsa-sha2-nistp(256|384|521)|sk-[a-z0-9-]+@openssh\.com) [A-Za-z0-9+/]+={0,2}( .+)?$`. PGP armour is multi-line, so both PGP keys get prose rules ("starts with `-----BEGIN PGP PUBLIC KEY BLOCK-----` and ends with …"), not a regex. Private keys are never regex-validated.
- PGP records the primary key's algorithm only; subkeys with other algorithms are out of scope — say so in the field description.
- Hints: never log the private half; keep the armour block exactly as written, line breaks included.

## Algorithm catalogue entity

- `Code` (string, required, the natural key and still a field), `Name` (optional, 1–50), `Description` (optional). Identity stays `[ID]`.
- SSH Code = the key-type token (the public key regex's alternation, anchored alone).
- OpenPGP Code = the IANA algorithm identifier as a string, `one of: 1, 2, 3, 16, 17, 18, 19, 22, 25, 26, 27, 28` — verified against https://www.iana.org/assignments/openpgp (RFC 9580 §9.1), never recalled.
- References: the defining RFCs (4253, 5656, 8709 for SSH; 9580 for OpenPGP) and, for PGP, the IANA registry as the authoritative list.

## Sibling JSON, added after the documents

Rows are `{ "id", "code", "name", "description" }`, sorted by code, "the most common" algorithms — a curated snapshot, not a register. Mint a fixed UUID v4 per row once (the `prefix.json` / `name-category.json` pattern), and validate every row against the document's own rules before writing:

- code full-matches the Code regex or belongs to the `one of` list;
- name 1–50, description 1–250 and trimmed;
- `uuid.UUID(id).version == 4` and `variant == uuid.RFC_4122`;
- codes unique and sorted.

Write with `json.dumps(..., indent=4) + "\n"` and read the file back.

Then patch the document; this edits an approved doc, so everything else stays untouched:

- References: `- [<name>.json](<name>.json): the most common …, each with a fixed ID, code, name and description.`
- Hints: `- All languages: load the … from [<name>.json](<name>.json) rather than hard-coding them.` and `- All languages: the IDs in [<name>.json](<name>.json) never change, so a reference stays valid.`

This mirrors `prefix.md` and `name-category.md`.

Sets used: SSH — ssh-ed25519, ssh-rsa, ecdsa-sha2-nistp256/384/521. OpenPGP — 1 RSA, 19 ECDSA, 22 EdDSA, 25 X25519, 27 Ed25519 (code values are the registry numbers, not tokens).

## Challenge data

- `challenge-data.md`: Questions (List [Challenge Question], `Owned: yes`, required yes, may be empty, each element unique), Description, Labels (`Owned: no`); cross-field rule that no two pairs share the same question text.
- `challenge-question.md` (struct): Question (1–200), Answer (1–100), both required; the answer is a secret, compared ignoring case and surrounding whitespace; OWASP Forgot Password Cheat Sheet in References.
- The pair is a struct because it has no identity of its own. The list field is named after its head noun (`Questions`), as `Names` and `Dates` are.

## Passkey

- `passkey.md`: URL ([URL](/docs/location/url/url.md), required yes — its host is the relying party ID), Username (1–254, required no; a discoverable passkey may have none), Credential ID (required yes, base64url without padding, `^[A-Za-z0-9_-]+$`, 1–1024 characters), Private Key (required yes, opaque base string, e.g. a COSE key export), Description, Labels (`Owned: no`).
- The user chose the client-side record (site, credential ID, private key) over the server-side public-key credential, and deliberately left out an algorithm field: the private key blob already carries it, so no companion algorithm entity and no JSON.
- References: W3C, Web Authentication Level 3 (Recommendation, 25 August 2026) https://www.w3.org/TR/webauthn-3/ and https://fidoalliance.org/passkeys/. Hints: the private key is a secret; the relying party ID is the host of URL, and a passkey for one host cannot sign in to another.
- WebAuthn Level 3 is the current REC (Level 2 was 2021), and credential IDs are opaque bytes written as base64url — both are look-ups, not memory.

## API key

- `application-programming-interface-key.md`: Key (base string, required yes, 1–1024, opaque — no format regex because API key formats vary too widely), URL ([URL](/docs/location/url/url.md), required no), Description, Labels (`Owned: no`). No expiry field, no algorithm entity, no JSON.
- The user chose one record per key value over a key-ID-plus-secret pair (AWS style) — ask, don't infer it from the name.
- Title and file are the long form ("Application Programming Interface Key"), as with Secure Shell and Pretty Good Privacy; `_Avoid_: API key, API token, access key, bearer token`.
- References: OWASP API Security Top 10, API2:2023 Broken Authentication. Hints: the key is a secret; it is a bearer credential, so rotate it when it may have leaked.
- Field descriptions the round did not spell out (Description, Labels) follow the sibling pattern, and the report names them as filled in.

## Mirroring an approved sibling

- "Follow same rules as for the SSH entity" means the same package: field names and order, the referenced algorithm entity, and the sibling JSON with the same row shape. State that reading in the round.
- Long-form names: `Secure Shell Key Pair` (not SSH Key Pair) and `Pretty Good Privacy Key Pair` (not PGP Key Pair); the acronyms go in `_Avoid_` and the file carries the long form, as with Uniform Resource Identifier.

## Token records (Access, Bearer, Refresh)

Three documents written in one batch: `access-token.md`, `bearer-token.md`, `refresh-token.md`, titled Access Token, Bearer Token, Refresh Token. The request's "Refreash Token" was read as Refresh and said so in the reply; treat such misspellings as obvious.

Shared fields, in order, repeated in all three (no shared struct, no JSON):

- Value — base string, required yes, `length >= 1` — the token string as issued.
- Issued At — [Date Time](/docs/measurement/time/date-time.md), required no.
- Expires At — [Date Time](/docs/measurement/time/date-time.md), required no — "stops being valid, if it expires".
- URL — [URL](/docs/location/url/url.md), required no.
- Description, Labels (`Owned: no`).
- Every doc carries `If both are present, Expires At must be after Issued At (review: non-standard rule)`.

Access Token alone adds Scopes (List string, required no, if present at least 1 element, each element 1–100), placed after Expires At.

References: RFC 6750 (Bearer Token Usage) in all three; RFC 6749 (OAuth 2.0) additionally on Access and Refresh. Hints in all three: the token is a secret, never log it; a bearer token can be used by anyone holding it.

Glossary slots: Access Token is the first entry, directly under the empty `## Language` heading (before Affix Formatter); Bearer Token before Biometric Faceprint; Refresh Token before Secure Shell Key Algorithm. The one-sentence definitions were composed at write time (the round fixed only the `_Avoid_` lists) and named in the report. Note the `_Avoid_` overlap with Application Programming Interface Key ("API token, access key, bearer token"): acceptable per entry, but mention it if the user cares.

## X.509 certificate

`x509-certificate.md`, titled "X.509 Certificate" — the dot stays in the title and drops from the file name.

- Certificate — base string, required yes, PEM; prose rule "starts with `-----BEGIN CERTIFICATE-----` and ends with `-----END CERTIFICATE-----` (review: non-standard rule)" because the block is multi-line.
- URL — [URL](/docs/location/url/url.md), required no; Description; Labels (`Owned: no`).
- Minimal set by choice: subject, issuer, serial number and validity are parsed from the certificate, so they stay out. Offer queryable Not Before / Not After ([Date Time]) only if the user asks for expiry tracking.
- References: RFC 5280. Hints: the certificate is public, the private key is the secret; PEM is base64 DER wrapped in the BEGIN/END lines, so parse the block instead of comparing text.
- Glossary sorts before Year and after Week; the first insert landed inside the Year block (see the SKILL.md pitfall on append-ordered blocks).
