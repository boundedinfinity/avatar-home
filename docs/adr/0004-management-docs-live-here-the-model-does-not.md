# Management docs live here; the model does not

This repo holds the documents that manage the work: how the repos fit together, which standards apply where, which skill to reach for, where issues go. It does not hold the domain model. The glossary and the model documents stay in canonical-entities, because that is where they are read, reviewed and generated from.

Considered and rejected:

- Copy each repo's coding standards into one Home Repo document. One place to read, but every copy goes stale the moment a repo's `AGENTS.md` changes, and the repo's own copy is the one that must win. The index in `docs/coding-standards.md` points instead.
- Put the glossary here, since every repo uses it. It would immediately diverge from the model documents it describes, and `canonical-entities` already owns that vocabulary.

Consequences: a reader looking for "the standards" lands on an index of pointers and must follow one. That is the cost of never having two versions of a rule. `docs/adr/` here records decisions about how the work is managed — layout, tooling, where things live — never decisions about the data model, which belong in canonical-go's `docs/adr/`.
