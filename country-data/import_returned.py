#!/usr/bin/env python3
"""Check a returned country data-request workbook and convert it to JSON.

Reads a completed workbook (as built by build_templates.py and filled in by a
national programme, in English, French or Portuguese), checks it, prints a
list of clarification questions, and writes data/country-reports/<country>.json.

The clarification questions are for Zach to put to the respondent informally,
alongside setting up payment. They are not a condition of payment: a
respondent who has filled in the workbook has done what we asked.

Usage:
    python3 country-data/import_returned.py country-data/returned/Ghana.xlsx
    python3 country-data/import_returned.py FILE.xlsx --check-only   # no JSON written

Exit status is 1 if the workbook's structure is broken (renamed sheets,
changed headings, edited months), so it can't be loaded at all. Data problems
(gaps, inconsistencies) are listed as clarification questions but don't stop
the import: someone needs to read them and decide what, if anything, to ask.
The questions are printed in English; translate any you send.

A workbook downloaded from Google Sheets (File > Download > .xlsx) works too.
"""
import json
import sys
from datetime import date
from pathlib import Path

from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_templates as T  # noqa: E402
from strings import STRINGS, detect_lang, internal_name  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "country-reports"

MONTHLY_KEYS = ["month", "vaccine", "receivedEstimate", "received", "dose1", "dose2", "dose3", "dose4",
                "discardedExpired", "discardedDamaged", "discardedOpenVial", "notes"]
REGION_KEYS = ["area", "month", "vaccine", "delivered", "dose1", "dose2", "dose3", "dose4",
               "discarded", "notes"]
ABOUT_KEYS = ["country", "name", "jobTitle", "email", "dateCompleted", "dataSources", "publication",
              "approved", "otherNotes"]
CONTEXT_KEYS = ["firstDoseDate", "areasAndStartDates", "doseAges", "seasonality", "eligiblePopulation",
                "stockNow", "stockLevelsCovered", "largeLosses", "dropOffReasons", "dataQuality"]


class Problems:
    def __init__(self):
        self.fatal, self.questions = [], []

    def fail(self, msg):
        self.fatal.append(msg)

    def ask(self, msg):
        self.questions.append(msg)


def cell_number(v, where, probs):
    """Blank -> None; whole non-negative number -> int; anything else is asked about."""
    if v is None or (isinstance(v, str) and v.strip() == ""):
        return None
    if isinstance(v, bool):
        probs.ask(f"{where}: unexpected value {v!r}.")
        return None
    if isinstance(v, (int, float)):
        if v < 0 or int(v) != v:
            probs.ask(f"{where}: {v} is not a whole number of doses.")
            return None
        return int(v)
    s = str(v).replace(",", "").replace(" ", "").strip()
    if s.isdigit():
        return int(s)
    probs.ask(f"{where}: {v!r} is not a number.")
    return None


def text(v):
    if v is None:
        return None
    s = str(v).strip()
    return s or None


def check_headers(ws, cols, probs):
    got = [text(ws.cell(row=1, column=i).value) for i in range(1, len(cols) + 1)]
    want = [c[0] for c in cols]
    if got != want:
        for i, (g, w) in enumerate(zip(got, want), start=1):
            if g != w:
                probs.fail(f"Sheet '{ws.title}', column {i}: heading is {g!r}, expected {w!r}.")


def read_workbook(path, probs):
    wb = load_workbook(path, data_only=True)
    lang = detect_lang(wb.sheetnames)
    if lang is None:
        probs.fail("Missing or renamed sheets: the sheet names don't match any language's template "
                   f"(found: {', '.join(wb.sheetnames)}).")
        return None
    S = STRINGS[lang]
    sheet = S["sheets"]

    # About
    about_ws = wb[sheet["about"]]
    about = {}
    for i, (key, (question, _)) in enumerate(zip(ABOUT_KEYS, T.about_rows(lang)), start=2):
        if text(about_ws.cell(row=i, column=1).value) != question:
            probs.fail(f"About sheet, row {i}: question text changed.")
        about[key] = text(about_ws.cell(row=i, column=2).value)
    about["country"] = internal_name(about.get("country"))
    country = about["country"]
    if country not in set(T.TARGETS):
        probs.fail(f"About sheet: country {country!r} is not one of the target countries.")
    # Store the publication choice in English whatever the workbook's language.
    pub = about.get("publication")
    if pub in S["publish_options"]:
        about["publication"] = STRINGS["en"]["publish_options"][S["publish_options"].index(pub)]
    elif pub:
        probs.ask(f"About sheet: publication answer {pub!r} is not one of the options. What did they mean?")

    # Context
    cx = wb[sheet["context"]]
    context = {}
    for i, (key, q) in enumerate(zip(CONTEXT_KEYS, S["context_questions"]), start=2):
        if text(cx.cell(row=i, column=2).value) != q:
            probs.fail(f"Context sheet, question {i - 1}: question text changed.")
        context[key] = text(cx.cell(row=i, column=3).value)

    # Monthly
    mcols = T.monthly_cols(lang)
    ws = wb[sheet["monthly"]]
    check_headers(ws, mcols, probs)
    monthly = []
    for r in range(2, ws.max_row + 1):
        vals = [ws.cell(row=r, column=c).value for c in range(1, len(mcols) + 1)]
        if all(v is None or str(v).strip() == "" for v in vals):
            continue
        row = {"month": text(vals[0]), "vaccine": text(vals[1])}
        where = f"Monthly sheet, {row['month']} {row['vaccine']}"
        for key, v in zip(MONTHLY_KEYS[2:11], vals[2:11]):
            row[key] = cell_number(v, f"{where}, {key}", probs)
        row["notes"] = text(vals[11])
        monthly.append(row)

    # By area
    rcols = T.region_cols(lang)
    rg = wb[sheet["area"]]
    check_headers(rg, rcols, probs)
    regions = []
    for r in range(2, rg.max_row + 1):
        vals = [rg.cell(row=r, column=c).value for c in range(1, len(rcols) + 1)]
        if all(v is None or str(v).strip() == "" for v in vals):
            continue
        row = {"area": text(vals[0]), "month": text(vals[1]), "vaccine": text(vals[2])}
        where = f"By area sheet, row {r} ({row['area']} {row['month']})"
        for key, v in zip(REGION_KEYS[3:9], vals[3:9]):
            row[key] = cell_number(v, f"{where}, {key}", probs)
        row["notes"] = text(vals[9])
        if not row["area"] or not row["month"] or row["vaccine"] not in T.PRODUCTS:
            probs.ask(f"{where}: area, month or vaccine is missing or not recognised.")
        regions.append(row)

    return {"about": about, "context": context, "monthly": monthly, "byArea": regions, "_lang": lang}


def check_rows_unchanged(data, shipments, probs):
    """The month/vaccine rows must be the ones we sent.

    An extended workbook (build_templates.py --extend) has extra rows. Google
    Sheets drops the file's properties, so the extension is worked out from the
    rows themselves: a vaccine may start earlier than in the standard workbook,
    or be an extra one, but every month from there on must be present, in order.
    Returns the extension, {vaccine: first month}, or {}."""
    country = data["about"]["country"]
    standard = {}
    for month, vaccine, _ in T.monthly_rows(country, shipments):
        standard.setdefault(vaccine, month)
    got = [(r["month"], r["vaccine"]) for r in data["monthly"]]
    extend = {}
    for month, vaccine in got:
        if vaccine in T.PRODUCTS and T.is_month(month) and month < min(
                standard.get(vaccine, "9999-99"), extend.get(vaccine, "9999-99")):
            extend[vaccine] = month
    if got != [(m, v) for m, v, _ in T.monthly_rows(country, shipments, extend=extend)]:
        probs.fail("Monthly sheet: the month and vaccine rows differ from the ones we sent "
                   "(rows added, removed, reordered or edited).")
    return extend


def check_consistency(data, probs):
    m = data["monthly"]
    filled = [r for r in m if any(r[k] is not None for k in ("received", "dose1", "dose2", "dose3", "dose4"))]
    if not filled:
        probs.ask("No monthly figures at all have been filled in.")
        return
    last = max(r["month"] for r in filled)
    first = min(r["month"] for r in filled)

    # Gaps: months inside the filled range with no doses-given figures.
    for r in m:
        if first <= r["month"] <= last and all(r[f"dose{i}"] is None for i in range(1, 5)):
            if any(x["month"] == r["month"] and x["vaccine"] != r["vaccine"] and x["dose1"] is not None for x in m):
                continue  # the other vaccine is filled that month: this one may not be in use
            probs.ask(f"{r['month']} {r['vaccine']}: no doses-given figures, but earlier and later months have them.")

    # Received vs our estimate.
    for r in m:
        est, got = r["receivedEstimate"], r["received"]
        if est and got is None and r["month"] <= last:
            probs.ask(f"{r['month']} {r['vaccine']}: our estimate is {est:,} doses received, "
                      "but no figure was given. Did this shipment arrive?")
        elif est is not None and got is not None and est != got:
            probs.ask(f"{r['month']} {r['vaccine']}: received {got:,} vs our estimate {est:,}. "
                      "Worth confirming (could be a different arrival month).")

    for vac in T.PRODUCTS:
        rows = [r for r in m if r["vaccine"] == vac and r["month"] <= last]
        if not rows:
            continue
        tot = lambda k: sum(r[k] or 0 for r in rows)
        d = [tot(f"dose{i}") for i in range(1, 5)]
        # Later doses can't exceed earlier ones in total (allowing 2% for timing at the edges).
        for i in range(1, 4):
            if d[i] > d[i - 1] * 1.02 and d[i] > 0:
                probs.ask(f"{vac}: total dose {i + 1} ({d[i]:,}) exceeds total dose {i} ({d[i - 1]:,}).")
        given = sum(d)
        discarded = tot("discardedExpired") + tot("discardedDamaged") + tot("discardedOpenVial")
        received = tot("received")
        if received and given + discarded > received * 1.02:
            probs.ask(f"{vac}: doses given plus discarded ({given + discarded:,}) exceed doses received "
                      f"({received:,}) up to {last}. Missing receipts, or doses from before our first month?")

    # Stock check (all vaccines together, since the stock question isn't per vaccine).
    # The answer is free text ("about 1,200,000 doses on 30 Nov"), so take the first number in it.
    import re
    mnum = re.search(r"\d[\d,\s]*\d|\d", data["context"].get("stockNow") or "")
    stock = int(re.sub(r"[,\s]", "", mnum.group())) if mnum else None
    if stock is not None:
        tot = lambda k: sum(r[k] or 0 for r in m if r["month"] <= last)
        balance = tot("received") - sum(tot(f"dose{i}") for i in range(1, 5)) - \
            tot("discardedExpired") - tot("discardedDamaged") - tot("discardedOpenVial")
        gap = balance - stock
        data["derived"] = {"bookBalance": balance, "stockReported": stock, "unaccounted": gap, "upTo": last}
        if balance and abs(gap) > 0.05 * max(balance, stock, 1):
            probs.ask(f"Stock: received − given − discarded up to {last} is {balance:,}, but stock reported is "
                      f"{stock:,} (difference {gap:,}). Unrecorded losses, or a stock count covering only some levels?")

    for key, q in zip(CONTEXT_KEYS, T.CONTEXT_QUESTIONS):
        if not data["context"].get(key):
            probs.ask(f"Context question not answered: {q}")
    for key, (q, _) in zip(ABOUT_KEYS, T.ABOUT_ROWS):
        if key != "otherNotes" and not data["about"].get(key):
            probs.ask(f"About sheet not answered: {q}")


def main(argv):
    if not argv or argv[0].startswith("-"):
        print(__doc__)
        return 2
    path = Path(argv[0])
    probs = Problems()
    data = read_workbook(path, probs)
    extend = {}
    if data and not probs.fatal:
        shipments = json.loads((ROOT / "data" / "shipments.json").read_text())
        extend = check_rows_unchanged(data, shipments, probs)
    if probs.fatal:
        print(f"CANNOT LOAD {path.name}:")
        for f in probs.fatal:
            print("  -", f)
        return 1
    check_consistency(data, probs)
    country = data["about"]["country"]
    lang = data.pop("_lang")
    print(f"{country} ({lang}): {len(data['monthly'])} monthly rows, {len(data['byArea'])} area rows.")
    if extend:
        print("Extended workbook, with rows our records don't cover: "
              + "; ".join(f"{v} from {m}" for v, m in extend.items()) + ".")
    if probs.questions:
        print(f"\n{len(probs.questions)} clarification question(s) to raise informally "
              "(not a condition of payment):")
        for i, q in enumerate(probs.questions, 1):
            print(f"  {i}. {q}")
    else:
        print("No clarification questions: complete and consistent.")
    if "--check-only" not in argv:
        OUT.mkdir(parents=True, exist_ok=True)
        data["source"] = {"file": path.name, "imported": date.today().isoformat(),
                          "templateVersion": T.TEMPLATE_VERSION, "language": lang,
                          "extendedFrom": extend,
                          "clarificationQuestions": probs.questions}
        out = OUT / f"{T.slug(country)}.json"
        out.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        print(f"\nwrote {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
