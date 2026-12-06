# Validation Evidence — TaskForge

Base repository: **pallets/click @ `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1` (tag 8.5.1)**.
Base suite at that commit (full run, before any change): **2,434 passed, 24 skipped, 1 xfailed**.
Full suite in the cumulative tree (all 5 features implemented together, plus all 27 new tests): **2,461 passed, 24 skipped, 1 xfailed, 0 failed** (2,434 + 27 new tests). Each task package is graded independently from the base commit, exactly as Harbor does — see Method.

## Method (Harbor-equivalent, run with pytest — no Docker on the build machine)

For each task, in a **fresh copy** of pristine click 8.5.1:
- **Baseline (`nop` equivalent):** copy the task's new tests in, run `pytest`. Feature tests must FAIL; regression tests must PASS. (Harbor reward 0.0.)
- **Oracle:** apply the task's `solution.patch`, run the same tests. **All must PASS.** (Harbor reward 1.0.)
- **Mutation:** deliberately break one line of the solution, re-run. Feature tests must FAIL again — proving the tests detect a broken implementation.
- **Regression:** the full click suite in the cumulative tree (all 5 features + all 27 new tests) must pass (see above). Each task's `solution.patch` is minimal — it contains only that task's own changes — and is verified to apply cleanly to the pristine base commit on its own.

Harbor itself was **not** run here: the build machine has no Docker (`docker: command not found`).
Packages are Harbor 0.25.x conformant. Judges should run:
```bash
pip install "harbor==0.25.*"
harbor run -p tasks/<slug> -a nop    -k 1 -o out --no-delete -y  # expect reward 0.0
harbor run -p tasks/<slug> -a oracle -k 1 -o out --no-delete -y  # expect reward 1.0
```

## Per-task results

### task-01-group-command-aliases
- Patch applies cleanly to base commit: **yes** (`git apply`, verified).
- Baseline: 0 passed, 7 failed — fail_to_pass: 7 tests.
- Oracle: 7 passed, 0 failed.
- Mutation (src/click/core.py): 4 passed, 3 failed — feature tests fail again, as required.
- fail_to_pass (7):
  - `tests/test_task01_aliases.py::test_add_command_aliases`
  - `tests/test_task01_aliases.py::test_alias_collision_rejected`
  - `tests/test_task01_aliases.py::test_alias_invokes_command`
  - `tests/test_task01_aliases.py::test_alias_second_command`
  - `tests/test_task01_aliases.py::test_alias_shown_in_help`
  - `tests/test_task01_aliases.py::test_canonical_name_still_works`
  - `tests/test_task01_aliases.py::test_unknown_command_still_errors`

### task-02-count-option-max
- Patch applies cleanly to base commit: **yes** (`git apply`, verified).
- Baseline: 1 passed, 5 failed — fail_to_pass: 5 tests.
- Oracle: 6 passed, 0 failed.
- Mutation (src/click/core.py): 3 passed, 3 failed — feature tests fail again, as required.
- fail_to_pass (5):
  - `tests/test_task02_max_count.py::test_count_above_max_is_usage_error`
  - `tests/test_task02_max_count.py::test_count_above_max_long_form`
  - `tests/test_task02_max_count.py::test_count_below_max_ok`
  - `tests/test_task02_max_count.py::test_count_within_max_ok`
  - `tests/test_task02_max_count.py::test_max_zero_rejects_any_use`

### task-03-required-if-option
- Patch applies cleanly to base commit: **yes** (`git apply`, verified).
- Baseline: 0 passed, 5 failed — fail_to_pass: 5 tests.
- Oracle: 5 passed, 0 failed.
- Mutation (src/click/core.py): 3 passed, 2 failed — feature tests fail again, as required.
- fail_to_pass (5):
  - `tests/test_task03_required_if.py::test_missing_when_trigger_absent_ok`
  - `tests/test_task03_required_if.py::test_missing_when_trigger_present_errors`
  - `tests/test_task03_required_if.py::test_present_when_trigger_present_ok`
  - `tests/test_task03_required_if.py::test_required_if_with_value_trigger`
  - `tests/test_task03_required_if.py::test_trigger_given_as_flag_after_dependent`

### task-04-choice-suggestions
- Patch applies cleanly to base commit: **yes** (`git apply`, verified).
- Baseline: 0 passed, 5 failed — fail_to_pass: 5 tests.
- Oracle: 5 passed, 0 failed.
- Mutation (src/click/types.py): 3 passed, 2 failed — feature tests fail again, as required.
- fail_to_pass (5):
  - `tests/test_task04_choice_suggest.py::test_no_close_match_no_suggestion`
  - `tests/test_task04_choice_suggest.py::test_suggest_off_keeps_old_message`
  - `tests/test_task04_choice_suggest.py::test_typo_suggests_closest_choice`
  - `tests/test_task04_choice_suggest.py::test_typo_suggests_green`
  - `tests/test_task04_choice_suggest.py::test_valid_choice_unaffected`

### task-05-confirmation-attempt-limit
- Patch applies cleanly to base commit: **yes** (`git apply`, verified).
- Baseline: 1 passed, 3 failed — fail_to_pass: 3 tests.
- Oracle: 4 passed, 0 failed.
- Mutation (src/click/termui.py): 2 passed, 2 failed — feature tests fail again, as required.
- fail_to_pass (3):
  - `tests/test_task05_confirm_attempts.py::test_aborts_after_max_mismatches`
  - `tests/test_task05_confirm_attempts.py::test_mismatch_then_match_succeeds`
  - `tests/test_task05_confirm_attempts.py::test_option_confirmation_attempts_wired_through`

## Logs

Full pytest output for every run is in `validation/` (`<slug>-baseline.log`, `<slug>-oracle.log`, `<slug>-mutation.log`, `full-suite-all-patches.log`).

## Failure cases found and fixed during the build

- Two upstream regressions were caught by the full-suite run and fixed before delivery: (1) a top-level `import difflib` in `click/types.py` broke `test_light_imports` — fixed by importing `difflib` lazily inside the suggestion method; (2) adding `suggest` to `Choice.to_info_dict()` broke `test_parameter[Choice ParamType]` — fixed by keeping the attribute out of the info dict. After the fixes the full suite is green (2,461 passed, 0 failed).
- One implementation bug was caught by the task-03 tests: using `_()` (gettext) inside `Command.parse_args()` collided with the function's own `_` throwaway variable — fixed by building the message with a plain f-string.