#!/usr/bin/env python3
"""Turn a stock count into a supplier order: what to buy to get back to par, rounded to pack sizes.

stock.csv columns:
    item, unit, on_hand (counted), par (what you want on the shelf after delivery),
    supplier, pack_size (units per pack, default 1), pack_price (optional), shelf_life_days (optional),
    daily_use (optional: average use per day; used for days of cover and to cap perishables)

Order qty = par - on_hand, rounded up to whole packs. With daily_use and shelf_life_days the order is capped
so stock does not outlive its shelf life (on_hand + order <= daily_use x shelf_life_days); capped items are
listed so the chef can decide. Items below --low-days of cover are marked urgent.

    python3 par_order.py stock.csv --by-supplier
    python3 par_order.py stock.csv --out order.csv

Exit codes: 0 = nothing urgent, 1 = some item is urgent or has bad data, 2 = error.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from collections import defaultdict


def read(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(fh)]


def num(v: str | None) -> float | None:
    try:
        return float((v or "").replace(",", "")) if (v or "").strip() else None
    except ValueError:
        return None


def plan_item(row: dict, low_days: float) -> dict:
    item = row.get("item", "?")
    on_hand, par = num(row.get("on_hand")), num(row.get("par"))
    out: dict = {"item": item, "unit": row.get("unit", ""), "supplier": row.get("supplier", "") or "-", "notes": []}
    if on_hand is None or par is None:
        out.update({"order_packs": 0, "order_qty": 0.0, "status": "bad data"})
        out["notes"].append("on_hand or par missing")
        return out
    pack = num(row.get("pack_size")) or 1.0
    use, life = num(row.get("daily_use")), num(row.get("shelf_life_days"))
    need = max(par - on_hand, 0.0)
    packs = math.ceil(round(need / pack, 6)) if need else 0
    if use and life:
        cap = use * life - on_hand
        max_packs = max(math.floor(round(cap / pack, 6)), 0)
        if packs > max_packs:
            out["notes"].append(f"capped from {packs} to {max_packs} pack(s): shelf life {life:g} days at {use:g}/day")
            packs = max_packs
    qty = packs * pack
    cover = round(on_hand / use, 1) if use else None
    status = "order" if packs else "ok"
    if cover is not None and cover < low_days:
        status = "urgent"
        out["notes"].append(f"only {cover:g} day(s) of stock")
    if on_hand > par * 1.5 and par > 0:
        out["notes"].append("well above par: check for over-ordering or slow use")
    price = num(row.get("pack_price"))
    out.update({"on_hand": on_hand, "par": par, "pack_size": pack, "order_packs": packs, "order_qty": qty,
                "days_cover": cover, "cost": round(packs * price, 2) if price is not None else None,
                "status": status})  # fmt: skip
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("stock")
    ap.add_argument("--low-days", type=float, default=1.0, help="mark items with less cover than this urgent (1)")
    ap.add_argument("--by-supplier", action="store_true", help="group the order per supplier with totals")
    ap.add_argument("--out", help="write the order lines to this CSV")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        rows = [plan_item(r, a.low_days) for r in read(a.stock)]
    except OSError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    lines = [r for r in rows if r["order_packs"]]
    if a.out:
        with open(a.out, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["supplier", "item", "packs", "pack_size", "qty", "unit", "cost"])
            for r in lines:
                w.writerow([r["supplier"], r["item"], r["order_packs"], r["pack_size"], r["order_qty"], r["unit"],
                            "" if r["cost"] is None else r["cost"]])  # fmt: skip
    if a.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        groups: dict[str, list[dict]] = defaultdict(list)
        for r in rows:
            groups[r["supplier"] if a.by_supplier else "all"].append(r)
        for g, items in sorted(groups.items()):
            if a.by_supplier:
                print(f"## {g}")
            print("| Item | On hand | Par | Order | Cover (days) | Cost | Status | Notes |")
            print("|---|---:|---:|---|---:|---:|---|---|")
            for r in sorted(items, key=lambda x: (x["status"] != "urgent", x["item"])):
                order = f"{r['order_packs']} x {r.get('pack_size', 1):g} {r['unit']}" if r["order_packs"] else "-"
                cover = "-" if r.get("days_cover") is None else f"{r['days_cover']:g}"
                cost = "-" if r.get("cost") is None or not r["order_packs"] else f"{r['cost']:g}"
                on_hand = "-" if r.get("on_hand") is None else f"{r['on_hand']:g}"
                par = "-" if r.get("par") is None else f"{r['par']:g}"
                print(f"| {r['item']} | {on_hand} | {par} | {order} | {cover} | {cost} | "
                      f"{r['status']} | {'; '.join(r['notes'])} |")  # fmt: skip
            total = sum(r["cost"] or 0 for r in items if r["order_packs"])
            if total:
                print(f"Order total: {total:g}")
            print()
    bad = [r for r in rows if r["status"] in ("urgent", "bad data")]
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
