#!/usr/bin/env python3
"""TaskForge — Coding Task Factory pipeline (Innodata AI Hackathon, Track 1).

Generates Harbor 0.25.x task packages from the specs in ``specs/``.

Usage:
    python3 pipeline.py                 # generate tasks/ from specs/
    python3 pipeline.py --validate      # also run baseline/oracle pytest
                                        # checks in temp checkouts
    python3 pipeline.py --base-src DIR  # use a local click checkout
                                        # (default: clone pallets/click)

Each spec (``specs/<slug>/``) holds:
    instruction.md   the requirement document (only file the evaluated AI sees)
    solution.patch   reference implementation as a git patch vs base_commit
    tests/*.py       new feature tests
    meta.json        title, fail_to_pass / pass_to_pass test IDs, results

Each generated package (``tasks/<slug>/``) holds:
    instruction.md, solution/solution.patch, tests/*.py,
    tests/fail_to_pass.json, tests/pass_to_pass.json,
    environment/Dockerfile, task.toml
"""
import argparse, json, pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent
SPECS = ROOT / "specs"
TASKS = ROOT / "tasks"
REPO_URL = "https://github.com/pallets/click.git"
BASE_COMMIT = "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"

DOCKERFILE = f"""FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*
RUN git clone {REPO_URL} /repo \
    && cd /repo && git checkout {BASE_COMMIT} \
    && pip install --no-cache-dir -e . pytest
WORKDIR /repo
"""

TASK_TOML = """[task]
name = "{slug}"
repo = "pallets/click"
base_commit = "{base_commit}"
license = "BSD-3-Clause"

[harbor]
version = "0.25.x"
"""


def load_specs():
    specs = []
    for d in sorted(SPECS.iterdir()):
        if d.is_dir():
            meta = json.loads((d / "meta.json").read_text())
            specs.append((d, meta))
    return specs


def generate():
    if TASKS.exists():
        shutil.rmtree(TASKS)
    for spec_dir, meta in load_specs():
        slug = meta["slug"]
        out = TASKS / slug
        (out / "solution").mkdir(parents=True)
        (out / "tests").mkdir(parents=True)
        (out / "environment").mkdir(parents=True)
        (out / "instruction.md").write_text((spec_dir / "instruction.md").read_text())
        shutil.copy(spec_dir / "solution.patch", out / "solution" / "solution.patch")
        for tf in (spec_dir / "tests").glob("*.py"):
            shutil.copy(tf, out / "tests" / tf.name)
        (out / "tests" / "fail_to_pass.json").write_text(
            json.dumps(meta["fail_to_pass"], indent=2) + "\n")
        (out / "tests" / "pass_to_pass.json").write_text(
            json.dumps(meta["pass_to_pass"], indent=2) + "\n")
        (out / "environment" / "Dockerfile").write_text(DOCKERFILE)
        (out / "task.toml").write_text(
            TASK_TOML.format(slug=slug, base_commit=BASE_COMMIT))
        print(f"generated tasks/{slug} "
              f"({len(meta['fail_to_pass'])} fail_to_pass, "
              f"{len(meta['pass_to_pass'])} pass_to_pass)")
    print(f"\n{len(load_specs())} task packages generated in tasks/")


def _python():
    # The venv that has pytest installed (this build machine). Fall back
    # to the current interpreter; if it lacks pytest the run errors loudly.
    venv_py = pathlib.Path("/home/hatch/workspace/innodata/.venv/bin/python")
    return str(venv_py) if venv_py.exists() else sys.executable


def _pytest(cwd, testfile):
    env = dict(__import__("os").environ)
    env["PYTHONPATH"] = str(pathlib.Path(cwd) / "src")
    return subprocess.run(
        [_python(), "-m", "pytest", testfile, "-q", "-p", "no:cacheprovider"],
        cwd=cwd, env=env, capture_output=True, text=True, timeout=300)


def validate(base_src=None):
    """Baseline (feature tests fail) + oracle (patch applied, all pass)."""
    ok = True
    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td)
        for spec_dir, meta in load_specs():
            slug, test = meta["slug"], meta["test_file"]
            for mode in ("base", "oracle"):
                dest = td / slug / mode
                if base_src:
                    shutil.copytree(base_src, dest,
                                    ignore=shutil.ignore_patterns(".git"))
                else:
                    subprocess.run(["git", "clone", "--quiet", REPO_URL, str(dest)],
                                   check=True, timeout=300)
                    subprocess.run(["git", "-C", str(dest), "checkout", "--quiet",
                                    BASE_COMMIT], check=True, timeout=120)
                shutil.copy(spec_dir / "tests" / pathlib.Path(test).name,
                            dest / "tests" / pathlib.Path(test).name)
                if mode == "oracle":
                    patch = (ROOT / "tasks" / slug / "solution" / "solution.patch").read_bytes()
                    subprocess.run(["git", "apply"], input=patch, cwd=dest, check=True)
                r = _pytest(dest, test)
                out = r.stdout + r.stderr
                failed = [ln for ln in out.splitlines()
                          if ln.startswith("FAILED ")]
                if " passed" not in out and " failed" not in out:
                    print(f"{slug} [{mode}]: ERROR running pytest:\\n{out[-500:]}")
                    ok = False
                    continue
                print(f"{slug} [{mode}]: "
                      f"{'FAIL ' + str(len(failed)) if failed else 'all pass'}")
                if mode == "base" and not failed:
                    print(f"  !! baseline should fail feature tests"); ok = False
                if mode == "oracle" and failed:
                    print(f"  !! oracle should pass all tests"); ok = False
    print("validation:", "OK" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--validate", action="store_true")
    ap.add_argument("--base-src")
    args = ap.parse_args()
    generate()
    if args.validate:
        sys.exit(validate(args.base_src))
