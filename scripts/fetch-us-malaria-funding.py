#!/usr/bin/env python3
"""Refresh pmiFunding (US malaria spending) from ForeignAssistance.gov.

Sums disbursements in the US sector "Malaria" by country and US fiscal year
(October to September). Deposits into USAID's Working Capital Fund are left
out: they are USAID paying itself, not money reaching a programme.

    python3 scripts/fetch-us-malaria-funding.py --year 2025            # check
    python3 scripts/fetch-us-malaria-funding.py --year 2025 --write    # apply

It streams a file of about 4 GB (a few minutes) and stores none of it. Use
--input FILE to read a copy already downloaded. --write updates
data/countries.json and sources/us-malaria-disbursements.csv. Use only a
complete fiscal year, then update the year wherever it is shown (runbook B2).
"""
import argparse
import csv
import io
import json
import re
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
URL = "https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv"
FIRST_YEAR = 2022
# Tracker name -> ForeignAssistance.gov name, where they differ.
ALIASES = {
    "DRC": "Democratic Republic of the Congo",
    "Congo-Brazzaville": "Congo",
    "Côte d'Ivoire": "Cote d'Ivoire",
    "The Gambia": "Gambia",
    "São Tomé and Príncipe": "Sao Tome and Principe",
}


def totals(stream):
    """Return ({(country, year): dollars}, the same for excluded deposits, all country names)."""
    csv.field_size_limit(10**9)
    spent, excluded, names = defaultdict(float), defaultdict(float), set()
    for r in csv.DictReader(stream):
        names.add(r["Country Name"])
        if r["US Sector Name"] != "Malaria" or r["Transaction Type Name"] != "Disbursements":
            continue
        year = int(r["Fiscal Year"][:4])
        if year < FIRST_YEAR:
            continue
        internal = "Working Capital Fund" in r["Activity Name"] or "WCF" in r["Activity Project Number"]
        (excluded if internal else spent)[r["Country Name"], year] += float(r["Current Dollar Amount"])
    return spent, excluded, names


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--year", type=int, required=True, help="complete US fiscal year to show")
    ap.add_argument("--input", help="local copy of the CSV")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()

    raw = open(a.input, "rb") if a.input else urllib.request.urlopen(URL)
    with raw:
        spent, excluded, names = totals(io.TextIOWrapper(raw, encoding="utf-8-sig", newline=""))
    if not any(y == a.year for _, y in spent):
        sys.exit(f"No malaria disbursements found for {a.year}")

    path = ROOT / "data" / "countries.json"
    text = path.read_text(encoding="utf-8")
    for c in json.loads(text):
        name = ALIASES.get(c["name"], c["name"])
        if name not in names:
            print(f"note: {c['name']} ({name}) isn't in the file; set to 0")
        value = round(spent.get((name, a.year), 0))
        if value < 0:
            print(f"note: {c['name']} is negative ({value}: refunds exceed spending); set to 0")
            value = 0
        print(f"{c['name']:28} {c['pmiFunding']:>12,.0f} -> {value:>12,}")
        pattern = r'("name": %s,.*?"pmiFunding": )[\d.]+' % re.escape(json.dumps(c["name"], ensure_ascii=False))
        text, n = re.subn(pattern, lambda m: m[1] + str(value), text, count=1, flags=re.S)
        if n != 1:
            sys.exit(f"Couldn't update {c['name']}")
    if not a.write:
        print("Check only; add --write to apply.")
        return
    path.write_text(text, encoding="utf-8")
    with open(ROOT / "sources" / "us-malaria-disbursements.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["country", "us_fiscal_year", "disbursed_usd", "excluded_working_capital_fund_usd"])
        for k in sorted(set(spent) | set(excluded)):
            w.writerow([*k, round(spent.get(k, 0)), round(excluded.get(k, 0))])


if __name__ == "__main__":
    main()
