# Concepts

Shared vocabulary for working on Red Pill, so a term means one thing across sessions.
Inventory terms (buffer, ROP, pipeline, ADS) are defined in
`skills/redpill-inventory/references/formulas.md` and are not repeated here.

- **Instruction-only promise** — a guarantee stated in SKILL.md, a command, or the README
  that no code carries. It holds only if the model remembers. See
  `docs/solutions/design/2026-11-29-instruction-only-promises.md`.
- **Context-only setting** — a profile value that is saved and echoed in the report but
  changes no number (`retail_type`, `tracked_fields`). The opposite of an
  **engine-read setting** (`currency`, `budget`, `transfer_days`).
- **Enforceable rule** — a policy the engine applies as a hard constraint; exactly the
  keys in `POLICY_KEYS`. Anything else in `policies.json` is a **note**: recorded,
  disclosed as not applied.
- **Run directory** — the folder one analysis writes into (`.redpill/runs/<as-of>/`). The
  engine refuses a folder that already holds unrelated files.
- **Side file** — an optional input that travels with a run: `overrides.json`,
  `mappings.json`, `config.json`, `policies.json`. The snapshot records which ones a run
  used; the engine never deletes one.
- **Intake** — everything between the user's file and parsed rows: encoding, delimiter,
  header-row detection, Excel reading. Owned by the engine and disclosed in
  `assumptions`; never done by the model.
- **Blocked / degraded / healthy** — the run verdict. Blocked means no plan numbers may
  be presented and no cockpit exists.
- **Hollow gate** — a check that exits cleanly without having run its cases (for example
  a headless run that stopped at an expired sign-in). Counts as failed, never as passed.
