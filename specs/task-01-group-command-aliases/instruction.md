# Task: Add command aliases to `click.Group`

## Context
Click 8.5.1 groups have no way to give a subcommand a short alias. Users
must type the full command name every time (for example `list` instead of
`ls`). This task adds alias support to `click.Group`.

## Requirements

1. `click.Group` accepts a new keyword argument `aliases`, a mapping from
   alias name to canonical command name, for example
   `click.group(aliases={"ls": "list", "rm": "remove"})`.
2. Invoking the group with an alias runs the canonical command with the
   same arguments, for example `cli ls` behaves exactly like `cli list`.
3. The canonical command name keeps working unchanged.
4. `Group.add_command(cmd, name=None, aliases=None)` also accepts a
   sequence of aliases for that command, for example
   `cli.add_command(status, aliases=["st", "stat"])`.
5. Registering an alias that collides with an existing command name or an
   existing alias raises `ValueError`.
6. The group's `--help` output shows each alias next to its command, in the
   form `list  List items. (alias: ls)`. The word "alias" must appear in
   the help text for a command that has aliases.
7. An unknown command name still fails with `No such command`.
8. When a command is invoked through an alias, the invoked subcommand
   reported by the group is the canonical name, not the alias.

## Constraints
- Do not change the behaviour of any existing Click feature. The full
  existing Click test suite must keep passing.
- Aliases are not listed as separate commands in help or in
  `Group.list_commands()`.

## Verification
Run the provided tests with `pytest tests/test_task01_aliases.py`.
