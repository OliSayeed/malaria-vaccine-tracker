"""Parse malaria-vaccine lines from UNICEF Gavi shipment report text dumps.

Usage: parse_reports.py OUT.json TEXT=LABEL [TEXT=LABEL ...]
  TEXT is `pdftotext -layout` output of one report; LABEL is e.g. 2025-08.
"""
import json, re, sys
NAMES = {"Central Afr.Rep": "Central African Republic", "Central African Rep.": "Central African Republic",
         "Cote d'Ivoire": "Côte d'Ivoire", "Côte d'Ivoire": "Côte d'Ivoire", "DR of the Congo": "DRC", "DR Congo": "DRC",
         "Congo, Dem. Rep.": "DRC", "Niger (the)": "Niger", "Sudan (the)": "Sudan", "Guinea-Conakry": "Guinea",
         "Gambia (the)": "The Gambia", "Gambia": "The Gambia", "Congo": "Congo-Brazzaville", "Congo, Rep.": "Congo-Brazzaville"}
PAT = re.compile(r"^\s*(.+?)\s+(RTS/AS01|R21/MatrixM)\s+2ds vial\s+(\d{4})\s+(\S+)\s+(Co-financing|GAVI)\s+(On PO|Forecast)\s+(\S+)\s+([\d,]+)\s*$")
def parse(path, label):
    out, bad = [], []
    for line in open(path, encoding="utf-8"):
        if not re.search(r"RTS/AS01|R21/Matrix", line):
            continue
        m = PAT.match(line.rstrip())
        if not m:
            bad.append(line.strip()); continue
        c, prod, appr, key, fin, po, when, doses = m.groups()
        c = NAMES.get(c.strip(), c.strip())
        rec = dict(report=label, country=c, vaccine="R21" if prod.startswith("R21") else "RTS,S",
                   financing="Gavi" if fin == "GAVI" else "Co-financing", approval=appr, key=key, po=po,
                   doses=int(doses.replace(",", "")))
        if re.fullmatch(r"\d\d\.\d\d\.\d{4}", when):
            d, mo, y = when.split("."); rec.update(date=f"{y}-{mo}-{d}", status="Delivered")
        elif re.fullmatch(r"\d{4}-\d\d", when):
            rec.update(date=when + "-01", status="Purchased" if po == "On PO" else "Forecast")
        elif re.fullmatch(r"\d{4}", when):
            # No month given: count it from the end of the year (docs/SHIPMENT-LABELS.md)
            rec.update(date=when + "-12-31", yearOnly=True, status="Purchased" if po == "On PO" else "Forecast")
        else:
            bad.append(line.strip()); continue
        out.append(rec)
    return out, bad
if __name__ == "__main__":
    allrecs = []
    for arg in sys.argv[2:]:
        path, label = arg.split("=")
        recs, bad = parse(path, label)
        print(label, len(recs), "unparsed:", len(bad), file=sys.stderr)
        for b in bad: print("   ", b, file=sys.stderr)
        allrecs += recs
    json.dump(allrecs, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
