#!/usr/bin/env node
/**
 * How the model's results compare with other assumptions about children's malaria
 * risk. Behind reports/age-specific-risk.md. It works out results at the average risk
 * for all ages (the method before under-5 risk), then rescales them country by country, using the shares in data/countries.json (scripts/build-under5-risk.py).
 *
 *   node scripts/age-risk-estimate.js [YYYY-MM-DD]
 */
const fs = require("fs");
const path = require("path");
const vm = require("vm");
const { ROOT, atAllAgesRisk } = require("./lib/load-engine");

// WMR 2026 section 2.4: 75% of African Region deaths are under 5.
const REGION_SHARE = 0.75;
const now = new Date((process.argv[2] || new Date().toISOString().slice(0, 10)) + "T00:00:00Z");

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
  const restore = atAllAgesRisk(E);
  const by = {};
  for (const s of E.shipments) {
    const r = E.calculateShipmentImpact(s, now);
    const b = (by[s.country] ??= { lives: 0, cases: 0, full: 0 });
    b.lives += r.livesSaved;
    b.cases += r.casesAverted;
    b.full += r.childrenFullyVaccinated;
  }
  restore();
  return by;
}

const f = (x) => Math.round(x).toLocaleString("en");

async function main() {
  const E = await loadEngine();
  const E3 = await loadEngine(noLate3Dose);

  const names = Object.keys(E.countries);
  const under5Pop = Object.fromEntries(names.map((n) => [n, E.countries[n].under5ShareOfPopulation]));
  const who = (n) => E.countries[n].under5ShareOfDeaths;
  const shares = { "flat 60%": () => 0.6, "flat 75%": () => REGION_SHARE, "WHO by country": who };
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
    const byGroup = sum((n, b) => (b.cases * E.countries[n].under5ShareOfCases) / under5Pop[n]);
    console.log(`  cases, share by country group: ${f(byGroup)} (x${(byGroup / cases).toFixed(1)})`);
    for (const s of [0.25, 0.35, 0.45]) {
      const v = sum((n, b) => (b.cases * s) / under5Pop[n]);
      console.log(`  cases, under-5 share ${s * 100}%: ${f(v)} (x${(v / cases).toFixed(1)})`);
    }
    if (scenario !== "Average") continue;
    console.log("  Country | WHO under-5 share % | lives now | flat 75% | WHO by country | both cautious cases");
    for (const [n, b] of rows.slice(0, 14)) {
      const w = (b.lives * who(n)) / under5Pop[n];
      console.log(`  ${n} | ${(100 * who(n)).toFixed(0)} | ${f(b.lives)} | `
        + `${f((b.lives * REGION_SHARE) / under5Pop[n])} | ${f(w)} | ${f(SEVERE_RATIO * (by3[n].lives * who(n)) / under5Pop[n])}`);
    }
  }
}

main().catch((e) => { console.error(e); process.exit(1); });
