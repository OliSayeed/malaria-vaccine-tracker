#!/usr/bin/env node
/**
 * Publication filter: private country series -> public data/country-reported.json.
 *
 * Step 5 of the build plan in docs/COUNTRY-DATA-TRACKER-DESIGN.md (§4). Reads
 * every <country>.series.json that build_series.py wrote into the private,
 * git-ignored data/country-reports/, and writes the only country-reported file
 * that may be committed to this public repo.
 *
 * What each country's answer to "How may we publish this data?" allows:
 *   credited        full per-country figures, monthly series and impact
 *   totals-only     only inside a multi-country total, never on its own
 *   do-not-publish  nothing
 *   unclear/blank   nothing, until confirmed
 *
 * The "totals only" trap: if per-country figures for credited countries are
 * public, a total that includes a single "totals only" country gives that
 * country's figures away by subtraction. So the total includes "totals only"
 * countries only when there are at least 2 of them.
 *
 * Personal details (the About sheet's name, job title and email) are never
 * copied, and neither is any free text (notes, context answers), which could
 * hold names. As a last check, the script refuses to write if any respondent's
 * name, job title or email appears anywhere in the output.
 *
 * Usage:
 *   node country-data/publish.js                               # data/country-reports -> data/country-reported.json
 *   node country-data/publish.js --dir DIR --out FILE --now 2027-02-01
 */
const fs = require("fs");
const path = require("path");
const { loadEngine, ROOT } = require("../scripts/lib/load-engine");

const MIN_TOTALS_ONLY = 2;
const DOSES = ["dose1", "dose2", "dose3", "dose4"];
const COUNTED = ["received", "receivedWhereEstimated", ...DOSES, "discardedExpired", "discardedDamaged", "discardedOpenVial"];

function arg(name, fallback) {
  const i = process.argv.indexOf(name);
  return i >= 0 ? process.argv[i + 1] : fallback;
}

function publicCountry(s, impact) {
  return {
    publication: "credited",
    figuresTo: s.figuresTo,
    completeness: { doseShare: s.completeness.doseShare, share: s.completeness.share },
    notReported: s.notReported,
    vaccines: Object.fromEntries(Object.entries(s.vaccines).map(([v, x]) => [v, {
      months: x.months.map(r => ({
        month: r.month, receivedEstimate: r.receivedEstimate, received: r.received,
        dose1: r.dose1, dose2: r.dose2, dose3: r.dose3, dose4: r.dose4,
        discarded: { expired: r.discarded.expired, damaged: r.discarded.damaged, openVial: r.discarded.openVial },
      })),
    }])),
    totals: s.totals,
    completion: s.completion,
    stock: s.stock ? { reported: s.stock.reported, upTo: s.stock.upTo } : null,
    impact,
  };
}

function sumTotals(list) {
  const out = { receivedEstimate: 0 };
  for (const f of COUNTED) out[f] = { value: 0, isMinimum: false };
  for (const s of list) {
    const t = s.totals.all;
    if (!t) continue;
    out.receivedEstimate += t.receivedEstimate || 0;
    for (const f of COUNTED) {
      out[f].value += t[f].value;
      out[f].isMinimum = out[f].isMinimum || t[f].isMinimum;
    }
  }
  return out;
}

function personalStrings(dir) {
  const found = [];
  for (const f of fs.readdirSync(dir)) {
    if (!f.endsWith(".json") || f.endsWith(".series.json")) continue;
    const about = (JSON.parse(fs.readFileSync(path.join(dir, f), "utf-8")).about) || {};
    for (const k of ["name", "jobTitle", "email"]) {
      if (typeof about[k] === "string" && about[k].trim().length >= 3) found.push(about[k].trim());
    }
  }
  return found;
}

async function main() {
  const dir = path.resolve(arg("--dir", path.join(ROOT, "data", "country-reports")));
  const outFile = path.resolve(arg("--out", path.join(ROOT, "data", "country-reported.json")));
  const now = new Date(arg("--now", new Date().toISOString().slice(0, 10)) + "T00:00:00Z");

  const files = fs.existsSync(dir) ? fs.readdirSync(dir).filter(f => f.endsWith(".series.json")).sort() : [];
  if (!files.length) {
    console.error(`No series in ${dir}. Run import_returned.py and build_series.py first.`);
    process.exit(1);
  }
  const series = files.map(f => JSON.parse(fs.readFileSync(path.join(dir, f), "utf-8")));
  const Engine = await loadEngine();
  const impactOf = s => Engine.calculateCohortImpact(s.country, s, now);

  const credited = series.filter(s => s.publication === "credited");
  const totalsOnly = series.filter(s => s.publication === "totals-only");
  const inTotal = [...credited, ...(totalsOnly.length >= MIN_TOTALS_ONLY ? totalsOnly : [])];

  const countries = {};
  for (const s of credited) countries[s.country] = publicCountry(s, impactOf(s));

  let total = null;
  if (inTotal.length) {
    const impacts = inTotal.map(impactOf);
    const withImpact = impacts.filter(i => i.available);
    total = {
      countries: inTotal.map(s => s.country).sort(),
      countriesWithImpact: withImpact.length,
      figuresTo: {
        earliest: inTotal.map(s => s.figuresTo).filter(Boolean).sort()[0] || null,
        latest: inTotal.map(s => s.figuresTo).filter(Boolean).sort().slice(-1)[0] || null,
      },
      totals: sumTotals(inTotal),
      impact: {
        casesAverted: withImpact.reduce((a, i) => a + i.casesAverted, 0),
        livesSaved: withImpact.reduce((a, i) => a + i.livesSaved, 0),
        isMinimum: withImpact.length < inTotal.length || withImpact.some(i => i.isMinimum),
        asOf: now.toISOString().slice(0, 10),
      },
    };
  }

  const out = {
    generated: now.toISOString().slice(0, 10),
    note: "Country-reported malaria vaccine figures, cleared for publication. Blanks are never "
      + "estimated: a figure marked isMinimum, or a null, means some months weren't reported. "
      + "See docs/COUNTRY-DATA-TRACKER-DESIGN.md.",
    countries,
    total,
    totalsOnlyHeldBack: totalsOnly.length && totalsOnly.length < MIN_TOTALS_ONLY ? totalsOnly.length : 0,
  };
  const text = JSON.stringify(out, null, 2) + "\n";

  const leaks = personalStrings(dir).filter(p => text.toLowerCase().includes(p.toLowerCase()));
  if (leaks.length) {
    console.error("REFUSING TO WRITE: the output contains a respondent's personal details.");
    process.exit(1);
  }

  fs.writeFileSync(outFile, text);
  console.log(`Wrote ${path.relative(process.cwd(), outFile)}: ${credited.length} credited country(ies) `
    + `shown individually; total covers ${inTotal.length} country(ies)`
    + (out.totalsOnlyHeldBack ? `; ${out.totalsOnlyHeldBack} "totals only" country held back until a second joins` : "")
    + `; ${series.length - inTotal.length - out.totalsOnlyHeldBack} not published.`);
}

main().catch(e => { console.error(e); process.exit(1); });
