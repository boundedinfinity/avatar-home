# avatar-home

My Home Repo: shared skills, rules that apply to all my repos, and pointers to those repos. Run the agent from here and work in a repo by its path.

## Skills

- Skills live in `.agents/skills/<name>/`, with relative symlinks from `.claude/skills/<name>` and `.hermes/skills/<name>`. Edit only the folder under `.agents/`. A new skill needs the folder and both symlinks.
- My own skills: `canonical-entity`, `canonical-primitive`, `canonical-struct`, `canonical-union` (interviews that write canonical-entities docs), `canonical-entities-docs` (that repo's conventions), `canonical-go` and `canonical-go-implementation` (the Go side).
- Installed skills come from `mattpocock/skills`. They're pinned in `skills-lock.json`, which the installer generates, so don't hand-edit it. `bootstrap.md` lists the install commands. Pick a flow with `ask-matt`.
- Some installed skills reference skills that aren't installed (`to-tickets`, `implement`, `triage`, `handoff`). Check `.agents/skills/` before invoking one.
- `wizard/template.sh`: never edit the library section above the `STAGES` marker.

## Git

- Commit messages are short and lowercase and list what changed by folder, e.g. `add measurement/angle, measurement/area`.
- Don't put any LLM or AI information in commit messages: no `Co-Authored-By` trailers, model names, or "generated with" lines.
- `hooks/commit-msg` enforces both rules. This repo and every repo below use it via `git config core.hooksPath ~/Projects/avatar-home/hooks` (local, uncommitted config). Run that in any newly cloned repo. Each repo's own AGENTS.md carries a copy of this section, so the rules hold when a repo is opened on its own.

## Other Repos

Clone missing repos beside this one, in `~/Projects`.

- canonical-entities (language-neutral Markdown specs of the canonical data model; the source of truth): ~/Projects/canonical-entities. Clone from git@github.com:boundedinfinity/canonical-entity.git if missing. Read its AGENTS.md first, and write docs with the canonical-* skills.
- canonical-go (Go implementation of the canonical-entities models: model, database, repository): ~/Projects/canonical-go. Clone from git@github.com:boundedinfinity/canonical-go.git if missing. Read its AGENTS.md and docs/adr first.
- avatar (personal management system in Go and NATS, restarted from scratch): ~/Projects/avatar. Clone from git@github.com:boundedinfinity/avatar.git if missing. Read its AGENTS.md first. It builds against sibling checkouts of canonical-go and go-commoner.
- go-commoner (general-purpose Go helpers): ~/Projects/go-commoner. Clone from git@github.com:boundedinfinity/go-commoner.git if missing. Read its AGENTS.md first, and check it for an existing helper before writing a new one.
