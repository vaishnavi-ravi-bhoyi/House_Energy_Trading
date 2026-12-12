from backend.app.calculations import calculate
from backend.app.models import HouseInput
from backend.app.trading import match_energy

def trade(readings):
    houses = {name: HouseInput(used=used, generated=generated) for name, used, generated in readings}
    results, _ = calculate(houses)
    return match_energy(results)

def test_example_matches_in_house_order_and_leaves_excess_surplus():
    result = trade([("A", 10, 15), ("B", 20, 12), ("C", 8, 18), ("D", 15, 10)])
    assert [(t["sender"], t["receiver"], t["energy_kwh"]) for t in result["transfers"]] == [
        ("A", "B", 5), ("C", "B", 3), ("C", "D", 5)
    ]
    assert result["summary"] == {
        "total_surplus_kwh": 15, "total_deficit_kwh": 13, "matched_kwh": 13,
        "unmatched_surplus_kwh": 2, "unmatched_deficit_kwh": 0,
    }
    assert result["remaining_by_house"] == [
        {"house": "A", "remaining_surplus_kwh": 0, "remaining_deficit_kwh": 0},
        {"house": "B", "remaining_surplus_kwh": 0, "remaining_deficit_kwh": 0},
        {"house": "C", "remaining_surplus_kwh": 2, "remaining_deficit_kwh": 0},
        {"house": "D", "remaining_surplus_kwh": 0, "remaining_deficit_kwh": 0},
    ]

def test_insufficient_surplus_leaves_buyer_deficit():
    result = trade([("A", 1, 4), ("B", 7, 2), ("C", 2, 2), ("D", 3, 1)])
    assert result["summary"]["matched_kwh"] == 3
    assert result["summary"]["unmatched_surplus_kwh"] == 0
    assert result["summary"]["unmatched_deficit_kwh"] == 4
    assert result["remaining_by_house"][1]["remaining_deficit_kwh"] == 2
    assert result["remaining_by_house"][3]["remaining_deficit_kwh"] == 2

def test_exact_balance_and_zero_energy():
    balanced = trade([("A", 1, 4), ("B", 5, 2), ("C", 2, 2), ("D", 3, 3)])
    assert balanced["summary"] == {
        "total_surplus_kwh": 3, "total_deficit_kwh": 3, "matched_kwh": 3,
        "unmatched_surplus_kwh": 0, "unmatched_deficit_kwh": 0,
    }
    zero = trade([(name, 0, 0) for name in "ABCD"])
    assert zero["transfers"] == []
    assert zero["summary"] == {key: 0 for key in (
        "total_surplus_kwh", "total_deficit_kwh", "matched_kwh",
        "unmatched_surplus_kwh", "unmatched_deficit_kwh"
    )}
