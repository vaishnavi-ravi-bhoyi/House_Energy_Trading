from .models import HouseResult, Totals

def _status(net):
    return "surplus" if net > 0 else "deficit" if net < 0 else "balanced"

def calculate(houses):
    results = []
    for name in ("A", "B", "C", "D"):
        item = houses[name]
        used, generated = float(item.used), float(item.generated)
        net = generated - used
        results.append(HouseResult(house=name, used=used, generated=generated, net_usage=net, status=_status(net)))
    used = sum(x.used for x in results)
    generated = sum(x.generated for x in results)
    net = generated - used
    return results, Totals(used=used, generated=generated, net_usage=net, status=_status(net))
