#!/usr/bin/env python3
"""Turn the importer's output into one monthly series per country.

Step 3 of the build plan in docs/COUNTRY-DATA-TRACKER-DESIGN.md. Reads each
data/country-reports/<country>.json written by import_returned.py and writes
data/country-reports/<country>.series.json beside it. Both are private
(git-ignored); publish.js turns the series into the public file.

**Nothing is estimated.** Every figure is copied as reported, and a blank
stays null ("not reported"). Totals add up reported figures only, so where
anything inside the reporting window is blank the total is marked as a
minimum. The script also lists every figure not reported, which doubles as a
list of clarification questions.

The reporting window for a country runs from its first workbook row to the
last month with any figure filled in (`figuresTo`). Months after that aren't
counted as missing: the figures simply stop there ("figures to Oct 2026").

Usage:
    python3 country-data/build_series.py                    # every country in data/country-reports/
    python3 country-data/build_series.py --dir OTHER_DIR    # read and write somewhere else
"""
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DIR = ROOT / "data" / "country-reports"
SERIES_VERSION = "1"

DOSES = ["dose1", "dose2", "dose3", "dose4"]
DISCARDS = {"expired": "discardedExpired", "damaged": "discardedDamaged", "openVial": "discardedOpenVial"}
FIELDS = ["received"] + DOSES + list(DISCARDS.values())
LABELS = {"received": "doses received", "dose1": "dose 1", "dose2": "dose 2", "dose3": "dose 3",
          "dose4": "dose 4", "discardedExpired": "discarded (expired)",
          "discardedDamaged": "discarded (damaged)", "discardedOpenVial": "discarded (open vial)"}

# The workbook's publication answers (stored in English by the importer).
PUBLICATION = {
    "Publish, credited to our national immunisation programme": "credited",
    "Publish only as part of totals across several countries": "totals-only",
    "Do not publish: for the tracker team's internal use only": "do-not-publish",
}


def dose_lags():
    """Months from dose 1 to each later dose, from data/config.json."""
    t = json.loads((ROOT / "data" / "config.json").read_text()).get(
        "doseTimingMonths", {"dose1to2": 1, "dose2to3": 1, "dose3to4": 12})
    return {"dose2": t["dose1to2"], "dose3": t["dose1to2"] + t["dose2to3"],
            "dose4": t["dose1to2"] + t["dose2to3"] + t["dose3to4"]}


def add_months(month, n):
    y, m = int(month[:4]), int(month[5:7]) - 1 + n
    return f"{y + m // 12:04d}-{m % 12 + 1:02d}"


def total(rows, field):
    """Sum of reported figures, how many months were reported, and whether it's a minimum."""
    reported = [r[field] for r in rows if r[field] is not None]
    return {"value": sum(reported), "monthsReported": len(reported), "monthsInWindow": len(rows),
            "isMinimum": len(reported) < len(rows)}


def completion(rows, figures_to, lags):
    """Share of children starting (dose 1) who reached each later dose.

    Lag-adjusted: dose k given up to `figures_to` is compared with dose 1 given
    up to `figures_to` minus the scheduled gap, since children starting later
    weren't yet due. Shown only when every figure it uses was reported: a rate
    built from minimums could be too high or too low.
    """
    by_month = {r["month"]: r for r in rows}
    out = {}
    for dose in DOSES[1:]:
        cut = add_months(figures_to, -lags[dose])
        starters = [r for m, r in by_month.items() if m <= cut]
        if not starters:
            out[dose] = {"value": None, "reason": f"too early: needs dose 1 figures from before {add_months(cut, 1)}"}
            continue
        if any(r["dose1"] is None for r in starters) or any(r[dose] is None for r in rows):
            out[dose] = {"value": None, "reason": "not shown: some dose 1 or "
                                                  f"{LABELS[dose]} figures not reported"}
            continue
        d1 = sum(r["dose1"] for r in starters)
        out[dose] = {"value": (sum(r[dose] for r in rows) / d1) if d1 else None,
                     "dose1Through": cut, "reason": None if d1 else "no dose 1 given"}
    return out


def build(report, lags):
    about, monthly = report["about"], report["monthly"]
    country = about["country"]
    filled = [r for r in monthly if any(r[f] is not None for f in FIELDS)]
    figures_to = max((r["month"] for r in filled), default=None)

    series = {
        "country": country,
        "seriesVersion": SERIES_VERSION,
        "built": date.today().isoformat(),
        "source": {k: report.get("source", {}).get(k) for k in ("file", "imported", "templateVersion", "language")},
        "publication": PUBLICATION.get(about.get("publication"), "unclear"),
        "publicationAnswer": about.get("publication"),
        "approvalAnswer": about.get("approved"),
        "figuresTo": figures_to,
        "vaccines": {},
        "totals": {},
        "completion": {},
        "completeness": {"cellsInWindow": 0, "cellsReported": 0, "share": None,
                         "doseCellsInWindow": 0, "doseCellsReported": 0, "doseShare": None},
        "notReported": [],
        "stock": None,
        "byAreaRows": len(report.get("byArea", [])),
    }
    if figures_to is None:
        series["notReported"].append("No monthly figures at all.")
        return series

    for vac in sorted({r["vaccine"] for r in monthly}):
        rows = [r for r in monthly if r["vaccine"] == vac]
        window = [r for r in rows if r["month"] <= figures_to]
        series["vaccines"][vac] = {"months": [
            {"month": r["month"], "receivedEstimate": r["receivedEstimate"], "received": r["received"],
             **{d: r[d] for d in DOSES},
             "discarded": {k: r[f] for k, f in DISCARDS.items()}}
            for r in rows]}
        series["totals"][vac] = {"receivedEstimate": sum(r["receivedEstimate"] or 0 for r in window),
                                 # Received in months our estimate covers: the figure to compare with it.
                                 # Extended workbooks have months (e.g. a pilot) we have no estimate for.
                                 "receivedWhereEstimated": total(
                                     [r for r in window if r["receivedEstimate"] is not None], "received"),
                                 **{f: total(window, f) for f in FIELDS}}
        series["completion"][vac] = completion(window, figures_to, lags)

        c = series["completeness"]
        for f in FIELDS:
            n = sum(r[f] is not None for r in window)
            c["cellsInWindow"] += len(window)
            c["cellsReported"] += n
            if f in DOSES:
                c["doseCellsInWindow"] += len(window)
                c["doseCellsReported"] += n
            gaps = [r["month"] for r in window if r[f] is None]
            if gaps:
                series["notReported"].append(f"{vac} {LABELS[f]}: {describe_months(gaps)}")

    # All vaccines together (sums of the per-vaccine totals).
    summed = FIELDS + ["receivedWhereEstimated"]
    allv = {f: {"value": 0, "monthsReported": 0, "monthsInWindow": 0, "isMinimum": False} for f in summed}
    for t in series["totals"].values():
        for f in summed:
            for k in ("value", "monthsReported", "monthsInWindow"):
                allv[f][k] += t[f][k]
            allv[f]["isMinimum"] |= t[f]["isMinimum"]
    allv["receivedEstimate"] = sum(t["receivedEstimate"] for t in series["totals"].values())
    series["totals"]["all"] = allv

    c = series["completeness"]
    c["share"] = c["cellsReported"] / c["cellsInWindow"] if c["cellsInWindow"] else None
    c["doseShare"] = c["doseCellsReported"] / c["doseCellsInWindow"] if c["doseCellsInWindow"] else None

    derived = report.get("derived")
    if derived:
        series["stock"] = {"reported": derived["stockReported"], "bookBalance": derived["bookBalance"],
                           "upTo": derived["upTo"]}
    return series


def describe_months(months):
    """'2024-03 to 2024-05, 2024-09' from a sorted list of months."""
    runs, start, prev = [], months[0], months[0]
    for m in months[1:]:
        if m == add_months(prev, 1):
            prev = m
            continue
        runs.append(start if start == prev else f"{start} to {prev}")
        start = prev = m
    runs.append(start if start == prev else f"{start} to {prev}")
    return ", ".join(runs)


def main(argv):
    folder = Path(argv[argv.index("--dir") + 1]) if "--dir" in argv else DEFAULT_DIR
    reports = sorted(p for p in folder.glob("*.json") if not p.name.endswith(".series.json"))
    if not reports:
        print(f"No imported reports in {folder}. Run import_returned.py first.")
        return 1
    lags = dose_lags()
    for path in reports:
        series = build(json.loads(path.read_text()), lags)
        out = path.with_name(path.stem + ".series.json")
        out.write_text(json.dumps(series, indent=2, ensure_ascii=False) + "\n")
        share = series["completeness"]["doseShare"]
        badge = f"{share:.0%} of dose-months reported, figures to {series['figuresTo']}" if share is not None \
            else "no monthly figures"
        print(f"{series['country']}: {badge}; publication: {series['publication']}; "
              f"{len(series['notReported'])} gap(s). Wrote {out.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
