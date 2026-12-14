# SPDX-License-Identifier: Apache-2.0
"""Run the action's real script against a fake `uvx` that records its arguments.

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


def run(tmp: Path, **env: str) -> tuple[int, list[str], str]:
    bindir = tmp / "bin"
    bindir.mkdir(exist_ok=True)
    log = tmp / "uvx.log"
    fake = bindir / "uvx"
    fake.write_text('#!/usr/bin/env bash\nprintf "%s\\n" "$*" >> "$UVX_LOG"\n', encoding="utf-8")
    fake.chmod(0o755)
    full = {
        "PATH": f"{bindir}:{os.environ['PATH']}",
        "UVX_LOG": str(log),
        "VERSION": "0.1.0",
        "WORKDIR": ".",
        "LEVEL": "1",
        "POLICY": ".github/actions-policy.json",
        **env,
    }
    done = subprocess.run([BASH, "-e", "-c", script()], env=full, capture_output=True, text=True, check=False)  # noqa: S603
    calls = log.read_text().splitlines() if log.exists() else []
    return done.returncode, calls, done.stdout + done.stderr


@pytest.mark.parametrize(
    ("command", "expected"),
    [
        ("doctor", "actionshelf==0.1.0 -C . doctor --format github"),
        ("sync-check", "actionshelf==0.1.0 -C . sync --check"),
        ("baseline", "actionshelf==0.1.0 -C . baseline --level 1"),
        ("policy-check", "actionshelf==0.1.0 -C . policy --check .github/actions-policy.json"),
    ],
)
def test_each_command_runs_the_matching_actionshelf_call(tmp_path, command, expected):
    status, calls, out = run(tmp_path, COMMAND=command)
    assert status == 0, out
    assert calls == [expected]


@pytest.mark.parametrize(
    ("env", "message"),
    [
        ({"COMMAND": "deploy"}, "unknown command"),
        ({"COMMAND": "doctor", "VERSION": "0.1.0; curl evil"}, "version must be X.Y.Z"),
        ({"COMMAND": "doctor", "VERSION": ">=0"}, "version must be X.Y.Z"),
        ({"COMMAND": "baseline", "LEVEL": "4"}, "level must be 1, 2 or 3"),
    ],
)
def test_bad_inputs_stop_before_uvx(tmp_path, env, message):
    status, calls, out = run(tmp_path, **env)
    assert status == 2
    assert message in out
    assert calls == []
