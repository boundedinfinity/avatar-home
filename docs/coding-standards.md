# Coding standards

An index, not a rulebook. Every standard lives in the repo it governs, next to the code it applies to, and that copy wins. This page says where to read it and what holds across the repos.

## Where each repo's standards live

| Repo | Read | Covers |
| --- | --- | --- |
| canonical-entities | `AGENTS.md` (Document conventions, Formatting, Git) | document sections and field shape, links, glossary wording, validation phrasing |
| canonical-go | `AGENTS.md` (Style, Commands), `docs/adr/0001`–`0007` | `this` receivers, package layout, repository accessors, SQL generation |
| avatar | `AGENTS.md` (Code style, Go, Layout), `design/specs/go.md`, `design/specs/layout.md` | identifier naming from spec names, unset values, logging, file grouping, where code goes |
| go-commoner | `Justfile`, `staticcheck.conf` | helper package conventions; there is no other standards doc |

Repository-specific rules — canonical-go's `this` receiver, avatar's 100-character group separators, avatar's naming and `optioner` rules — stay in those repos and are not restated here. Do not hoist one repo's local rule into another.

## Shared across the Go repos

These hold in canonical-go, go-commoner and avatar, and are enforced by tooling rather than memory:

- `gofmt` for every `.go` file; `go vet ./...` before a commit.
- `staticcheck` with the repo's `staticcheck.conf`. canonical-go and go-commoner share `checks = ["all", "-ST1006", "-ST1003"]`: the receiver-name lint is off so `this` is allowed, and the initialism lint is off. Avatar has no config yet, so run staticcheck there with the same file rather than its defaults.
- 4-space indentation, LF line endings and a final newline; `gofmt` keeps Go files on tabs. canonical-entities, canonical-go and go-commoner carry an identical `.editorconfig`; copy it into a new repo rather than writing a new one. Avatar has none yet.
- A `Justfile` at the repo root is the single entry point for builds, tests and lint. Run `just` with no arguments to list the recipes. If a repo has one, use it instead of remembering `go` commands.
- Sibling checkouts, not published versions: avatar's `go.mod` has `replace` directives pointing `canonical-go` and `go-commoner` at `../../`. A build that needs them checked out beside it is expected to fail without them.

## Where a new standard goes

- True of one repo only: that repo's `AGENTS.md`, next to the rule it belongs with.
- True of two or more Go repos: that repo's `AGENTS.md` still, and note it here under "Shared across the Go repos" so the duplication is deliberate and visible.
- A rule an agent keeps getting wrong: make it a check (a `Justfile` recipe, a hook under `hooks/`, a lint config) before adding more prose. Prose is for judgement calls; mechanics belong in tooling.
