---
description: Red Pill — view or edit the business rules Red Pill must never break
---

Read `.redpill/policies.json` (if absent, say no rules are set and offer the seeded list from
`/redpill:setup` question 4). Show current rules as a numbered list. Let the user add/remove
via bounded questions (numbered choices baseline; cards where supported). Save only what they
confirm, in the engine's own format (the same keys `/redpill:setup` uses):
`protected_stores` `[names]`, `no_transfer_lanes` `[[from, to]]`, `no_reorder_skus` `[skus]`,
optional `lane_costs` `[[from, to, cost per unit]]`, and `notes` `[free text]`.

Be exact about what is enforced: the first four are hard constraints on every future run and
each application is disclosed in the report (`policy_applications`). `notes` are only
recorded — the engine does not enforce free-text rules, so say so whenever one is added.
Names must match the stock file's spelling (case does not matter).
