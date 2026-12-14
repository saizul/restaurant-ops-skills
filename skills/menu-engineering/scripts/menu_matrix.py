#!/usr/bin/env python3
"""Menu engineering: sort dishes into stars, plowhorses, puzzles and dogs from your sales and plate costs.

sales.csv columns: dish, qty (portions sold in the period), price (net menu price), category (optional)
    Several rows per dish (e.g. one per day) are added up; price is taken as the sold-qty weighted average.
costs.csv columns: dish, plate_cost  (from recipe_cost.py --json or your own costing)

Classic method (Kasavana and Smith): within each category
  * popularity is high when a dish's share of portions is at least 70% of an equal share (1 / number of dishes)
  * profit is high when its contribution margin (price - plate cost) is at least the category's
    sold-weighted average margin
  star = high/high, plowhorse = popular but low margin, puzzle = high margin but unpopular, dog = low/low

    python3 menu_matrix.py sales.csv costs.csv --by-category

Exit codes: 0 = ok, 1 = some dishes have no cost or a negative margin, 2 = error.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict

ACTIONS = {
    "star": "keep quality and portion; feature it",
    "plowhorse": "raise price slightly or cut plate cost; pair with high-margin sides",
    "puzzle": "move to a better menu spot, rename or recommend it; check the price",
    "dog": "rework or remove, unless it serves a purpose (kids, dietary)",
}


def read(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(fh)]


def num(v: str | None) -> float | None:
    try:
        return float((v or "").replace(",", "")) if (v or "").strip() else None
    except ValueError:
        return None


def analyse(sales: list[dict], costs: dict[str, float], by_category: bool, threshold: float = 0.7) -> dict:
    agg: dict[str, dict] = {}
    for row in sales:
        dish = row.get("dish", "")
        qty, price = num(row.get("qty")) or 0.0, num(row.get("price"))
        a = agg.setdefault(dish, {"dish": dish, "category": row.get("category", "") or "all", "qty": 0.0, "rev": 0.0})
        a["qty"] += qty
        if price is not None:
            a["rev"] += qty * price
    problems, groups = [], defaultdict(list)
    for a in agg.values():
        a["price"] = round(a["rev"] / a["qty"], 2) if a["qty"] else 0.0
        cost = costs.get(a["dish"])
        if cost is None:
            problems.append(f"{a['dish']}: no plate cost")
            continue
        a["plate_cost"] = cost
        a["margin"] = round(a["price"] - cost, 2)
        if a["margin"] < 0:
            problems.append(f"{a['dish']}: sells below plate cost ({a['price']:g} vs {cost:g})")
        groups[a["category"] if by_category else "all"].append(a)
    rows = []
    for cat, items in groups.items():
        total_qty = sum(i["qty"] for i in items) or 1.0
        avg_margin = sum(i["margin"] * i["qty"] for i in items) / total_qty
        pop_line = threshold / len(items)
        for i in items:
            i["mix_pct"] = round(i["qty"] / total_qty * 100, 1)
            popular = i["qty"] / total_qty >= pop_line
            profitable = i["margin"] >= avg_margin
            i["class"] = {(True, True): "star", (True, False): "plowhorse", (False, True): "puzzle",
                          (False, False): "dog"}[(popular, profitable)]  # fmt: skip
            i["total_margin"] = round(i["margin"] * i["qty"], 2)
            i["group"] = cat
            i["group_avg_margin"] = round(avg_margin, 2)
            i["popularity_line_pct"] = round(pop_line * 100, 1)
            i["action"] = ACTIONS[i["class"]]
            rows.append(i)
    order = ["star", "plowhorse", "puzzle", "dog"]
    rows.sort(key=lambda r: (r["group"], order.index(r["class"]), -r["total_margin"]))
    for r in rows:
        r.pop("rev", None)
    return {"dishes": rows, "problems": problems}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("sales")
    ap.add_argument("costs")
    ap.add_argument("--by-category", action="store_true", help="compare dishes only within their category")
    ap.add_argument("--threshold", type=float, default=0.7, help="popularity line as a share of an equal mix (0.7)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        costs = {r["dish"]: float(r["plate_cost"]) for r in read(a.costs) if r.get("plate_cost")}
        result = analyse(read(a.sales), costs, a.by_category, a.threshold)
    except (OSError, ValueError, KeyError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        group = None
        for r in result["dishes"]:
            if r["group"] != group:
                group = r["group"]
                print(
                    f"\n## {group} (average margin {r['group_avg_margin']:g}, "
                    f"popular from {r['popularity_line_pct']:g}% of mix)"
                )
                print("| Dish | Sold | Mix | Price | Cost | Margin | Total margin | Class | Action |")
                print("|---|---:|---:|---:|---:|---:|---:|---|---|")
            print(f"| {r['dish']} | {r['qty']:g} | {r['mix_pct']:g}% | {r['price']:g} | {r['plate_cost']:g} | "
                  f"{r['margin']:g} | {r['total_margin']:g} | {r['class']} | {r['action']} |")  # fmt: skip
        for p in result["problems"]:
            print(f"  ! {p}")
    return 1 if result["problems"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
