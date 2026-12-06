# Task: Limit confirmation attempts in `click.prompt()`

## Context
Click 8.5.1's `prompt()` with `confirmation_prompt=True` asks the user to
repeat the value, and on a mismatch it loops forever until the two entries
agree. There is no way to give up after a few mismatches. This task adds a
`confirmation_attempts` limit.

## Requirements

1. `click.prompt("Password", hide_input=True, confirmation_prompt=True,
   confirmation_attempts=N)` aborts after N mismatched confirmations.
2. On abort, the prompt raises `click.Abort` (non-zero exit) and the
   output contains `Too many mismatched confirmations.`
3. A mismatch followed by a matching pair still succeeds when the limit
   has not been reached.
4. `confirmation_attempts=0` (the default) keeps the historical unlimited
   behaviour: any number of mismatches followed by a match succeeds.
5. The limit is also available on options:
   `click.option("--secret", prompt=True, hide_input=True,
   confirmation_prompt=True, confirmation_attempts=1)` aborts after one
   mismatched confirmation.
6. The mismatch error `Error: The two entered values do not match.` is
   still printed for each mismatch.

## Constraints
- Do not change the behaviour of any existing Click feature. The full
  existing Click test suite must keep passing.

## Verification
Run the provided tests with `pytest tests/test_task05_confirm_attempts.py`.
