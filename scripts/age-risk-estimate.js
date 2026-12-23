#!/usr/bin/env node
/**
 * What would the headline be if vaccinated children carried under-5 risk,
 * not the all-ages average? Behind reports/age-specific-risk.md. Changes nothing
 * on the site: it rescales the engine's results, country by country.
 *
 * Under-5 rate / all-ages rate =
 *   (under-5s' share of deaths) / (under-5s' share of the population)
 *
 *   node scripts/age-risk-estimate.js population.csv [YYYY-MM-DD]
 *
 * population.csv is total population from Our World in Data (UN WPP). The 2023
 * rows are used, to match populationUnderFive:
 *   https://ourworldindata.org/grapher/population.csv?v=1&csvType=full&useColumnShortNames=true
 * Under-5 malaria deaths are in sources/ (scripts/fetch-who-under5-malaria.py).
 */
const fs = require("fs");
const path = require("path");
const vm = require("vm");
const { ROOT } = require("./lib/load-engine");

// WMR 2026 section 2.4: 75% of African Region deaths are under 5.
const REGION_SHARE = 0.75;
// All-age deaths in 2024 (WMR 2026 Annex 3-G), to match WHO's 2024 under-5 deaths.
const DEATHS_2024 = JSON.parse(process.env.DEATHS_2024 || "null") || readAnnex();

const popFile = process.argv[2];
if (!popFile) {
  console.error("Usage: age-risk-estimate.js population.csv [YYYY-MM-DD]");
  process.exit(1);
}
const now = new Date((process.argv[3] || new Date().toISOString().slice(0, 10)) + "T00:00:00Z");

/** Annex 3-G is an .xlsx, so read it with openpyxl. */
function readAnnex() {
  const py = `
import json, openpyxl
ws = openpyxl.load_workbook("sources/wmr2026_annex_3g.xlsx", read_only=True, data_only=True)["Long_Format"]
print(json.dumps({r[1]: r[5] for r in ws.iter_rows(min_row=2, values_only=True)
                  if r[4] == "Deaths Point" and r[3] == 2024 and isinstance(r[5], (int, float))}))`;
  return JSON.parse(require("child_process").execFileSync("python3", ["-c", py], { cwd: ROOT, encoding: "utf-8" }));
}

/**
 * Load engine.js, optionally with a change to its source, so a different
 * efficacy assumption can be tried without touching the site.
 */
async function loadEngine(edit) {
  let src = fs.readFileSync(path.join(ROOT, "engine.js"), "utf-8");
  if (edit) {
    const before = src;
    src = edit(src);
    if (src === before) throw new Error("The engine edit no longer applies");
  }
  const mod = { exports: {} };
  const fetch = async (p) => {
    const file = path.join(ROOT, String(p).replace(/^.*?data\//, "data/"));
    const text = fs.readFileSync(file, "utf-8");
    return { ok: true, status: 200, json: async () => JSON.parse(text) };
  };
  vm.runInNewContext(src, { module: mod, fetch, console: { log() {}, error: console.error }, Date, Math });
  await mod.exports.loadData();
  return mod.exports;
}

// Cautious cases for protection against death. The model uses efficacy against
// clinical malaria. In the RTS,S phase 3 trial (Lancet 2015, PMC5626001; ages 5-17
// months, about 4 years) four doses gave 36.3% against clinical and 32.2% against
// severe malaria, and three doses 28.3% and 1.1%. The later pilot programme found
// better protection (see the report), so these are low cases, not best estimates:
// 0.75 is a round, deliberately cautious ratio.
const SEVERE_RATIO = 0.75;
const noLate3Dose = (src) => src.replace(
  "const curve = config.efficacy[vaccine];",
  "if (doses === 3 && yearsElapsed > 1.5) return 0; const curve = config.efficacy[vaccine];");

function impactByCountry(E, scenario) {
  E.setCompletionScenario(scenario);
  const by = {};
  for (const s of E.shipments) {
    const r = E.calculateShipmentImpact(s, now);
    const b = (by[s.country] ??= { lives: 0, cases: 0, full: 0 });
    b.lives += r.livesSaved;
    b.cases += r.casesAverted;
    b.full += r.childrenFullyVaccinated;
  }
  return by;
}

const f = (x) => Math.round(x).toLocaleString("en");

async function main() {
  const E = await loadEngine();
  const E3 = await loadEngine(noLate3Dose);

  const births = fs.readFileSync(path.join(ROOT, "scripts", "fetch-owid-births.py"), "utf-8");
  const iso = {};
  for (const m of births.matchAll(/"([^"]+)": "([A-Z]{3})"/g)) iso[m[1]] = m[2];
  const pop = {};
  for (const line of fs.readFileSync(popFile, "utf-8").split("\n")) {
    const [code, year, n] = line.split(",").slice(-3);
    if (year === "2023") pop[code] = Number(n);
  }
  const u5 = {};
  for (const line of fs.readFileSync(path.join(ROOT, "sources", "who-under5-malaria-deaths.csv"), "utf-8").trim().split(/\r?\n/).slice(1)) {
    const p = line.split(",");
    u5[p[1]] = p[3] === "" ? null : Number(p[3]);
  }

  // Where WHO doesn't publish a country, use the share its missing countries must have
  // between them for WHO's global total to hold.
  const names = Object.keys(E.countries);
  let published = u5.OTHER, missingDeaths = 0;
  const missing = [];
  for (const n of names) {
    if (u5[iso[n]] === null) { missing.push(n); missingDeaths += DEATHS_2024[iso[n]] || 0; }
    else published += u5[iso[n]];
  }
  const missingShare = (u5.GLOBAL - published) / missingDeaths;

  const under5Pop = {};
  for (const n of names) {
    if (!pop[iso[n]]) throw new Error(`No population for ${n}`);
    under5Pop[n] = E.countries[n].populationUnderFive / pop[iso[n]];
  }
  const who = (n) => (u5[iso[n]] === null || !DEATHS_2024[iso[n]]
    ? missingShare : Math.min(1, u5[iso[n]] / DEATHS_2024[iso[n]]));
  const shares = { "flat 60%": () => 0.6, "flat 75%": () => REGION_SHARE, "WHO by country": who };
  console.log(`Not published: ${missing.join(", ")}`);
  console.log(`Their combined under-5 share: ${(100 * missingShare).toFixed(0)}% of ${f(missingDeaths)} deaths`);

  for (const scenario of ["Optimistic", "Average", "Pessimistic"]) {
    const by = impactByCountry(E, scenario);
    const by3 = impactByCountry(E3, scenario);
    const rows = Object.entries(by).sort((a, z) => z[1].lives - a[1].lives);
    const sum = (g, src = by) => Object.entries(src).reduce((a, [n, b]) => a + g(n, b), 0);
    const lives = sum((n, b) => b.lives);
    const cases = sum((n, b) => b.cases);
    const full = sum((n, b) => b.full);
    console.log(`\n${scenario}: lives saved ${f(lives)}, cases averted ${f(cases)}, fully vaccinated ${f(full)}`);
    const show = (label, v) => console.log(`  lives, ${label}: ${f(v)} (x${(v / lives).toFixed(1)}; ${(1000 * v / full).toFixed(1)} per 1,000 fully vaccinated)`);
    for (const [k, share] of Object.entries(shares)) {
      show(k, sum((n, b) => (b.lives * share(n)) / under5Pop[n]));
    }
    show("WHO by country, cautious efficacy (x0.75)", SEVERE_RATIO * sum((n, b) => (b.lives * who(n)) / under5Pop[n]));
    show("same, and no late 3-dose protection", SEVERE_RATIO * sum((n, b) => (b.lives * who(n)) / under5Pop[n], by3));
    for (const s of [0.25, 0.35, 0.45]) {
      const v = sum((n, b) => (b.cases * s) / under5Pop[n]);
      console.log(`  cases, under-5 share ${s * 100}%: ${f(v)} (x${(v / cases).toFixed(1)})`);
    }
    if (scenario !== "Average") continue;
    console.log("  Country | WHO under-5 share % | lives now | flat 75% | WHO by country | both cautious cases");
    for (const [n, b] of rows.slice(0, 14)) {
      const w = (b.lives * who(n)) / under5Pop[n];
      console.log(`  ${n}${u5[iso[n]] === null ? "*" : ""} | ${(100 * who(n)).toFixed(0)} | ${f(b.lives)} | `
        + `${f((b.lives * REGION_SHARE) / under5Pop[n])} | ${f(w)} | ${f(SEVERE_RATIO * (by3[n].lives * who(n)) / under5Pop[n])}`);
    }
  }
}

main().catch((e) => { console.error(e); process.exit(1); });
