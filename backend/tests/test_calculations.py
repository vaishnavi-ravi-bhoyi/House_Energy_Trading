from backend.app.calculations import calculate
from backend.app.models import HouseInput

def test_individual_house_results_and_statuses():
    houses = {
        "A": HouseInput(used=5, generated=8),
        "B": HouseInput(used=8, generated=3),
        "C": HouseInput(used=4, generated=4),
        "D": HouseInput(used=1, generated=0),
    }
    results, _ = calculate(houses)
    assert [(r.net_usage, r.status) for r in results] == [(3, "surplus"), (-5, "deficit"), (0, "balanced"), (-1, "deficit")]

def test_overall_totals():
    houses = {name: HouseInput(used=used, generated=generated) for name, used, generated in [
        ("A", 10, 12), ("B", 8, 4), ("C", 5, 5), ("D", 7, 9)
    ]}
    _, totals = calculate(houses)
    assert (totals.used, totals.generated, totals.net_usage, totals.status) == (30, 30, 0, "balanced")
