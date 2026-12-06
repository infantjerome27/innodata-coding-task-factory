# Task: Add conditionally required options with `required_if`

## Context
Click 8.5.1 options are either always required or never required. There is
no way to say "this option is required only when that option was given"
(for example `--token` is required only when `--auth` is passed). This task
adds `required_if` to `click.Option`.

## Requirements

1. `click.option("--token", required_if="auth")` declares that `--token`
   is required whenever the option named `auth` was given a truthy value.
2. When the trigger option is absent or falsy, the dependent option stays
   optional and its value is `None`.
3. When the trigger option is truthy and the dependent option is missing,
   parsing fails with exit code 2 and an error message containing the
   words `required` and the dependent option's name (for example `token`).
4. The order of options on the command line must not matter: the check
   runs after all options have been parsed.
5. `required_if` also accepts a sequence of option names; the dependent
   option is required when any of them is truthy.
6. A trigger option with a truthy default counts as given (for example an
   option `--mode` with `default="basic"` triggers `required_if="mode"`),
   while a falsy value (for example `--mode ""`) does not.

## Constraints
- Do not change the behaviour of any existing Click feature. The full
  existing Click test suite must keep passing.
- The check must not break prompting, defaults, or environment variables.

## Verification
Run the provided tests with `pytest tests/test_task03_required_if.py`.
