#!/usr/bin/env node
/**
 * What would the headline be if vaccinated children carried under-5 risk,
 * not the all-ages average? Behind reports/age-specific-risk.md. Changes nothing
 * on the site: it rescales the engine's current results, country by country.
 *
 * Under-5 rate / all-ages rate =
 *   (under-5s' share of deaths) / (under-5s' share of the population)
 *
 *   node scripts/age-risk-estimate.js population.csv [YYYY-MM-DD]
 *
 * population.csv is total population from Our World in Data (UN WPP). The 2023
 * rows are used, to match populationUnderFive:
 *   https://ourworldindata.org/grapher/population.csv?v=1&csvType=full&useColumnShortNames=true
 */
const fs = require("fs");
const path = require("path");
const { loadEngine, ROOT } = require("./lib/load-engine");

// WMR 2025, WHO African Region section: "just over 75%" of deaths are under 5.
const REGION_SHARE = 0.75;
// WMR 2025, section 2.1: Nigeria has 30.3% of the world's 610,000 deaths and
// 38.6% of its under-5 deaths. World under-5 deaths are taken as the African
// Region's (75% of 579,000), slightly too low, so Nigeria's share is too.
const UNDER5 = REGION_SHARE * 579000;
const NIGERIA_ALL = 0.303 * 610000;
const NIGERIA = (0.386 * UNDER5) / NIGERIA_ALL;
const REST = (UNDER5 - 0.386 * UNDER5) / (579000 - NIGERIA_ALL);
// WMR 2025, methods for Table 2.1: under-5 share from all-age deaths per 1,000 at risk.
const whoFormula = (m) => -0.2288 * m * m + 0.823 * m + 0.2239;

const popFile = process.argv[2];
if (!popFile) {
  console.error("Usage: age-risk-estimate.js population.csv [YYYY-MM-DD]");
  process.exit(1);
}
const now = new Date((process.argv[3] || new Date().toISOString().slice(0, 10)) + "T00:00:00Z");

// Country codes are kept in the births script.
const births = fs.readFileSync(path.join(ROOT, "scripts", "fetch-owid-births.py"), "utf-8");
const iso = {};
for (const m of births.matchAll(/"([^"]+)": "([A-Z]{3})"/g)) iso[m[1]] = m[2];

const pop = {};
for (const line of fs.readFileSync(popFile, "utf-8").split("\n")) {
  const [code, year, n] = line.split(",").slice(-3);
  if (year === "2023") pop[code] = Number(n);
}

const f = (x) => Math.round(x).toLocaleString("en");

async function main() {
  const E = await loadEngine();
  const under5Pop = {};  // under-5s' share of the population
  const mortality = {};  // all-age deaths per 1,000 at risk
  let allDeaths = 0, formulaDeaths = 0;
  for (const [n, c] of Object.entries(E.countries)) {
    if (!pop[iso[n]]) throw new Error(`No population for ${n}`);
    under5Pop[n] = c.populationUnderFive / pop[iso[n]];
    mortality[n] = (1000 * c.malariaDeathsPerYear) / c.populationAtRisk;
    allDeaths += c.malariaDeathsPerYear;
    formulaDeaths += c.malariaDeathsPerYear * whoFormula(mortality[n]);
  }
  const shares = {
    "flat 60%": () => 0.6,
    "flat 75%": () => REGION_SHARE,
    "Nigeria split": (n) => (n === "Nigeria" ? NIGERIA : REST),
    "WHO formula": (n) => whoFormula(mortality[n]),
  };
  console.log(`Nigeria split: Nigeria ${(NIGERIA * 100).toFixed(1)}%, rest of region ${(REST * 100).toFixed(1)}%`);
  console.log(`WHO formula: ${((100 * formulaDeaths) / allDeaths).toFixed(1)}% across the 45 countries, `
    + `Nigeria ${(100 * whoFormula(mortality.Nigeria)).toFixed(1)}%`);

  for (const scenario of ["Optimistic", "Average", "Pessimistic"]) {
    E.setCompletionScenario(scenario);
    const by = {};
    for (const s of E.shipments) {
      const r = E.calculateShipmentImpact(s, now);
      const b = (by[s.country] ??= { lives: 0, cases: 0 });
      b.lives += r.livesSaved;
      b.cases += r.casesAverted;
    }
    const rows = Object.entries(by).sort((a, z) => z[1].lives - a[1].lives);
    const sum = (g) => rows.reduce((a, [n, b]) => a + g(n, b), 0);
    const lives = sum((n, b) => b.lives);
    const cases = sum((n, b) => b.cases);
    console.log(`\n${scenario}: lives saved ${f(lives)}, cases averted ${f(cases)}`);
    for (const [k, share] of Object.entries(shares)) {
      const v = sum((n, b) => (b.lives * share(n)) / under5Pop[n]);
      console.log(`  lives, ${k}: ${f(v)} (x${(v / lives).toFixed(1)})`);
    }
    for (const s of [0.25, 0.35, 0.45]) {
      const v = sum((n, b) => (b.cases * s) / under5Pop[n]);
      console.log(`  cases, under-5 share ${s * 100}%: ${f(v)} (x${(v / cases).toFixed(1)})`);
    }
    if (scenario !== "Average") continue;

    console.log("  Country | under-5 % of population | WHO formula % | lives now | flat 75% | split | formula");
    for (const [n, b] of rows.slice(0, 12)) {
      const g = (k) => f((b.lives * shares[k](n)) / under5Pop[n]);
      console.log(`  ${n} | ${(100 * under5Pop[n]).toFixed(1)} | ${(100 * whoFormula(mortality[n])).toFixed(0)} | `
        + `${f(b.lives)} | ${g("flat 75%")} | ${g("Nigeria split")} | ${g("WHO formula")}`);
    }
    for (const n of ["DRC", "Nigeria", "Uganda"]) {
      const x = E.getCostEffectiveness(n, "R21").costPerLifeSaved;
      const y = (x * under5Pop[n]) / whoFormula(mortality[n]);
      console.log(`  ${n}, R21 cost per life saved: $${f(x)} now, $${f(y)} with the WHO formula`);
    }
  }
}

main().catch((e) => { console.error(e); process.exit(1); });
