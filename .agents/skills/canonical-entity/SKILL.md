---
name: canonical-entity
description: Interview the user and write the markdown document for a Canonical Entity, a concept made of several named fields that has an identity (an id), such as a customer, an order, or a playlist. Builds on canonical-struct and adds an identity. Use when the user wants to create, define, or specify a canonical entity.
---

# Canonical Entity

A **Canonical Entity** is a Canonical Struct that also has an **identity**: one Canonical Primitive that tells it apart from every other entity of its kind, even when all other fields match. Two entities are the same entity when their identities are equal.

## How to use this skill

Read `../canonical-struct/SKILL.md` and follow all of it: its before-starting steps, interview, editing flow, validation phrasings, links, layout, and finishing. Wherever it says "struct", read "entity". Apply these changes on top:

1. **Output folder.** Ask for it the same way, but recommend from existing entities and default to `docs/canonical-entities/` in place of `docs/canonical-structs/`. Also find the Canonical Structs folder the same way as the primitives folder (asking if neither exists, recommending `docs/canonical-structs/`), and list existing entities as well as structs and primitives.
2. **Identity step.** After the Folder step, ask which Canonical Primitive identifies the entity, e.g. [Playlist Id](/docs/canonical-primitives/music/playlist-id.md). It must be a scalar primitive, never a struct or enumeration. Recommend a generated primitive (one with a `## Generation` section) unless the concept already has a real-world unique code, such as a currency code, in which case recommend that supplied primitive. If a concept seems to need a key of several parts, recommend a generated id instead, with the parts as ordinary required fields. The rules for the identity belong to the primitive, not the entity.
3. **Field types.** A field may also link to another Canonical Entity.
4. **Ownership step.** For every field whose type links to another Canonical Entity or Canonical Struct, ask whether this entity **owns** it — its lifecycle and storage belong to this entity, so it is part of the entity — or only **references** one that exists independently, e.g. an Order owning its Line Items but referencing its Customer. Recommend owned when the type is a Canonical Struct, because a struct has no identity of its own, and referenced when the type is an Entity unless the concept is clearly a part of the whole. Ask it in the same round as the field, once its type is known.
5. **Equality step.** Skip it. Entities are equal by identity, so they have no `## Equality` section.
6. **Breaking changes.** When editing, changing the identity is also a breaking change, and so is changing a field from owned to referenced or the reverse.
7. **Layout.** Put an `## Identity` section, holding only the link to the primitive, between the description and `## Fields`. A field whose type links to another Canonical Entity or Canonical Struct carries an `- **Owned:**` bullet (`yes` or `no`) between `**Type**` and `**Required**`; fields with a base type or primitive don't:

    ```markdown
    # Playlist

    A user defined, ordered list of [Tracks](track.md).

    ## Identity

    [Playlist Id](/docs/canonical-primitives/music/playlist-id.md)

    ## Fields

    ### Tracks

    - **Type:** List [Track](track.md)
    - **Owned:** yes
    - **Required:** yes
    - **Description:** The tracks in play order.
    ```

8. **Missing documents.** When listing missing linked documents, the skill to run for each may also be `canonical-entity`.
