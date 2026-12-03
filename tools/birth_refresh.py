# SPDX-FileCopyrightText: 2026 Rob Fischer
#
# SPDX-License-Identifier: Apache-2.0

"""Lock a fresh render's dependencies under the fleet's release-age floor.

The ONE refresh for a python birth. The Scaffolder birth Job runs it from this
template at the birth tag, and foundry-tools' template:newborn-python runs the
pull's own copy before it builds the render, so a pin or refresh change here is
graded with the newborn it makes.

Two locks. The first resolves with --upgrade under Renovate's floors: 14 days,
and 1 day for the fleet's own packages, which devpi now serves with PEP 700
upload-time (flux devpi-upload-time, lovelace91-008; before it uv dropped every
fleet file under --exclude-newer). uv writes the floor into uv.lock's [options], and a
later `uv sync --locked` without the flags calls that lock stale, so the second,
plain lock re-resolves preferring the locked versions: the floored picks stay
and the options go.

Usage: python3 tools/birth_refresh.py <rendered-dir>
"""

from __future__ import annotations

import asyncio
import shutil
import sys
from pathlib import Path

PUBLIC_DAYS = 14
FLEET_DAYS = 1
FLEET_PYPI = ("forge-testkit", "chaos", "stellar-core", "thalassa", "urania", "loutron")


def floored_lock_args() -> list[str]:
    """List the arguments of the floored `uv lock`."""
    args = ["lock", "--upgrade", "--exclude-newer", f"{PUBLIC_DAYS} days"]
    for name in FLEET_PYPI:
        args += ["--exclude-newer-package", f"{name}={FLEET_DAYS} days"]
    return args


async def _exec(argv: list[str], cwd: Path) -> int:
    proc = await asyncio.create_subprocess_exec(*argv, cwd=cwd)
    return await proc.wait()


def uv(cwd: Path, args: list[str]) -> int:
    """Run `uv args...` in cwd and answer its exit code."""
    binary = shutil.which("uv")
    if binary is None:
        print("birth-refresh: uv is not on PATH", file=sys.stderr)
        return 127
    print("birth-refresh: uv", " ".join(args), flush=True)
    return asyncio.run(_exec([binary, *args], cwd))


def refresh(cwd: Path) -> int:
    """Lock cwd under the floor, then plainly; answer the first non-zero exit."""
    if not (cwd / "pyproject.toml").exists():
        print("birth-refresh: no pyproject.toml", flush=True)
        return 0
    return uv(cwd, floored_lock_args()) or uv(cwd, ["lock"])


def main(argv: list[str]) -> int:
    """Entry point: refresh the render named by argv[1]."""
    if len(argv) != 2:
        print("usage: birth_refresh.py <rendered-dir>", file=sys.stderr)
        return 2
    return refresh(Path(argv[1]).resolve())


if __name__ == "__main__":
    sys.exit(main(sys.argv))
