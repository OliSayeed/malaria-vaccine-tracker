#!/usr/bin/env python3
"""
Fetch yearly under-five population and births for the tracker's 45 countries
from Our World in Data (UN World Population Prospects 2024).

2023 is WPP 2024's last estimate; later years are its medium-variant
projections. In data/countries.json this fills:

- `populationUnderFive` and `birthsPerYear`: the 2023 estimates;
- `demographics`: both figures for each year from 2023 to 2030. The site uses
  the current year's row for coverage and vaccination needs.

OWID includes the UN's January 2026 revision for Togo, which the `PPgp/wpp2024`
package (scripts/fetch-wpp-under5.py) doesn't. For the other countries the two
agree.

Usage:
    python3 scripts/fetch-owid-demographics.py            # prints a comparison
    python3 scripts/fetch-owid-demographics.py --apply    # writes data/countries.json

This is a maintenance helper for the demographics refresh
(see docs/DATA-UPDATE-RUNBOOK.md §B). Only --apply changes a tracker file.
"""

import csv
import io
import json
import os
import sys
import urllib.request

BASE = "https://ourworldindata.org/grapher/"
QUERY = ".csv?v=1&csvType=full&useColumnShortNames=true"
SERIES = {
    "populationUnderFive": ("population-by-age-group-with-projections", "population__sex_all__age_0_4"),
    "birthsPerYear": ("births-and-deaths-projected-to-2100", "births__sex_all__age_all"),
}
BASE_YEAR = 2023  # last estimate year; matches DEMOGRAPHIC_BASE_YEAR in engine.js
LAST_YEAR = 2030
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


def fetch(slug, column):
    """{(ISO3 code, year): value}, estimates up to BASE_YEAR and projections after."""
    req = urllib.request.Request(BASE + slug + QUERY,
                                 headers={"User-Agent": "malaria-vaccine-tracker data script"})
    with urllib.request.urlopen(req) as resp:
        rows = csv.DictReader(io.StringIO(resp.read().decode("utf-8")))
        out = {}
        for r in rows:
            year = int(r["year"])
            variant = "estimates" if year <= BASE_YEAR else "medium__projected"
            value = r[f"{column}__variant_{variant}"]
            if value:
                out[r["code"], year] = int(float(value))
        return out


def main():
    series = {field: fetch(*source) for field, source in SERIES.items()}
    years = range(BASE_YEAR, LAST_YEAR + 1)
    missing = [f"{name} {field} {y}" for name, code in ISO3.items()
               for field in series for y in years if (code, y) not in series[field]]
    if missing:
        sys.exit("Missing from OWID: " + ", ".join(missing))

    table = {name: {str(y): {field: series[field][code, y] for field in series} for y in years}
             for name, code in ISO3.items()}
    for field in series:
        base = sum(t[str(BASE_YEAR)][field] for t in table.values())
        for y in years:
            total = sum(t[str(y)][field] for t in table.values())
            print(f"{field:<20} {y} {total:>12,}  {total / base - 1:+.1%} on {BASE_YEAR}")

    if "--apply" in sys.argv[1:]:
        with open(COUNTRIES_JSON, encoding="utf-8") as f:
            countries = json.load(f)
        for c in countries:
            c.update(table[c["name"]][str(BASE_YEAR)])
            c["demographics"] = table[c["name"]]
        with open(COUNTRIES_JSON, "w", encoding="utf-8") as f:
            json.dump(countries, f, indent=2, ensure_ascii=False)
        print(f"Updated {len(countries)} countries in data/countries.json")


if __name__ == "__main__":
    main()
