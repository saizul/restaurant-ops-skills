#!/usr/bin/env python3
"""Cost every dish from its recipe and your ingredient prices: plate cost, food cost %, price at a target %.

ingredients.csv columns: ingredient, unit (kg, g, l, ml, pcs), price (per unit, what you pay),
    yield_pct (usable share after trimming/peeling, default 100)
recipes.csv columns: dish, ingredient, qty, unit (g, kg, ml, l, pcs), portions (portions the recipe makes, default 1)
menu.csv (optional) columns: dish, price (menu price), vat_included (yes/no, default no)

Food cost % = plate cost / net menu price. Suggested price = plate cost / target %, before VAT, rounded up to --round.
Prices and targets are yours: the script contains no market prices.

    python3 recipe_cost.py ingredients.csv recipes.csv --menu menu.csv --target 32 --vat 7.5

Exit codes: 0 = all dishes at or under target, 1 = some dish over target or missing data, 2 = error.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from collections import defaultdict

TO_BASE = {"g": ("kg", 0.001), "kg": ("kg", 1.0), "ml": ("l", 0.001), "l": ("l", 1.0), "pcs": ("pcs", 1.0),
           "pc": ("pcs", 1.0), "piece": ("pcs", 1.0), "dozen": ("pcs", 12.0)}  # fmt: skip


def read(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(fh)]


def num(v: str | None, default: float | None = None) -> float | None:
    s = (v or "").replace(",", "").strip()
    try:
        return float(s) if s else default
    except ValueError:
        return default


def base(unit: str) -> tuple[str, float]:
    u = unit.lower().strip()
    if u not in TO_BASE:
        raise ValueError(f"unknown unit {unit!r}")
    return TO_BASE[u]


def cost_recipes(ingredients: list[dict], recipes: list[dict]) -> dict[str, dict]:
    prices: dict[str, tuple[str, float]] = {}
    for row in ingredients:
        b, f = base(row.get("unit", ""))
        price = num(row.get("price"))
        if price is None:
            continue
        yld = (num(row.get("yield_pct"), 100.0) or 100.0) / 100
        prices[row["ingredient"].lower()] = (b, price / f / yld)  # price per usable base unit
    dishes: dict[str, dict] = defaultdict(lambda: {"cost": 0.0, "lines": [], "missing": [], "portions": 1.0})
    for row in recipes:
        d = dishes[row["dish"]]
        d["portions"] = num(row.get("portions"), d["portions"]) or 1.0
        ing = row.get("ingredient", "").lower()
        qty = num(row.get("qty"))
        if ing not in prices or qty is None:
            d["missing"].append(row.get("ingredient", "?"))
            continue
        b, f = base(row.get("unit", ""))
        pb, ppu = prices[ing]
        if b != pb:
            d["missing"].append(f"{row['ingredient']} (unit {row['unit']} vs price per {pb})")
            continue
        line = qty * f * ppu
        d["cost"] += line
        d["lines"].append((row["ingredient"], round(line, 2)))
    out = {}
    for dish, d in dishes.items():
        per = d["cost"] / d["portions"]
        lines = sorted(d["lines"], key=lambda x: -x[1])
        out[dish] = {"plate_cost": round(per, 2), "portions": d["portions"], "missing": d["missing"],
                     "top_ingredients": [(n, round(c / d["portions"], 2)) for n, c in lines[:3]]}  # fmt: skip
    return out


def price_dishes(costs: dict[str, dict], menu: list[dict] | None, target: float, vat: float, step: float) -> list[dict]:
    menu_by = {m["dish"]: m for m in (menu or [])}
    rows = []
    for dish, c in costs.items():
        r = {"dish": dish, **c, "menu_price": None, "net_price": None, "food_cost_pct": None, "status": "no price"}
        suggested = c["plate_cost"] / (target / 100)
        r["suggested_price"] = math.ceil(suggested / step) * step if step else round(suggested, 2)
        m = menu_by.get(dish)
        if m and num(m.get("price")):
            gross = num(m.get("price")) or 0.0
            net = gross / (1 + vat / 100) if m.get("vat_included", "no").lower() in ("yes", "y", "true", "1") else gross
            pct = c["plate_cost"] / net * 100 if net else None
            r.update({"menu_price": gross, "net_price": round(net, 2), "food_cost_pct": round(pct, 1) if pct else None})
            r["status"] = "over target" if pct and pct > target else "ok"
        if c["missing"]:
            r["status"] = "missing data"
        rows.append(r)
    rows.sort(key=lambda x: -(x["food_cost_pct"] or 0))
    return rows


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("ingredients")
    ap.add_argument("recipes")
    ap.add_argument("--menu", help="menu prices CSV (dish, price, vat_included)")
    ap.add_argument("--target", type=float, default=30.0, help="target food cost %% (30; set your own)")
    ap.add_argument("--vat", type=float, default=0.0, help="VAT %% on menu prices, if any (0)")
    ap.add_argument("--round", type=float, default=10.0, help="round suggested prices up to this step (10)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        costs = cost_recipes(read(a.ingredients), read(a.recipes))
        menu = read(a.menu) if a.menu else None
    except (OSError, ValueError, KeyError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    rows = price_dishes(costs, menu, a.target, a.vat, a.round)
    if a.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        print(
            f"Target food cost {a.target:g}%" + (f", menu prices include VAT {a.vat:g}% where marked" if a.vat else "")
        )
        print(
            "| Dish | Plate cost | Menu price | Food cost % | Price at target (before VAT) | Status | Biggest costs |"
        )
        print("|---|---:|---:|---:|---:|---|---|")
        for r in rows:
            top = ", ".join(f"{n} {c:g}" for n, c in r["top_ingredients"])
            mp = "-" if r["menu_price"] is None else f"{r['menu_price']:g}"
            pct = "-" if r["food_cost_pct"] is None else f"{r['food_cost_pct']:g}%"
            print(
                f"| {r['dish']} | {r['plate_cost']:g} | {mp} | {pct} | {r['suggested_price']:g} | "
                f"{r['status']} | {top} |"
            )
        for r in rows:
            if r["missing"]:
                print(f"  ! {r['dish']}: no price or unit mismatch for {', '.join(r['missing'])}")
    bad = [r for r in rows if r["status"] in ("over target", "missing data")]
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
