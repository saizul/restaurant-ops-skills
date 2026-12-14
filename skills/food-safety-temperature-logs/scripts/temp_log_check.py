#!/usr/bin/env python3
"""Check kitchen temperature logs: readings out of range, missed checks, repeat problems per unit.

log.csv columns: date (YYYY-MM-DD), time (HH:MM), unit (e.g. "Walk-in fridge"), type, temp_c, initials, action
    type is one of: fridge, freezer, hot-hold, cook, reheat, delivery-chilled, delivery-frozen
    (or set a type per unit with --unit-type "Bar fridge=fridge")

Default limits (common food safety guidance; your local rules and your food safety plan decide):
    fridge <= 5 C, freezer <= -18 C, hot-hold >= 63 C, cook (core) >= 75 C, reheat (core) >= 75 C,
    delivery-chilled <= 8 C, delivery-frozen <= -15 C
Override any of them with --limit "fridge<=8" --limit "cook>=70".

It also reports days with fewer than --per-day checks for a fridge, freezer or hot-hold unit, readings
out of range with no corrective action written, and units out of range on 2+ days (call a technician).

    python3 temp_log_check.py log.csv --per-day 2 --from 2026-12-08 --to 2026-12-14

Exit codes: 0 = all fine, 1 = problems found, 2 = error.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from datetime import date, timedelta

LIMITS: dict[str, tuple[str, float]] = {
    "fridge": ("<=", 5.0), "freezer": ("<=", -18.0), "hot-hold": (">=", 63.0), "cook": (">=", 75.0),
    "reheat": (">=", 75.0), "delivery-chilled": ("<=", 8.0), "delivery-frozen": ("<=", -15.0),
}  # fmt: skip
DAILY = {"fridge", "freezer", "hot-hold"}


def read(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(fh)]


def parse_limit(text: str) -> tuple[str, tuple[str, float]]:
    m = re.fullmatch(r"\s*([a-z-]+)\s*(<=|>=)\s*(-?\d+(?:\.\d+)?)\s*", text)
    if not m:
        raise ValueError(f"bad --limit {text!r}; use e.g. fridge<=8")
    return m.group(1), (m.group(2), float(m.group(3)))


def ok(temp: float, rule: tuple[str, float]) -> bool:
    op, lim = rule
    return temp <= lim if op == "<=" else temp >= lim


def check(rows: list[dict], limits: dict, unit_types: dict[str, str], per_day: int,
          start: date | None, end: date | None) -> dict:  # fmt: skip
    bad, no_action, errors = [], [], []
    counts: dict[tuple[str, date], int] = defaultdict(int)
    units: dict[str, str] = {}
    bad_days: dict[str, set[date]] = defaultdict(set)
    for r in rows:
        unit = r.get("unit", "?")
        kind = unit_types.get(unit.lower()) or r.get("type", "").lower()
        try:
            d = date.fromisoformat(r["date"])
            temp = float(r["temp_c"].replace(",", "."))
        except (KeyError, ValueError):
            errors.append(f"unreadable row: {r.get('date')} {r.get('time')} {unit} {r.get('temp_c')!r}")
            continue
        if (start and d < start) or (end and d > end):
            continue
        if kind not in limits:
            errors.append(f"{unit}: unknown type {kind!r}")
            continue
        units[unit] = kind
        counts[(unit, d)] += 1
        if not ok(temp, limits[kind]):
            op, lim = limits[kind]
            entry = {"date": d.isoformat(), "time": r.get("time", ""), "unit": unit, "temp_c": temp,
                     "limit": f"{op} {lim:g}", "action": r.get("action", ""),
                     "initials": r.get("initials", "")}  # fmt: skip
            bad.append(entry)
            bad_days[unit].add(d)
            if not entry["action"]:
                no_action.append(entry)
    missed = []
    days = sorted({d for _, d in counts})
    if days:
        first, last = start or days[0], end or days[-1]
        for unit, kind in sorted(units.items()):
            if kind not in DAILY:
                continue
            d = first
            while d <= last:
                n = counts.get((unit, d), 0)
                if n < per_day:
                    missed.append(f"{unit}: {n} of {per_day} checks on {d:%a %d %b}")
                d += timedelta(days=1)
    repeat = [f"{u}: out of range on {len(ds)} days ({', '.join(f'{x:%d %b}' for x in sorted(ds))})"
              for u, ds in sorted(bad_days.items()) if len(ds) >= 2]  # fmt: skip
    return {"out_of_range": bad, "no_corrective_action": no_action, "missed_checks": missed,
            "repeat_units": repeat, "errors": errors, "units": units}  # fmt: skip


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("log")
    ap.add_argument("--limit", action="append", default=[], help='override a limit, e.g. "fridge<=8"')
    ap.add_argument("--unit-type", action="append", default=[], help='set a unit\'s type, e.g. "Bar fridge=fridge"')
    ap.add_argument(
        "--per-day", type=int, default=2, help="checks expected per day for fridges, freezers, hot-hold (2)"
    )
    ap.add_argument("--from", dest="start", help="first day (YYYY-MM-DD)")
    ap.add_argument("--to", dest="end", help="last day (YYYY-MM-DD)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        limits = dict(LIMITS)
        limits.update(parse_limit(x) for x in a.limit)
        unit_types = {}
        for x in a.unit_type:
            k, _, v = x.partition("=")
            unit_types[k.strip().lower()] = v.strip().lower()
        start = date.fromisoformat(a.start) if a.start else None
        end = date.fromisoformat(a.end) if a.end else None
        r = check(read(a.log), limits, unit_types, a.per_day, start, end)
    except (OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print(f"{len(r['units'])} units checked")
        print(f"\nOut of range ({len(r['out_of_range'])}):")
        for b in r["out_of_range"]:
            act = b["action"] or "NO ACTION WRITTEN"
            print(f"  - {b['date']} {b['time']} {b['unit']}: {b['temp_c']:g} C (limit {b['limit']}) -> {act}")
        print(f"\nMissed checks ({len(r['missed_checks'])}):")
        for m in r["missed_checks"]:
            print(f"  - {m}")
        if r["repeat_units"]:
            print("\nRepeat problems (check the unit, call a technician):")
            for u in r["repeat_units"]:
                print(f"  - {u}")
        for e in r["errors"]:
            print(f"  ! {e}")
        print("\nLimits are common guidance; follow your local rules and food safety plan.")
    problems = r["out_of_range"] or r["missed_checks"] or r["errors"]
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
