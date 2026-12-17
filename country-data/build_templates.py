#!/usr/bin/env python3
"""Build the country data-request workbooks sent to national EPI programmes.

One .xlsx per country, pre-filled with a row for every month since that
country's first malaria-vaccine shipment, and with the doses our UNICEF-derived
shipment data says arrived each month (for the respondent to correct).

The sheet names, header rows and column order are a fixed contract: the
importer that turns returned workbooks into tracker data relies on them. If you
change the layout, bump TEMPLATE_VERSION (stored in the workbook's document
properties, not on any sheet).

Every country gets an English workbook. Countries listed in
strings.COUNTRY_LANG also get one in their language (file name ending _FR or
_PT), which is the one to send; the English copy is for us to read alongside.
All the text lives in strings.py.

Usage:
    python3 country-data/build_templates.py                 # all target countries
    python3 country-data/build_templates.py Ghana Zambia    # just these
    python3 country-data/build_templates.py --blank         # country-neutral copies, every language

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

sys.path.insert(0, str(Path(__file__).resolve().parent))
from strings import LANGS, STRINGS, display_name, lang_for  # noqa: E402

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



HEAD = Font(bold=True, color="FFFFFF")
HEAD_FILL = PatternFill("solid", fgColor="2F5D62")
REF_FILL = PatternFill("solid", fgColor="E0E0E0")     # our numbers, for reference
INPUT_FILL = PatternFill("solid", fgColor="FFF8E1")   # cells to fill in
THIN = Side(style="thin", color="BBBBBB")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")

# (width, kind) per column; headings come from strings.py.
# kind: key | ref | num | text
MONTHLY_SPEC = [(12, "key"), (12, "key"), (20, "ref"), (20, "num"),
                (13, "num"), (13, "num"), (13, "num"), (13, "num"),
                (14, "num"), (18, "num"), (16, "num"), (40, "text")]
REGION_SPEC = [(22, "key"), (12, "key"), (12, "key"), (16, "num"),
               (13, "num"), (13, "num"), (13, "num"), (13, "num"),
               (14, "num"), (40, "text")]
# Which About row holds what: the country (filled in by us), the publication
# dropdown, or a free answer.
ABOUT_KINDS = ["country", "", "", "", "", "", "publish", "", ""]


def monthly_cols(lang="en"):
    return [(h, w, k) for h, (w, k) in zip(STRINGS[lang]["monthly_cols"], MONTHLY_SPEC, strict=True)]


def region_cols(lang="en"):
    return [(h, w, k) for h, (w, k) in zip(STRINGS[lang]["area_cols"], REGION_SPEC, strict=True)]


def about_rows(lang="en"):
    return list(zip(STRINGS[lang]["about_rows"], ABOUT_KINDS, strict=True))


# English versions, under the names older code used.
MONTHLY_COLS = monthly_cols()
REGION_COLS = region_cols()
ABOUT_ROWS = about_rows()
CONTEXT_QUESTIONS = STRINGS["en"]["context_questions"]
PUBLISH_OPTIONS = STRINGS["en"]["publish_options"]

# A month typed as YYYY-MM (text). Works in Excel, LibreOffice and Google Sheets.
MONTH_RULE = ('AND(LEN({c})=7,MID({c},5,1)="-",ISNUMBER(VALUE(LEFT({c},4))),'
              'VALUE(RIGHT({c},2))>=1,VALUE(RIGHT({c},2))<=12)')


def header_row(ws, cols, freeze_col=3, height=62):
    for i, (name, width, _kind) in enumerate(cols, start=1):
        c = ws.cell(row=1, column=i, value=name)
        c.font, c.fill, c.alignment, c.border = HEAD, HEAD_FILL, WRAP, BOX
        ws.column_dimensions[get_column_letter(i)].width = width
    ws.row_dimensions[1].height = height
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


def validate_numbers(ws, cols, first, last, lang="en"):
    title, msg = STRINGS[lang]["err_number"]
    dv = DataValidation(type="whole", operator="greaterThanOrEqual", formula1="0",
                        allow_blank=True, showErrorMessage=True,
                        errorTitle=title, error=msg)
    for i, (_n, _w, kind) in enumerate(cols, start=1):
        if kind == "num":
            L = get_column_letter(i)
            dv.add(f"{L}{first}:{L}{last}")
    ws.add_data_validation(dv)


def validate_month(ws, col, first, last, lang="en"):
    title, msg = STRINGS[lang]["err_month"]
    L = get_column_letter(col)
    # Text format, so Excel doesn't turn a typed "2023-10" into a date.
    for r in range(first, last + 1):
        ws.cell(row=r, column=col).number_format = "@"
    dv = DataValidation(type="custom", formula1=MONTH_RULE.format(c=f"{L}{first}"),
                        allow_blank=True, showErrorMessage=True,
                        errorTitle=title, error=msg)
    dv.add(f"{L}{first}:{L}{last}")
    ws.add_data_validation(dv)


def validate_vaccine(ws, col, first, last, lang="en"):
    title, msg = STRINGS[lang]["err_vaccine"]
    # A typed-in list can't contain "RTS,S" (it has a comma), so the options
    # live on the hidden 'Lists' sheet.
    L = get_column_letter(col)
    dv = DataValidation(type="list", formula1="=Lists!$A$1:$A$2", allow_blank=True,
                        showErrorMessage=True, errorTitle=title, error=msg)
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
    """Doses by (month, vaccine) for every shipment in our data up to `end`,
    planned ones included: if a UNICEF report said doses were due that month,
    our estimate is that they arrived. Respondents correct it."""
    end_key = f"{end[0]:04d}-{end[1]:02d}"
    by = defaultdict(int)
    first = {}
    for s in shipments:
        if s["country"] != country or s["date"][:7] > end_key:
            continue
        month = s["date"][:7]
        by[(month, s["vaccine"])] += s["doses"]
        v = s["vaccine"]
        first[v] = min(first.get(v, month), month)
    return by, first


def build(country, shipments, end=END_MONTH, lang="en"):
    S = STRINGS[lang]
    sheet = S["sheets"]
    # Longer headings in French and Portuguese need a taller heading row.
    head_h = 62 if lang == "en" else 80
    wb = Workbook()
    wb.properties.keywords = f"template_version={TEMPLATE_VERSION}" + ("" if lang == "en" else f";lang={lang}")
    wb.properties.title = S["title"]

    readme = wb.active
    readme.title = sheet["readme"]
    lists = wb.create_sheet("Lists")
    for i, p in enumerate(PRODUCTS, start=1):
        lists.cell(row=i, column=1, value=p)
    for i, opt in enumerate(S["publish_options"], start=1):
        lists.cell(row=i, column=2, value=opt)
    lists.sheet_state = "veryHidden"   # not shown, and can't be unhidden from the menu

    by, first = shipment_summary(country, shipments, end) if country else ({}, {})
    end_label = f"{end[0]:04d}-{end[1]:02d}"

    # --- Read me ---------------------------------------------------------
    shown = display_name(country, lang) if country else S["blank_country"]
    lines = [(text.format(title=S["title"], country=shown, end=end_label), style)
             for text, style in S["readme"]]
    readme.column_dimensions["A"].width = 120
    for i, (text, style) in enumerate(lines, start=1):
        c = readme.cell(row=i, column=1, value=text)
        c.alignment = Alignment(wrap_text=True)
        if style == "title":
            c.font = Font(bold=True, size=14)
        elif style == "bold":
            c.font = Font(bold=True)

    # --- About -----------------------------------------------------------
    about = wb.create_sheet(sheet["about"])
    about.column_dimensions["A"].width = 60
    about.column_dimensions["B"].width = 60
    for cidx, h in enumerate(S["about_head"], start=1):
        c = about.cell(row=1, column=cidx, value=h)
        c.font, c.fill, c.border = HEAD, HEAD_FILL, BOX
    for r, (q, kind) in enumerate(about_rows(lang), start=2):
        about.cell(row=r, column=1, value=q).alignment = WRAP
        a = about.cell(row=r, column=2, value=display_name(country, lang) if kind == "country" else None)
        a.fill, a.border, a.alignment = INPUT_FILL, BOX, WRAP
        if kind != "country":
            a.protection = UNLOCKED
        if kind == "publish":
            dv = DataValidation(type="list", formula1=f"=Lists!$B$1:$B${len(S['publish_options'])}",
                                allow_blank=True)
            dv.add(f"B{r}")
            about.add_data_validation(dv)
    protect(about)

    # --- Monthly (national) ---------------------------------------------
    mcols = monthly_cols(lang)
    ws = wb.create_sheet(sheet["monthly"])
    header_row(ws, mcols, height=head_h)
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
                ws.cell(row=r, column=3, value=by.get((month, prod), 0))
                r += 1
    last = max(r - 1, 2)
    style_rows(ws, mcols, 2, last)
    validate_numbers(ws, mcols, 2, last, lang)
    protect(ws)

    # --- Context ---------------------------------------------------------
    cx = wb.create_sheet(sheet["context"])
    cx.column_dimensions["A"].width = 5
    cx.column_dimensions["B"].width = 70
    cx.column_dimensions["C"].width = 80
    for cidx, h in enumerate(S["context_head"], start=1):
        c = cx.cell(row=1, column=cidx, value=h)
        c.font, c.fill, c.border = HEAD, HEAD_FILL, BOX
    for i, q in enumerate(S["context_questions"], start=1):
        cx.cell(row=i + 1, column=1, value=i).alignment = WRAP
        cx.cell(row=i + 1, column=2, value=q).alignment = WRAP
        a = cx.cell(row=i + 1, column=3)
        a.fill, a.border, a.alignment = INPUT_FILL, BOX, WRAP
        a.protection = UNLOCKED
        cx.row_dimensions[i + 1].height = 45 if lang == "en" else 60
    protect(cx)

    # --- By area (optional) ------------------------------------------------
    rcols = region_cols(lang)
    rg = wb.create_sheet(sheet["area"])
    header_row(rg, rcols, freeze_col=4, height=head_h)
    style_rows(rg, rcols, 2, 400, keys_editable=True)
    validate_numbers(rg, rcols, 2, 400, lang)
    validate_month(rg, 2, 2, 400, lang)
    validate_vaccine(rg, 3, 2, 400, lang)
    protect(rg)
    protect(readme)

    wb.move_sheet("Lists", offset=len(wb.sheetnames))
    wb.active = 0
    # Stops sheets being renamed, added, deleted, moved or unhidden.
    wb.security = WorkbookProtection(lockStructure=True)
    return wb


def slug(name):
    return (name.replace("ô", "o").replace("'", "").replace(" ", "-")) if name else "blank"


def filename(name, lang="en"):
    suffix = "" if lang == "en" else f"_{lang.upper()}"
    return f"malaria-vaccine-data-request_{slug(name)}{suffix}.xlsx"


def main(argv):
    shipments = json.loads((ROOT / "data" / "shipments.json").read_text())
    if isinstance(shipments, dict):
        shipments = shipments.get("shipments", [])
    OUT.mkdir(parents=True, exist_ok=True)
    names = [None] if "--blank" in argv else ([a for a in argv if not a.startswith("-")] or TARGETS)
    for name in names:
        langs = LANGS if name is None else sorted({"en", lang_for(name)})
        for lang in langs:
            wb = build(name, shipments, lang=lang)
            path = OUT / filename(name, lang)
            wb.save(path)
            print(f"wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main(sys.argv[1:])
