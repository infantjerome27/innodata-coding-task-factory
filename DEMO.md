# Demo walkthrough — TaskForge (no video was recorded)

Run this live, end to end, in about 3 minutes. Everything below was
executed during the build; the pipeline genuinely runs.

```bash
# 1. Generate all 5 Harbor task packages from the specs
python3 pipeline.py
# -> 5 task packages generated in tasks/

# 2. Validate them: baseline (feature tests fail) + oracle (all pass)
python3 pipeline.py --validate
# -> task-01 ... [base]: FAIL 7 / [oracle]: all pass
# -> task-02 ... [base]: FAIL 5 / [oracle]: all pass
# -> task-03 ... [base]: FAIL 5 / [oracle]: all pass
# -> task-04 ... [base]: FAIL 5 / [oracle]: all pass
# -> task-05 ... [base]: FAIL 3 / [oracle]: all pass
# -> validation: OK

# 3. Inspect one package
ls tasks/task-01-group-command-aliases/
# instruction.md  solution/solution.patch  tests/  environment/Dockerfile  task.toml

# 4. Show a generated feature working (after applying its patch to click)
#    e.g. task 01: `cli ls` invokes the `list` command; help shows "(alias: ls)".
```

No demo video exists for this submission. The live prototype demo is the
pipeline run above.
