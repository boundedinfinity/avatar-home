# Issues live where their subject lives

An issue about one repo goes in that repo's tracker: canonical-entity, canonical-go, avatar, go-commoner. This Home Repo's tracker holds what has no single home — research tasks, overall planning, and decisions that shape the system rather than one repo.

Considered and rejected:

- Everything in the Home Repo tracker. One queue to read, but it pulls single-repo work away from the repo where the code and the history are, and every child repo already has a tracker.
- Everything in child trackers, nothing here. Cross-repo planning then has no place to live.

Consequences: the Home Repo tracker stays small and mostly planning-shaped, which is what makes it worth reading. A cross-repo feature is one issue here that names the child-repo issues it depends on, rather than an issue per repo. The five triage labels are set up here too, even though triage of raw incoming reports mostly happens in child repos.
