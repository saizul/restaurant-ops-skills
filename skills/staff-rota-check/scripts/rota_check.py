#!/usr/bin/env python3
"""Check a restaurant staff rota against the cover you need, rest between shifts and weekly hours.

shifts.csv columns: staff, role, date (YYYY-MM-DD), start (HH:MM), end (HH:MM; past midnight is fine)
needs.csv columns: day (mon..sun or a date), role, start, end, min_staff
    e.g. "fri,server,19:00,22:00,4" means at least 4 servers on every Friday from 19:00 to 22:00.

Checks:
  * cover: every 30-minute slot of each need has at least min_staff people of that role
  * double booking: one person in two overlapping shifts
  * rest: fewer than --min-rest hours between one shift's end and the same person's next start
  * hours: more than --max-week hours per person in the rota, or more than --max-shift hours in one shift
The limits are settings, not law: set them from your contracts and your country's labour rules.

    python3 rota_check.py shifts.csv --needs needs.csv --min-rest 11 --max-week 48

Exit codes: 0 = no problems, 1 = problems found, 2 = error.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict
from datetime import datetime, timedelta

DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
SLOT = timedelta(minutes=30)


def read(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(fh)]


def span(day: str, start: str, end: str) -> tuple[datetime, datetime]:
    s = datetime.strptime(f"{day} {start}", "%Y-%m-%d %H:%M")
    e = datetime.strptime(f"{day} {end}", "%Y-%m-%d %H:%M")
    if e <= s:
        e += timedelta(days=1)
    return s, e


def check(shifts: list[dict], needs: list[dict], min_rest: float, max_week: float, max_shift: float) -> dict:
    parsed, errors = [], []
    for r in shifts:
        try:
            s, e = span(r["date"], r["start"], r["end"])
        except (KeyError, ValueError) as exc:
            errors.append(f"bad shift row {r}: {exc}")
            continue
        parsed.append({"staff": r.get("staff", "?"), "role": r.get("role", "").lower(), "start": s, "end": e})
    by_person: dict[str, list[dict]] = defaultdict(list)
    for p in parsed:
        by_person[p["staff"]].append(p)
    people = []
    for name, items in sorted(by_person.items()):
        items.sort(key=lambda x: x["start"])
        hours = sum((i["end"] - i["start"]).total_seconds() / 3600 for i in items)
        if hours > max_week:
            errors.append(f"{name}: {hours:g} hours in the rota (limit {max_week:g})")
        for i in items:
            h = (i["end"] - i["start"]).total_seconds() / 3600
            if h > max_shift:
                errors.append(f"{name}: {h:g}-hour shift on {i['start']:%a %d %b} (limit {max_shift:g})")
        for a, b in zip(items, items[1:], strict=False):
            gap = (b["start"] - a["end"]).total_seconds() / 3600
            if gap < 0:
                errors.append(
                    f"{name}: double booked {a['start']:%a %H:%M}-{a['end']:%H:%M} "
                    f"and {b['start']:%H:%M}-{b['end']:%H:%M}"
                )
            elif gap < min_rest:
                errors.append(
                    f"{name}: only {gap:g} h rest between {a['end']:%a %H:%M} "
                    f"and {b['start']:%a %H:%M} (min {min_rest:g})"
                )
        people.append({"staff": name, "shifts": len(items), "hours": round(hours, 2)})
    gaps = []
    if parsed and needs:
        first = min(p["start"].date() for p in parsed)
        last = max(p["start"].date() for p in parsed)
        d = first
        while d <= last:
            for n in needs:
                key = n.get("day", "").lower()[:3] if not n.get("day", "")[:1].isdigit() else n.get("day", "")
                if key not in (DAYS[d.weekday()], d.isoformat()):
                    continue
                try:
                    s, e = span(d.isoformat(), n["start"], n["end"])
                    need = int(n.get("min_staff") or 1)
                except (KeyError, ValueError) as exc:
                    errors.append(f"bad need row {n}: {exc}")
                    continue
                role = n.get("role", "").lower()
                t, short = s, []
                while t < e:
                    have = sum(1 for p in parsed if p["role"] == role and p["start"] <= t and p["end"] >= t + SLOT)
                    if have < need:
                        short.append((t, have))
                    t += SLOT
                if short:
                    lo = min(h for _, h in short)
                    gaps.append(
                        f"{d:%a %d %b} {role}: {short[0][0]:%H:%M}-{short[-1][0] + SLOT:%H:%M} "
                        f"has as few as {lo} of {need}"
                    )
            d += timedelta(days=1)
    return {"people": people, "problems": errors, "cover_gaps": gaps}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("shifts")
    ap.add_argument("--needs", help="minimum staff per role and time (day, role, start, end, min_staff)")
    ap.add_argument("--min-rest", type=float, default=11.0, help="minimum hours between shifts (11)")
    ap.add_argument("--max-week", type=float, default=48.0, help="maximum hours per person in the rota (48)")
    ap.add_argument("--max-shift", type=float, default=12.0, help="maximum hours in one shift (12)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        r = check(read(a.shifts), read(a.needs) if a.needs else [], a.min_rest, a.max_week, a.max_shift)
    except OSError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print("| Staff | Shifts | Hours |")
        print("|---|---:|---:|")
        for p in r["people"]:
            print(f"| {p['staff']} | {p['shifts']} | {p['hours']:g} |")
        print("\nCover gaps:" if r["cover_gaps"] else "\nCover: every need is met.")
        for g in r["cover_gaps"]:
            print(f"  - {g}")
        print("Problems:" if r["problems"] else "No rest, hours or double-booking problems.")
        for p in r["problems"]:
            print(f"  - {p}")
    return 1 if r["problems"] or r["cover_gaps"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
