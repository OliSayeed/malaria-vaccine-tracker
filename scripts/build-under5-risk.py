#!/usr/bin/env python3
"""Work out under-5s' share of malaria deaths, cases and population, by country.

Writes `under5ShareOfDeaths`, `under5ShareOfCases` and `under5ShareOfPopulation` to
data/countries.json, and the working to sources/under5-risk-shares.csv. The engine
uses them when the "Malaria risk" setting is on under-5s. Reasoning:
reports/age-specific-risk.md.

    python3 scripts/build-under5-risk.py population.csv [--write]

population.csv is total population from Our World in Data (UN WPP); 2023 rows are
used, to match populationUnderFive:
https://ourworldindata.org/grapher/population.csv?v=1&csvType=full&useColumnShortNames=true

DEATHS. WHO's under-5 malaria deaths / its all-age deaths. WHO has three ways of
estimating all-age deaths (WMR 2026, Annex 1), and that decides the year:

- From under-5 deaths ("CHERG" in the annex; most high-burden countries): 2024.
- From cases or registered deaths ("CFR", "INDIGENOUS"): 2023. In 2024 WHO's under-5
  figures for these countries keep 2023's malaria share of child deaths, while the
  all-age figures move, so the two don't match (South Africa would come out at 140%).

Where WHO doesn't publish the under-5 figure, it is derived from WHO's method:

- CHERG countries. WHO's over-5 deaths are a fixed rate per person at risk, set from
  2006. So under-5 deaths = all-age deaths less that rate x the population at risk.
  This reproduces WHO's published 2024 figure to within 0.1% in Ghana, Kenya, Zambia
  and Malawi. It fails where WHO adjusts the country separately (e.g. Mali, Guinea,
  Sierra Leone).
- CFR countries: WHO's formula for the under-5 share (under5_share_formula below).
- Burkina Faso is adjusted by WHO, so it gets what is left of WHO's global total.

The report prints the CHERG formula as the share of deaths *over* 5, but only the
share *under* 5 fits WHO's own figures (e.g. Nigeria 2006: 96% against 98%).

If the under-5 figure is above the all-age one (Namibia: a modelled estimate against a
count of registered deaths), or deaths are below MIN_DEATHS, the formula is used.

CASES. Under-5s' share of cases reported to WHO in 2025, by WHO's country group (WMR
2026, Annex 2). Sudan, Somalia and Djibouti are in WHO's Eastern Mediterranean Region
with Pakistan and others, so they go with the African group whose incidence is closest.
"""
import csv
import json
import re
import sys
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
YEAR, BASE = 2024, 2006
REMAINDER = "Burkina Faso"
MIN_DEATHS = 10              # below this, the ratio means nothing


# (under-5 share of reported cases, countries)
CASE_GROUPS = {
    "West Africa": (0.331, ["Benin", "Burkina Faso", "Côte d'Ivoire", "The Gambia", "Ghana", "Guinea",
                            "Guinea-Bissau", "Liberia", "Mali", "Mauritania", "Niger", "Nigeria", "Senegal",
                            "Sierra Leone", "Togo"]),
    "Central Africa": (0.434, ["Angola", "Burundi", "Cameroon", "Central African Republic", "Chad",
                               "Congo-Brazzaville", "DRC", "Equatorial Guinea", "Gabon", "São Tomé and Príncipe"]),
    "East and Southern Africa": (0.298, ["Ethiopia", "Kenya", "Madagascar", "Malawi", "Mozambique", "Rwanda",
                                         "South Sudan", "Uganda", "Tanzania", "Zambia", "Zimbabwe",
                                         "Sudan"]),                 # Sudan: not WHO's grouping
    "Low transmission": (0.109, ["Botswana", "Comoros", "Eritrea", "Eswatini", "Namibia", "South Africa",
                                 "Somalia", "Djibouti"]),           # Somalia, Djibouti: likewise
}


def under5_share_formula(deaths_per_1000):
    """WHO's formula for under-5s' share of malaria deaths, from the all-age death rate."""
    m = deaths_per_1000
    return -0.2288 * m ** 2 + 0.823 * m + 0.2239


def under5_base(total, at_risk):
    """Under-5 deaths in 2006 that satisfy WHO's Category 2 formula (lowest root)."""
    prev, n = None, 20000
    for i in range(1, n + 1):
        u = total * i / n
        rate = u / at_risk * 1000
        gap = u - total * (-0.293 * rate ** 2 + 0.8918 * rate + 0.2896)
        if prev is not None and prev < 0 <= gap:
            return u
        prev = gap
    return None


def derive(method, d, p, d0, p0):
    if method == "CFR":
        return d * under5_share_formula(d / p * 1000)
    if method == "CHERG":
        u0 = under5_base(d0, p0)
        if u0 is not None:
            return d - (d0 - u0) * p / p0
    return None


def main():
    births = (ROOT / "scripts" / "fetch-owid-births.py").read_text(encoding="utf-8")
    iso = dict(re.findall(r'"([^"]+)": "([A-Z]{3})"', births))
    with open(sys.argv[1], encoding="utf-8") as f:
        pop = {r[-3]: float(r[-1]) for r in csv.reader(f) if r[-2] == "2023" and r[-3]}

    deaths, risk, method = {}, {}, {}
    ws = openpyxl.load_workbook(ROOT / "sources" / "wmr2026_annex_3g.xlsx", data_only=True)["Long_Format"]
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[4] == "Deaths Point":
            deaths[r[1], r[3]] = r[5]
            method[r[1], r[3]] = r[6]
        elif r[4] == "Population at risk":
            risk[r[1], r[3]] = r[5]

    who, before, world, other = {}, {}, None, 0
    with (ROOT / "sources" / "who-under5-malaria-deaths.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            v = float(r["under5_malaria_deaths"]) if r["under5_malaria_deaths"] else None
            if int(r["year"]) == YEAR - 1:
                before[r["country"]] = v
            elif r["code"] == "GLOBAL":
                world = v
            elif r["code"] == "OTHER":
                other = v
            else:
                who[r["country"]] = v

    path = ROOT / "data" / "countries.json"
    countries = json.loads(path.read_text(encoding="utf-8"))
    rows = {}
    for c in countries:
        n = c["name"]
        k = iso[n]
        d = deaths[k, YEAR] or 0
        u5, basis = who[n], "WHO"
        if u5 is None and d:
            u5 = derive(method[k, YEAR], d, risk[k, YEAR], deaths[k, BASE], risk[k, BASE])
            basis = "derived"
        rows[n] = [k, d, u5, basis]
    known = sum(r[2] or 0 for n, r in rows.items() if n != REMAINDER)
    rows[REMAINDER][2:] = [world - other - known, "remainder"]

    group = {n: (g, share) for g, (share, names) in CASE_GROUPS.items() for n in names}
    if sorted(group) != sorted(rows):
        sys.exit("CASE_GROUPS doesn't match the countries in countries.json")

    text = path.read_text(encoding="utf-8")
    out = []
    for c in countries:
        n = c["name"]
        k, d, u5, basis = rows[n]
        year = YEAR
        if basis == "WHO" and method[k, YEAR] != "CHERG":
            year, d, u5 = YEAR - 1, deaths[k, YEAR - 1] or 0, before[n]
        if d < MIN_DEATHS or u5 is None or u5 > d:
            year, basis = "", "formula"
            share = under5_share_formula(c["malariaDeathsPerYear"] / c["populationAtRisk"] * 1000)
        else:
            share = u5 / d
        if not 0 < share < 1:
            sys.exit(f"{n}: impossible share {share}")
        g, cshare = group[n]
        pshare = c["populationUnderFive"] / pop[k]
        out.append([n, k, year, d if year else "", round(u5) if year else "", basis, f"{share:.4f}", g, cshare, f"{pshare:.4f}"])
        block = re.compile(r'(\{\s*"name": %s,[^{}]*?)((?:,\s*"under5ShareOf\w+": [\d.]+)*)(\s*\})'
                           % re.escape(json.dumps(n, ensure_ascii=False)))
        text, hits = block.subn(
            lambda m: f'{m[1]},\n    "under5ShareOfDeaths": {share:.4f},\n    "under5ShareOfCases": {cshare},'
                      f'\n    "under5ShareOfPopulation": {pshare:.4f}{m[3]}', text)
        if hits != 1:
            sys.exit(f"{n}: found {hits} times in countries.json")
    json.loads(text)
    for r in out:
        print(*r, sep=" | ")
    if "--write" in sys.argv:
        path.write_text(text, encoding="utf-8")
        with (ROOT / "sources" / "under5-risk-shares.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["country", "code", "year", "all_age_malaria_deaths", "under5_malaria_deaths", "basis",
                        "under5_share_of_deaths", "case_group", "under5_share_of_cases", "under5_share_of_population"])
            w.writerows(out)
        print("Written.")


if __name__ == "__main__":
    main()
