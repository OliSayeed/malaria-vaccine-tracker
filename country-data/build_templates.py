#!/usr/bin/env python3
"""Build the country data-request workbooks sent to national EPI programmes.

One .xlsx per country, pre-filled with a row for every month since that
country's first malaria-vaccine shipment, and with the doses our UNICEF-derived
shipment data says arrived each month (for the respondent to correct).

The sheet names, header rows and column order are a fixed contract: the
importer that turns returned workbooks into tracker data relies on them. If you
change the layout, bump TEMPLATE_VERSION (stored in the workbook's document
properties, not on any sheet).

Usage:
    python3 country-data/build_templates.py                 # all target countries
    python3 country-data/build_templates.py Ghana Zambia    # just these
    python3 country-data/build_templates.py --blank         # country-neutral copy

Needs openpyxl (pip install openpyxl). Reads data/shipments.json.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Protection, Side
from openpyxl.utils import get_column_letter
from openpyxl.workbook.protection import WorkbookProtection
from openpyxl.worksheet.datavalidation import DataValidation

TEMPLATE_VERSION = "3"
ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent / "templates"

# Countries in the first outreach round (names as used in data/*.json).
TARGETS = [
    "Nigeria", "DRC", "Uganda", "Burkina Faso", "Ghana", "Sierra Leone",
    "Zambia", "Ethiopia", "Mozambique", "Angola", "Côte d'Ivoire", "Mali",
]

PRODUCTS = ["R21", "RTS,S"]

# The monthly sheet runs to this month. Collection is due to finish by
# February 2027, so this includes the month the requests go out.
END_MONTH = (2026, 12)

# Date of the latest UNICEF shipment report in data/shipments.json. After it,
# our data holds only plans, so the "our estimate" column is left blank
# rather than showing planned shipments as received.
REPORT_CUTOFF = "2026-08-31"


HEAD = Font(bold=True, color="FFFFFF")
HEAD_FILL = PatternFill("solid", fgColor="2F5D62")
REF_FILL = PatternFill("solid", fgColor="E0E0E0")     # our numbers, for reference
INPUT_FILL = PatternFill("solid", fgColor="FFF8E1")   # cells to fill in
THIN = Side(style="thin", color="BBBBBB")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")

MONTHLY_COLS = [
    # (header, width, kind)  kind: key | ref | num | text
    ("Month (YYYY-MM)", 12, "key"),
    ("Vaccine (R21 or RTS,S)", 12, "key"),
    ("Doses received: our estimate from UNICEF reports", 20, "ref"),
    ("Doses received at national store: your records", 20, "num"),
    ("Doses given: dose 1", 13, "num"),
    ("Doses given: dose 2", 13, "num"),
    ("Doses given: dose 3", 13, "num"),
    ("Doses given: dose 4", 13, "num"),
    ("Doses discarded: expired", 14, "num"),
    ("Doses discarded: damaged before opening (heat, freezing, breakage)", 18, "num"),
    ("Doses discarded: left over in opened vials (if recorded)", 16, "num"),
    ("Notes", 40, "text"),
]

REGION_COLS = [
    ("Area (region, province or state)", 22, "key"),
    ("Month (YYYY-MM)", 12, "key"),
    ("Vaccine (R21 or RTS,S)", 12, "key"),
    ("Doses delivered to this area", 16, "num"),
    ("Doses given: dose 1", 13, "num"),
    ("Doses given: dose 2", 13, "num"),
    ("Doses given: dose 3", 13, "num"),
    ("Doses given: dose 4", 13, "num"),
    ("Doses discarded: all reasons", 14, "num"),
    ("Notes", 40, "text"),
]

ABOUT_ROWS = [
    ("Country", "country"),
    ("Name of person completing this workbook", ""),
    ("Job title", ""),
    ("Email address", ""),
    ("Date completed (YYYY-MM-DD)", ""),
    ("Which systems or records did the figures come from? (For example DHIS2, an electronic stock system, or paper registers.)", ""),
    ("How may we publish this data?", "publish"),
    ("Has everyone who needs to approve sharing this data approved it? (Yes / No / No approval needed)", ""),
    ("Is there anything else we should know?", ""),
]

CONTEXT_QUESTIONS = [
    "On what date was the malaria vaccine first given to children in routine immunisation in your country?",
    "Which areas give the malaria vaccine, and on what date did each start? You may attach a separate list instead.",
    "At what age in months is each dose scheduled to be given? If the schedule allows a range of ages for a dose, please give the range.",
    "Is the vaccine given all year round, or only in certain months (for example, before the rainy season)? If only in certain months, which months?",
    "How many children of eligible age live in the areas that give the vaccine? Please give the year and the source of this figure.",
    "How many doses are currently in stock (received but not yet given or discarded), and on what date was that counted?",
    "Does that stock figure include only the national store, or also regional and district stores and health facilities?",
    "Have there been times when a store or health facility had no malaria vaccine left, so that children who came for a dose could not get it? If so, roughly when, where, and for how long?",
    "Have large numbers of doses been lost at once (for example a batch expiring, or a fridge failure)? If so, roughly when and how many?",
    "In your view, what are the main reasons children miss later doses?",
    "Are any of the figures in this workbook likely to be incomplete or unreliable? For example, months when not all facilities reported.",
]

PUBLISH_OPTIONS = [
    "Publish, credited to our national immunisation programme",
    "Publish only as part of totals across several countries",
    "Do not publish: for the tracker team's internal use only",
]

# A month typed as YYYY-MM (text). Works in Excel, LibreOffice and Google Sheets.
MONTH_RULE = ('AND(LEN({c})=7,MID({c},5,1)="-",ISNUMBER(VALUE(LEFT({c},4))),'
              'VALUE(RIGHT({c},2))>=1,VALUE(RIGHT({c},2))<=12)')


def header_row(ws, cols, freeze_col=3):
    for i, (name, width, _kind) in enumerate(cols, start=1):
        c = ws.cell(row=1, column=i, value=name)
        c.font, c.fill, c.alignment, c.border = HEAD, HEAD_FILL, WRAP, BOX
        ws.column_dimensions[get_column_letter(i)].width = width
    ws.row_dimensions[1].height = 62
    ws.freeze_panes = ws.cell(row=2, column=freeze_col)


UNLOCKED = Protection(locked=False)


def style_rows(ws, cols, first, last, keys_editable=False):
    """Borders and fills; yellow cells are unlocked for editing. With
    keys_editable, the key columns (area, month, vaccine) are inputs too."""
    for r in range(first, last + 1):
        for i, (_n, _w, kind) in enumerate(cols, start=1):
            c = ws.cell(row=r, column=i)
            c.border = BOX
            if kind == "ref":
                c.fill = REF_FILL
            elif kind in ("num", "text") or (kind == "key" and keys_editable):
                c.fill = INPUT_FILL
                c.protection = UNLOCKED
            if kind in ("num", "ref"):
                c.number_format = "#,##0"


def protect(ws):
    """Lock the sheet so headings, questions and our figures can't be edited.
    Unlocked (yellow) cells stay editable; columns and rows can still be
    resized. No password: this prevents accidents, not determined edits."""
    p = ws.protection
    p.sheet = True
    p.formatColumns = False
    p.formatRows = False
    p.formatCells = False


def validate_numbers(ws, cols, first, last):
    dv = DataValidation(type="whole", operator="greaterThanOrEqual", formula1="0",
                        allow_blank=True, showErrorMessage=True,
                        errorTitle="Whole number",
                        error="Please enter a whole number of doses (0 or more), or leave blank if unknown.")
    for i, (_n, _w, kind) in enumerate(cols, start=1):
        if kind == "num":
            L = get_column_letter(i)
            dv.add(f"{L}{first}:{L}{last}")
    ws.add_data_validation(dv)


def validate_month(ws, col, first, last):
    L = get_column_letter(col)
    # Text format, so Excel doesn't turn a typed "2023-10" into a date.
    for r in range(first, last + 1):
        ws.cell(row=r, column=col).number_format = "@"
    dv = DataValidation(type="custom", formula1=MONTH_RULE.format(c=f"{L}{first}"),
                        allow_blank=True, showErrorMessage=True,
                        errorTitle="Month", error="Please type the month as YYYY-MM, for example 2023-10.")
    dv.add(f"{L}{first}:{L}{last}")
    ws.add_data_validation(dv)


def validate_vaccine(ws, col, first, last):
    # A typed-in list can't contain "RTS,S" (it has a comma), so the options
    # live on the hidden 'Lists' sheet.
    L = get_column_letter(col)
    dv = DataValidation(type="list", formula1="=Lists!$A$1:$A$2", allow_blank=True,
                        showErrorMessage=True, errorTitle="Vaccine", error="Please choose R21 or RTS,S.")
    dv.add(f"{L}{first}:{L}{last}")
    ws.add_data_validation(dv)


def months_between(start, end):
    y, m = start
    while (y, m) <= end:
        yield f"{y:04d}-{m:02d}"
        m += 1
        if m == 13:
            y, m = y + 1, 1


def shipment_summary(country, shipments):
    """Doses by (month, vaccine) for shipments up to the report cutoff, and
    the vaccines this country has received."""
    by = defaultdict(int)
    first = {}
    for s in shipments:
        if s["country"] != country or s["date"] > REPORT_CUTOFF:
            continue
        month = s["date"][:7]
        by[(month, s["vaccine"])] += s["doses"]
        v = s["vaccine"]
        first[v] = min(first.get(v, month), month)
    return by, first


def build(country, shipments, end=END_MONTH):
    wb = Workbook()
    wb.properties.keywords = f"template_version={TEMPLATE_VERSION}"
    wb.properties.title = "Malaria vaccine programme data request"

    readme = wb.active
    readme.title = "Read me"
    lists = wb.create_sheet("Lists")
    for i, p in enumerate(PRODUCTS, start=1):
        lists.cell(row=i, column=1, value=p)
    for i, opt in enumerate(PUBLISH_OPTIONS, start=1):
        lists.cell(row=i, column=2, value=opt)
    lists.sheet_state = "veryHidden"   # not shown, and can't be unhidden from the menu

    by, first = shipment_summary(country, shipments) if country else ({}, {})
    end_label = f"{end[0]:04d}-{end[1]:02d}"
    cutoff_month = REPORT_CUTOFF[:7]

    # --- Read me ---------------------------------------------------------
    lines = [
        ("Malaria vaccine programme data request", "title"),
        (f"Country: {country or '(blank template)'}", None),
        ("", None),
        ("Thank you for helping 1Day Africa's malaria vaccine impact tracker. This workbook asks for "
         "figures that most immunisation programmes already record for routine reporting and stock "
         "management. Please fill in the yellow cells.", None),
        ("", None),
        ("Sheets to complete", "bold"),
        ("1. About: who completed the workbook, and how we may use the data.", None),
        ("2. Monthly (national): national totals for each month since the vaccine was introduced.", None),
        ("3. Context: short questions about how the programme runs.", None),
        ("4. By area (optional): the same figures for each region, province or state.", None),
        ("", None),
        ("Terms used", "bold"),
        ("Doses received: doses that arrived at the national vaccine store.", None),
        ("Doses given: doses given to children, counted separately for each dose in the schedule (dose 1, 2, 3 and 4).", None),
        ("Doses discarded: doses that were never given and had to be thrown away, for example because they expired, "
         "were damaged, or were left over in a vial that had been opened.", None),
        ("In stock: doses received but not yet given or discarded, wherever they are stored.", None),
        ("Area: the largest administrative unit below national level (called a region, province or state, "
         "depending on the country).", None),
        ("", None),
        ("Rules", "bold"),
        ("- Leave a cell blank if you do not know the figure. Enter 0 only if the true figure is zero.", None),
        ("- The grey column shows the doses that UNICEF shipment reports suggest arrived each month (0 means our "
         f"records show no delivery that month). Our records run to {cutoff_month}, so later months are blank. "
         "These are our estimates: please give your own figures in the column next to them, even where they agree.", None),
        (f"- There is one row for each month from the first shipment we know of to {end_label}. Fill in every "
         "month for which you have complete figures, and leave later months blank.", None),
        ("- If your country has used both R21 and RTS,S, each vaccine has its own rows.", None),
        ("- If you have figures for months or a vaccine not listed (for example from an earlier pilot), please "
         "tell us in your email and we will send an extended workbook.", None),
        ("- Use the Notes column for anything unusual, such as a month when not all facilities reported.", None),
        ("- You are welcome to attach exports from your own systems as well, but please complete this workbook.", None),
        ("", None),
        ("Please do not rename sheets or change column headings: we read the workbook automatically.", "bold"),
    ]
    readme.column_dimensions["A"].width = 120
    for i, (text, style) in enumerate(lines, start=1):
        c = readme.cell(row=i, column=1, value=text)
        c.alignment = Alignment(wrap_text=True)
        if style == "title":
            c.font = Font(bold=True, size=14)
        elif style == "bold":
            c.font = Font(bold=True)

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
        if kind != "country":
            a.protection = UNLOCKED
        if kind == "publish":
            dv = DataValidation(type="list", formula1=f"=Lists!$B$1:$B${len(PUBLISH_OPTIONS)}",
                                allow_blank=True)
            dv.add(f"B{r}")
            about.add_data_validation(dv)
    protect(about)

    # --- Monthly (national) ---------------------------------------------
    ws = wb.create_sheet("Monthly (national)")
    header_row(ws, MONTHLY_COLS)
    r = 2
    if first:
        # Every month from the country's first shipment of any vaccine, for
        # each vaccine it has received.
        start = min((int(m[:4]), int(m[5:7])) for m in first.values())
        for month in months_between(start, end):
            for prod in PRODUCTS:
                if prod not in first:
                    continue
                ws.cell(row=r, column=1, value=month)
                ws.cell(row=r, column=2, value=prod)
                est = by.get((month, prod), 0) if month <= cutoff_month else None
                ws.cell(row=r, column=3, value=est)
                r += 1
    last = max(r - 1, 2)
    style_rows(ws, MONTHLY_COLS, 2, last)
    validate_numbers(ws, MONTHLY_COLS, 2, last)
    protect(ws)

    # --- Context ---------------------------------------------------------
    cx = wb.create_sheet("Context")
    cx.column_dimensions["A"].width = 5
    cx.column_dimensions["B"].width = 70
    cx.column_dimensions["C"].width = 80
    for cidx, h in enumerate(("#", "Question", "Answer"), start=1):
        c = cx.cell(row=1, column=cidx, value=h)
        c.font, c.fill, c.border = HEAD, HEAD_FILL, BOX
    for i, q in enumerate(CONTEXT_QUESTIONS, start=1):
        cx.cell(row=i + 1, column=1, value=i).alignment = WRAP
        cx.cell(row=i + 1, column=2, value=q).alignment = WRAP
        a = cx.cell(row=i + 1, column=3)
        a.fill, a.border, a.alignment = INPUT_FILL, BOX, WRAP
        a.protection = UNLOCKED
        cx.row_dimensions[i + 1].height = 45
    protect(cx)

    # --- By area (optional) ------------------------------------------------
    rg = wb.create_sheet("By area (optional)")
    header_row(rg, REGION_COLS, freeze_col=4)
    style_rows(rg, REGION_COLS, 2, 400, keys_editable=True)
    validate_numbers(rg, REGION_COLS, 2, 400)
    validate_month(rg, 2, 2, 400)
    validate_vaccine(rg, 3, 2, 400)
    protect(rg)
    protect(readme)

    wb.move_sheet("Lists", offset=len(wb.sheetnames))
    wb.active = 0
    # Stops sheets being renamed, added, deleted, moved or unhidden.
    wb.security = WorkbookProtection(lockStructure=True)
    return wb


def slug(name):
    return (name.replace("ô", "o").replace("'", "").replace(" ", "-")) if name else "blank"


def main(argv):
    shipments = json.loads((ROOT / "data" / "shipments.json").read_text())
    if isinstance(shipments, dict):
        shipments = shipments.get("shipments", [])
    OUT.mkdir(parents=True, exist_ok=True)
    names = [None] if "--blank" in argv else ([a for a in argv if not a.startswith("-")] or TARGETS)
    for name in names:
        wb = build(name, shipments)
        path = OUT / f"malaria-vaccine-data-request_{slug(name)}.xlsx"
        wb.save(path)
        print(f"wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main(sys.argv[1:])
