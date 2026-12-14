---
name: recipe-costing
description: Cost restaurant dishes from recipes and the kitchen's own ingredient prices, with unit conversion (g, kg, ml, l, pieces), trim and cooking yield, batch recipes divided into portions, plate cost, food cost percentage against the menu price (with or without VAT) and the price that would hit a target food cost. Flags dishes over target and recipe lines with no price or a unit mismatch. Contains no market prices. Use when the user asks what a dish costs to make, why food cost is high, how to price a new dish, or to update costs after supplier prices change.
license: MIT
compatibility: Python 3.10+ standard library only. Works on the restaurant's own CSV exports. Offline.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Recipe costing

Food cost creeps up one supplier price at a time. This skill costs every dish from its
recipe and the prices the kitchen actually pays, so the owner sees which plates lost their
margin and what price would restore it. All prices and targets come from the user.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "What does our chicken biryani cost per plate?"
- "Beef went up 10%: which dishes are now over 35% food cost?"
- Pricing a new dish, or building a costing sheet for the first time

## When not to use

- Deciding which dishes to keep, push or drop: `menu-engineering` (uses these costs)
- Ordering stock: `stock-par-ordering`

## Workflow

1. **Collect three sheets** (see [references/costing-sheet-guide.md](references/costing-sheet-guide.md)):
   ingredient prices with usable yield, recipes with quantities and portions, and menu prices.
   Weigh real portions; recipe cards are often out of date.
2. **Cost and compare**:
   ```bash
   python3 scripts/recipe_cost.py ingredients.csv recipes.csv --menu menu.csv --target 32
   ```
   Use the owner's own target; if there is none, ask. Add `--vat` if menu prices include VAT.
3. **Fix missing data first**: every "no price or unit mismatch" line understates the cost.
4. **For each dish over target** look at the biggest costs and offer options: portion,
   cheaper equivalent ingredient, recipe change, or price. The owner decides.
5. Save the `--json` output as `costs.csv` input for `menu-engineering`.

## Output

```text
$ python3 scripts/recipe_cost.py ingredients.csv recipes.csv --menu menu.csv --target 32
Target food cost 32%
| Dish | Plate cost | Menu price | Food cost % | Price at target (before VAT) | Status | Biggest costs |
|---|---:|---:|---:|---:|---|---|
| Paratha | 19.42 | 30 | 64.7% | 70 | over target | Ghee 14, Flour 5.42 |
| Beef burger | 198.45 | 380 | 52.2% | 630 | over target | Beef 137.65, Cheese slice 30, Burger bun 25 |
| Beef kala bhuna | 208.13 | 420 | 49.6% | 660 | over target | Beef 183.53, Spice mix 9, Onion 8 |
| Chicken biryani | 143.32 | 320 | 44.8% | 450 | over target | Chicken (whole) 85.71, Ghee 26.25, Basmati rice 17.5 |
| Egg curry | 43.28 | 150 | 28.9% | 140 | missing data | Egg 26, Spice mix 7.2, Onion 5.33 |
| Dal | 11.53 | 80 | 14.4% | 40 | ok | Lentils 6.5, Cooking oil 1.9, Spice mix 1.8 |
  ! Egg curry: no price or unit mismatch for Tomato
```

Fixture prices are invented. Then a short list of actions per dish over target.
