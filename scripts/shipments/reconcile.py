"""Rebuild expected shipments from parsed reports and diff against the tracker.

Usage: reconcile.py REPORTS.json data/shipments.json EXPECTED_OUT.json
"""
import json, sys
from collections import Counter
R = json.load(open(sys.argv[1])); S = json.load(open(sys.argv[2]))
LATEST = {"2023": "2023", "2024": "2024", "2025": "2025-08", "2026": "2026-08"}
plan = {lab: yr for yr, lab in LATEST.items()}
lines = [r for r in R if r["report"] in plan]
for r in lines: r["plan"] = plan[r["report"]]
# carry-overs: undelivered line in plan Y that reappears in a later plan
carried, flagged = [], []
for r in lines:
    if r["status"] == "Delivered": continue
    later = [x for x in lines if x["plan"] > r["plan"] and x["country"] == r["country"] and x["vaccine"] == r["vaccine"]
             and x["financing"] == r["financing"] and x["approval"] == r["approval"] and not x.get("_used")]
    exact = [x for x in later if abs(x["doses"] - r["doses"]) <= max(5, 0.01 * r["doses"])]
    if exact:
        exact[0]["_used"] = True; r["_carried"] = exact[0]; carried.append(r)
# Orders that reappear in a later plan resized: the later lines replace the
# earlier one (decided Dec 2026; see reports/shipments-reconciliation-all-reports.md).
# Other resized orders (Guinea, Guinea-Bissau Dec 2025) are kept as well as
# the later lines, which the default rule already does.
REPLACED = {("Uganda", "R21", "Gavi", "2025", 3921100), ("Mozambique", "R21", "Gavi", "2025", 1649300)}
for r in lines:
    if (r["country"], r["vaccine"], r["financing"], r["approval"], r["doses"]) in REPLACED and r["status"] != "Delivered":
        r["_carried"] = "replaced by resized later lines"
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
    c = r["_carried"]
    if isinstance(c, str):
        print(f"  {r['country']:24} {r['vaccine']:5} {r['financing']:12} {r['doses']:>10,} {r['plan']} plan {r['date']} -> {c}")
        continue
    print(f"  {r['country']:24} {r['vaccine']:5} {r['financing']:12} {r['doses']:>10,} {r['plan']} plan {r['date']} {r['status']:9} -> {c['plan']} plan {c['date']} {c['status']} ({c['doses']:,})")
print("\nIN REPORTS (expected) BUT NOT IN TRACKER:")
for k, n in sorted(only_e.items()): print(f"  {k[0]:24} {k[1]:5} {k[2]:12} {k[3]} {k[4]:>10,}  x{n}  [{stat_e[k]}]")
print("\nIN TRACKER BUT NOT IN EXPECTED:")
for k, n in sorted(only_d.items()): print(f"  {k[0]:24} {k[1]:5} {k[2]:12} {k[3]} {k[4]:>10,}  x{n}  [{next(s['status'] for s in S if key(s)==k)}]")
print("\nSTATUS DIFFERS:", status_diff)
json.dump([{k: v for k, v in r.items() if not k.startswith('_')} for r in expected], open(sys.argv[3], "w"), indent=1, ensure_ascii=False)
