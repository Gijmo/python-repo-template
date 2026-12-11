# SPDX-FileCopyrightText: 2026 Rob Fischer
#
# SPDX-License-Identifier: Apache-2.0

"""CLAUDE-INIT.md describes one repo, so the template must never render one."""

from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent / "template"


def test_template_renders_no_claude_init() -> None:
    assert TEMPLATE.is_dir()
    found = [str(p.relative_to(TEMPLATE)) for p in TEMPLATE.rglob("*CLAUDE-INIT.md*")]
    assert found == [], "CLAUDE-INIT.md belongs at the template repo's root, not in its payload"
