# Task: Suggest the closest choice on invalid `Choice` values

## Context
Click 8.5.1's `Choice` type rejects an invalid value with a plain error
listing the valid choices. A small typo (for example `reed` instead of
`red`) gets no hint about the intended value. This task adds an opt-in
closest-match suggestion.

## Requirements

1. `click.Choice(["red", "green", "blue"], suggest=True)` enables
   suggestions. `suggest` defaults to `False`.
2. With `suggest=True`, an invalid value that is close to one of the
   choices produces an error message containing
   `Did you mean 'red'?` (with the closest choice substituted), for
   example `--color reed` suggests `'red'` and `--color gren` suggests
   `'green'`.
3. Valid values are unaffected.
4. With `suggest=False` (the default) the error message is exactly the
   historical one: no `Did you mean` text appears.
5. When the invalid value is not close to any choice (for example
   `zzzz`), no suggestion is appended.
6. Suggestions use a standard string-similarity measure with a
   conservative cutoff, so only genuinely close values are suggested.

## Constraints
- Do not change the behaviour of any existing Click feature. The full
  existing Click test suite must keep passing, including the light-import
  test: do not add a heavy top-level import to `click.types`.

## Verification
Run the provided tests with `pytest tests/test_task04_choice_suggest.py`.
