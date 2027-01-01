#!/usr/bin/env node
/**
 * Fit the RTS,S efficacy curve to the trial. Behind reports/efficacy-curve.md.
 *
 * The trial reports average efficacy over periods, not the level at one time. This finds
 * the levels at 2 and 3.17 years after dose 3 that make the engine's own curve average
 * 37.4% over months 21-32 and 12.3% over months 33-48 since dose 1 (four doses). R21's
 * later levels are RTS,S's, scaled by the ratio of their first-year efficacy.
 *
 *   node scripts/fit-efficacy-curve.js            print the fitted levels
 *   node scripts/fit-efficacy-curve.js --write    also put them in data/config.json
 */
const fs = require("fs");
const path = require("path");
const { loadEngine, averageEfficacy, ROOT } = require("./lib/load-engine");

const TARGETS = [[20, 32, 0.374], [32, 48, 0.123]];  // months since dose 1 (from, to), average

(async () => {
  const E = await loadEngine();
  const points = E.config.efficacy["RTS,S"].points;
  const errors = (x) => {
    points[1].efficacy = x[0]; points[2].efficacy = x[1];
    return TARGETS.map(([from, to, target]) => averageEfficacy(E, "RTS,S", from, to, 4) - target);
  };

  // Newton's method for two unknowns, with numerical derivatives
  let x = [0.374, 0.123];
  for (let i = 0; i < 20; i++) {
    const e = errors(x), h = 1e-6;
    const a = errors([x[0] + h, x[1]]), b = errors([x[0], x[1] + h]);
    const [j11, j21, j12, j22] = [(a[0] - e[0]) / h, (a[1] - e[1]) / h, (b[0] - e[0]) / h, (b[1] - e[1]) / h];
    const det = j11 * j22 - j12 * j21;
    x = [x[0] - (j22 * e[0] - j12 * e[1]) / det, x[1] - (j11 * e[1] - j21 * e[0]) / det];
  }
  const left = errors(x);
  if (left.some(v => Math.abs(v) > 1e-9)) throw new Error("The fit did not converge");

  const scale = E.config.efficacy.R21.points[0].efficacy / points[0].efficacy;
  const round = (v) => Number(v.toFixed(4));
  const fitted = { "RTS,S": x.map(round), R21: x.map(v => round(v * scale)) };
  for (const [vaccine, [two, three]] of Object.entries(fitted)) {
    console.log(`${vaccine}: ${(100 * two).toFixed(2)}% at 2 years, ${(100 * three).toFixed(2)}% at 3.17 years`);
  }

  if (process.argv.includes("--write")) {
    const file = path.join(ROOT, "data", "config.json");
    let text = fs.readFileSync(file, "utf-8");
    // Replace only the two numbers in each vaccine's block, to keep the file's layout
    for (const [vaccine, levels] of Object.entries(fitted)) {
      const at = text.indexOf(`"${vaccine}": {`);
      let n = 0;
      text = text.slice(0, at) + text.slice(at).replace(/"efficacy": [\d.]+/g, (m) => {
        n++;
        return n === 2 || n === 3 ? `"efficacy": ${levels[n - 2]}` : m;
      });
    }
    JSON.parse(text);
    fs.writeFileSync(file, text);
    console.log("Written to data/config.json");
  }
})().catch(e => { console.error(e); process.exit(1); });
