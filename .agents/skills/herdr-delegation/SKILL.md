---
name: herdr-delegation
description: Use when a skill says to spawn a subagent and the run should be visible or able to ask the user questions — run it as a Herdr-hosted Hermes agent instead of delegate_task.
---

# Delegating to a Herdr pane agent

`delegate_task` children are deliberately closed: no `clarify`, no visibility, one summary at the end. When the work may need a decision mid-run, run it as a real `hermes` process in a sibling Herdr pane instead. `hermes` is a recognised Herdr agent kind, so the pane reports `idle` / `working` / `blocked` / `done` and the parent drives it through the `herdr` CLI.

## Check you can

    test "${HERDR_ENV:-}" = 1 && command -v herdr

If either fails, you are not inside Herdr (or Herdr is unavailable). Fall back to `delegate_task` and say why.

## Procedure

1. **Make a pane.** Split the current pane, keep focus where it is, keep the working directory:

       herdr pane split --current --direction right --cwd "$PWD" --no-focus

   Read `.result.pane.pane_id` from the JSON. Split `down` instead when the pane is narrow or tall.

2. **Start an agent.** Name it after the ticket, `wf-<slug>` (names match `[a-z][a-z0-9_-]{0,31}`):

       herdr agent start wf-<slug> --kind hermes --pane <pane_id>

   For work that edits code, pass `--worktree` through: `... -- --worktree`. Preload skills the ticket needs with `--skills <a,b>` if it saves it guessing.

3. **Write the brief to a file**, not into the prompt string: ticket URL, why it matters, deliverable path and branch, what not to touch, and "ask me before assuming anything". Then:

       herdr agent prompt wf-<slug> "Read /tmp/wf-<slug>-brief.md and carry it out." --wait --timeout 120000

   A self-contained brief is the whole point; the pane agent knows nothing about this conversation.

4. **Watch the status.** `idle` or `done` means it is ready for input; `blocked` means a question or approval is sitting in the pane.

5. **When blocked, hand it to the human.** Say which pane has the question and stop that piece of work. Never answer it yourself: `herdr agent prompt` refuses while blocked (`agent_blocked`), which is the point. Wait for the user with

       herdr agent wait wf-<slug> --until idle --timeout 600000

   then continue from where the answer leaves it.

6. **Take the result as a file.** Require the agent to write its result to a path and reply with that path; read the file. Use `herdr agent read wf-<slug> --source recent-unwrapped --lines 120` only to see what it is doing, not as the deliverable. Both processes share the filesystem, so a file is the reliable hand-off.

7. **Record, then clean up.** Post the resolution where it belongs, then close the pane you created:

       herdr pane close <pane_id>

   The prompt response carries the agent's session id (`agent_session.value`); resume later with `hermes --resume <id>`.

## Rules

- One pane per ticket, named after it. The ticket's claim (assignee) still applies; the pane agent does not re-claim.
- The parent orchestrates; it does not stand in for the human in a HITL exchange.
- Keep focus: `--no-focus` everywhere, and never close a pane you did not create.
- Each pane agent is a full Hermes session with its own tools and token spend. Fan out only as far as the effort allows.
- Genuinely AFK work nobody needs to watch — a one-line lookup, a format check — is cheaper with `delegate_task`. Say which you chose and why.
