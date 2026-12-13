# Biometric entities: fingerprint and faceprint

Two entities, one design, written together into a new `docs/biometric/` folder
rather than `docs/credential/` (the user accepted that recommendation: these are
stored biometric data, not issued credentials).

| Title | File | Reference |
| --- | --- | --- |
| Biometric Fingerprint | `docs/biometric/fingerprint.md` | ISO/IEC 19794-2:2011, Part 2: Finger minutiae data |
| Biometric Faceprint | `docs/biometric/faceprint.md` | ISO/IEC 19794-5:2011, Part 5: Face image data |

The title keeps the concept prefix; the file drops it.

## Field blocks (identical in both)

```markdown
### Template

- **Type:** string
- **Required:** yes
- **Description:** The stored template, as the matching system records it. Binary data is base64-encoded.
- **Validation:**
    - length >= 1

### Person

- **Type:** [Person](/docs/person/person.md)
- **Owned:** no
- **Required:** no
- **Description:** The person the biometric belongs to, if recorded.
- **Validation:** none

### Description

- **Type:** [Description](/docs/util/description.md)
- **Required:** no
- **Description:** A note about the template, e.g. which finger it records.
- **Validation:** none

### Labels

- **Type:** List [Label](/docs/label/label.md)
- **Owned:** no
- **Required:** no
- **Description:** Labels that categorize the biometric.
- **Validation:**
    - if present, at least 1 element
    - each element unique (review: non-standard rule)
```

The faceprint's Description line instead reads "e.g. when the face data was
recorded." Both Description lines are filled in the sibling pattern; the round
only fixed the shared fields, so say so in the report.

## Ownership calls

- Template and Description are base type / primitive: no `Owned` bullet.
- Person is entity-typed and optional: `Owned: no` — the Person record exists
  independently and a template may be stored before it is bound.
- Labels is `Owned: no` like every other Labels field in the repo.

No regex on the template: ISO/IEC 19794 describes interchange formats, but the
stored template here is whatever the matcher records, so the document keeps it
opaque and says so in a hint.

## References and hints

```markdown
- ISO/IEC 19794-2:2011, Biometric data interchange formats, Part 2: Finger minutiae data: https://www.iso.org/standard/50864.html
- ISO/IEC 19794-5:2011, Biometric data interchange formats, Part 5: Face image data: https://www.iso.org/standard/50867.html

- All languages: the template is sensitive biometric data; never log it.
- All languages: keep the template opaque — its internal format belongs to the matching system.
```

## Glossary entries

Inserted between Canonical Value and Body Measurement, Faceprint first because
the order is case-insensitive alphabetical:

```markdown
**Biometric Faceprint**:
A face's stored template, used to verify a person's identity.
_Avoid_: faceprint, face template, facial recognition, face scan

**Biometric Fingerprint**:
A fingerprint's stored template, used to verify a person's identity.
_Avoid_: fingerprint, fingerprint template, finger scan
```

## Verification run

- Heading order in both files: `## Shape`, `## Identity`, four `###` fields,
  `## Validation`, `## Notes` with References and Implementation hints.
- `grep -n '^- \*\*'` shows Owned only on Person and Labels.
- `check_links.py` output identical before and after; the Person link resolves.
- Both files end with a single LF; nested Validation bullets use 4 spaces.
