from collections import deque

EPSILON = 1e-9

def match_energy(house_results):
    """Match each seller to buyers in house order without exceeding either balance."""
    remaining = {result.house: float(result.net_usage) for result in house_results}
    sellers = deque(name for name in ("A", "B", "C", "D") if remaining[name] > EPSILON)
    buyers = deque(name for name in ("A", "B", "C", "D") if remaining[name] < -EPSILON)
    transfers = []
    matched = 0.0

    while sellers and buyers:
        sender, receiver = sellers[0], buyers[0]
        quantity = min(remaining[sender], -remaining[receiver])
        if quantity <= EPSILON:
            break
        transfers.append({"sender": sender, "receiver": receiver, "energy_kwh": quantity})
        remaining[sender] -= quantity
        remaining[receiver] += quantity
        matched += quantity
        if remaining[sender] <= EPSILON:
            remaining[sender] = max(0.0, remaining[sender])
            sellers.popleft()
        if remaining[receiver] >= -EPSILON:
            remaining[receiver] = min(0.0, remaining[receiver])
            buyers.popleft()

    balances = []
    for name in ("A", "B", "C", "D"):
        value = remaining[name]
        balances.append({
            "house": name,
            "remaining_surplus_kwh": max(0.0, value),
            "remaining_deficit_kwh": max(0.0, -value),
        })
    total_surplus = sum(max(0.0, float(item.net_usage)) for item in house_results)
    total_deficit = sum(max(0.0, -float(item.net_usage)) for item in house_results)
    return {
        "transfers": transfers,
        "remaining_by_house": balances,
        "summary": {
            "total_surplus_kwh": total_surplus,
            "total_deficit_kwh": total_deficit,
            "matched_kwh": matched,
            "unmatched_surplus_kwh": sum(item["remaining_surplus_kwh"] for item in balances),
            "unmatched_deficit_kwh": sum(item["remaining_deficit_kwh"] for item in balances),
        },
    }
