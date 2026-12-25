#!/usr/bin/env python3
"""End-to-end test of the country-reported pipeline on synthetic returns.

Fills in real templates (as build_templates.py makes them) with made-up
figures, then runs them through import_returned.py, build_series.py and
publish.js in a temporary folder. Nothing touches data/country-reports/ or
data/country-reported.json, and no real return is used.

    python3 country-data/test_pipeline.py

Checks: blanks are never filled in; totals are minimums where something is
missing; only "credited" countries appear individually; a "totals only"
country is held back until there are two; "do not publish" and unanswered
countries appear nowhere; personal details never reach the public file;
extended workbooks import, and edited rows are still refused.
"""
import json
import shutil
import subprocess
import sys
import tempfile
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_series as B  # noqa: E402
import build_templates as T  # noqa: E402
import import_returned as I  # noqa: E402
from strings import STRINGS, lang_for  # noqa: E402

ROOT = HERE.parent
SHIPMENTS = json.loads((ROOT / "data" / "shipments.json").read_text())
failures = []


def check(name, ok, detail=""):
    print(f"{'ok  ' if ok else 'FAIL'} {name}{f' ({detail})' if detail else ''}")
    if not ok:
        failures.append(name)


def doses(i):
    """Made-up monthly doses for the i-th month: steady growth, typical drop-off."""
    d1 = 4000 + 150 * i
    return {"dose1": d1, "dose2": round(d1 * 0.9), "dose3": round(d1 * 0.8),
            "dose4": round(d1 * 0.5) if i >= 14 else 0}


def fill(country, publication, stop="2026-11", blanks=(), person=None, extend=None):
    """A filled-in workbook. `blanks` is a set of (month, field) left empty;
    `publication` is an index into the publish options, or None for blank."""
    lang = lang_for(country)
    S = STRINGS[lang]
    wb = T.build(country, SHIPMENTS, lang=lang, extend=extend)
    about = wb[S["sheets"]["about"]]
    person = person or {"name": f"Test Person {country}", "jobTitle": "EPI data officer",
                        "email": f"test.{T.slug(country).lower()}@example.org"}
    answers = {"name": person["name"], "jobTitle": person["jobTitle"], "email": person["email"],
               "dateCompleted": "2027-01-20", "dataSources": "DHIS2",
               "publication": None if publication is None else S["publish_options"][publication],
               "approved": "Yes", "otherNotes": None}
    for r, key in enumerate(I.ABOUT_KEYS, start=2):
        if key in answers:
            about.cell(row=r, column=2, value=answers[key])
    cx = wb[S["sheets"]["context"]]
    for r in range(2, 2 + len(I.CONTEXT_KEYS)):
        cx.cell(row=r, column=3, value="Synthetic answer")
    ws = wb[S["sheets"]["monthly"]]
    cols = {k: i for i, k in enumerate(I.MONTHLY_KEYS, start=1)}
    i_by_vac = {}
    for r in range(2, ws.max_row + 1):
        month, vac = ws.cell(row=r, column=1).value, ws.cell(row=r, column=2).value
        if not month or month > stop:
            continue
        i = i_by_vac[vac] = i_by_vac.get(vac, -1) + 1
        values = {"received": ws.cell(row=r, column=3).value, **doses(i),
                  "discardedExpired": 0, "discardedDamaged": 10, "discardedOpenVial": 0}
        for field, v in values.items():
            if (month, field) not in blanks:
                ws.cell(row=r, column=cols[field], value=v)
    return wb


def run(tmp, scenario):
    """Import every workbook in tmp/returned, build series, publish. Returns (public JSON or None, exit code)."""
    reports = tmp / "reports"
    shutil.rmtree(reports, ignore_errors=True)
    I.OUT = reports
    for p in sorted((tmp / "returned").glob("*.xlsx")):
        with redirect_stdout(StringIO()):
            assert I.main([str(p)]) == 0, f"import failed for {p.name}"
    with redirect_stdout(StringIO()):
        B.main(["--dir", str(reports)])
    out = tmp / f"public-{scenario}.json"
    proc = subprocess.run(["node", str(HERE / "publish.js"), "--dir", str(reports), "--out", str(out),
                           "--now", "2027-02-01"], capture_output=True, text=True)
    return (json.loads(out.read_text()) if proc.returncode == 0 else None), proc.returncode, reports


def series_of(reports, country):
    return json.loads((reports / f"{T.slug(country)}.series.json").read_text())


def import_code(tmp, wb):
    """The importer's exit status for one workbook (checked only, nothing written)."""
    path = tmp / "one.xlsx"
    wb.save(path)
    with redirect_stdout(StringIO()):
        return I.main([str(path), "--check-only"])


def test_extended(tmp, returned):
    """Workbooks with rows for months or vaccines our records don't cover."""
    pilot = {"RTS,S": "2019-05"}
    standard = T.monthly_rows("Ghana", SHIPMENTS)
    extended = T.monthly_rows("Ghana", SHIPMENTS, extend=pilot)
    added = extended[:-len(standard)]
    check("extended: standard rows follow the added ones unchanged", extended[-len(standard):] == standard)
    check("extended: only the pilot vaccine and months are added, with no estimate",
          added[0][0] == "2019-05" and all(v == "RTS,S" and e is None for _, v, e in added), f"{len(added)} rows")

    for p in returned.glob("*.xlsx"):
        p.unlink()
    fill("Ghana", 0, extend=pilot).save(returned / "Ghana.xlsx")
    fill("Angola", 0, extend={"R21": "2025-03"}).save(returned / "Angola.xlsx")
    pub, code, reports = run(tmp, "extended")
    check("extended: Ghana and Angola import and publish",
          code == 0 and set(pub["countries"]) == {"Angola", "Ghana"})
    gh = series_of(reports, "Ghana")
    check("extended: Ghana's series starts with the pilot",
          gh["vaccines"]["RTS,S"]["months"][0]["month"] == "2019-05"
          and gh["vaccines"]["R21"]["months"][0]["month"] == standard[0][0])
    t = gh["totals"]["all"]
    check("extended: comparison with our estimate leaves out the pilot months",
          t["receivedWhereEstimated"]["value"] == t["receivedEstimate"]
          and t["receivedWhereEstimated"]["monthsInWindow"] < t["received"]["monthsInWindow"])
    report = json.loads((reports / "Ghana.json").read_text())
    check("extended: the import records the extension", report["source"]["extendedFrom"] == pilot)

    def edited(change, **kw):
        wb = fill("Ghana", 0, **kw)
        change(wb[STRINGS["en"]["sheets"]["monthly"]])
        return import_code(tmp, wb)
    check("a standard workbook with its first row deleted is refused", edited(lambda ws: ws.delete_rows(2)) == 1)
    check("an extended workbook with a pilot month deleted is refused",
          edited(lambda ws: ws.delete_rows(10), extend=pilot) == 1)
    check("an extended workbook with an edited month is refused",
          edited(lambda ws: ws.cell(row=5, column=1, value="2018-01"), extend=pilot) == 1)
    check("an unchanged standard workbook is accepted", edited(lambda ws: None) == 0)


def main():
    tmp = Path(tempfile.mkdtemp(prefix="pipeline-test-"))
    returned = tmp / "returned"
    returned.mkdir()
    bf_blanks = {("2025-03", "dose2"), ("2025-04", "dose2"), ("2025-06", "dose3")}
    books = {
        "Ghana": fill("Ghana", 0),                                       # credited, complete
        "Burkina Faso": fill("Burkina Faso", 1, blanks=bf_blanks),       # totals only, French, gaps
        "Uganda": fill("Uganda", 1, stop="2026-06"),                     # totals only, stops early
        "Sierra Leone": fill("Sierra Leone", 2),                         # do not publish
        "Zambia": fill("Zambia", None),                                  # publication left blank
    }
    for name, wb in books.items():
        wb.save(returned / f"{T.slug(name)}.xlsx")

    # --- Scenario A: two "totals only" countries --------------------------------
    pub, code, reports = run(tmp, "A")
    check("publish succeeds", code == 0 and pub is not None)
    text = json.dumps(pub, ensure_ascii=False)

    check("only credited countries appear individually", set(pub["countries"]) == {"Ghana"})
    check("total includes both 'totals only' countries",
          pub["total"]["countries"] == ["Burkina Faso", "Ghana", "Uganda"], str(pub["total"]["countries"]))
    check("'do not publish' and unanswered countries appear nowhere",
          "Sierra Leone" not in text and "Zambia" not in text)
    check("no personal details in the public file",
          not any(s in text for s in ("Test Person", "@example.org", "EPI data officer")))
    check("no free text in the public file", "Synthetic answer" not in text and "DHIS2" not in text)

    gh, bf, ug = (series_of(reports, c) for c in ("Ghana", "Burkina Faso", "Uganda"))
    gh_rows = [r for v in gh["vaccines"].values() for r in v["months"] if r["month"] <= gh["figuresTo"]]
    check("Ghana: totals are sums of reported figures",
          gh["totals"]["all"]["dose1"]["value"] == sum(r["dose1"] for r in gh_rows))
    check("Ghana: complete, so not a minimum",
          not gh["totals"]["all"]["dose1"]["isMinimum"] and gh["completeness"]["doseShare"] == 1)
    check("Ghana: figures to its last filled month", gh["figuresTo"] == "2026-11", gh["figuresTo"])

    bf_rows = [r for v in bf["vaccines"].values() for r in v["months"]]
    blank_cells = {(r["month"], f) for r in bf_rows for f in ("dose2", "dose3")
                   if r[f] is None and r["month"] <= bf["figuresTo"]}
    check("Burkina Faso: blanks stay blank", blank_cells == bf_blanks, str(sorted(blank_cells)))
    check("Burkina Faso: dose 2 total is a minimum of the reported figures",
          bf["totals"]["all"]["dose2"]["isMinimum"]
          and bf["totals"]["all"]["dose2"]["value"] == sum(r["dose2"] or 0 for r in bf_rows))
    check("Burkina Faso: completion not shown for doses with gaps",
          all(bf["completion"][v]["dose2"]["value"] is None for v in bf["completion"]))
    check("Burkina Faso: gaps listed", any("dose 2: 2025-03 to 2025-04" in g for g in bf["notReported"]),
          "; ".join(bf["notReported"]))
    check("Burkina Faso: badge share below 100%", bf["completeness"]["doseShare"] < 1)
    check("Uganda: figures stop where the return stops", ug["figuresTo"] == "2026-06", ug["figuresTo"])

    tot = pub["total"]["totals"]["dose1"]["value"]
    check("total adds up the three countries",
          tot == sum(s["totals"]["all"]["dose1"]["value"] for s in (gh, bf, ug)))
    check("total is a minimum because one country has gaps", pub["total"]["impact"]["isMinimum"]
          and pub["total"]["totals"]["dose2"]["isMinimum"])
    gi = pub["countries"]["Ghana"]["impact"]
    check("Ghana impact computed", gi["available"] and gi["casesAverted"] > 0 and gi["isMinimum"] is False,
          f"{gi['casesAverted']:,.0f} cases")
    comp = pub["countries"]["Ghana"]["completion"]
    check("Ghana completion rates plausible",
          all(0 < comp[v][d]["value"] <= 1 for v in comp for d in ("dose2", "dose3", "dose4")))

    # --- Scenario B: only one "totals only" country -----------------------------
    (returned / "Uganda.xlsx").unlink()
    pub, code, _ = run(tmp, "B")
    check("one 'totals only' country is held back",
          code == 0 and pub["total"]["countries"] == ["Ghana"] and pub["totalsOnlyHeldBack"] == 1)
    check("held-back country appears nowhere", "Burkina" not in json.dumps(pub, ensure_ascii=False))

    # --- Scenario C: a personal detail that would leak ---------------------------
    fill("Sierra Leone", 2, person={"name": "credited", "jobTitle": "x", "email": "x"}).save(
        returned / "Sierra-Leone.xlsx")
    _, code, _ = run(tmp, "C")
    check("refuses to write if a respondent's details would appear", code != 0)

    # --- Extended workbooks -----------------------------------------------------
    test_extended(tmp, returned)

    shutil.rmtree(tmp)
    print(f"\n{len(failures)} test(s) failed." if failures else "\nAll pipeline tests passed.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
