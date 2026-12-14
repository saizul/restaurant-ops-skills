import json

from conftest import FIXTURES, load_script, run_script

rc = load_script("staff-rota-check", "rota_check.py")
SCRIPT = ("staff-rota-check", "rota_check.py")


def s(name, day, start, end, role="server"):
    return {"staff": name, "role": role, "date": day, "start": start, "end": end}


def test_overnight_shift_and_rest():
    r = rc.check([s("A", "2026-12-18", "16:00", "00:30"), s("A", "2026-12-19", "08:00", "16:00")], [], 11, 48, 12)
    assert r["people"][0]["hours"] == 16.5
    assert r["problems"] == ["A: only 7.5 h rest between Sat 00:30 and Sat 08:00 (min 11)"]


def test_double_booking_and_limits():
    r = rc.check([s("B", "2026-12-18", "10:00", "23:30"), s("B", "2026-12-18", "20:00", "23:00")], [], 11, 12, 12)
    text = " | ".join(r["problems"])
    assert "double booked" in text
    assert "13.5-hour shift" in text
    assert "hours in the rota (limit 12)" in text


def test_cover_by_weekday_and_date():
    shifts = [s("A", "2026-12-18", "18:00", "23:00"), s("B", "2026-12-18", "20:00", "23:00")]
    need = [{"day": "fri", "role": "server", "start": "19:00", "end": "22:00", "min_staff": "2"}]
    gaps = rc.check(shifts, need, 11, 48, 12)["cover_gaps"]
    assert gaps == ["Fri 18 Dec server: 19:00-20:00 has as few as 1 of 2"]
    need_date = [{"day": "2026-12-18", "role": "server", "start": "20:00", "end": "22:00", "min_staff": "2"}]
    assert rc.check(shifts, need_date, 11, 48, 12)["cover_gaps"] == []


def test_cli_on_fixture():
    r = run_script(*SCRIPT, str(FIXTURES / "shifts.csv"), "--needs", str(FIXTURES / "needs.csv"))
    assert r.returncode == 1
    assert "Fri 18 Dec server: 19:00-22:00 has as few as 2 of 4" in r.stdout
    data = json.loads(run_script(*SCRIPT, str(FIXTURES / "shifts.csv"), "--min-rest", "7", "--json").stdout)
    assert data["problems"] == []
    assert len(data["people"]) == 6


def test_cli_errors():
    assert run_script(*SCRIPT, "nope.csv").returncode == 2
