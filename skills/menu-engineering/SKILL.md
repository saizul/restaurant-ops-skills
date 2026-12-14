---
name: menu-engineering
description: Menu engineering for restaurants with the classic popularity and contribution margin matrix. A script combines the restaurant's sales export and plate costs, adds up rows per dish, computes menu mix, margin and total margin, and classifies each dish as star, plowhorse, puzzle or dog within its category, with a suggested action; it flags dishes with no cost or sold below cost. Includes menu layout and pricing tactics. Use when the user asks which dishes to keep, promote, reprice or remove, how to redesign the menu, or why profit is low although sales are good.
license: MIT
compatibility: Python 3.10+ standard library only. Works on the restaurant's own CSV exports. Offline.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Menu engineering

The best-selling dish is not always the one that pays the rent. This skill uses the classic
matrix (popularity against contribution margin) on the restaurant's own sales and costs so
menu decisions rest on numbers, then turns each class into practical actions.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "Which dishes should we drop or promote on the new menu?"
- "Sales are fine but profit is not: why?"
- Quarterly menu review

## When not to use

- Getting plate costs in the first place: `recipe-costing`
- Answering a guest's complaint about a dish: `guest-review-replies`

## Workflow

1. **Sales** for one comparable period (4-8 weeks, no festival spike) from the POS:
   dish, quantity, net price, category. **Costs** from `recipe-costing`.
2. **Classify** within categories, so a side dish is not compared with a main:
   ```bash
   python3 scripts/menu_matrix.py sales.csv costs.csv --by-category
   ```
3. **Fix problems first**: dishes with no cost cannot be judged; a dish sold below cost
   needs a decision now.
4. **Act per class** using [references/menu-tactics.md](references/menu-tactics.md): stars
   stay as they are, plowhorses get a small price or portion change, puzzles get a better spot or
   a server recommendation, dogs get reworked or removed (unless they serve a purpose).
5. **Measure again** after 4-8 weeks with the same period length.

## Output

```text
$ python3 scripts/menu_matrix.py sales.csv costs.csv --by-category
## mains (average margin 180.52, popular from 17.5% of mix)
| Dish | Sold | Mix | Price | Cost | Margin | Total margin | Class | Action |
|---|---:|---:|---:|---:|---:|---:|---|---|
| Beef kala bhuna | 260 | 31.7% | 420 | 208.13 | 211.87 | 55086.2 | star | keep quality and portion; feature it |
| Chicken biryani | 410 | 50% | 320 | 143.32 | 176.68 | 72438.8 | plowhorse | raise price slightly or cut plate cost; pair with high-margin sides |
| Beef burger | 60 | 7.3% | 380 | 198.45 | 181.55 | 10893 | puzzle | move to a better menu spot, rename or recommend it; check the price |
| Egg curry | 90 | 11% | 150 | 43.28 | 106.72 | 9604.8 | dog | rework or remove, unless it serves a purpose (kids, dietary) |

## sides (average margin 27.77, popular from 35% of mix)
| Dish | Sold | Mix | Price | Cost | Margin | Total margin | Class | Action |
|---|---:|---:|---:|---:|---:|---:|---|---|
| Paratha | 900 | 70.3% | 30 | 19.42 | 10.58 | 9522 | plowhorse | raise price slightly or cut plate cost; pair with high-margin sides |
| Dal | 380 | 29.7% | 80 | 11.53 | 68.47 | 26018.6 | puzzle | move to a better menu spot, rename or recommend it; check the price |
  ! Vegetable bhaji: no plate cost
```
