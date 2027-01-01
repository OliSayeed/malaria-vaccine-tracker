/**
 * Load engine.js in Node, reading data/*.json from disk.
 *
 * The engine fetches its data files as the browser would; this shims fetch to
 * read them from the repo instead. Used by the cohort test and by
 * country-data/publish.js. (scripts/snapshot-test.js has its own copy.)
 */
const fs = require("fs");
const path = require("path");

const ROOT = path.join(__dirname, "..", "..");

async function loadEngine() {
  global.fetch = async (p) => {
    const file = path.join(ROOT, String(p).replace(/^.*?data\//, "data/"));
    if (!fs.existsSync(file)) {
      return { ok: false, status: 404, statusText: "Not Found", json: async () => ({}) };
    }
    const text = fs.readFileSync(file, "utf-8");
    return { ok: true, status: 200, statusText: "OK", json: async () => JSON.parse(text) };
  };
  const origLog = console.log;
  console.log = () => {};  // the engine logs on load
  try {
    const Engine = require(path.join(ROOT, "engine.js"));
    await Engine.loadData();
    return Engine;
  } finally {
    console.log = origLog;
  }
}

/**
 * Give vaccinated children the average malaria risk for all ages, by setting under-5s'
 * share of cases and deaths to their share of the population. For tests and comparisons;
 * the site always uses under-5s' own risk. Returns a function that undoes it.
 */
function atAllAgesRisk(E) {
  const saved = Object.values(E.countries).map(c => [c, c.under5ShareOfCases, c.under5ShareOfDeaths]);
  const clearCaches = () => E.setCompletionScenario(E.getCompletionScenario());
  for (const [c] of saved) c.under5ShareOfCases = c.under5ShareOfDeaths = c.under5ShareOfPopulation;
  clearCaches();
  return () => {
    for (const [c, cases, deaths] of saved) { c.under5ShareOfCases = cases; c.under5ShareOfDeaths = deaths; }
    clearCaches();
  };
}

/** Average efficacy between two times, in months since dose 1 (as the RTS,S trial counts them). */
function averageEfficacy(E, vaccine, from, to, doses) {
  const { dose1to2, dose2to3 } = E.config.doseTimingMonths;
  const n = 4000;
  let sum = 0;
  for (let i = 0; i < n; i++) {
    const month = from + (i + 0.5) / n * (to - from);
    sum += E.getEfficacy(vaccine, (month - dose1to2 - dose2to3) / 12, doses);
  }
  return sum / n;
}

module.exports = { loadEngine, atAllAgesRisk, averageEfficacy, ROOT };
