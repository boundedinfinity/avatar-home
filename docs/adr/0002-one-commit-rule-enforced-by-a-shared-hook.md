# One commit rule, enforced by a shared hook

Every repo says the same thing about commits: short lowercase messages that list what changed by folder, and no LLM or AI credit of any kind. The rule is duplicated as a `## Git` section in each repo's `AGENTS.md`, because a repo opened on its own must carry its own rules, and it is enforced by one hook, `hooks/commit-msg` here, wired into each repo with `git config core.hooksPath ~/Projects/avatar-home/hooks`.

Considered and rejected:

- A skill that agents load and follow. An agent has to choose to load it; git runs a hook on every commit, from any harness.
- The rule only in this repo's `AGENTS.md`, scoped to the repos it lists. It stops working the moment a session starts in a child repo.
- A committed `.githooks/` in each repo. That makes the enforcement travel with a clone, but it is four copies of one script and each needs its own `core.hooksPath`.

Consequences: `core.hooksPath` is local config, so a fresh clone has no hook until that command runs; the AGENTS.md copy still applies, by convention rather than enforcement. `--no-verify` bypasses it, which is deliberate: a human's judgement beats a regex. The hook ignores tokens that look like paths, so a subject naming `.claude/skills` or `CLAUDE.md` passes.
