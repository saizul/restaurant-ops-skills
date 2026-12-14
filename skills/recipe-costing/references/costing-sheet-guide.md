# Costing sheet guide

## ingredients.csv

| Column | Meaning |
|---|---|
| ingredient | name used in recipes (case does not matter) |
| unit | the unit you buy in: kg, g, l, ml, pcs (dozen also works) |
| price | what you pay per unit, including delivery if you pay it |
| yield_pct | usable share after trimming, peeling, deboning or cooking loss (whole chicken to meat ~ measured by you) |

Measure yield yourself: weigh before and after prep for three batches and take the average.

## recipes.csv

| Column | Meaning |
|---|---|
| dish | menu name |
| ingredient | as in ingredients.csv |
| qty, unit | amount in the recipe, in a unit of the same kind as the price (weight, volume or pieces) |
| portions | portions the recipe makes (batch dishes such as biryani or dal) |

Include oil, ghee, spices and garnish: small items add up. Add packaging for takeaway dishes
as an ingredient (unit pcs).

## menu.csv

| Column | Meaning |
|---|---|
| dish | menu name |
| price | menu price |
| vat_included | yes if the menu price includes VAT (then pass `--vat`) |

## Reading the result

- Food cost % = plate cost / menu price before VAT.
- Price at target = plate cost / target %, rounded up; a starting point, not a rule:
  check what guests will pay and what similar places charge.
