import json

from conftest import FIXTURES, load_script, run_script

mm = load_script("menu-engineering", "menu_matrix.py")
SCRIPT = ("menu-engineering", "menu_matrix.py")


def sale(d, q, p, c="mains"):
    return {"dish": d, "qty": str(q), "price": str(p), "category": c}


def test_four_classes():
    sales = [sale("Star", 100, 300), sale("Horse", 120, 150), sale("Puzzle", 10, 400), sale("Dog", 10, 100)]
    costs = {"Star": 100, "Horse": 100, "Puzzle": 100, "Dog": 80}
    rows = {r["dish"]: r["class"] for r in mm.analyse(sales, costs, by_category=False)["dishes"]}
    assert rows == {"Star": "star", "Horse": "plowhorse", "Puzzle": "puzzle", "Dog": "dog"}


def test_rows_are_aggregated_with_weighted_price():
    sales = [sale("A", 10, 100), sale("A", 30, 200), sale("B", 40, 150)]
    r = {x["dish"]: x for x in mm.analyse(sales, {"A": 50, "B": 50}, False)["dishes"]}
    assert r["A"]["qty"] == 40
    assert r["A"]["price"] == 175
    assert r["A"]["mix_pct"] == 50


def test_problems_and_categories():
    sales = [sale("A", 10, 100), sale("B", 5, 50, "sides"), sale("C", 5, 40, "sides")]
    res = mm.analyse(sales, {"A": 120, "B": 10}, True)
    assert "A: sells below plate cost (100 vs 120)" in res["problems"]
    assert "C: no plate cost" in res["problems"]
    assert {r["group"] for r in res["dishes"]} == {"mains", "sides"}


def test_cli_on_fixture():
    r = run_script(*SCRIPT, str(FIXTURES / "sales.csv"), str(FIXTURES / "costs.csv"), "--by-category")
    assert r.returncode == 1
    assert "Vegetable bhaji: no plate cost" in r.stdout
    data = json.loads(run_script(*SCRIPT, str(FIXTURES / "sales.csv"), str(FIXTURES / "costs.csv"), "--by-category",
                                 "--json").stdout)  # fmt: skip
    cls = {d["dish"]: d["class"] for d in data["dishes"]}
    assert cls["Beef kala bhuna"] == "star"
    assert cls["Chicken biryani"] == "plowhorse"
    assert cls["Egg curry"] == "dog"


def test_cli_errors():
    assert run_script(*SCRIPT, "nope.csv", "nope.csv").returncode == 2
