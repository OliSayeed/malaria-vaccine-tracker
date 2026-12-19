#!/usr/bin/env python3
"""
Fetch annual births by country from Our World in Data (UN World Population
Prospects 2024 estimates), for the tracker's 45 countries.

`birthsPerYear` in data/countries.json is the number of live births in the
year, taken from OWID's "Births and deaths" chart (WPP estimates variant).
It replaced the earlier approximation of under-five population / 5, which
understated births by a median of about 8% because some children die before
age five and each new cohort is bigger than the last.

Use the same year as `populationUnderFive` (currently 2023, WPP 2024's last
estimate year) so the demographics stay on one vintage.

Usage:
    python3 scripts/fetch-owid-births.py [YEAR]            # default 2023; prints
    python3 scripts/fetch-owid-births.py 2023 --json out.json
    python3 scripts/fetch-owid-births.py 2023 --apply      # writes birthsPerYear
                                                           # into data/countries.json

This is a maintenance helper for the demographics refresh
(see docs/DATA-UPDATE-RUNBOOK.md §B). Only --apply changes a tracker file.
"""

import csv
import io
import json
import os
import sys
import urllib.request

CSV_URL = ("https://ourworldindata.org/grapher/births-and-deaths-projected-to-2100.csv"
           "?v=1&csvType=full&useColumnShortNames=true")
COLUMN = "births__sex_all__age_all__variant_estimates"
COUNTRIES_JSON = os.path.join(os.path.dirname(__file__), "..", "data", "countries.json")

# Tracker country name -> ISO 3166-1 alpha-3 code (OWID's `code` column).
ISO3 = {
    "Angola": "AGO", "Benin": "BEN", "Botswana": "BWA", "Burkina Faso": "BFA",
    "Burundi": "BDI", "Cameroon": "CMR", "Central African Republic": "CAF",
    "Chad": "TCD", "Comoros": "COM", "Congo-Brazzaville": "COG",
    "Côte d'Ivoire": "CIV", "Djibouti": "DJI", "DRC": "COD",
    "Equatorial Guinea": "GNQ", "Eritrea": "ERI", "Eswatini": "SWZ",
    "Ethiopia": "ETH", "Gabon": "GAB", "The Gambia": "GMB", "Ghana": "GHA",
    "Guinea": "GIN", "Guinea-Bissau": "GNB", "Kenya": "KEN", "Liberia": "LBR",
    "Madagascar": "MDG", "Malawi": "MWI", "Mali": "MLI", "Mauritania": "MRT",
    "Mozambique": "MOZ", "Namibia": "NAM", "Niger": "NER", "Nigeria": "NGA",
    "Rwanda": "RWA", "São Tomé and Príncipe": "STP", "Senegal": "SEN",
    "Sierra Leone": "SLE", "Somalia": "SOM", "South Africa": "ZAF",
    "South Sudan": "SSD", "Sudan": "SDN", "Tanzania": "TZA", "Togo": "TGO",
    "Uganda": "UGA", "Zambia": "ZMB", "Zimbabwe": "ZWE",
}


def main():
    args = sys.argv[1:]
    year = args[0] if args and args[0].isdigit() else "2023"
    out_path = args[args.index("--json") + 1] if "--json" in args else None

    req = urllib.request.Request(CSV_URL, headers={"User-Agent": "malaria-vaccine-tracker data script"})
    with urllib.request.urlopen(req) as resp:
        rows = list(csv.DictReader(io.StringIO(resp.read().decode("utf-8"))))
    births = {r["code"]: int(float(r[COLUMN])) for r in rows
              if r["year"] == year and r.get(COLUMN)}

    result, missing = {}, []
    print(f"Births, {year} (UN WPP 2024 estimates, via Our World in Data):")
    for name, code in ISO3.items():
        if code in births:
            result[name] = births[code]
            print(f"  {name:<26}{births[code]:>13,}")
        else:
            missing.append(name)
            print(f"  {name:<26}{'MISSING':>13}")
    if missing:
        sys.exit(f"No {year} estimate for: {', '.join(missing)} "
                 "(is the year past WPP's last estimate year?)")

    if out_path:
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"Wrote {out_path}")

    if "--apply" in args:
        with open(COUNTRIES_JSON, encoding="utf-8") as f:
            countries = json.load(f)
        for c in countries:
            c["birthsPerYear"] = result[c["name"]]
        with open(COUNTRIES_JSON, "w", encoding="utf-8") as f:
            json.dump(countries, f, indent=2, ensure_ascii=False)
        print(f"Updated birthsPerYear for {len(countries)} countries in data/countries.json")


if __name__ == "__main__":
    main()
