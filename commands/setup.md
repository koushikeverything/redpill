---
description: Red Pill — one-time setup — profile, tracked fields, business rules (all skippable)
---

Set up (or revisit) the Red Pill profile for this project. Ask with bounded questions —
native selection cards where the surface supports them, otherwise numbered choices in chat.
Every question is skippable; defaults apply. Ask, in order:

1. Retail type (apparel/lifestyle is the tuned default; others work with generic vocabulary).
2. Currency symbol (default ₹).
3. Which optional fields their stock file tracks: reserved/online stock · damaged stock ·
   case-pack size · supplier · promotions calendar. (Multi-select.)
4. Business rules to never break — seed with: never drain a named flagship store · no
   transfers between named locations · no fresh orders for clearance items. Plus free text.
5. Weekly purchase budget, if any (free text, skippable).

Write answers to `.redpill/config.json` using exactly these keys:
- Read by the engine: `currency` (symbol, e.g. "₹" or "$") and `budget` (a plain number,
  from question 5 — omit if skipped).
- Context only: `retail_type` (text) and `tracked_fields` (list). These are saved and
  echoed in the report so the conversation can use them, but they do not change any
  number. Say so if the user asks what they do.

Write rules to `.redpill/policies.json` using exactly the keys the engine enforces:
- "never drain a named flagship store" → `"protected_stores": ["Store name", ...]`
- "no transfers between named locations" → `"no_transfer_lanes": [["From", "To"], ...]`
  (one direction per pair; add both directions if the ban is two-way)
- "no fresh orders for clearance items" → `"no_reorder_skus": ["SKU", ...]`
- Any free-text rule that does not fit those three → `"notes": ["rule text", ...]`, and
  tell the user clearly: notes are recorded but the engine does NOT enforce them.
Store and SKU names must match the stock file's spelling (case does not matter).

Show the saved profile back in one compact block. Do not invent defaults for anything the user skipped —
absence means "engine defaults + ask later if it matters". Never write anything the user
didn't confirm.
