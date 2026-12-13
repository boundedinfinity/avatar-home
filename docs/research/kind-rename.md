# Where Avatar says Kind

Research for [avatar-home#3](https://github.com/boundedinfinity/avatar-home/issues/3). Answers one
question: every place in `~/Projects/avatar` that uses `Kind` in the sense this effort renames to
`Variant`, kept separate from the places where the same word means something else.

Read from `avatar` at `4937e4c` (clean tree, no edits) and `canonical-entities` at `b578a53`.

## How the list was built

`grep -rli kind` over the whole of `~/Projects/avatar` (excluding `.git`) returns **12 files** and
nothing else. Every other file in that repo — including `app/config/`, `app/cli/`, `app/tui/`,
`app/gui/*.go` and all of `app/gui/frontend/` — has zero occurrences of the word, case-insensitive.
So the tables below are the complete surface, not a sample.

Counts: **173 occurrences** in total.

| Layer | Occurrences | Files |
| - | - | - |
| Markdown specs (`design/specs/`) | 64 | 6 |
| Go source (`app/`, non-test) | 84 | 4 |
| Go tests | 21 | 1 |
| Wire (string literals inside the Go and spec files above) | — | — |
| Front-end assets (`app/gui/frontend/`) | 0 | 5 |
| Diagrams (`design/diagrams/`) | 4 | 1 |

Legend for the third column:

- **yes** — the Avatar term, renamed by this effort.
- **no** — the word is not this term: a variant's *value*, a subject, a header, or plain English.
- **different meaning** — the word belongs to another vocabulary (canonical-entities' Shape Kind, the
  canonical-union `Variant` field, or the API's event names).

---

## 1. Markdown specs — 64 occurrences, 6 files

### `design/specs/kind.md` — the term's own spec (3)

| file:line | current text | Avatar term? |
| - | - | - |
| kind.md:1 | `# Kind` | yes — spec title; the file itself should become `variant.md` |
| kind.md:3 | `Kind names are phrases, which may be single word phrases.` | yes |
| kind.md:13 | table header `Spec / Kind / Subject` (rows 15–17 give `Configuration → Configuration → configuration`, `Label → - → label`, `Label Group → - → label-group`) | yes — column header; the *values* in that column are not the term |

The `Kind` values in the table are the variant names (`configuration`, `label`, `label-group`) and keep
their names. Note the table's third column prints `configuration` while the running subjects are
`avatar.config.*` — see risk 5 in the summary.

### `design/specs/messaging.md` — 35 occurrences, 25 lines

| file:line | current text | Avatar term? |
| - | - | - |
| messaging.md:9 | `## Kind` | yes |
| messaging.md:11 | `Kinds are found in the following places:` | yes |
| messaging.md:16 | `The Kind name is created by following these rules:` | yes |
| messaging.md:18 | ``- If the `**Kind**` marker is followed by a `:` and a name, use that name`` | yes — and the `**Kind**` token is the one canonical-entities' Shape line uses (counter-examples below) |
| messaging.md:19 | ``- Otherwise use the specification name (the name after the `#` or `h1` marker)`` | yes |
| messaging.md:34 | ``The `Kind` is the basis for a NATS subject.`` | yes |
| messaging.md:36 | ``Any specification marked with `**Kind**` is converted into a subject.  The subject name is created using [Kind/Kebab](./kind.md#kebab) converation.`` | yes — also the only inbound link to `kind.md`, and it carries the `#kebab` anchor |
| messaging.md:44 | `"kind": "kind",` | yes — envelope key and placeholder value in the Message format example |
| messaging.md:60 | envelope table row for `kind`: "The kind as described above." | yes — envelope field doc |
| messaging.md:64 | envelope table row for `data`: "The data is defined by the kind." | yes |
| messaging.md:70–74 | `Returns single Kind by it's ID`, `Returns a list of Kinds base on…`, `Update a single Kind…`, `Marked a single Kind as deleted`, `Remove a single Kind from the system` | yes — prose in the Verb table |
| messaging.md:78 | `A kind should allow the following set of query criteria:` | yes |
| messaging.md:120 | `For example if a kind has the following:` | yes |
| messaging.md:172 | `A kind should allow the following set of update parameters:` | yes |
| messaging.md:211 | ``- its `kind` is missing or unknown (no handler),`` | yes — envelope field |
| messaging.md:212 | ``- its `data` doesn't match its `kind`, such as a `config` event…`` | yes |
| messaging.md:214 | ``…just the `data` when the kind's handler rejects it.`` | yes |
| messaging.md:218 | `Avatar-Subject` row: "… for a malformed envelope or unknown kind, or the kind's `incoming` subject (such as `avatar.config.incoming`)" | yes for the prose; the header name `Avatar-Subject` and the example subject are **no** |
| messaging.md:219 | `Avatar-Error` row: "Why the engine rejected it, e.g. ``unknown kind "nope"``. Always one line." | yes — the quoted error string is what `engine.go:180` emits |
| messaging.md:226 | ``…routes each event to its kind's `incoming` subject…`` | yes |
| messaging.md:239 | ``…The `AndWait` methods return the result from the kind's `complete` subject…`` | yes |
| messaging.md:242 | ``- Subjects, headers and kinds are constants: `SubjectIncoming`, `HeaderError`, `KindConfig`, `KindLabel` and so on. `Kind.Incoming()` and `Kind.Complete()` give a kind's subjects.`` | yes — names the Go identifiers that change |

### `design/specs/api.md` — 23 occurrences, 15 lines

| file:line | current text | Avatar term? |
| - | - | - |
| api.md:11 | ``…It subscribes to each kind's `avatar.<kind>.complete` subject…`` | yes for the prose; the subject template yields `avatar.config.complete`, which is **no** |
| api.md:15 | table header `Kind / Endpoint / HTTP Method` | yes — table column |
| api.md:25–30 | six mapping rows whose path is `/api/[kind]/list` or `/api/[kind]/[id]` or `/api/[kind]`, with descriptions like "List the items associated with the kind" and "using the `[kind]` and `[id]`" | yes — the placeholder is the term; the concrete paths (`/api/label-group/...`, `/api/config`) are **no** |
| api.md:32 | ``So for example for the `Label Group` kind:`` | yes |
| api.md:45 | ``…The request body is the event's `data`, and the endpoint's Kind column is its `kind`.`` | yes |
| api.md:57 | `{"kind": "config", "data": {"peer-name": "home", "peer-addresses": ["nats://a:4222"], ...}}` | yes — wire key in the example envelope |
| api.md:60 | ``…what `data` must hold is defined by the kind's row in the Messaging spec's [Subjects](messaging.md#subjects) table.`` | yes (the referenced table does not exist — see risk 6) |
| api.md:66 | ``- the item on `avatar.<kind>.complete`, matched by its `id` (a `config` has no `id`, so the next `avatar.config.complete` matches), or`` | yes for the template; `avatar.config.complete` is **no** |
| api.md:72 | status table row `201 Created`: "A `POST /api/[kind]` the engine stored…" | yes |
| api.md:79 | ``The API doesn't check `data` against its kind. That's the engine's job…`` | yes |

### `design/specs/sql.md` (1) and `design/specs/config.md` (1)

| file:line | current text | Avatar term? |
| - | - | - |
| sql.md:3 | `Any specification marked with **Kind** will have a table created for it.` | yes — and it is the same `**Kind**` marker canonical-entities uses for the Shape line |
| config.md:5 | `**Kind**` | yes — marks Avatar's own `config` variant. This variant is **not** a canonical model (its spec is `config.md`, first h1 `# Configuration`); it is still the Avatar term and is renamed with the rest |

### `design/specs/ui.md` (1) — not the term

| file:line | current text | Avatar term? |
| - | - | - |
| ui.md:150 | `The implmentation should be created using some kind of observable data structure.` | no — plain English |

### Specs with no local marker

`design/specs/canonical/label/label.md` has no `**Kind**` marker; it links to
`../../../../../canonical-entities/docs/label/label.md` (label.md:3), so its name comes from the h1
"Label" under messaging.md:19. `design/specs/canonical/label/label-group.md` is **0 bytes**, so there
is no h1 and no marker to derive the `label-group` variant from — nothing to cite, and nothing to
rename.

---

## 2. Go source — 84 occurrences, 4 files

### `app/engine/messages.go` — 25 occurrences, 18 lines

| file:line | current text | Avatar term? |
| - | - | - |
| messages.go:8–9 | `// NATS subjects, from design/specs/messaging.md. Each kind also has its own` / `// subjects; see Kind.` | yes |
| messages.go:48 | `// Kind says what an Event's Data holds. Each kind has two subjects:` | yes |
| messages.go:50 | `//   - avatar.<kind>.incoming gets the event's Data, without the envelope,` | yes for the placeholder; the rendered subject is **no** |
| messages.go:52 | `//   - avatar.<kind>.complete gets the result once the kind's handler has` | yes, as above |
| messages.go:54 | `type Kind string` | yes — the type itself |
| messages.go:56 | `// Kinds. Data model kinds are named after their spec in` | yes |
| messages.go:59 | `// KindConfig is a configuration event. Its Data is the complete new` | yes — constant name |
| messages.go:61 | `KindConfig Kind = "config"` | yes for both identifiers; the value `"config"` is **no** |
| messages.go:63 | `// KindLabel is a Label event. Its Data is a label.Label to create, or to` | yes — constant name |
| messages.go:65 | `KindLabel Kind = "label"` | yes for both identifiers; `"label"` is **no** |
| messages.go:68 | `// Incoming is the subject the kind's events are routed to.` | yes |
| messages.go:69 | `func (k Kind) Incoming() string { return "avatar." + string(k) + ".incoming" }` | yes for the receiver type and variable; the produced subject is **no** |
| messages.go:71 | `// Complete is the subject the kind's results are published on.` | yes |
| messages.go:72 | `func (k Kind) Complete() string { return "avatar." + string(k) + ".complete" }` | yes, as above; method names `Incoming`/`Complete` are not the term and keep their names |
| messages.go:76 | `Kind Kind            `json:"kind"`` | yes — field type and name, plus the wire key |
| messages.go:80 | `func encodeEvent(k Kind, data any) ([]byte, error) {` | yes |
| messages.go:85 | `return json.Marshal(Event{Kind: k, Data: raw})` | yes |

### `app/engine/engine.go` — 27 occurrences, 23 lines

| file:line | current text | Avatar term? |
| - | - | - |
| engine.go:2–4 | `// events from the avatar.incoming subject, routes each to its kind's` / `// avatar.<kind>.incoming subject, applies it and publishes the result on` / `// avatar.<kind>.complete, as described in design/specs/messaging.md.` | yes for the prose and placeholders; subjects **no** |
| engine.go:32–33 | `// handler applies the data of one event of its kind and returns the result` / `// to publish on the kind's complete subject, or why the data was rejected.` | yes |
| engine.go:42 | `handlers  map[Kind]handler` | yes — the handler map keyed by the type |
| engine.go:98 | `e.handlers = map[Kind]handler{` | yes |
| engine.go:99 | `KindConfig: e.handleConfig,` | yes |
| engine.go:100 | `KindLabel:  e.handleLabel,` | yes |
| engine.go:112 | `for kind, h := range e.handlers {` | yes — range variable |
| engine.go:114 | `err = subscribe(kind.Incoming(), e.apply(kind, h))` | yes — variable/parameter |
| engine.go:164 | `// kind's incoming subject. A message that isn't an envelope of a known kind` | yes |
| engine.go:176 | `if _, ok := e.handlers[ev.Kind]; !ok {` | yes — the `Event.Kind` field |
| engine.go:177 | `if ev.Kind == "" {` | yes |
| engine.go:178 | `e.deadLetter(msg, fmt.Errorf("event has no kind"))` | yes — user-visible dead-letter error text |
| engine.go:180 | `e.deadLetter(msg, fmt.Errorf("unknown kind %q", ev.Kind))` | yes — user-visible; quoted verbatim in the Messaging spec (messaging.md:219) |
| engine.go:185 | `e.deadLetter(msg, fmt.Errorf("%s event has no data", ev.Kind))` | yes for `ev.Kind`; the text interpolates the *value* (`config`, `label`) and is **no** |
| engine.go:189 | `routed := nats.NewMsg(ev.Kind.Incoming())` | yes |
| engine.go:197–198 | `// apply returns the subscriber for kind's incoming subject: it applies each` / `// message with h and publishes the result on the kind's complete subject. A` | yes |
| engine.go:200 | `func (e *Engine) apply(kind Kind, h handler) nats.MsgHandler {` | yes |
| engine.go:207 | `if err := e.nc.Publish(kind.Complete(), out); err != nil {` | yes |
| engine.go:208 | `slog.Warn("engine: publishing result", "subject", kind.Complete(), "error", err)` | yes |

### `app/engine/client.go` — 31 occurrences, 26 lines

| file:line | current text | Avatar term? |
| - | - | - |
| client.go:35 | `return c.publish(KindConfig, cfg)` | yes — constant |
| client.go:41 | `data, err := c.publishAndWait(KindConfig, cfg, timeout, func([]byte) bool { return true })` | yes |
| client.go:52 | `return onComplete(c, KindConfig, fn)` | yes |
| client.go:58 | `return c.publish(KindLabel, l)` | yes |
| client.go:64 | `data, err := c.publishAndWait(KindLabel, l, timeout, func(data []byte) bool {` | yes |
| client.go:78 | `return onComplete(c, KindLabel, fn)` | yes |
| client.go:90 | `// publish puts an event of kind with data on avatar.incoming.` | yes |
| client.go:91 | `func (c *Client) publish(kind Kind, data any) error {` | yes |
| client.go:92 | `ev, err := encodeEvent(kind, data)` | yes |
| client.go:96 | `return c.publishEvent(kind, ev)` | yes |
| client.go:99 | `func (c *Client) publishEvent(kind Kind, ev []byte) error {` | yes |
| client.go:101 | `return fmt.Errorf("publishing %s event: %w", kind, err)` | yes for the parameter; the message interpolates the value and is **no** |
| client.go:107 | `// result on the kind's complete subject that match accepts. If the engine` | yes |
| client.go:110 | `func (c *Client) publishAndWait(kind Kind, data any, timeout time.Duration, match func([]byte) bool) ([]byte, error) {` | yes |
| client.go:119 | `stopComplete, err := c.subscribe(kind.Complete(), push)` | yes |
| client.go:132 | `return nil, fmt.Errorf("encoding %s event: %w", kind, err)` | yes for the parameter; message **no** |
| client.go:134 | `ev, err := json.Marshal(Event{Kind: kind, Data: raw})` | yes — field name here |
| client.go:136 | `return nil, fmt.Errorf("encoding %s event: %w", kind, err)` | yes, as 132 |
| client.go:138 | `if err := c.publishEvent(kind, ev); err != nil {` | yes |
| client.go:147 | `// just its data on the kind's incoming subject.` | yes |
| client.go:150 | `(dl.Subject == kind.Incoming() && bytes.Equal(dl.Data, raw)) {` | yes |
| client.go:151 | `return nil, fmt.Errorf("%s event %w: %s", kind, ErrRejected, dl.Error)` | yes for the parameter; message **no** |
| client.go:159 | `return nil, fmt.Errorf("waiting for %s: %w", kind.Complete(), nats.ErrTimeout)` | yes for the call; the subject it prints is **no** |
| client.go:164 | `// onComplete calls fn with each result decoded from kind's complete subject.` | yes |
| client.go:165 | `func onComplete[T any](c *Client, kind Kind, fn func(T)) (func(), error) {` | yes |
| client.go:166 | `return c.subscribe(kind.Complete(), func(msg *nats.Msg) {` | yes |

### `app/api/api.go` (1) — a third meaning

| file:line | current text | Avatar term? |
| - | - | - |
| api.go:19 | `// Event kinds.` (above `EventStarted = "started"`, `EventConfigComplete = "config.complete"`, `EventLabelComplete = "label.complete"`, `EventDeadLetter = "dead-letter"`, api.go:20–25) | different meaning — names the API service's own event strings. The strings are variant values and keep their names; only this comment's wording is in question |

Help and CLI text is clean: every `Use:`/`Short:` string in `app/cli/` (api.go:14–15, gui.go:9–10,
root.go:16–17, tui.go:9–10) and every `### Help` block in `design/specs/config.md` (lines 151, 173,
189, 199, 207) is free of the word, so no `--help` output changes.

No other non-test Go file contains the word: `app/config/`, `app/cli/`, `app/tui/`, `app/gui/*.go`
and `app/cmd/` are all zero. The single `variant` in Go is `app/config/config.go:237`
(`// RFC 4122 variant`, inside UUID generation) and is unrelated.

---

## 3. Go tests — 21 occurrences, `app/engine/engine_test.go`

| file:line | current text | Avatar term? |
| - | - | - |
| engine_test.go:116 | `// An event's data is routed, without the envelope, to its kind's incoming` | yes |
| engine_test.go:118 | `func TestEventRoutedToKind(t *testing.T) {` | yes — test name |
| engine_test.go:121 | `sub, err := c.nc.Subscribe(KindConfig.Incoming(), func(msg *nats.Msg) { routed <- msg })` | yes |
| engine_test.go:131 | ``if err := c.nc.Publish(SubjectIncoming, []byte(`{"kind":"config","data":`+data+`}`)); err != nil {`` | yes — envelope literal with the wire key |
| engine_test.go:144 | `func TestKindSubjects(t *testing.T) {` | yes — test name |
| engine_test.go:145 | `if KindLabel.Incoming() != "avatar.label.incoming"` … (a two-clause `||` comparison, second clause `KindLabel.Complete() != "avatar.label.complete"`) | yes for the identifiers; both expected subjects are **no** |
| engine_test.go:146 | `t.Errorf("label subjects = %s, %s", KindLabel.Incoming(), KindLabel.Complete())` | yes, as 145 |
| engine_test.go:153 | `// bad data is rejected on the kind's incoming subject with just the data.` | yes |
| engine_test.go:170 | ``{`{"kind":"nope","data":{}}`, want{SubjectIncoming, `{"kind":"nope","data":{}}`, `unknown kind "nope"`}},`` | yes — envelope key and expected error text |
| engine_test.go:171 | ``{`{"data":{}}`, want{SubjectIncoming, `{"data":{}}`, "event has no kind"}},`` | yes — expected error text |
| engine_test.go:172 | ``{`{"kind":"config"}`, want{SubjectIncoming, `{"kind":"config"}`, "config event has no data"}},`` | yes for the key; `config event has no data` is **no** |
| engine_test.go:173 | ``{`{"kind":"config","data":"bad"}`, want{"avatar.config.incoming", `"bad"`, "malformed config event"}},`` | yes for the key; subject and message **no** |
| engine_test.go:174 | ``{`{"kind":"config","data":{"peer-addresses":["a"]}}`, want{"avatar.config.incoming", `{"peer-addresses":["a"]}`, "invalid config event: peer-name is required"}},`` | yes for the key; rest **no** |
| engine_test.go:175 | ``{`{"kind":"label","data":{"name":""}}`, want{"avatar.label.incoming", `{"name":""}`, "invalid label event"}},`` | yes for the key; rest **no** |
| engine_test.go:339 | ``if err := c.nc.Publish(SubjectIncoming, []byte(`{"kind":"config","data":{}}`)); err != nil {`` | yes — envelope key |
| engine_test.go:378 | `want, _ := encodeEvent(KindConfig, good)` | yes |

No other test file contains the word (`app/api/api_test.go`, `app/cli/cli_test.go`,
`app/config/config_test.go`, `app/gui/*_test.go`, `app/tui/tui_test.go`, `app/engine/label_test.go`
are all zero).

---

## 4. Wire — subjects, headers, JSON keys, dead letters

These are string literals inside the files above; they are called out separately because they are
what other processes and stored data depend on.

| Site | current text | Avatar term? |
| - | - | - |
| messages.go:13 | `SubjectIncoming = "avatar.incoming"` | no — no variant in it, unchanged |
| messages.go:18 | `SubjectDeadLetter = "avatar.dead-letter"` | no — unchanged |
| messages.go:69, 72 | `"avatar." + string(k) + ".incoming"` / `".complete"` | no — the *value* of the variant forms the subject; the built subjects stay `avatar.config.incoming`, `avatar.label.incoming`, `avatar.config.complete`, `avatar.label.complete` |
| messages.go:76 | ``Kind Kind `json:"kind"` `` | yes — the single definition of the envelope's JSON key |
| messages.go:26, 30, 35 | `HeaderSubject = "Avatar-Subject"`, `HeaderError = "Avatar-Error"`, `HeaderSource = "Avatar-Source"` | no — header names carry no variant word; their *values* hold subjects and reasons |
| engine.go:178, 180 | `"event has no kind"`, `"unknown kind %q"` | yes — these strings land in the `Avatar-Error` header, so they are user-visible wire text |
| engine.go:185 | `"%s event has no data"` | no — interpolates the value (`config event has no data`) |
| engine_test.go:131, 170–175, 339 | envelope literals `{"kind": ...}` — 9 `kind` keys on 7 lines | yes — they encode the key |
| engine_test.go:136, 145, 173–175 | `"avatar.config.incoming"`, `"avatar.label.incoming"`, `"avatar.label.complete"` | no — subject values |
| api.go:21–24 | `"started"`, `"config.complete"`, `"label.complete"`, `"dead-letter"` | no — API event names derived from variant values |
| api.go:36–41 | `DeadLetter` JSON keys `subject`, `error`, `source`, `data` | no — the dead-letter JSON has **no** `kind` key; the reason travels in `error`/the `Avatar-Error` header |
| messaging.md:44, 60, 211, 212; api.md:45, 57 | envelope docs and examples with `"kind"` | yes — must change with the key |

---

## 5. Front-end assets — 0 occurrences, 5 files

`app/gui/frontend/index.html`, `app.js`, `components.js`, `labels.js`, `style.css` contain no
`kind` and no `variant` (case-insensitive). What they do contain are variant *values*:

| file:line | current text | Avatar term? |
| - | - | - |
| app.js:167 | `Events.On("config.complete", (event) => render(event.data));` | no — Wails event named after the variant value |
| app.js:168 | `Events.On("label.complete", async () => {` | no — same |
| app.js:162–163 (comment) | `// The Go side pushes every configuration the engine announces, whatever` / `// changed it.` | no |
| labels.js:4 | `// updates from the label.complete event.` | no |
| labels.js:11, 16 | `getJSON("/labels/limits")` and `getJSON("/labels?search=…")` | no — the front end calls the GUI's `/labels` routes (app/gui/labels.go:121–163), not `/api/[kind]`; no rename follows from the term |
| index.html:6 | `<title>Avatar</title>` | no |

The one Go-side counterpart: `app/gui/labels.go:16`
`const eventLabelComplete = "label.complete"`. It is a variant value and keeps its name.

---

## 6. Diagrams — 4 occurrences, 1 file

`design/diagrams/create-message.mmd`:

| file:line | current text | Avatar term? |
| - | - | - |
| create-message.mmd:7 | `participant SUB as NATS<br/>steam:avatar<br/>subject:kind` | no — a generic placeholder in a diagram |
| create-message.mmd:16 | `P ->> P: validate the kind` | no — generic |
| create-message.mmd:25 | `P ->> P: process the kind` | no — generic |
| create-message.mmd:26 | `P ->> DB: store the kind` | no — generic |

The diagram is already stale (it names the subject `dead-letter-queue`, where the code uses
`avatar.dead-letter`), so it is outside the rename's scope; touching it is optional cleanup.

---

## 7. Counter-examples: the other meanings, which must not be renamed

### canonical-entities' Shape Kind

Every model doc in `canonical-entities` opens its `## Shape` with this line. It says which *shape*
the model is, not which Avatar variant it is, and it is a different term.

| file:line | current text |
| - | - |
| `canonical-entities/docs/label/label.md:7` | `- **Kind:** canonical-entity` |
| `canonical-entities/docs/credential/digital/digital-credential.md:7` | `- **Kind:** canonical-union` |
| `canonical-entities/docs/util/description.md:7` | `- **Kind:** canonical-primitive` |
| `.agents/skills/canonical-entities-docs/SKILL.md:23` | "The first entry is `- **Kind:**` with exactly `canonical-primitive`, `canonical-struct`, or `canonical-entity` as its value. … Kind describes the model, not which skill was invoked." |

The glossary already treats the slang as wrong for the model: `canonical-entities/GLOSSARY.md:77`
("Canonical Entity") reads `_Avoid_: Canonical kind, kind, model, spec`, and `GLOSSARY.md:85` does the
same for "canonical kind" under Canonical Value.

### canonical-entities' union `Variant` field

The union discriminator is already named `Variant`, and it is a *field inside a union*, not the
Avatar envelope's type.

| file:line | current text |
| - | - |
| `canonical-entities/docs/credential/digital/digital-credential.md:11` | `### Variant` |
| `canonical-entities/docs/credential/digital/digital-credential.md:13–17` | `- **Type:** string` … `- **Validation:** - one of: access-token, …, x509-certificate` |
| `canonical-entities/docs/credential/digital/digital-credential.md:15` | `- **Description:** Which kind of credential this is, written as the variant's name.` |
| `.agents/skills/canonical-union/SKILL.md:10` | "Its variants are chosen by a **discriminator** field, `Variant`, which names the selected variant." |
| `.agents/skills/canonical-union/SKILL.md:61` | "a union writes as `{"variant":"passkey","passkey":{…}}` — the discriminator key `variant` is required" |

Read against the Avatar term, this is the awkward one: canonical unions already put a `variant` key
on the wire, with values like `passkey`, while Avatar's envelope would put `variant` on the wire with
values like `config`. Same key, two vocabularies, one JSON document apart.

---

## 8. Rename surface

### Changes name

- **The Go type and its constants**: `Kind` → `Variant` (messages.go:54), `KindConfig` →
  `VariantConfig` (messages.go:61), `KindLabel` → `VariantLabel` (messages.go:65).
- **Everything typed by it**: `Event.Kind` → `Event.Variant` (messages.go:76), `handlers
  map[Kind]handler` (engine.go:42), the `map[Kind]handler` literal and its entries
  (engine.go:98–100), the `kind Kind` parameters and `kind` variables in engine.go:112–208 and
  client.go:90–166, `encodeEvent`'s parameter (messages.go:80).
- **Methods**: `Kind.Incoming()` / `Kind.Complete()` keep their names; only the receiver type
  changes (messages.go:69, 72). Their *output* is unchanged.
- **Specs**: `design/specs/kind.md` → `variant.md`, its title (kind.md:1), its prose (kind.md:3), its
  column header (kind.md:13), and the link in messaging.md:36 (`./kind.md#kebab`, anchor `#kebab`
  survives the rename). The `## Kind` section and the prose throughout messaging.md and api.md
  (35 and 23 occurrences); the `**Kind**` markers at config.md:5 and sql.md:3; the wording rules at messaging.md:18–19.
- **The envelope key**: `"kind"` → `"variant"` at messages.go:76, the 9 test envelope keys, api.md:44 and
  api.md:57, with the field docs at messaging.md:60, 211–212 and api.md:45 following.
- **User-visible error text**: `"event has no kind"` and `"unknown kind %q"` (engine.go:178, 180),
  quoted in messaging.md:219 and asserted in engine_test.go:170–171.
- **Test names**: `TestEventRoutedToKind` (engine_test.go:118), `TestKindSubjects` (144).
- **One comment**: `// Event kinds.` (api.go:19) — rename to "API event names" or drop, so the word
  does not come back in a third sense after the sweep.

### Keeps its name

- **Every subject**: `avatar.incoming`, `avatar.dead-letter`, and the built
  `avatar.<value>.incoming` / `avatar.<value>.complete`, i.e. `avatar.config.incoming`,
  `avatar.label.incoming`, `avatar.config.complete`, `avatar.label.complete`. `avatar.label.incoming`
  names the *label* variant, not the type; renaming the type does not touch it. Only the template
  spelling in comments and docs (`avatar.<kind>.…`) is reworded, never the emitted string.
- **The variant values** `"config"` and `"label"` (messages.go:61, 65) — constant identifiers change,
  string values do not.
- **Header names** `Avatar-Subject`, `Avatar-Error`, `Avatar-Source`, and the dead-letter JSON keys
  `subject`/`error`/`source`/`data` (api.go:36–41). No variant word in any of them, and
  `Avatar-Subject`'s value is a subject, which is unchanged.
- **API and GUI event names**: `started`, `config.complete`, `label.complete`, `dead-letter`
  (api.go:21–24, app.js:167–168, gui/labels.go:16).
- **HTTP routes**: `/api/config`, `/api/label-group/...`, and the GUI's `/labels`, `/labels/limits`,
  `/config.json`. The `[kind]` *placeholder* in api.md:25–30 changes to `[variant]`; the concrete
  routes do not.
- **Plain English and unrelated homonyms**: ui.md:150 ("some kind of"), the 4 diagram lines, and
  `config.go:237`'s `// RFC 4122 variant`.

### Must not be renamed

- `- **Kind:** canonical-entity | canonical-struct | canonical-primitive | canonical-union` in any
  canonical-entities document, and in any canonical doc Avatar imports under
  `design/specs/canonical/` (none carries it today). It describes the model's shape. Renaming it
  breaks `canonical-entities-docs` conventions and every code generator that reads it.
- The canonical union's `Variant` field and its `variant` wire key. Different concept: already
  named Variant, values are type file names (`passkey`, `x509-certificate`), and it lives inside the
  payload rather than in Avatar's envelope.

---

## 9. Where renaming would break something

1. **Replaying the source log.** The engine writes each incoming message byte-for-byte to
   `cfg.SourceLog` (engine.go:279–283), and `route` rejects anything without a recognised envelope
   key (engine.go:176–183). Every file written before the rename carries `"kind"`; after it the key is
   unknown, `ev.Variant` decodes empty, and a replay dead-letters each file as "event has no variant"
   (engine.go:177–178). Either accept that older source logs
   cannot be replayed, add a `"kind"` fallback on decode for one release, or rewrite the stored files.
2. **The envelope key is the whole contract.** `"kind"` is the only field that tells the engine where
   to route (messages.go:76, engine.go:176). Changing it silently changes what every external
   publisher must send, and the API example (api.md:57) and the GUI/TUI publishers all go through
   `encodeEvent`, so the failure mode is a clean dead-letter rather than a crash — but anything
   outside this repo that publishes an envelope breaks with no compile-time warning.
3. **Two meanings of `variant` on one wire.** canonical unions already emit `{"variant":"passkey",…}`
   as their discriminator (canonical-union SKILL.md:61). After the rename, an Avatar envelope's
   `variant` and a union payload's `variant` sit in the same JSON tree with different value domains
   and different owners. Any handler that walks a message looking for `variant` has to know which
   level it is at. Consider whether the envelope key should be something else, or document the two
   levels explicitly.
4. **The marker versus canonical-entities' Shape line.** messaging.md:18 says that
   a `**Kind**` marker followed by `:` and a name supplies the variant name. canonical-entities'
   Shape line is `- **Kind:** canonical-entity` (label.md:7). Copy any canonical doc into
   `design/specs/canonical/` verbatim and the rule yields the variant `canonical-entity`, producing
   `avatar.canonical-entity.incoming`. It does not bite today only because
   `design/specs/canonical/label/label.md` links out instead of copying the Shape block. Renaming the
   marker to `**Variant**` closes that hole, because canonical docs have no `**Variant**` marker (their
   `### Variant` is a field heading). This is an argument for the rename, not against it — but do not
   "fix" the collision by making canonical docs carry `**Variant:**` too.
5. **`config` is already spelled two ways.** config.md:5 carries a bare `**Kind**` with no `:` and no
   name, so messaging.md:19 falls through to the h1 and yields "Configuration" → kebab
   "configuration"; kind.md:15's table agrees with "configuration". The code uses `"config"`
   (messages.go:61) and every subject and endpoint is `config` (`avatar.config.complete`, `/api/config`,
   api.md:57). A rename that mechanically rewrites "Kind" will preserve this contradiction. Settle it:
   either the spec table and rule learn that `config` is the name, or the value changes to
   `configuration` and the subjects move with it.
6. **Stale anchors the rename will walk into.** api.md:60 and messaging.md:60 both point at a
   "Subjects table" in the Messaging spec; `## Subjects` (messaging.md:32) has prose and no table, so
   `messaging.md#subjects` lands on a section that never lists variants. Likewise,
   `design/specs/canonical/label/label-group.md` is empty, so the `label-group` variant has no spec
   to cite at all.
7. **The `config` variant is not a canonical model.** It is Avatar's own application configuration
   (config.md, h1 "Configuration"), so renaming it to Variant must not sweep it into the canonical
   variant set or give it a canonical Shape line. It is the one variant whose spec lives in
   `design/specs/`, not `design/specs/canonical/` — and messages.go:56 says data-model variants are
   "named after their spec in design/specs/canonical/", which is already false for `config`.
