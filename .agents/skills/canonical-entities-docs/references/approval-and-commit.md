# Approval and commit notes

Two places this repo's batches go wrong outside the documents themselves.

## 1. A draft the message cut short

Twice a review draft was truncated mid-message - once after the operation list
(`quarter-collection`) and once after the first implementation hint (`insurance`).
The user replied "approve" to what was on screen, so the file would have been
approved without its operations or hints ever being read.

Rules:

- Before reading "approve" as approval of a draft, reread your own last message.
  If it stops mid-document, say so at the top of the reply.
- Write the design the interview questions confirmed, not the fragment.
- Name the parts you supplied from the confirmed answers, so the user knows which
  sections they never saw: "because you pre-approved before round two, I filled the
  operations and hints by mirroring the sibling collections".
- Pre-approval ("yes, and approve") still needs the full document shown in the same
  reply. It removes the second confirmation, not the display.

## 2. Commit notes are a proposal

Batches end with "git command and write commit notes for me to approve".

- Print the commands and the message; run neither until told which one.
- Message style, from AGENTS.md: short, lowercase, listing what was added by folder
  (`add measurement/angle, measurement/area`). No `Co-Authored-By`, model names or
  "generated with" lines. The repo's own examples never list `GLOSSARY.md`.
- On a big batch offer two subjects: folder-level (names in a second `-m`) and one
  subject of `folder/name` pairs. Recommend the folder-level one - a 29-document
  pair list ran to about 600 characters.
- Commands: `git add -A` then `git commit -m "<subject>" -m "<body>"`.
- Say that `git add -A` stages the other writer's untracked documents too, and name
  the folders that came from the other workstream (`appliance/`, `business/`, the
  person formatters) so the user can split the commit if they want.
- Quote `git status --short` and `git diff --stat` from the current run, never from
  an earlier turn's output.
