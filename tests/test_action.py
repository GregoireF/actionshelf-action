# SPDX-License-Identifier: Apache-2.0
"""Run the action's real script against fake `gh` and `uvx` commands that record their arguments.

The script comes straight out of action.yml, so the test cannot drift from what runs.
Linux and bash only, like the runners: `uv run --with ruamel.yaml --with pytest pytest tests`.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest
from ruamel.yaml import YAML

ROOT = Path(__file__).resolve().parents[1]
BASH = shutil.which("bash")
pytestmark = pytest.mark.skipif(BASH is None or os.name == "nt", reason="needs Linux bash, as on runners")


def script() -> str:
    data = YAML(typ="safe").load((ROOT / "action.yml").read_text(encoding="utf-8"))
    return next(s["run"] for s in data["runs"]["steps"] if s.get("name") == "actionshelf")


# The fake gh records each call; `release download` writes the wheel into --dir, and
# `attestation verify` fails when GH_VERIFY_FAILS is set.
FAKE_GH = """#!/usr/bin/env bash
printf "%s\\n" "$*" >> "$GH_LOG"
if [ "$1 $2" = "release download" ]; then
  while [ $# -gt 0 ]; do
    case "$1" in --pattern) pattern="$2" ;; --dir) dir="$2" ;; esac
    shift
  done
  mkdir -p "$dir" && touch "$dir/$pattern"
elif [ "$1 $2" = "attestation verify" ] && [ -n "${GH_VERIFY_FAILS:-}" ]; then
  echo "verification failed" >&2
  exit 1
fi
"""


def run(tmp: Path, **env: str) -> tuple[int, list[str], str, list[str]]:
    bindir = tmp / "bin"
    bindir.mkdir(exist_ok=True)
    log = tmp / "uvx.log"
    gh_log = tmp / "gh.log"
    fake = bindir / "uvx"
    fake.write_text('#!/usr/bin/env bash\nprintf "%s\\n" "$*" >> "$UVX_LOG"\n', encoding="utf-8")
    fake.chmod(0o755)
    gh = bindir / "gh"
    gh.write_text(FAKE_GH, encoding="utf-8")
    gh.chmod(0o755)
    full = {
        "PATH": f"{bindir}:{os.environ['PATH']}",
        "UVX_LOG": str(log),
        "GH_LOG": str(gh_log),
        "RUNNER_TEMP": str(tmp),
        "VERSION": "0.1.0",
        "WORKDIR": ".",
        "LEVEL": "1",
        "POLICY": ".github/actions-policy.json",
        **env,
    }
    done = subprocess.run([BASH, "-e", "-c", script()], env=full, capture_output=True, text=True, check=False)  # noqa: S603
    calls = log.read_text().splitlines() if log.exists() else []
    gh_calls = gh_log.read_text().splitlines() if gh_log.exists() else []
    return done.returncode, calls, done.stdout + done.stderr, gh_calls


@pytest.mark.parametrize(
    ("command", "expected"),
    [
        ("doctor", "doctor --format github"),
        ("sync-check", "sync --check"),
        ("baseline", "baseline --level 1"),
        ("policy-check", "policy --check .github/actions-policy.json"),
    ],
)
def test_each_command_runs_the_verified_wheel(tmp_path, command, expected):
    status, calls, out, _ = run(tmp_path, COMMAND=command)
    assert status == 0, out
    wheel = tmp_path / "actionshelf-0.1.0" / "actionshelf-0.1.0-py3-none-any.whl"
    assert calls == [f"--from {wheel} actionshelf -C . {expected}"]


def test_the_wheel_is_verified_before_it_runs(tmp_path):
    status, _, out, gh_calls = run(tmp_path, COMMAND="doctor")
    assert status == 0, out
    wheel = tmp_path / "actionshelf-0.1.0" / "actionshelf-0.1.0-py3-none-any.whl"
    assert gh_calls == [
        f"release download v0.1.0 --repo GregoireF/actionshelf --pattern {wheel.name} --dir {wheel.parent} --clobber",
        f"attestation verify {wheel} --repo GregoireF/actionshelf"
        " --signer-workflow GregoireF/actionshelf/.github/workflows/release.yml",
    ]


def test_a_failed_verification_stops_before_uvx(tmp_path):
    status, calls, out, _ = run(tmp_path, COMMAND="doctor", GH_VERIFY_FAILS="1")
    assert status != 0
    assert "verification failed" in out
    assert calls == []


@pytest.mark.parametrize(
    ("env", "message"),
    [
        ({"COMMAND": "deploy"}, "unknown command"),
        ({"COMMAND": "doctor", "VERSION": "0.1.0; curl evil"}, "version must be X.Y.Z"),
        ({"COMMAND": "doctor", "VERSION": ">=0"}, "version must be X.Y.Z"),
        ({"COMMAND": "baseline", "LEVEL": "4"}, "level must be 1, 2 or 3"),
    ],
)
def test_bad_inputs_stop_before_any_download(tmp_path, env, message):
    status, calls, out, gh_calls = run(tmp_path, **env)
    assert status == 2
    assert message in out
    assert calls == []
    assert gh_calls == []
