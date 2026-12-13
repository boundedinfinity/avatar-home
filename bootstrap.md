# Bootstrap

How this Home Repo was set up. I'm using the [Home Repo](https://www.aihero.dev/the-home-repo-pattern) system.

## Skills

Installed from `mattpocock/skills` at the commit recorded in `skills-lock.json`:

    cd ~/Projects/avatar-home
    npx skills@latest add mattpocock/skills --skill=ask-matt --skill=grilling --skill=grill-with-docs \
      --skill=grill-me --skill=domain-modeling --skill=to-spec --skill=to-tickets \
      --skill=implement --skill=implement-spec --skill=tdd --skill=code-review \
      --skill=prototype --skill=research --skill=retro --skill=wayfinder --skill=triage \
      --skill=diagnosing-bugs --skill=improve-codebase-architecture --skill=codebase-design \
      --skill=to-questionnaire --skill=teach --skill=wait-what --skill=writing-for-agents \
      --skill=setup-matt-pocock-skills

The installer copies into `.claude/skills/`. Move each new folder to `.agents/skills/<name>/` and symlink it back into `.claude/skills/` and `.hermes/skills/`; that is the layout this repo keeps.

## Harness

    hermes skills trust ~/Projects/avatar-home

Hermes loads `<repo>/.agents/skills` and `<repo>/.hermes/skills` once the repo is trusted. `CLAUDE.md` is a one-line pointer to `AGENTS.md` for Claude Code.

## Git hook

    git config core.hooksPath ~/Projects/avatar-home/hooks

Run that in every repo this Home Repo points at. It is local config, so it is not committed and does not travel with a clone.
