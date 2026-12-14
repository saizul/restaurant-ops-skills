---
name: stock-par-ordering
description: Turn a restaurant stock count into supplier orders. A script compares counted stock with par levels, rounds the order up to whole packs, caps perishable orders so stock does not outlive its shelf life at the current daily use, marks items with less than a day of cover as urgent, groups lines per supplier with totals and can write an order CSV. Includes how to set par levels and run a stock count. Use when the user asks what to order today, wants par levels set or checked, or wants to cut waste from over-ordering perishables.
license: MIT
compatibility: Python 3.10+ standard library only. Works on the restaurant's own CSV exports. Offline.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Stock par ordering

Running out of chicken on a Friday and binning milk on a Monday are the same problem: orders
that do not follow use. This skill turns the evening count into an order per supplier and
keeps perishables within their shelf life. It never places orders.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "Here is tonight's count: what do we order for tomorrow?"
- Setting or reviewing par levels
- Too much waste from perishables, or frequent stock-outs

## When not to use

- Costing dishes: `recipe-costing`
- Analysing which dishes sell: `menu-engineering`

## Workflow

1. **Count** at the same time each day in the units of the sheet; see
   [references/par-levels.md](references/par-levels.md) for setting par, pack size,
   shelf life and daily use.
2. **Build the order**:
   ```bash
   python3 scripts/par_order.py stock.csv --by-supplier --out order.csv
   ```
   Exit code 1 means something is urgent or a line has bad data.
3. **Read the notes**: a capped perishable means par is set above what the kitchen can use
   before it spoils; lower par or order more often.
4. **The manager checks** quantities against bookings, events and the weather before sending
   the order to each supplier from their usual channel.

## Output

```text
$ python3 scripts/par_order.py stock.csv --by-supplier
## City Meat House
| Item | On hand | Par | Order | Cover (days) | Cost | Status | Notes |
|---|---:|---:|---|---:|---:|---|---|
| Beef | 14 | 25 | 1 x 5 kg | 2.8 | 3900 | order | capped from 3 to 1 pack(s): shelf life 4 days at 5/day |
Order total: 3900

## Daily Dairy
| Item | On hand | Par | Order | Cover (days) | Cost | Status | Notes |
|---|---:|---:|---|---:|---:|---|---|
| Milk | - | - | - | - | - | bad data | on_hand or par missing |

## Fresh Poultry Co
| Item | On hand | Par | Order | Cover (days) | Cost | Status | Notes |
|---|---:|---:|---|---:|---:|---|---|
| Chicken (whole) | 6 | 30 | 2 x 10 kg | 0.7 | 6400 | urgent | capped from 3 to 2 pack(s): shelf life 3 days at 9/day; only 0.7 day(s) of stock |
| Egg | 40 | 180 | 5 x 30 pcs | 1.6 | 1950 | order |  |
Order total: 8350

## Green Grain Traders
| Item | On hand | Par | Order | Cover (days) | Cost | Status | Notes |
|---|---:|---:|---|---:|---:|---|---|
| Onion | 4 | 40 | 4 x 10 kg | 0.7 | 2400 | urgent | only 0.7 day(s) of stock |
| Basmati rice | 18 | 50 | 2 x 25 kg | 3 | 7000 | order |  |
| Cooking oil | 22 | 20 | - | 14.7 | - | ok |  |
Order total: 9400
```
