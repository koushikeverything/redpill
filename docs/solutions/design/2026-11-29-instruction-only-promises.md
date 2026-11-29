---
category: design
tags: [instructions-vs-code, enforcement, plugin-commands, settings, review]
date: 2026-11-29
artifact: redpill 2.2.0 (claude-plugin)
---

# Instruction-only promises: a promise is real only when code carries it end to end

## Problem / symptoms

Red Pill told users things that sounded enforced and were not. None of them crashed,
failed a test, or looked wrong in a demo.

- `/redpill:setup` and `/redpill:policies` saved business rules "applied as hard
  constraints on future runs". The engine supported `--policies`, but neither the skill
  nor `/redpill:run` ever passed the flag. A saved rule changed nothing.
- Setup asked for a currency and a weekly budget. The engine had `--budget`; nothing
  passed it. The currency was hard-coded to ₹ in the engine and the cockpit.
- The policies file was written as free text; the engine expected four specific keys.
- "Convert Excel to CSV" was an instruction, so a deterministic pipeline began with an
  improvised step, different every conversation, needing a package that was not installed.
- SKILL.md said "the engine caps override swings". The engine only warned.
- A `buffer_factor` override was logged in provenance as applied and had no effect.

## Root cause

The artifact has two layers — prose the model follows and code that computes — and the
promises were written in the prose layer while the mechanism lived (or did not live) in
the code layer. Nothing connected the two:

1. **Save side and read side were built separately.** One command wrote a file; a
   different instruction was supposed to pass it on; no test crossed that boundary.
2. **Tests exercised the mechanism directly.** `test_policies_enforced_and_disclosed`
   proved the engine enforces a policy *when given the flag*. It could not see that the
   instructions never gave it. Green tests bought confidence in a path users never took.
3. **Prose has no compiler.** A sentence that names a flag, a key, or a guarantee is not
   checked against anything unless a test reads the sentence.

## Evidence

- Audit, 2026-11-28: `grep` for `--policies`, `--budget`, `--transfer-days` across
  `SKILL.md` and `commands/` returned only "read `.redpill/policies.json`" mentions.
- Override probe: `{"set": {"buffer_factor": 9}}` produced provenance
  `buffer_factor: user override (blank) -> 9` with buffer 126.0 = 84 × the default 1.5.
- Independent security review, finding 6: "Claims without a mechanism."
- **It recurred inside the fix.** The rewritten `commands/setup.md` said to save
  `retail_type` and `tracked_fields` "so the engine can read them". The engine reads
  neither. Found while writing this note, one day after fixing the original — which is
  the argument for enforcing it mechanically rather than by care.

## Failed approach

Fixing each instance by editing the sentence. It works once and decays: the next edit to
a command or a flag reintroduces the gap, and review by reading does not catch it —
three reviewers and the author all read the `setup.md` sentence above without noticing.

## Working solution

For every promise, name the code that carries it and close the loop with a test that
reads **both** layers.

1. **Move deterministic work into code.** The engine reads `.xlsx` itself; file intake is
   no longer an instruction.
2. **Let the code read the saved setting directly** where it can: `config.json` now
   supplies `budget`, `transfer_days`, `transfer_cost_per_unit` and `currency`, so the
   promise no longer depends on the model remembering a flag.
3. **One vocabulary, owned by the code.** `POLICY_KEYS` in the engine is the list of
   enforceable rules; commands must write those keys; anything else is reported in
   `warnings` as "NOT applied".
4. **Say what is not enforced.** Free-text rules go under `notes` and are described to
   the user as recorded, not enforced. `retail_type` and `tracked_fields` are labelled
   "context only".
5. **Never log an effect that did not happen.** Unknown override fields produce a warning,
   not a provenance line.

## Prevention / generalization

The rule: **a sentence that promises behaviour must point at a mechanism, and a test must
read the sentence.** This applies to any artifact that pairs instructions with code —
skills with scripts, plugins with commands, MCP servers with tool descriptions.

Three questions to ask of every instruction that names a guarantee:

- *Who passes it?* If the answer is "the model, if it remembers", either move it into
  code or pin the instruction text with a test.
- *Does the saved value have a reader?* Trace every key a command writes to the line of
  code that reads it. No reader means say "context only" or delete the question.
- *Does the test go through the path the user takes?* A test that calls the mechanism
  with the flag already set proves the mechanism, not the promise.

## Where future builders apply it

- **Design:** in the surface table, give every promise a "carried by" column
  (file:symbol). Rows that say "instruction" are risks to list, not features.
- **Build:** when a command writes a file, add the cross-layer test in the same unit.
- **Check:** the rubric's mechanism-reachability step already asks "X is enforced by Y:
  find Y, prove it runs". Extend it from security claims to every user-visible promise.

## Enforcement — what now catches this automatically

Tests in `tests/test_robustness.py`, run in CI on Python 3.8, 3.12 and Windows:

| Promise | Test |
|---|---|
| A profile key setup says the engine reads is read by the engine; a "context only" key is not silently used | `TestNoInstructionOnlyPromises.test_every_profile_key_setup_calls_engine_read_is_read_by_the_engine` |
| Every `--flag` named in SKILL.md and the commands exists in the engine | `TestNoInstructionOnlyPromises.test_every_flag_the_instructions_use_exists_in_the_engine` |
| Instructions pass `--policies`, `--config`, `--mappings`, `--overrides` | `TestPromisesKept.test_instructions_pass_every_profile_file_to_the_engine` |
| Setup and policies commands write the keys the engine enforces | `TestPromisesKept.test_setup_and_policies_commands_use_the_keys_the_engine_enforces` |
| A rule the engine cannot enforce is disclosed as not applied | `TestPromisesKept.test_unenforceable_rules_are_disclosed_as_not_applied` |
| An override that claims an effect has that effect | `TestPromisesKept.test_buffer_factor_override_changes_the_math_it_claims_to` |
| Profile budget and currency reach the run | `TestPromisesKept.test_profile_budget_and_currency_reach_the_run` |

Limit of this enforcement: the tests pin the *text* of the instructions and the *code*.
They do not prove a live model follows the text. That is what the triggering and
end-to-end runs in the check report cover, and those are not yet repeatable in CI.

## Not selected this run (still in the check report's candidates)

One learning per run. These remain in `docs/checks/2026-11-28-check.md` §6 and already
have their own tests: a cleanup fix that deletes files it did not write; a gate that
exits without running its cases; first-time platforms failing in the test harness.

## Pack candidates (for the next koushik-jr maintenance pass)

Observations from this run, each with its source. They are facts to verify, not rules.

| Observation | Source | Date |
|---|---|---|
| `${CLAUDE_PLUGIN_ROOT}` is substituted in plugin command bodies and skill bodies; `${CLAUDE_SKILL_DIR}` in skill bodies. Both missing from the claude-plugin pack. | code.claude.com/docs/en/skills.md and plugins-reference.md, read by two reviewer agents; confirmed live — headless runs invoked the engine by absolute path from a foreign working directory | 2026-11-28 |
| marketplace.json accepts a top-level `description`, `owner.url`, and `"source": "./"` for a root plugin; `claude plugin validate --strict` passes with them on CLI 2.1.316. | live validator output | 2026-11-28 |
| `bin/jr-doctor` reported "claude plugin eval available and ungated" on CLI 2.1.316; the pack still describes it as early-access gated (probed on 2.1.238). Not exercised here — no eval cases exist in this repo. | jr-doctor output | 2026-11-28 |
| A headless `claude -p` run with an expired sign-in emits one assistant message "Failed to authenticate: OAuth session expired and could not be refreshed", a `result` event with `subtype: "success"` and `is_error: true`, zero tool events, and process exit 1. A grader keyed on `subtype` alone would read it as a completed run. | stream-json output of seven runs | 2026-11-28 |
| `scripts/validate-plugin.py` in koushik-jr validates koushik-jr itself; run against another plugin it reports 13 "missing references/…" errors that do not apply. Only its description warnings ("Use when", "Not for") transfer. | script output | 2026-11-28 |
| A Windows checkout rewrites LF to CRLF by default, so any byte comparison between a packaged bundle and its source fails there unless `.gitattributes` pins `eol=lf` for the packaged files. Data fixtures need `-text`. | first Windows CI run, github actions run 46235440247 | 2026-11-29 |
| A plugin whose marketplace `source` is `"./"` ships the whole repository; here 48 MB including a 38 MB video. | spec reviewer, `git ls-files` | 2026-11-28 |
