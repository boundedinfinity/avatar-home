# Skills the user drives

Fifteen of the skills in `.agents/skills/` set `disable-model-invocation: true`: the agent will not reach for them on its own, so you have to ask for one by name. This page says when each is the right one, in the order they appear on the main flow. The rest of the skills are model-invoked: most get pulled in by these flows, and the few worth asking for by name yourself are in the last section.

Ask `ask-matt` if you don't know which fits: it reads this set and routes.

## Main flow: idea → ship

| Skill | Use it when | It leaves behind |
| --- | --- | --- |
| `grill-with-docs` | You have an idea and you're working in a repo. Relentless interview in rounds that records what it learns as it goes. Start here for anything you intend to build. | `GLOSSARY.md` entries and ADRs, plus a plan you both agree on |
| `grill-me` | The same interview with no repo under it: a plan, a design, a piece of writing. It is stateless, so nothing is written down. | Nothing but the sharpened plan |
| `to-spec` | The grilling settled the decisions and the conversation holds them. No interview: it synthesizes what was already said. | A spec in the issue tracker |
| `to-tickets` | A spec or plan exists and needs splitting into tracer-bullet slices, each declaring what blocks it. | One ticket per slice, with blocking edges, in the tracker |
| `implement` | One ticket or one spec item, worked in its own context window. Drives `tdd` and closes with `code-review`. | Code, a commit, a review |
| `implement-spec` | The whole spec in one run, with implementer subagents across the ready tickets landing on one integration branch. | An integration branch and one review over it |
| `retro` | After a build, especially one that went sideways. Looks at the agent's environment, not the code. | Proposed changes to skills, standards and tooling |

## Before the main loop

| Skill | Use it when | It leaves behind |
| --- | --- | --- |
| `setup-matt-pocock-skills` | Once, before the first engineering flow in a repo. Sets the issue tracker, the triage labels and where domain docs live. | `docs/agents/issue-tracker.md`, `domain.md`, `triage-labels.md` and the `## Agent skills` block |
| `ask-matt` | You know the job but not the skill, or you want to check that a step can be skipped. | A route through the skills, nothing written |

## On-ramps

| Skill | Use it when | It leaves behind |
| --- | --- | --- |
| `triage` | Issues or pull requests arrived that you did not create. Not for tickets `to-tickets` produced; those are already agent-ready. | Triage states, categories and agent-ready briefs on the tracker |
| `wayfinder` | The effort is bigger than one session and the route isn't visible yet: a greenfield project or a very large feature. | A map of decision tickets, resolved one at a time, then a hand-off to `to-spec` |

## Upkeep and standalone

| Skill | Use it when | It leaves behind |
| --- | --- | --- |
| `improve-codebase-architecture` | You have a spare moment and want deepening opportunities: shallow modules turned into deep ones. | An HTML report; picking one gives you an idea for `grill-with-docs` |
| `to-questionnaire` | The answer is in someone else's head and won't come out in an interview with you. | A Markdown questionnaire for them to fill in |
| `teach` | You want to learn a concept over several sessions. The current directory becomes the workspace. | `lessons/` and learning state in that directory |
| `wait-what` | A message didn't land, mid-any-skill. Re-pitches in plain English using the glossary. | A clearer restatement, nothing written |

## Not installed

`ask-matt` mentions two skills this repo does not have: `handoff` (carry work to a fresh session or another harness) and `pr` (shape a pull request body). Check `.agents/skills/` before following a route that names one.

## Model-invoked, but yours to drive

| Skill | Use it when | It leaves behind |
| --- | --- | --- |
| `wayfinder-next` | A wayfinder map is charted and its next decision should start without you switching sessions. Picks the next frontier ticket, claims it, and starts it in a Herdr pane agent, which can ask you questions in its own pane. | A claimed ticket, a running pane agent, and a recorded resolution when it finishes |
| `wizard` | The next step can only be done by a human: provisioning infrastructure, setting up credentials or CI secrets, clicking through an unfamiliar dashboard, a one-off migration or cutover. Ask for it when you know that's coming; otherwise the agent offers it the moment it hits a wall only you can pass. | A bash wizard under `scripts/` with stage-by-stage prompts, confirmation gates, hidden secret entry, and writes into `.env` and `gh secret`, deleted when the job's done |

My own `canonical-*` skills don't set the flag, so the agent can reach for them, but in practice you drive them by asking: "write a canonical entity for X", "rebuild the label package". `canonical-entity`, `canonical-primitive`, `canonical-struct` and `canonical-union` interview you in rounds and write the document; `canonical-entities-docs` carries that repo's conventions; `canonical-go` and `canonical-go-implementation` cover the Go side.
