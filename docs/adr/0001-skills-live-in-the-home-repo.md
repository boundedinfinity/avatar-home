# Skills live in the Home Repo

Skills that were spread across my user folders now live in one place: `.agents/skills/` of this repo, with relative symlinks from `.claude/skills/` and `.hermes/skills/`. The canonical-* skills were moved here from `~/.config/agents/skills` and `~/.hermes/skills` and deleted there, and the user-level `domain-modeling` was uninstalled so the newer copy here is the only one.

Considered and rejected:

- Keep them in `~/.config/agents/skills` and symlink into the repo. That keeps every harness finding every skill, everywhere, but leaves two sources of truth and no history.
- Copy into each repo that needs them. That is the duplication the Home Repo exists to remove.

Consequences: a skill fires only when the agent runs from this repo. A session started directly inside canonical-entities or canonical-go does not see the canonical-* skills, so cross-repo work starts here. The `npx skills` installer copies into `.claude/skills/` by default, so every install needs its folders moved into `.agents/skills/` and re-symlinked; `bootstrap.md` records the step.
