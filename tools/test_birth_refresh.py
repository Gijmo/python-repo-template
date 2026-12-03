# SPDX-FileCopyrightText: 2026 Rob Fischer
#
# SPDX-License-Identifier: Apache-2.0

"""The python birth refresh: the floored lock's arguments."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import birth_refresh as br


def test_the_floored_lock_upgrades_under_fourteen_days():
    args = br.floored_lock_args()
    assert args[:4] == ["lock", "--upgrade", "--exclude-newer", "14 days"]


def test_every_fleet_package_takes_the_one_day_floor():
    args = br.floored_lock_args()
    for name in br.FLEET_PYPI:
        assert f"{name}=1 days" in args


def test_a_render_without_pyproject_is_left_alone(tmp_path):
    assert br.refresh(tmp_path) == 0


def test_usage_without_a_directory():
    assert br.main(["birth_refresh.py"]) == 2
