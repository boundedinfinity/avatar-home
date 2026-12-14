# avatar-home

My Home Repo: shared skills, rules that apply to all my repos, and pointers to those repos. Run the agent from here and work in a repo by its path. Clone it from git@github.com:boundedinfinity/avatar-home.git to ~/Projects/avatar-home if missing.

## How the repos fit together

The canonical data model is the root of everything. Write it once in `canonical-model`, implement it in `canonical-go`, then build programs on that.

- **canonical-model**: the domain model. Language-neutral Markdown specs, and the source of truth for every model. Entities, values and unions are defined here and nowhere else.
- **canonical-go**: the Go implementation of that model. Never invents model rules; when a spec changes, the code follows.
- **avatar**: the end program, built on canonical-go. Its own specs live in `design/specs/`.
- **go-commoner**: general-purpose Go helpers shared by canonical-go and avatar. Both take it from its published tag, never from a sibling path; it tags every push and bumps its patch level per change, so a consumer that needs a new helper waits for the tag and then bumps its `require`. Check it before writing a new helper.

A change that crosses this chain starts from the model, and the spec is amended before the code that implements it.

## Skills

- Skills live in `.agents/skills/<name>/`, with relative symlinks from `.claude/skills/<name>` and `.hermes/skills/<name>`. Edit only the folder under `.agents/`. A new skill needs the folder and both symlinks.
- My own skills: `canonical-entity`, `canonical-primitive`, `canonical-struct`, `canonical-union` (interviews that write canonical-model docs), `canonical-entities-docs` (that repo's conventions), `canonical-go` and `canonical-go-implementation` (the Go side).
- Installed skills come from `mattpocock/skills`, pinned in `skills-lock.json`, which the installer generates, so don't hand-edit it. `bootstrap.md` records how this repo is bootstrapped. Pick a flow with `ask-matt`.
- `docs/skills.md` lists the 15 skills you invoke by name and when each one fits.
- The installer defaults to copying into `.claude/skills/`, which is wrong here: move each new folder to `.agents/skills/` and symlink it back into `.claude/skills/` and `.hermes/skills/`.
- `wizard/template.sh`: never edit the library section above the `STAGES` marker.

## Coding standards

Each repo's AGENTS.md holds the standards for its own code, and they win over anything here. `docs/coding-standards.md` is the index: which file to read for each repo and what is shared across all of them.

## Worktrees

Each repo is cloned once. Feature work gets its own worktree, so several agents can work in one repo at the same time:

    ~/.herdr/worktrees/<repo>/worktree-<name>

Never work directly on a child repo's master; branch or worktree first. SolidCraft is the exception, with its own in-repo `.worktrees/` convention described in its AGENTS.md.

## Issues

Issues live in the tracker of the repo they're about. Cross-repo design, research tasks and overall planning live in this Home Repo.

## Agent skills

### Issue tracker

Cross-repo work, research and planning go in this repo's GitHub Issues; single-repo issues go in that repo's tracker. See `docs/agents/issue-tracker.md`.

### Triage labels

The five canonical triage roles map one-to-one to label names. See `docs/agents/triage-labels.md`.

### Domain docs

The domain model and glossary live in canonical-model, not here. See `docs/agents/domain.md`.

### Delegation

When a skill says to spawn a subagent for a ticket, run it as a Herdr-hosted `hermes` agent following the `herdr-delegation` skill, not `delegate_task`, so the run sits in a pane in its own delegation tab and can ask questions. `delegate_task` stays for quick work nobody needs to watch.

## Docs in this repo

Management documents, not the model. The model stays in canonical-model. And no implementation: no application code, no module file, no build output — the test and the reasoning are in [ADR 0005](adr/0005-the-home-repo-holds-no-implementation.md).

- `docs/adr/`: decisions about how this setup works — where skills live, how the commit rule is enforced, where issues go, why no code lives here. Read before changing any of it.
- `docs/skills.md`: the 15 skills you invoke by name and when each fits.
- `docs/coding-standards.md`: an index pointing at each repo's own standards.
- `docs/agents/`: the tracker, triage-label and domain-doc conventions the engineering skills read.

## Git

- Commit messages are short and lowercase and list what changed by folder, e.g. `add measurement/angle, measurement/area`.
- Don't put any LLM or AI information in commit messages: no `Co-Authored-By` trailers, model names, or "generated with" lines.
- `hooks/commit-msg` enforces both rules. This repo and every repo below use it via `git config core.hooksPath ~/Projects/avatar-home/hooks` (local, uncommitted config). Run that in any newly cloned repo. Each repo's own AGENTS.md carries a copy of this section, so the rules hold when a repo is opened on its own.

## Other Repos

Clone missing repos beside this one, in `~/Projects`.

- canonical-model (language-neutral Markdown specs of the canonical data model; the source of truth): ~/Projects/canonical-model. Clone from git@github.com:boundedinfinity/canonical-model.git if missing. Read its AGENTS.md first, and write docs with the canonical-* skills.
- canonical-go (Go implementation of the canonical-model specs: model, database, repository): ~/Projects/canonical-go. Clone from git@github.com:boundedinfinity/canonical-go.git if missing. Read its AGENTS.md and docs/adr first.
- avatar (personal management system in Go and NATS, restarted from scratch; the end program): ~/Projects/avatar. Clone from git@github.com:boundedinfinity/avatar.git if missing. Read its AGENTS.md first. It builds against sibling checkouts of canonical-go and go-commoner.
- go-commoner (general-purpose Go helpers): ~/Projects/go-commoner. Clone from git@github.com:boundedinfinity/go-commoner.git if missing. Read its AGENTS.md first, and check it for an existing helper before writing a new one.
