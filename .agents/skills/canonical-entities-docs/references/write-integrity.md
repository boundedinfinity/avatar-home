# Write integrity: cases that bit, and the checks that caught them

Concrete failures from authoring the `measurement/time` documents one at a time.
Each was caught by a mechanical check, not by rereading the prose.

## 1. Long single-call writes corrupt themselves

A 60-line document typed into one `write_file` call came out with:

- two `## Operations` headings (the second held `Months`)
- an em dash where the approved text had `→`
- a missing operation (`After`)
- a throwaway line `**End of fields**`
- a stray closing fence and a `## Verification` placeholder section

Check:

```sh
grep -n '^#' docs/<concept>/<file>.md       # order + each section exactly once
grep -n 'Placeholder\|TODO\|Verification\|^```' docs/<concept>/<file>.md   # expect no output
```

Only the heading inventory catches a duplicated section; prose reading does not.

## 2. A retyped draft shown in chat

A review draft was retyped into chat instead of pasted from the file. It printed
with duplicated field bullets, a stray `**End of fields**` line, and no operations
at all; the user replied "approve" to that broken text. The file was then written
from the interview answers, and the mismatch was flagged in the reply.

Rule: paste the exact bytes you intend to write. Never retype a document for
approval.

## 2b. Placeholder sections after a mangled write

A first write of `quarter-collection.md` landed a placeholder `## Verification`
section, a `**Required:** no` line inside an operation, and the word "hour" in a
quarter document. Rewritten fresh rather than patched; the second write passed the
heading inventory and a `grep -n 'hour\|Verification'` that printed nothing.

## 3. Glossary collateral edits

Inserting an entry by anchoring on the previous entry's `_Avoid_` line:

```
old_string: "_Avoid_: weight unit, unit of measure, UOM\n\n**NIST Handbook 44**:"
new_string: "_Avoid_: weight unit, unit of measure, unit\n\n**Month**: ...\n\n**NIST Handbook 44**:"
```

The Mass Unit entry lost `UOM` and gained `unit`. Caught by reading the patch diff,
fixed with a one-line patch.

Rule: anchor on the next entry's heading only (`**NIST Handbook 44**: → entry + heading`),
and read `git diff GLOSSARY.md` before reporting.

## 4. Concurrent writer

A parallel session created `hour-of-day-collection.md`, `week.md`, `year.md` and
others while this one ran, and edited `GLOSSARY.md` between read and patch. It then
replaced `hour-of-day-range.md` (wrap design, approved) with its own no-wrap design
minutes after the write, while the glossary still said "wraps past midnight".

What worked: stop pushing. Show both designs, let the user choose (they kept
no-wrap), then rewrite only the glossary entry to match the document on disk.

Check before/after every write:

```sh
git status --short
ls -la --time-style=+%H:%M:%S docs/<concept>/
```

## 5. Verifying across repos

Deleting the `canonical-go` source is a different tree from the one you are
editing. Confirm absence with `ls <path>` (expect "No such file or directory"),
and never delete a sibling you were not asked about — the `.json` was in scope
once and out of scope on other documents.
