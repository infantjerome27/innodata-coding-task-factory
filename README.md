# TaskForge — Coding Task Factory

**Innodata AI Hackathon, Track 1: Coding Task Factory.**
An automated pipeline that generates realistic, testable feature-development
task packages for evaluating AI coding systems — built on
[pallets/click](https://github.com/pallets/click) 8.5.1.

## What it is

Instead of hand-writing benchmark tasks, TaskForge runs a pipeline over a
real open-source repository and produces 5 distinct feature-development
task packages. Each package is a Harbor 0.25.x task:

```
tasks/<slug>/
  instruction.md            the requirement (the only file the evaluated AI sees)
  solution/solution.patch   reference implementation as a git patch vs base_commit
  tests/<test file>.py      new feature tests
  tests/fail_to_pass.json   tests that fail before the solution, pass after it
  tests/pass_to_pass.json   regression tests that pass before and after
  environment/Dockerfile    builds the repo at the recorded base commit
  task.toml                 repo, base_commit, licence
```

Base repository: **pallets/click @ `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`
(tag 8.5.1)** — verified building and passing its full test suite
(2,434 passed, 24 skipped, 1 xfailed) before any task was generated.

## The 5 generated tasks

| # | Task | Feature |
|---|------|---------|
| 01 | `task-01-group-command-aliases` | Short aliases for `click.Group` subcommands (`ls` → `list`), shown in help |
| 02 | `task-02-count-option-max` | `max_count=N` cap for `count=True` options; over-use is a usage error |
| 03 | `task-03-required-if-option` | `required_if="other"` — an option required only when another option is given |
| 04 | `task-04-choice-suggestions` | `Choice(..., suggest=True)` appends `Did you mean 'red'?` to invalid-choice errors |
| 05 | `task-05-confirmation-attempt-limit` | `prompt(..., confirmation_attempts=N)` aborts after N mismatched confirmations |

All 5 features were verified **missing** in Click 8.5.1 (by grepping the
source) before being used. No bug-fix tasks, no features that already exist
upstream.

## Quick start

```bash
# 1. Generate the task packages from the specs (regenerates tasks/)
python3 pipeline.py

# 2. Re-run the full local validation (baseline + oracle, no Docker needed)
python3 pipeline.py --validate

# 3. Validate one task by hand (needs a click checkout at the base commit)
git clone https://github.com/pallets/click.git /tmp/click
cd /tmp/click && git checkout cf19179e8e2fd54c601378cec9e0d21bb12b6fb1
pip install -e . pytest
cp <repo>/tasks/task-01-group-command-aliases/tests/test_task01_aliases.py tests/
pytest tests/test_task01_aliases.py -q        # feature tests FAIL (baseline)
git apply <repo>/tasks/task-01-group-command-aliases/solution/solution.patch
pytest tests/test_task01_aliases.py -q        # all PASS (oracle)
```

## Harbor validation (judges' environment, Docker required)

```bash
pip install "harbor==0.25.*"
harbor run -p tasks/task-01-group-command-aliases -a nop    -k 1 -o out --no-delete -y  # expect reward 0.0
harbor run -p tasks/task-01-group-command-aliases -a oracle -k 1 -o out --no-delete -y  # expect reward 1.0
```

Harbor/Docker validation was **not** run during the build: the build machine
has no Docker. See [VALIDATION.md](VALIDATION.md) for the local pytest
baseline/oracle evidence that substitutes for it, and the exact commands
judges should run.

## Layout

```
pipeline.py            the factory: specs/ -> tasks/ (+ --validate)
specs/<slug>/          factory inputs: instruction.md, solution.patch,
                       tests/*.py, meta.json
tasks/<slug>/          generated Harbor task packages (do not edit by hand)
validation/            pytest logs for every baseline/oracle/mutation run
presentation/          IDEA SUBMISSION deck (TaskForge_Idea_Submission.pptx/pdf)
README.md              this file
TECHNICAL_EXPLANATION.md  design decisions, assumptions, tool declaration
VALIDATION.md          per-task validation evidence
DEMO.md                end-to-end walkthrough script (no video was recorded)
```

## Team

Team **BIT2BRAIN** (4 members): **Infant Jerome S** (team leader, infantjerome11@gmail.com), Sam Linus, Revati Gangadhar Chavadal, Vishal Vishwakarma.
