#!/usr/bin/env python3
"""Build the country data-request workbooks sent to national EPI programmes.

One .xlsx per country, pre-filled with the months since that country's first
malaria-vaccine shipment and with the doses our UNICEF-derived shipment data
says arrived each month (for the respondent to correct).

The sheet names, header rows and column order are a fixed contract: the
importer that turns returned workbooks into tracker data relies on them. If you
change the layout, bump TEMPLATE_VERSION.

Usage:
    python3 country-data/build_templates.py                 # all target countries
    python3 country-data/build_templates.py Ghana Zambia    # just these
    python3 country-data/build_templates.py --blank         # country-neutral copy

Needs openpyxl (pip install openpyxl). Reads data/shipments.json.
"""
import json
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

TEMPLATE_VERSION = "1"
ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent / "templates"

# Countries in the first outreach round (names as used in data/*.json).
TARGETS = [
    "Nigeria", "DRC", "Uganda", "Burkina Faso", "Ghana", "Sierra Leone",
    "Zambia", "Ethiopia", "Mozambique", "Angola", "Côte d'Ivoire", "Mali",
]

# Last complete month we ask for. Respondents can add rows below it.
def last_complete_month(today=None):
    today = today or date.today()
    y, m = today.year, today.month - 1
    if m == 0:
        y, m = y - 1, 12
    return y, m

HEAD = Font(bold=True, color="FFFFFF")
HEAD_FILL = PatternFill("solid", fgColor="2F5D62")
REF_FILL = PatternFill("solid", fgColor="E0E0E0")     # our numbers, for reference
INPUT_FILL = PatternFill("solid", fgColor="FFF8E1")   # cells to fill in
THIN = Side(style="thin", color="BBBBBB")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")

MONTHLY_COLS = [
    # (header, width, kind)  kind: key | ref | num | text
    ("Month (YYYY-MM)", 14, "key"),
    ("Product (R21 or RTS,S)", 14, "key"),
    ("Doses received: our estimate from UNICEF reports", 20, "ref"),
    ("Doses received at central store (your records)", 20, "num"),
    ("Doses administered: dose 1", 14, "num"),
    ("Doses administered: dose 2", 14, "num"),
    ("Doses administered: dose 3", 14, "num"),
    ("Doses administered: dose 4", 14, "num"),
    ("Doses administered: dose 5 (seasonal schedules only)", 16, "num"),
    ("Doses discarded: expired", 14, "num"),
    ("Doses discarded: other unopened-vial loss (heat, freezing, breakage)", 18, "num"),
    ("Doses discarded: opened vials (if recorded)", 16, "num"),
    ("Stock on hand at end of month", 16, "num"),
    ("Notes", 40, "text"),
]

CUMULATIVE_COLS = [
    ("Totals up to and including (YYYY-MM-DD)", 18, "key"),
    ("Product (R21 or RTS,S)", 14, "key"),
] + MONTHLY_COLS[3:]

REGION_COLS = [
    ("Region / province", 22, "key"),
    ("Period (YYYY-MM, or YYYY-Q1..Q4)", 16, "key"),
    ("Product (R21 or RTS,S)", 14, "key"),
    ("Doses received or issued to region", 18, "num"),
    ("Doses administered: dose 1", 14, "num"),
    ("Doses administered: dose 2", 14, "num"),
    ("Doses administered: dose 3", 14, "num"),
    ("Doses administered: dose 4", 14, "num"),
    ("Doses discarded (all reasons)", 16, "num"),
    ("Target population (children of eligible age)", 18, "num"),
    ("Notes", 40, "text"),
]

ABOUT_ROWS = [
    ("Country", "country"),
    ("Name of person completing this workbook", ""),
    ("Role / position", ""),
    ("Email", ""),
    ("Date completed (YYYY-MM-DD)", ""),
    ("Data sources used (e.g. DHIS2, stock management tool, paper registers)", ""),
    ("Which levels does 'stock on hand' cover? (central only / central + regional / all levels)", ""),
    ("How may we publish this data?", "publish"),
    ("Has this data release been approved by the Ministry? (yes / no / not required)", ""),
    ("Anything else we should know", ""),
]

CONTEXT_QUESTIONS = [
    "Date the malaria vaccine was first given in routine immunisation.",
    "Which regions or districts offer it, and when did each start? (Attach a list if easier.)",
    "Schedule in use: age at each dose. Age-based or seasonal? If seasonal, which months?",
    "Target population: number of children of eligible age in the areas offering the vaccine, latest year, and its source.",
    "Have there been stock-outs? Approximate dates and places.",
    "Have there been expiry events or other large losses? Approximate dates and quantities.",
    "In your view, what are the main reasons children miss later doses?",
    "Known gaps or problems in the data above (e.g. months with incomplete reporting).",
]

PUBLISH_OPTIONS = [
    "Publish, credited to the Ministry of Health",
    "Publish only as totals across countries",
    "Internal use only",
]


def header_row(ws, cols, row=1):
    for i, (name, width, _kind) in enumerate(cols, start=1):
        c = ws.cell(row=row, column=i, value=name)
        c.font, c.fill, c.alignment, c.border = HEAD, HEAD_FILL, WRAP, BOX
        ws.column_dimensions[get_column_letter(i)].width = width
    ws.row_dimensions[row].height = 60
    ws.freeze_panes = ws.cell(row=row + 1, column=3)


def style_body(ws, cols, first, last):
    for r in range(first, last + 1):
        for i, (_n, _w, kind) in enumerate(cols, start=1):
            c = ws.cell(row=r, column=i)
            c.border = BOX
            if kind == "ref":
                c.fill = REF_FILL
            elif kind in ("num", "text"):
                c.fill = INPUT_FILL
            if kind in ("num", "ref"):
                c.number_format = "#,##0"


def add_number_validation(ws, cols, first, last):
    dv = DataValidation(type="whole", operator="greaterThanOrEqual", formula1="0",
                        allow_blank=True, showErrorMessage=True,
                        errorTitle="Whole number", error="Please enter a whole number of doses (0 or more), or leave blank if unknown.")
    for i, (_n, _w, kind) in enumerate(cols, start=1):
        if kind == "num":
            L = get_column_letter(i)
            dv.add(f"{L}{first}:{L}{last}")
    ws.add_data_validation(dv)


def add_product_validation(ws, col_idx, first, last):
    # A list literal can't contain "RTS,S" (comma), so point at a range instead.
    ws.parent["Lists"]["A1"] = "R21"
    ws.parent["Lists"]["A2"] = "RTS,S"
    dv = DataValidation(type="list", formula1="=Lists!$A$1:$A$2", allow_blank=True)
    L = get_column_letter(col_idx)
    dv.add(f"{L}{first}:{L}{last}")
    ws.add_data_validation(dv)


def months_between(start, end):
    y, m = start
    while (y, m) <= end:
        yield f"{y:04d}-{m:02d}"
        m += 1
        if m == 13:
            y, m = y + 1, 1


def shipment_summary(country, shipments, end):
    """Doses by (month, product) for shipments dated on or before `end`."""
    end_key = f"{end[0]:04d}-{end[1]:02d}"
    by = defaultdict(int)
    products = set()
    first = None
    for s in shipments:
        if s["country"] != country:
            continue
        month = s["date"][:7]
        if month > end_key:
            continue
        by[(month, s["vaccine"])] += s["doses"]
        products.add(s["vaccine"])
        first = month if first is None or month < first else first
    return by, sorted(products), first


def build(country, shipments, end):
    wb = Workbook()
    readme = wb.active
    readme.title = "Read me"
    lists = wb.create_sheet("Lists")
    lists.sheet_state = "hidden"
    lists["B1"], lists["B2"] = "template_version", TEMPLATE_VERSION
    for i, opt in enumerate(PUBLISH_OPTIONS, start=1):
        lists.cell(row=i, column=3, value=opt)

    by, products, first = shipment_summary(country, shipments, end) if country else ({}, [], None)
    products = products or ["R21"]
    end_label = f"{end[0]:04d}-{end[1]:02d}"

    # --- Read me ---------------------------------------------------------
    lines = [
        ("Malaria vaccine programme data request", True),
        (f"Country: {country or '(blank template)'}", False),
        ("", False),
        ("Thank you for helping. This workbook asks for figures most programmes already record "
         "for routine reporting and stock control. Please fill in the yellow cells.", False),
        ("", False),
        ("Required sheets: 'About', 'Monthly (national)' and 'Context'.", True),
        ("Optional sheet: 'By region'. If monthly figures are too hard to get, fill in 'Cumulative (fallback)' instead.", False),
        ("", False),
        ("Rules", True),
        ("- Leave a cell blank if the figure is unknown. Enter 0 only if the true figure is zero.", False),
        ("- Grey cells show what UNICEF shipment reports suggest arrived. They are our estimates: please give your own figures in the column next to them, even where they agree.", False),
        (f"- Rows run from the first month with a shipment to {end_label}. Add rows if vaccination started earlier, "
         "or add the current month if you have it.", False),
        ("- If both R21 and RTS,S were used, give each product its own rows.", False),
        ("- 'Doses administered' means doses given to children, by dose number in the schedule.", False),
        ("- 'Doses discarded' means doses lost and not given (expired, damaged, discarded from opened vials).", False),
        ("- Use the Notes column for anything unusual (e.g. incomplete reporting that month).", False),
        ("- You may attach your own system exports as supporting evidence, but please also complete this workbook.", False),
        ("", False),
        ("Please do not change sheet names or column headings: the workbook is read automatically.", True),
        (f"Template version {TEMPLATE_VERSION}", False),
    ]
    readme.column_dimensions["A"].width = 120
    for i, (text, bold) in enumerate(lines, start=1):
        c = readme.cell(row=i, column=1, value=text)
        c.alignment = Alignment(wrap_text=True)
        if bold:
            c.font = Font(bold=True, size=14 if i == 1 else 11)

    # --- About -----------------------------------------------------------
    about = wb.create_sheet("About")
    about.column_dimensions["A"].width = 60
    about.column_dimensions["B"].width = 60
    for cidx, h in enumerate(("Question", "Answer"), start=1):
        c = about.cell(row=1, column=cidx, value=h)
        c.font, c.fill, c.border = HEAD, HEAD_FILL, BOX
    for r, (q, kind) in enumerate(ABOUT_ROWS, start=2):
        about.cell(row=r, column=1, value=q).alignment = WRAP
        a = about.cell(row=r, column=2, value=country if kind == "country" else None)
        a.fill, a.border, a.alignment = INPUT_FILL, BOX, WRAP
        if kind == "publish":
            dv = DataValidation(type="list", formula1=f"=Lists!$C$1:$C${len(PUBLISH_OPTIONS)}", allow_blank=True)
            dv.add(f"B{r}")
            about.add_data_validation(dv)

    # --- Monthly (national) ---------------------------------------------
    ws = wb.create_sheet("Monthly (national)")
    header_row(ws, MONTHLY_COLS)
    start = (int(first[:4]), int(first[5:7])) if first else (2023, 1)
    r = 2
    for month in months_between(start, end):
        for prod in products:
            ws.cell(row=r, column=1, value=month)
            ws.cell(row=r, column=2, value=prod)
            est = by.get((month, prod))
            ws.cell(row=r, column=3, value=est if est else None)
            r += 1
    last = max(r - 1, 2) + 24  # spare rows for additions
    style_body(ws, MONTHLY_COLS, 2, last)
    add_number_validation(ws, MONTHLY_COLS, 2, last)
    add_product_validation(ws, 2, 2, last)

    # --- Cumulative (fallback) --------------------------------------------
    cu = wb.create_sheet("Cumulative (fallback)")
    header_row(cu, CUMULATIVE_COLS)
    cu.freeze_panes = "C2"
    r = 2
    for d in ("2025-12-31", None):
        for prod in products:
            cu.cell(row=r, column=1, value=d)
            cu.cell(row=r, column=2, value=prod)
            r += 1
    style_body(cu, CUMULATIVE_COLS, 2, r + 3)
    add_number_validation(cu, CUMULATIVE_COLS, 2, r + 3)
    add_product_validation(cu, 2, 2, r + 3)

    # --- Context ---------------------------------------------------------
    cx = wb.create_sheet("Context")
    cx.column_dimensions["A"].width = 6
    cx.column_dimensions["B"].width = 70
    cx.column_dimensions["C"].width = 80
    for cidx, h in enumerate(("#", "Question", "Answer"), start=1):
        c = cx.cell(row=1, column=cidx, value=h)
        c.font, c.fill, c.border = HEAD, HEAD_FILL, BOX
    for i, q in enumerate(CONTEXT_QUESTIONS, start=1):
        cx.cell(row=i + 1, column=1, value=i)
        cx.cell(row=i + 1, column=2, value=q).alignment = WRAP
        a = cx.cell(row=i + 1, column=3)
        a.fill, a.border, a.alignment = INPUT_FILL, BOX, WRAP
        cx.row_dimensions[i + 1].height = 45

    # --- By region (optional) ---------------------------------------------
    rg = wb.create_sheet("By region (optional)")
    header_row(rg, REGION_COLS)
    style_body(rg, REGION_COLS, 2, 300)
    add_number_validation(rg, REGION_COLS, 2, 300)
    add_product_validation(rg, 3, 2, 300)

    # Keep the hidden list sheet last.
    wb.move_sheet("Lists", offset=len(wb.sheetnames))
    return wb


def slug(name):
    return (name.replace("ô", "o").replace("'", "").replace(" ", "-")) if name else "blank"


def main(argv):
    shipments = json.loads((ROOT / "data" / "shipments.json").read_text())
    if isinstance(shipments, dict):
        shipments = shipments.get("shipments", [])
    end = last_complete_month()
    OUT.mkdir(parents=True, exist_ok=True)
    if "--blank" in argv:
        names = [None]
    else:
        names = [a for a in argv if not a.startswith("-")] or TARGETS
    for name in names:
        wb = build(name, shipments, end)
        path = OUT / f"malaria-vaccine-data-request_{slug(name)}.xlsx"
        wb.save(path)
        print(f"wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main(sys.argv[1:])
