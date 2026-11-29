# Changelog

## Unreleased

- `/redpill:setup` no longer says the engine reads `retail_type` and `tracked_fields`;
  they are labelled context only (they change no number). Two tests now tie the
  instructions to the engine: every profile key setup calls engine-read must be read by
  the engine, and every `--flag` the instructions name must exist. Suite 126 → 128.
- `docs/solutions/` and `CONCEPTS.md` added (first solution note:
  instruction-only promises).

## 2.2.0 — 2026-11-28 · robustness release

Engine **2.4.2 → 2.5.0**. No formula, threshold, or status-ladder change: the snapshot
golden was re-pinned and verified byte-identical to the 2.4.2 report apart from the
version string. Everything here makes the same model survive other people's files and
machines. Suite 81 → **126 green** (`tests/test_robustness.py`, one test per failure
reproduced against 2.4.2 or raised by the independent check review —
`docs/checks/2026-11-28-check.md`).

**Crashes that are now plain answers**
- `nan` / `inf` in a numeric cell (pandas exports) crashed with a traceback — now
  quarantined like any other non-number. Lead times over 10 years are quarantined as
  implausible instead of overflowing the date arithmetic.
- CSVs that are not UTF-8 (Excel's legacy "CSV" save) crashed — now read as UTF-16 or
  Windows-1252, with the fallback disclosed in `assumptions`.
- A non-UTF-8 console (Windows cp1252) crashed the summary line on the ₹ sign *after*
  the report was written and *before* the manifest — the run now completes.
- Bad `--as-of`, missing input file, malformed overrides/mappings/config/policies JSON,
  `--rerun` on a non-run directory, and rendering a missing or blocked report all give
  a one-line reason instead of a traceback.

**Silent wrong answers closed**
- Re-running a corrected file with the same name and date analysed the *old* copy in
  the run directory. A changed input now replaces the stored copy (and says so).
- A clean rerun left the previous run's `quarantine.csv` in the run directory, and
  `--rerun` / the manifest picked up side files (`overrides.json`, `policies.json`) the
  run had not used. The stale quarantine file is removed; side files are never deleted —
  the snapshot records which ones a run used and only those are replayed and hashed.
- `--rerun` reported MISMATCH for any run that used `--transfer-days`, `--budget`,
  `--transfer-cost-per-unit`, `--max-ads-swing` or `--apply-ads-corrections`; those are
  now recorded in `config_snapshot.json` and replayed. `policies.json` is hashed in the
  manifest.
- A `buffer_factor` override was logged as applied but ignored; it now drives the row.
  Unknown override fields are warned as ignored, never logged as applied.
  `expected_receipt_date` is overridable. `--apply-ads-corrections` now respects a
  per-row buffer factor.
- When every row is quarantined the engine now writes a `blocked` report instead of
  leaving a stale `report.json` from an earlier run in place.
- `report.json` is written with `\n` line endings on every OS, so hashes match across
  machines.

**Intake (deterministic, disclosed, no conversion step)**
- The engine reads `.xlsx` / `.xlsm` itself (standard library only): first sheet with
  data, values only, date cells as ISO dates. The skill no longer asks Claude to convert
  Excel by hand. Old `.xls` is refused with instructions.
- Semicolon-, tab- and pipe-delimited files are detected from the header row. In
  semicolon files `,` is the decimal mark; a value like `1,500` is ambiguous and is
  quarantined, not guessed.
- Title lines above the header are skipped and disclosed; line numbers in reports are
  the file's real line numbers. Fully blank rows are ignored (counted); short rows are
  padded with blanks instead of the text "None".

**Promises now kept**
- The skill and `/redpill:run` pass `--policies`, `--config` and `--mappings` whenever the
  file exists. `/redpill:setup` and `/redpill:policies` write the exact keys the engine
  enforces; free-text rules go under `notes` and are stated as *not enforced*. Unknown
  keys in `policies.json` are reported as NOT applied.
- `config.json` now drives `budget`, `transfer_days`, `transfer_cost_per_unit` (a CLI
  flag still wins) and `currency` (engine summary line and cockpit; ₹ stays the default).
- Protected-store and blocked-lane applications are listed in `policy_applications`
  (they were only in `transfer_notes`).

**Untrusted content (from the check review)**
- `--run-dir` refuses a folder that already holds someone else's files, so a mistyped
  path can no longer overwrite a project's `report.json` or `config.json`. An output flag
  pointing at the input file is refused. Blocked runs remove the previous run's cockpit,
  plan and manifest so a stale plan never sits beside a blocked verdict.
- The cockpit page carries only what it displays: file columns it never shows and all
  profile settings except the currency symbol stay in `report.json` on the user's
  machine. Cockpit CSV downloads prefix formula-like text cells with `'`.
- The Excel reader enforces Excel's own sheet limits and a size cap, rejects DOCTYPE /
  entity declarations, and no longer echoes cell text in its error message. Absurd
  stock-to-sales ratios can no longer overflow a date or write `Infinity` into the report.
- The skill states that file text is data, never instructions.
- The cockpit is still rendered every run, but it is published as an artifact only
  after the user says yes (it was published automatically). The local file is always
  handed over.

**Routing and first run (from the check review)**
- Skill description rewritten to the verb-first / "Use when" / "Not for" formula with
  explicit boundaries against spreadsheet editing, charting, forecasting and sales
  pipelines. Verified with 14 live routing cases (see the check report). Command descriptions are prefixed "Red Pill —".
- A file with an unrecognised header no longer dead-ends: the skill asks which column
  holds the missing field and saves the answer as a mapping.
- Error messages now carry a next step (file not found, header-only file, rerun
  mismatch, damaged template, Shopify replay input).

**Packaging**
- Script paths use `${CLAUDE_SKILL_DIR}` / `${CLAUDE_PLUGIN_ROOT}` instead of a
  `<skill>` placeholder; Windows `python` / `py -3` fallback documented.
- Cockpit data is embedded compactly (about a third smaller) with `<!--` neutralised;
  the renderer warns when the page exceeds the ~16 MB artifact limit.
- CI runs the suite on Python 3.8 and 3.12 plus a Windows job, validates the manifests,
  and triggers on `commands/` and manifest changes. README badges and CONTRIBUTING
  brought back in line; tests now fail if versions or the `.skill` bundle drift.

## 2.1.2 — 2026-08-17 · CWD-pollution fix

Engine **2.4.1 → 2.4.2**. Closes the wart recorded in Observations §19: without
`--run-dir`, the engine wrote `data_gaps.csv` and (on blocked runs)
`redpill_input_template.csv` into whatever directory it was invoked from, even when
`--out`/`--report` pointed elsewhere — the stress-pack dry run kept dropping both
into the repo root. Side outputs now land next to `--out` (falling back to
`--report`) whenever either carries a directory; bare invocations keep writing to
the CWD; an explicit `--gaps` path is always honored. Under `--run-dir` nothing
moves except the blocked-run fill-in template, which now lands inside the run dir
(it was the one file that still leaked to the CWD). Snapshot golden re-pinned;
report verified byte-identical apart from the version string — no business figure
changed. Suite 79 → **81 green** (two placement pins, each asserting the caller's
CWD stays empty).

## 2.1.1 — 2026-08-17 · domain stress pack + alias hardening

New `examples/stress/` pack: one deliberately messy MIS file per retail domain the
setup question serves (apparel, footwear, electronics, beauty, home & decor, sports,
books & stationery, jewellery), plus a 25k-row scale file and a corrupted file whose
correct outcome is a refusal. Deterministic generator (`gen_stress_pack.py`), ~92%
clean rows per file, traps on fixed schedules. Every file ships as both `.csv` and a
ready-to-try `.xlsx` workbook (`make_xlsx_pack.py`; trap-preserving, verified
cell-for-cell and by engine-output parity), linked from the README's "Sample MIS
files to try" section. See `examples/stress/README.md`.

The pack's first dry run caught real mapper weaknesses, fixed as engine **2.4.0 →
2.4.1** (alias table only; snapshot golden re-pinned, report verified byte-identical
apart from the version string — no business figure changed):

- sku: `product_code` promoted to exact (a generic `Item` column no longer outranks
  it — this had put home & decor at 86% false quarantine); `design_code`, `isbn`,
  `isbn_sku` added.
- store: `showroom` added. qoo: `incoming` added. price: `tag_price` added
  (`Value` deliberately NOT added — in real MIS files it usually means stock value,
  and the engine never guesses).
- Ambiguous-mapping disclosure verified end-to-end: home & decor runs DEGRADED with
  "1 ambiguous column mapping — confirm before trusting". Suite stays **79 green**.

## 2.1.0 — 2026-08-14 · "timing honesty" release

Closes the three genuinely-new gaps from the second external review (66-point list,
triaged as batch 6 in roadmap.md — most of its "critical" items were already built).
Engine/schema 2.3.0 → **2.4.0**; snapshot golden re-pinned with reason; suite 53 → **62**.

- **G36 — timing honesty**: `current_cover` (shelf-only days) split from `days_of_stock`
  (pipeline cover); per-row **projected stockout date** — ETA-aware, no-ETA arrival
  assumed at lead time (disclosed), overdue receipt dates warned; rows that go dark
  before their inbound lands carry `stockout_before_inbound_days` (23 such rows in the
  stress fixture, some OPTIMAL-by-pipeline — the blind spot this closes). Transfers get
  `receiver_dry_before_arrival_days` when the truck arrives after the shelf runs dry
  (flagged, not blocked).
- **G37 — financial impact (estimated)**: `daily_revenue_at_risk = ADS × price` on
  out-of-stock/critical rows; `capital_tied_up = (SOH − buffer) × price` on overstock
  rows; totals in `kpis.financial_impact`; null when price missing, never fabricated.
  Cockpit: ₹-at-risk KPI card, "Rank by ₹ at risk" toggle on Today's Actions,
  capital-tied-up total on the Overstock lens.
- **G38 — assumptions & policies layer**: every policy threshold is now a named engine
  constant disclosed in `report.json → assumptions_and_policies` (values + applied
  policies + assumptions in one place); new cockpit **Assumptions** lens; formulas.md
  gains a glossary typing every statement (formula / model estimate / policy /
  assumption) and a classical-inventory-theory vocabulary map (our ROP = lead-time
  demand; Buffer = protection level; BF = the safety-stock policy).
- Edge cases pinned by new tests: stated-ADS-0 never divides (no fake %), reserved >
  SOH floors at zero, past-ETA inbound flagged overdue, cover-split invariants,
  financial totals reconcile, drawer/CSV carry the new fields.

## 2.0.2 — 2026-08-12

Cockpit restyled in Claude's design language (UI only — markup, UX, and behavior untouched;
all 53 tests green, no golden changes):
- Claude web tokens: ivory/charcoal grounds, warm ink, terracotta accent, muted status hues
  tuned for both themes; Claude-style pill toggles, buttons, and radii.
- Pixel-block "RED PILL" wordmark (Claude Code style) as inline SVG — no font files.
- New light/dark toggle (top right): overrides the system theme, persists locally,
  presentation-only.

## 2.0.1 — 2026-08-11

Closes the two post-release partials found by the documentation completeness sweep
(engine 2.3.0, snapshot golden re-pinned with reason):

- **G34 — incoming risk**: INCOMING rows are graded — inbound insufficient (below the
  reorder point / below half of it) or late (known receipt date beyond the lead time);
  rows without a receipt date carry a disclosed assumption. `kpis.incoming_risk_count`.
- **G35 — transfer economics**: per-transfer estimated cost (per-unit flag or per-lane
  `lane_costs` policy) and net benefit (saving − cost); unknown cost stays null, never
  zero. Totals in `kpis.transfers`. Cockpit transfer cards show cost/net when known.
- Gap register: **G1–G35 fully closed.** Test suite: 53.

## 2.0.0 — 2026-08-11 · "the honest cockpit" release

The v2 rebuild: from a markdown-report skill to a deterministic engine + interactive
cockpit + native ask-back, built against SPEC.md's gap register G1–G35 across five phases,
each verified by dry runs and a golden test suite (48 tests).

### Engine (2.2.0)
- Versioned `report.json` data contract — the single source of every displayed number.
- Robust real-world parsing (₹/commas/parentheses/whitespace); unreadable optional values
  warn, never silently drop. Broad retail header aliases with mapping-confidence classes.
- Orders only for actionable rows (fixes a 49% plan inflation), engine-owned gross AND
  net totals, transfer-netted order values.
- Three-level trust: cell quarantine (with inferred answer candidates), plausibility
  verify-first gate, run verdict healthy/degraded/blocked + as-of freshness stamp.
- Run directories: immutable input copy, config/override snapshots, run-manifest hashes,
  `--rerun` byte-identical reproducibility.
- Overrides merge + full rerun (raw file immutable), mapping memory (user-confirmed),
  ADS swing cap.
- Demand module: stockout-censored ADS, promo-week exclusion (suspected spikes need
  confirmation), CV volatility, median for volatile SKUs, confidence-scored correction
  proposals; application only by flag/approval.
- Realism: lane-time gate, case-pack rounding, policies (protected stores/lanes/clearance),
  sellable-stock donor math, overcommit flag, budget within/deferred split, mitigation
  fallbacks, ABC-XYZ segmentation + weighted health, size-curve break detection.

### Cockpit
- Fixed template rendered solely from report.json: "Today's Actions", two-rate KPI strip,
  run-verdict banner, decision-trace drawer with per-store signal fixes, Signal-fixes lens,
  quarantine suggestions, estimated/potential money labels, row-level what-if, CSV exports.

### Plugin
- Five namespaced commands: `/redpill:run · :setup · :template · :policies · :explain`.
- SKILL.md rewritten around seven non-negotiables; README with product boundary + privacy.
- Sample apparel workbook in `examples/`.

## 1.0.0 — 2026-07-29
Initial open-source release: skill + standalone engine + marketplace packaging.
