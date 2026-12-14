# The Home Repo holds no implementation

`avatar-home` holds what an agent reads to manage the work: the skills, the standards index, the tracker conventions, and the small tooling that keeps those documents consistent. It holds no implementation — no application code, no module file (`go.mod`, `package.json`, `Cargo.toml`), no vendored source, no build output. Anything that ships is built in the repository that owns it, and this repo points at that repository.

The test is whether it ships to someone. A spec or a diagram is documentation even when it is checked in beside code. A script that runs while an agent works — `hooks/commit-msg`, the scripts a skill invokes, `wizard/template.sh` — is tooling for the documents, and lives here because the documents do. A program a person installs, or a library another repository imports, lives in its own repository with its own `AGENTS.md`, its own tracker and its own releases.

This is why the repo has no `go.mod` even now that both `canonical-go` and `avatar` take `go-commoner` from a published tag: a go-commoner helper belongs in go-commoner, and a module file here would only make this repo buildable, which invites code into it.

Considered and rejected:

- **Give the Home Repo a module so it can carry Go helpers shared across repos.** That is `go-commoner`'s job. A second home for helpers means two places to look and two release processes.
- **Move the hook, the wizard template and the skill scripts into a separate tools repository.** They exist only to serve these documents; splitting them turns every skills change into a change in two repositories with two trackers.
- **Allow "small" implementations here — a helper that queries issues, say.** No test separates small from large, and the first one sets the precedent for the next.

Consequences: a session that wants to try a change cannot try it here; it must go to the repository that owns the code, which means a clone or a worktree there. One-off scripts get written in scratch directories instead of here, and some of them are lost. That loss is the trade: a Home Repo that stays readable, and never has a second copy of something that already lives somewhere else.
