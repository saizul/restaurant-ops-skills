import csv
import json

from conftest import FIXTURES, load_script, run_script

po = load_script("stock-par-ordering", "par_order.py")
SCRIPT = ("stock-par-ordering", "par_order.py")


def test_rounds_up_to_packs():
    r = po.plan_item({"item": "Rice", "on_hand": "18", "par": "50", "pack_size": "25", "pack_price": "3500"}, 1)
    assert r["order_packs"] == 2
    assert r["order_qty"] == 50
    assert r["cost"] == 7000
    assert r["status"] == "order"


def test_at_or_above_par():
    r = po.plan_item({"item": "Oil", "on_hand": "40", "par": "20"}, 1)
    assert r["order_packs"] == 0
    assert r["status"] == "ok"
    assert "well above par" in r["notes"][0]


def test_shelf_life_cap_and_urgent():
    r = po.plan_item({"item": "Chicken", "on_hand": "6", "par": "30", "pack_size": "10", "shelf_life_days": "3",
                      "daily_use": "9"}, 1)  # fmt: skip
    assert r["order_packs"] == 2
    assert r["status"] == "urgent"
    assert "capped from 3 to 2" in r["notes"][0]


def test_bad_data():
    assert po.plan_item({"item": "Milk", "on_hand": "", "par": "5"}, 1)["status"] == "bad data"


def test_cli_on_fixture(tmp_path):
    out = tmp_path / "order.csv"
    r = run_script(*SCRIPT, str(FIXTURES / "stock.csv"), "--by-supplier", "--out", str(out))
    assert r.returncode == 1
    assert "## Fresh Poultry Co" in r.stdout
    assert "Order total: 8350" in r.stdout
    with out.open() as fh:
        lines = list(csv.DictReader(fh))
    assert {x["item"] for x in lines} == {"Chicken (whole)", "Beef", "Basmati rice", "Onion", "Egg"}
    data = json.loads(run_script(*SCRIPT, str(FIXTURES / "stock.csv"), "--json").stdout)
    assert {d["item"] for d in data if d["status"] == "urgent"} == {"Chicken (whole)", "Onion"}


def test_cli_errors():
    assert run_script(*SCRIPT, "nope.csv").returncode == 2
