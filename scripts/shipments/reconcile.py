"""Rebuild expected shipments from parsed reports and diff against the tracker.

Usage: reconcile.py REPORTS.json data/shipments.json EXPECTED_OUT.json
"""
import json, sys
from collections import Counter, defaultdict

GROUP = ("country", "vaccine", "financing", "approval")
def find_carried(old, new):
    """Lines of `old` (one plan year's last report) that are counted again in `new`
    (the next plan year's). Returns [(old line, reason)].
    The rule and its reasons: reports/shipment-duplicates-proposal.md."""
    groups, later = defaultdict(list), defaultdict(list)
    for r in old:
        if r["status"] != "Delivered": groups[tuple(r[k] for k in GROUP)].append(r)
    for r in new: later[tuple(r[k] for k in GROUP)].append(r)
    carried = []
    for g, undelivered in groups.items():
        left, rest = list(later[g]), []
        # 1. The same quantity reappears (within 1%): drop the old line.
        for r in undelivered:
            same = [x for x in left if abs(x["doses"] - r["doses"]) <= max(5, 0.01 * r["doses"])]
            if same:
                x = min(same, key=lambda x: abs(x["doses"] - r["doses"]))
                left = [y for y in left if y is not x]
                carried.append((r, f"same quantity: {x['date']} {x['status']} ({x['doses']:,})"))
            else:
                rest.append(r)
        # 2. A different quantity reappears: drop old lines until they cover it,
        #    forecasts before purchase orders, then the latest planned first.
        reappears, dropped = sum(x["doses"] for x in left), 0
        rest.sort(key=lambda r: r["date"], reverse=True)
        rest.sort(key=lambda r: r["status"] != "Forecast")
        for r in rest:
            if dropped >= reappears: break  # 3. the others count as delivered when planned
            dropped += r["doses"]
            carried.append((r, f"different quantity: {reappears:,} reappears in {len(left)} line(s)"))
    return carried

R = json.load(open(sys.argv[1])); S = json.load(open(sys.argv[2]))
LATEST = {"2023": "2023", "2024": "2024", "2025": "2025-08", "2026": "2026-08"}
plan = {lab: yr for yr, lab in LATEST.items()}
lines = [r for r in R if r["report"] in plan]
for r in lines: r["plan"] = plan[r["report"]]
carried = []
years = sorted(LATEST)
for y, nxt in zip(years, years[1:]):
    for r, why in find_carried([r for r in lines if r["plan"] == y], [r for r in lines if r["plan"] == nxt]):
        r["_carried"] = why
        carried.append(r)
expected = [r for r in lines if "_carried" not in r]
key = lambda x: (x["country"], x["vaccine"], x["financing"], x["date"], x["doses"])
E = Counter(key(x) for x in expected); D = Counter(key(x) for x in S)
only_e = E - D; only_d = D - E
stat_e = {key(x): x["status"] for x in expected}
status_diff = [(k, stat_e[k], next(s["status"] for s in S if key(s) == k)) for k in (E & D) if stat_e[k] != next(s["status"] for s in S if key(s) == k)]
print(f"report lines (latest per plan year): {len(lines)}; carried into a later plan: {len(carried)}; expected: {len(expected)}; tracker: {len(S)}")
print("\nCARRIED OVER (earlier-plan line dropped in favour of later plan):")
for r in carried:
    print(f"  {r['country']:24} {r['vaccine']:5} {r['financing']:12} {r['doses']:>10,} {r['plan']} plan {r['date']} {r['status']:9} -> {r['_carried']}")
print("\nIN REPORTS (expected) BUT NOT IN TRACKER:")
for k, n in sorted(only_e.items()): print(f"  {k[0]:24} {k[1]:5} {k[2]:12} {k[3]} {k[4]:>10,}  x{n}  [{stat_e[k]}]")
print("\nIN TRACKER BUT NOT IN EXPECTED:")
for k, n in sorted(only_d.items()): print(f"  {k[0]:24} {k[1]:5} {k[2]:12} {k[3]} {k[4]:>10,}  x{n}  [{next(s['status'] for s in S if key(s)==k)}]")
print("\nSTATUS DIFFERS:", status_diff)
json.dump([{k: v for k, v in r.items() if not k.startswith('_')} for r in expected], open(sys.argv[3], "w"), indent=1, ensure_ascii=False)
