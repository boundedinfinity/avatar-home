---
name: wayfinder-next
description: Use when a wayfinder map is charted and its next decision should start — pick the next frontier ticket, claim it, and run it in a Herdr pane agent.
---

# wayfinder-next

One invocation starts one frontier ticket of a wayfinder map, worked by a Herdr-hosted `hermes` agent in its own delegation tab: visible to the user, and able to ask them questions in the pane.

This is the orchestration wrapper around `wayfinder`'s "Work through the map" mode. Same rules, started for you. To work a ticket in this session instead, use `wayfinder` directly.

## 1. Find the map and the ticket

Map: the URL or number the user gave; otherwise the open issue labelled `wayfinder:map`:

    gh issue list --label wayfinder:map --state open --json number,title

Ticket: the one the user named; otherwise the first frontier child, in map order:

    gh api --paginate repos/{owner}/{repo}/issues/<map>/sub_issues \
      --jq '.[] | select(.state=="open" and (.assignees|length)==0 and .issue_dependencies_summary.blocked_by==0) | "\(.number) \(.title)"'

Stop and say why when: no map is open; the frontier is empty (a charted map with fog left needs charting, not a ticket); or the named ticket is closed, blocked by an open ticket, or already assigned.

Read the ticket's body and labels — the `wayfinder:<type>` label names the procedure, the body never does. Read the map's Destination and Notes and skim Decisions so far.

## 2. Claim it

    gh issue edit <n> --add-assignee @me

The claim is the first write of the run. The pane agent shares your GitHub identity, so it does not claim again.

## 3. Open the pane

Follow `herdr-delegation` exactly: one delegation tab per effort, first agent in the tab's root pane, each later agent stacked below the newest, `--no-focus`, named `wf-<slug>`.

## 4. Brief the agent

Write the brief to a file; it must stand alone — the pane agent knows nothing about this conversation:

- The map URL and the ticket URL, each referred to by its name.
- The ticket type and what it means here: **grilling** — rounds of numbered questions to the human, each with a recommendation, then stop; **research** — a cited note on a `research/<slug>` branch, pushed, no PR; **prototype** — a prototype linked from the ticket as an asset; **task** — do the work and record what it produced.
- The ticket is already claimed; do not claim again.
- The resolution, in this order: post the answer as a comment, close the ticket, add the context pointer under the map's `## Decisions so far` (the name wraps the link), graduate whatever the answer makes specifiable out of `## Not yet specified`, and rule out — rather than resolve — anything that sits past the destination.
- The skills to load: `wayfinder` for the map rules, plus `grilling` and `domain-modeling` for a grilling round or `research` for research.
- "The human is watching this pane. Ask before assuming anything, and never answer your own questions."

## 5. Start it and report

    herdr agent prompt wf-<slug> "Read /tmp/wf-<slug>-brief.md and carry it out." --wait --timeout 120000

If it returns `blocked`, say which tab and pane holds the question and that the user should answer it there. Then stop unless the user asked you to supervise: the pane agent owns the ticket from here.

## 6. Supervise only when asked

Wait for `idle` or `done`, then verify rather than trust: the ticket is closed and the map gained its line (`gh issue view <n> --json state`, and the map body). If the agent stopped without recording, record its answer yourself from the ticket's comment — do not redo the decision. Then close the pane, and the tab once empty.

## Never

- Never start more than one ticket per invocation, even when several are unblocked.
- Never resolve the ticket's decision here and in the pane at once.
- Never answer the pane agent's questions for the user.
- Never pick a ticket that is assigned, blocked by an open ticket, or closed.
