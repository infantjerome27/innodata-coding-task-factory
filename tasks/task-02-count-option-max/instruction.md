# Task: Cap `count` options with `max_count`

## Context
Click 8.5.1 supports `count=True` options (for example `-v` / `--verbose`
repeated to raise verbosity), but there is no way to cap how many times the
flag may be given. A user can pass `-vvvvvvvv` without any error. This task
adds a `max_count` limit.

## Requirements

1. `click.option(..., count=True, max_count=N)` accepts a new keyword
   argument `max_count` (an integer >= 0).
2. Repeating the flag up to N times works normally and the callback
   receives the count (for example `-vvv` with `max_count=3` gives 3).
3. Repeating the flag more than N times is a usage error: exit code 2 and
   an error message containing `at most 3 times` (with N substituted).
   This applies to both the short form (`-vvvv`) and the long form
   (`--verbose --verbose --verbose --verbose`).
4. `max_count=0` rejects any use of the flag.
5. Passing `max_count` without `count=True` raises `TypeError` at
   decoration time.
6. Passing a negative `max_count` raises `ValueError`.
7. Behaviour of plain `count=True` options without `max_count` is unchanged.

## Constraints
- Do not change the behaviour of any existing Click feature. The full
  existing Click test suite must keep passing.

## Verification
Run the provided tests with `pytest tests/test_task02_max_count.py`.
