import json
from datetime import date

import pytest

from conftest import FIXTURES, load_script, run_script

tl = load_script("food-safety-temperature-logs", "temp_log_check.py")
SCRIPT = ("food-safety-temperature-logs", "temp_log_check.py")


def row(d, t, unit, kind, temp, action=""):
    return {"date": d, "time": t, "unit": unit, "type": kind, "temp_c": str(temp), "action": action}


def test_limits_both_directions():
    assert tl.ok(5, tl.LIMITS["fridge"])
    assert not tl.ok(5.1, tl.LIMITS["fridge"])
    assert tl.ok(63, tl.LIMITS["hot-hold"])
    assert not tl.ok(62, tl.LIMITS["hot-hold"])
    assert tl.parse_limit("fridge<=8") == ("fridge", ("<=", 8.0))
    with pytest.raises(ValueError):
        tl.parse_limit("fridge=8")


def test_out_of_range_missing_action_and_repeat():
    rows = [row("2026-12-01", "09:00", "F", "fridge", 7), row("2026-12-01", "17:00", "F", "fridge", 4),
            row("2026-12-02", "09:00", "F", "fridge", 6, "moved food"), row("2026-12-02", "17:00", "F", "fridge", 3)]  # fmt: skip
    r = tl.check(rows, tl.LIMITS, {}, 2, None, None)
    assert len(r["out_of_range"]) == 2
    assert len(r["no_corrective_action"]) == 1
    assert r["repeat_units"] == ["F: out of range on 2 days (01 Dec, 02 Dec)"]
    assert r["missed_checks"] == []


def test_missed_checks_unit_type_and_window():
    rows = [row("2026-12-01", "09:00", "Bar fridge", "", "4"), row("2026-12-03", "09:00", "Bar fridge", "", "4")]
    r = tl.check(rows, tl.LIMITS, {"bar fridge": "fridge"}, 1, None, None)
    assert r["missed_checks"] == ["Bar fridge: 0 of 1 checks on Wed 02 Dec"]
    r = tl.check(rows, tl.LIMITS, {"bar fridge": "fridge"}, 1, date(2026, 12, 3), date(2026, 12, 3))
    assert r["missed_checks"] == []
    unknown = tl.check(rows, tl.LIMITS, {}, 1, None, None)
    assert unknown["errors"][0].startswith("Bar fridge: unknown type")


def test_cli_on_fixture():
    r = run_script(*SCRIPT, str(FIXTURES / "temp_log.csv"))
    assert r.returncode == 1
    assert "Freezer 1: 1 of 2 checks on Sun 13 Dec" in r.stdout
    assert "Beef burger patty: 71 C (limit >= 75) -> NO ACTION WRITTEN" in r.stdout
    data = json.loads(run_script(*SCRIPT, str(FIXTURES / "temp_log.csv"), "--limit", "cook>=70", "--json").stdout)
    assert len(data["out_of_range"]) == 4
    assert len(data["no_corrective_action"]) == 1


def test_cli_errors():
    assert run_script(*SCRIPT, str(FIXTURES / "temp_log.csv"), "--limit", "bad").returncode == 2
    assert run_script(*SCRIPT, "nope.csv").returncode == 2
