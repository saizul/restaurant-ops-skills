import json

import pytest

from conftest import FIXTURES, load_script, run_script

rc = load_script("recipe-costing", "recipe_cost.py")
SCRIPT = ("recipe-costing", "recipe_cost.py")
ING = [
    {"ingredient": "Rice", "unit": "kg", "price": "100", "yield_pct": ""},
    {"ingredient": "Chicken", "unit": "kg", "price": "300", "yield_pct": "75"},
    {"ingredient": "Egg", "unit": "pcs", "price": "12"},
]


def test_units_and_yield():
    costs = rc.cost_recipes(ING, [
        {"dish": "Plate", "ingredient": "Rice", "qty": "200", "unit": "g"},
        {"dish": "Plate", "ingredient": "Chicken", "qty": "150", "unit": "g"},
        {"dish": "Plate", "ingredient": "egg", "qty": "1", "unit": "pcs"},
    ])  # fmt: skip
    assert costs["Plate"]["plate_cost"] == pytest.approx(20 + 60 + 12)
    assert costs["Plate"]["top_ingredients"][0] == ("Chicken", 60.0)


def test_portions_divide_cost():
    costs = rc.cost_recipes(ING, [{"dish": "Pot", "ingredient": "Rice", "qty": "1", "unit": "kg", "portions": "4"}])
    assert costs["Pot"]["plate_cost"] == 25


def test_missing_and_unit_mismatch():
    costs = rc.cost_recipes(ING, [
        {"dish": "X", "ingredient": "Salt", "qty": "5", "unit": "g"},
        {"dish": "X", "ingredient": "Egg", "qty": "50", "unit": "g"},
    ])  # fmt: skip
    assert costs["X"]["missing"][0] == "Salt"
    assert "unit g vs price per pcs" in costs["X"]["missing"][1]
    with pytest.raises(ValueError):
        rc.base("cup")


def test_pricing_target_and_vat():
    costs = {"A": {"plate_cost": 60.0, "portions": 1, "missing": [], "top_ingredients": []}}
    rows = rc.price_dishes(costs, [{"dish": "A", "price": "230", "vat_included": "yes"}], 30, 15, 10)
    r = rows[0]
    assert r["net_price"] == 200
    assert r["food_cost_pct"] == 30
    assert r["status"] == "ok"
    assert r["suggested_price"] == 200
    over = rc.price_dishes(costs, [{"dish": "A", "price": "150"}], 30, 0, 10)[0]
    assert over["status"] == "over target"
    assert rc.price_dishes(costs, None, 30, 0, 0)[0]["status"] == "no price"


def test_cli_on_fixture():
    args = [str(FIXTURES / "ingredients.csv"), str(FIXTURES / "recipes.csv"), "--menu", str(FIXTURES / "menu.csv")]
    r = run_script(*SCRIPT, *args, "--target", "32")
    assert r.returncode == 1
    assert "Egg curry: no price or unit mismatch for Tomato" in r.stdout
    data = {d["dish"]: d for d in json.loads(run_script(*SCRIPT, *args, "--json").stdout)}
    assert data["Chicken biryani"]["plate_cost"] == 143.32
    assert data["Dal"]["food_cost_pct"] == 14.4


def test_cli_errors():
    assert run_script(*SCRIPT, "nope.csv", "nope2.csv").returncode == 2
