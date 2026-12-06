# Technical Explanation — TaskForge (Coding Task Factory)

## 1. Problem and approach

AI coding benchmarks are usually hand-written, so they are small, leak into
training data, and go stale. TaskForge instead **generates** benchmark tasks
from a real repository: a pipeline consumes a task specification (feature
description + reference patch + tests) and emits a Harbor-conformant task
package. The same pipeline that produced the 5 sample packages in `tasks/`
can produce more from new specs — the factory, not the 5 tasks, is the
submission.

## 2. Design decisions

- **Base repository: pallets/click 8.5.1.** Python + pytest is the fastest
  stack to validate thoroughly here, Click is a real, well-tested library
  with a clean extension surface, and tag 8.5.1 is a recent stable release
  whose full suite passes at the chosen commit
  (`cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`, 2,434 passed / 24 skipped /
  1 xfailed). The other two permitted repos (zod, jsoncpp) would have
  needed a JS/C++ toolchain for the same depth of validation.
- **5 features, one behaviour each.** Every feature is a small, real,
  user-visible addition to Click's public API, chosen after grepping the
  8.5.1 source to confirm it does not already exist:
  1. Group aliases — `Group(aliases={...})` and
     `add_command(cmd, aliases=[...])`; resolution in `get_command()`,
     canonical name reported by `resolve_command()`, aliases shown in help.
  2. `max_count` — enforced in `Option.process_value()` after type casting,
     raising `UsageError` (exit 2). `max_count` without `count=True` is a
     `TypeError`; negative is a `ValueError`.
  3. `required_if` — checked in `Command.parse_args()` **after all
     parameters are parsed**, so option order on the command line does not
     matter. A truthy trigger (including a truthy default) makes the
     dependent option required; missing then raises `MissingParameter`.
  4. Choice suggestions — `difflib.get_close_matches(..., cutoff=0.6)` in
     `Choice.get_invalid_choice_message()`, opt-in via `suggest=True`.
     `difflib` is imported lazily inside the method so `click.types` stays
     light (the upstream `test_light_imports` test enforces this).
  5. Confirmation attempts — a counter in `termui.prompt()`; after N
     mismatched confirmations it echoes the limit message and raises
     `Abort`. `0` (default) preserves the historical unlimited loop. The
     option plumbing (`Option.confirmation_attempts`) forwards the value
     through `prompt_for_value()`.
- **One shared constructor hunk.** Tasks 02, 03 and 05 all add keyword
  arguments to `Option.__init__`; their solution patches therefore share
  the `Option.__init__` signature/storage hunk. Each patch is still
  self-contained and applies cleanly to the base commit on its own.
- **Deterministic, spec-driven generation.** Task specs are plain files
  (`instruction.md`, `solution.patch`, `tests/*.py`, `meta.json`).
  `pipeline.py` assembles packages mechanically: it stamps the base
  commit into `task.toml`, writes the Dockerfile, and copies the
  fail/pass lists. Re-running `pipeline.py` reproduces `tasks/` exactly.
- **Validation without Docker.** The build machine has no Docker, so
  Harbor runs were not possible. Every package was instead validated with
  the same two passes Harbor performs, executed with pytest in a fresh
  checkout: baseline (feature tests fail, regressions pass) and oracle
  (patch applied, everything passes). A mutation pass per task proves the
  tests actually detect a broken implementation. See VALIDATION.md.

## 3. Core assumptions

- The evaluated AI sees **only** `instruction.md`; every behaviour the
  tests check is stated there, including exact user-facing strings.
- Tasks start from a real commit where all tests pass; no task starts
  from a modified repository.
- Generated features must not exist upstream — verified by source grep
  for each of the 5 features (no `alias` support in `Group`, no
  `max_count`/`required_if`/`suggest` anywhere, no confirmation limit
  in `prompt()`).
- Feature tests use only Click's public API and `CliRunner`; they run
  with plain `pytest`, no network, no credentials.

## 4. Reused components

- pallets/click 8.5.1 (BSD-3-Clause) as the target repository.
- pytest (test runner), Python standard library only for the pipeline
  (`difflib` for suggestions, `subprocess`/`pathlib`/`json` for the factory).
- Harbor 0.25.x task-package layout (instruction / solution patch /
  tests with fail_to_pass + pass_to_pass / Dockerfile / task.toml).
  Harbor itself was **not** installed or run here (no Docker); the
  packages conform to its documented 0.25.x interface.

## 5. Model and tool declaration (honest)

- **No external LLM API was used** to generate tasks, code, or tests.
  No Claude Code API, no multimodal LLM API, no model API keys.
- The work was built by a Muse agent (Meta's personal AI agent) using
  deterministic, spec-driven construction: features were implemented by
  hand against the Click source, tests were written to the feature
  contract, and every result below was measured by running pytest.
- The pipeline contains no model calls at all: it assembles packages
  from spec files. A future version could add an LLM proposer for new
  feature ideas, but that is out of scope for this submission and is
  **not** claimed anywhere in the code, docs, or deck.

## 6. Task variation strategy

The 5 tasks differ in behaviour, code area, and interaction style, not
just wording: command dispatch (Group), option value validation
(count), cross-option dependency (required_if), type conversion error
reporting (Choice), and interactive prompting (termui). They touch
`core.py` (Group, Option, Command), `types.py` (Choice) and `termui.py`
(prompt) — three different subsystems.

## 7. Known limits

- Harbor/Docker validation not run in the build environment (no Docker);
  local pytest baseline/oracle is the evidence provided, with the exact
  Harbor commands documented for judges.
- No demo video was recorded in the time available; `DEMO.md` is a
  reproducible end-to-end walkthrough script, and the pipeline genuinely
  runs live (`python3 pipeline.py --validate`).
- The `required_if` check reads trigger values from `ctx.params` after
  parsing; a trigger supplied only via a prompt is not covered.
