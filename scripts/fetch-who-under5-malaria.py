#!/usr/bin/env python3
"""Fetch WHO's estimates of malaria deaths in under-5s, by country.

Source: WHO Global Health Observatory, indicator MORT_100 (number of deaths in
children aged under 5, by cause), cause CHILDCAUSE_CH8 (malaria). Writes the
tracker's countries and the global total to sources/who-under5-malaria-deaths.csv.
Countries WHO doesn't publish are left blank. scripts/build-under5-risk.py
turns them into the shares the site uses.

    python3 scripts/fetch-who-under5-malaria.py [YEAR]     # default 2024

It also saves the year before, which scripts/build-under5-risk.py needs.

Needs access to ghoapi.azureedge.net.
"""
import csv
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "sources" / "who-under5-malaria-deaths.csv"
API = "https://ghoapi.azureedge.net/api/MORT_100"


def main():
    year = int(sys.argv[1]) if len(sys.argv) > 1 else 2024
    # Country codes are kept in the demographics script.
    codes = (ROOT / "scripts" / "fetch-owid-demographics.py").read_text(encoding="utf-8")
    iso = dict(re.findall(r'"([^"]+)": "([A-Z]{3})"', codes))
    data = {}
    for y in (year, year - 1):
        query = urllib.parse.urlencode(
            {"$filter": f"TimeDim eq {y} and Dim3 eq 'CHILDCAUSE_CH8'"}, quote_via=urllib.parse.quote)
        with urllib.request.urlopen(f"{API}?{query}", timeout=60) as r:
            data[y] = {x["SpatialDim"]: x for x in json.load(r)["value"]}
        if "GLOBAL" not in data[y]:
            sys.exit(f"No global total for {y}; nothing written.")
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["country", "code", "year", "under5_malaria_deaths", "low", "high"])
        for y, rows in data.items():
            for name, code in [("World", "GLOBAL")] + sorted(iso.items()):
                x = rows.get(code)
                w.writerow([name, code, y] + ([round(x["NumericValue"]), round(x["Low"]), round(x["High"])] if x else [""] * 3))
            # Everywhere else, so the missing countries' combined deaths can be worked out.
            other = [x["NumericValue"] for c, x in rows.items() if c != "GLOBAL" and c not in iso.values()]
            w.writerow(["Other published countries", "OTHER", y, round(sum(other)), "", ""])
    missing = [n for n, c in sorted(iso.items()) if c not in data[year]]
    print(f"Wrote {OUT.relative_to(ROOT)}. Not published ({len(missing)}): {', '.join(missing)}")


if __name__ == "__main__":
    main()
