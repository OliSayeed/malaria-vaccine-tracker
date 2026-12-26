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

module.exports = { loadEngine, atAllAgesRisk, ROOT };
