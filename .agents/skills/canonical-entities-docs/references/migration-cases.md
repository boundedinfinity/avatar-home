# Measurement/time migration cases

Decisions taken while moving `canonical-go/domain-model/measurement/time/*.md` into
`canonical-entities/docs/measurement/time/`. Each source was deleted after the new doc
was approved, as an unstaged deletion in `canonical-go`.

| Source | Result | Type | Decisions |
| --- | --- | --- | --- |
| day-of-week-collection.md | day-of-week-collection.md | entity | ID + `Days`, required but may be empty and unique; ops Add Day, Add Range (wraps past Sunday), Before, After |
| hour-of-day-collection.md | hour-of-day-collection.md | entity | ID + `Hours`, ascending from midnight; description links Hour of Day Range for the gap/midnight contrast |
| hour-of-day-range.md | hour-of-day-range.md | entity | Kept `[ID]` because the entity skill was invoked before the closed-range convention settled; Start/End required; no representation |
| age.md | historical-age.md | entity | Renamed so "Age" stays free for elapsed time; natural key Name became a required field with uniqueness stated in hints; `age.json` ported and referenced like `date-category.md`; ops Get, Find, During |
| year.md | year.md | struct | One `Year` field (integer, unconstrained); representation `^-?(0|[1-9][0-9]*)$`; only operation Is Leap |
| year-range.md | year-range.md | struct | Both ends optional, ISO interval with `..`; ops Parse, Contains, Before, After, Overlaps |
| year-quarter.md | year-quarter.md | struct | `Year` + `Quarter`; representation `^-?(0|[1-9][0-9]*)-Q[1-4]$`; ops Parse (lowercase `q`) and Compare |
| year-quarter-range.md | year-quarter-range.md | struct | Closed ends; `2026-Q2/2028-Q1`; ordering by Year Quarter's Compare; five ops |
| datetime-range.md | date-time-range.md | struct | Renamed to match `date-time.md`; ISO interval of two Date Times; five ops; compares by instant |
| time-range.md | time-range.md | struct | `09:00:00-05:00/17:00:00-05:00`; documents the instant-vs-Time-equality difference near midnight; zero-value note dropped |
| quarter-range.md | quarter-range.md | struct | Closed ends; `Q1/Q4`; cross-year note repointed from Date Range to Year Quarter Range |
| month-range.md | month-collection.md | entity | Named a Range but modelled a set; renamed and `month range` added to `_Avoid_`; ops Add Month, Add Range (wraps past December), Contains, Before, After |
| year-collection.md | year-collection.md | entity | ID + `Years`; Add Range never wraps, a start after the end fails; long spans point at Year Range |
| year-quarter-collection.md | year-quarter-collection.md | entity | ID + `Year Quarters`; Add Range crosses Q4 to Q1 of the next year but never wraps backwards |

## Known divergence

`hour-of-day-range.md` is the only range written with an identity, because the entity skill was
invoked for it and the user approved that shape before the closed-range convention settled. The
other ranges are structs. If ranges are ever revised, flag this one rather than silently
converting it.

## Phrasings reused verbatim

- `each element unique (review: non-standard rule)` for lists that may not repeat.
- `End must be on or after Start (review: non-standard rule)`, and `Start and End equal means the range is a single hour/instant/quarter`.
- `Fails if the string doesn't match the format` in `Parse` descriptions.
- `not both ends .. , and the order of the years follows the cross-field rule (review: non-standard rule)` for open intervals.

## Things the source got wrong for this repo

- Almost every legacy file says **Entity**; ranges are structs here (`date-range.md`, `year-range.md`, `date-time-range.md`, `time-range.md` all have no identity).
- Legacy names can lie about the shape (`Month Range` was a set).
- Legacy notes about zero values ("an unset hour reads as 0", "a missing Time reads as 00:00:00Z") are Go artifacts; required fields cover presence, so drop them.
- A natural key is not an identity; the repo uses `[ID]` everywhere.
- Legacy free-form Notes become description text or `All languages:` hints, because `## Notes` only holds References and Implementation hints.
- "Unlike the other ranges, both ends are optional" was already false here: `date-range.md` also allows open ends. Check the claim against current siblings before copying it into a hint.
- Source links may name files that were renamed in the move (`datetime-range.md` → `date-time-range.md`); resolve every link against the current tree before writing it.
