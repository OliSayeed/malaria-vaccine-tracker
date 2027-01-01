#!/usr/bin/env node
/**
 * Tests for Engine.calculateCohortImpact (impact from country-reported monthly
 * dose counts), on synthetic series. No real country returns are used.
 *
 *   node scripts/cohort-test.js
 *
 * Hand-checkable cases first, then a fixed synthetic series whose result is
 * locked in (GOLDEN): if that changes, the cohort model's behaviour changed.
 */
const { loadEngine, atAllAgesRisk, averageEfficacy } = require("./lib/load-engine");

const YEAR_MS = 365.25 * 24 * 3600 * 1000;
let failures = 0;

function check(name, ok, detail = "") {
  console.log(`${ok ? "ok  " : "FAIL"} ${name}${detail ? ` (${detail})` : ""}`);
  if (!ok) failures++;
}
const close = (a, b, rel = 1e-6) => Math.abs(a - b) <= rel * Math.max(1, Math.abs(b));

function months(from, n) {
  const out = [];
  let [y, m] = from.split("-").map(Number);
  for (let i = 0; i < n; i++) {
    out.push(`${y}-${String(m).padStart(2, "0")}`);
    m++; if (m > 12) { m = 1; y++; }
  }
  return out;
}

// A series with every month reported as zero, then specific values set.
function series(start, n, set = {}, figuresTo = null) {
  const rows = months(start, n).map(month => ({ month, dose1: 0, dose2: 0, dose3: 0, dose4: 0, ...(set[month] || {}) }));
  return { figuresTo: figuresTo || rows[rows.length - 1].month, vaccines: { R21: { months: rows } } };
}

(async () => {
  const E = await loadEngine();
  const restore = atAllAgesRisk(E);  // simpler rates for the checks below; under-5s' are tested at the end
  const c = E.countries["Ghana"];
  const casesRate = c.malariaCasesPerYear / c.populationAtRisk;
  const deathsRate = c.malariaDeathsPerYear / c.populationAtRisk;
  const r21Initial = E.config.efficacy.R21.points[0].efficacy;

  // 1. One cohort, exactly one year of protection: efficacy is flat in year one.
  const start = Date.UTC(2024, 0, 15);
  const oneYear = new Date(start + YEAR_MS);
  const s1 = series("2024-01", 12, { "2024-01": { dose3: 1000 } });
  const r1 = E.calculateCohortImpact("Ghana", s1, oneYear);
  check("one cohort, one year: cases = children x initial efficacy x rate",
    close(r1.casesAverted, 1000 * r21Initial * casesRate), `${r1.casesAverted.toFixed(3)}`);
  check("one cohort, one year: lives likewise", close(r1.livesSaved, 1000 * r21Initial * deathsRate));
  check("complete series is not a minimum", r1.available && r1.isMinimum === false);

  // 2. Dose 4 reported 12 months later raises later impact, never lowers it.
  const later = new Date(start + 3 * YEAR_MS);
  const no4 = series("2024-01", 36, { "2024-01": { dose3: 1000 } });
  const with4 = series("2024-01", 36, { "2024-01": { dose3: 1000 }, "2025-01": { dose4: 800 } });
  const a = E.calculateCohortImpact("Ghana", no4, later), b = E.calculateCohortImpact("Ghana", with4, later);
  check("dose 4 counts raise impact after year one", b.casesAverted > a.casesAverted,
    `${a.casesAverted.toFixed(1)} -> ${b.casesAverted.toFixed(1)}`);
  check("dose-4 share taken from reported pairs", close(b.childrenWithDose4, 800));
  const capped = series("2024-01", 36, { "2024-01": { dose3: 1000 }, "2025-01": { dose4: 5000 } });
  check("dose-4 share capped at 100%", close(E.calculateCohortImpact("Ghana", capped, later).childrenWithDose4, 1000));

  // 3. Blanks are never estimated.
  const gap = series("2024-01", 12, { "2024-01": { dose3: 1000 }, "2024-02": { dose3: null } });
  const rg = E.calculateCohortImpact("Ghana", gap, oneYear);
  check("a blank dose-3 month adds nothing", close(rg.casesAverted, r1.casesAverted));
  check("a blank dose-3 month marks the result as a minimum", rg.isMinimum === true);
  const gap4 = series("2024-01", 36, { "2024-01": { dose3: 1000 }, "2025-01": { dose4: null } });
  const r4 = E.calculateCohortImpact("Ghana", gap4, later);
  check("blank dose 4 counts as 3-dose children (minimum)",
    close(r4.casesAverted, a.casesAverted) && r4.isMinimum === true);

  // 4. Dose 4 not yet due: 3-dose curve, and not a minimum.
  const notDue = series("2024-01", 6, { "2024-01": { dose3: 1000 } });
  check("dose 4 not yet due is not flagged as missing", E.calculateCohortImpact("Ghana", notDue, later).isMinimum === false);

  // 5. Months after figuresTo aren't counted, but earlier cohorts stay protected.
  const cut = series("2024-01", 12, { "2024-01": { dose3: 1000 }, "2024-06": { dose3: 500 } }, "2024-03");
  const rc = E.calculateCohortImpact("Ghana", cut, oneYear);
  check("doses after figuresTo not counted", close(rc.casesAverted, r1.casesAverted) && rc.childrenWithDose3 === 1000);

  // 6. Nothing to work with.
  check("no dose 3 column: no impact figure",
    E.calculateCohortImpact("Ghana", series("2024-01", 6, Object.fromEntries(months("2024-01", 6).map(m => [m, { dose3: null }]))), oneYear).available === false);
  check("unknown country: no impact figure", E.calculateCohortImpact("Atlantis", s1, oneYear).available === false);
  check("cohorts after `now` add nothing",
    E.calculateCohortImpact("Ghana", series("2024-01", 12, { "2024-06": { dose3: 1000 } }), new Date(Date.UTC(2024, 2, 1))).casesAverted === 0);

  // 7. Regression lock: three years of steady roll-out with typical drop-off.
  const set = {};
  months("2024-01", 36).forEach((m, i) => {
    const d1 = 20000 + 500 * i;
    set[m] = { dose1: d1, dose2: Math.round(d1 * 0.9), dose3: Math.round(d1 * 0.8), dose4: i >= 12 ? Math.round(d1 * 0.5) : 0 };
  });
  const g = E.calculateCohortImpact("Ghana", series("2024-01", 36, set), new Date(Date.UTC(2027, 0, 1)));
  const GOLDEN = { casesAverted: 141089, livesSaved: 225 };
  const got = { casesAverted: Math.round(g.casesAverted), livesSaved: Math.round(g.livesSaved) };
  check("synthetic three-year series matches the locked result",
    got.casesAverted === GOLDEN.casesAverted && got.livesSaved === GOLDEN.livesSaved, JSON.stringify(got));

  // Under-5 risk: higher rates up to age 5, then the lower over-5 rate.
  const long = new Date(start + 7 * YEAR_MS), ageAtDose3 = E.config.childRisk.ageAtDose1Months + 2;
  const s7 = series("2024-01", 84, { "2024-01": { dose3: 1000 } });
  const age5 = new Date(start + (60 - ageAtDose3) / 12 * YEAR_MS);
  const base1 = E.calculateCohortImpact("Ghana", s1, oneYear), baseAt5 = E.calculateCohortImpact("Ghana", s7, age5);
  const base7 = E.calculateCohortImpact("Ghana", s7, long);
  restore();
  const u1 = E.calculateCohortImpact("Ghana", s1, oneYear), u7 = E.calculateCohortImpact("Ghana", s7, long);
  const young = c.under5ShareOfDeaths / c.under5ShareOfPopulation;
  const older = (1 - c.under5ShareOfDeaths) / (1 - c.under5ShareOfPopulation);
  check("under-5 risk: lives scale by share of deaths / share of population",
    close(u1.livesSaved, base1.livesSaved * young));
  check("under-5 risk: cases scale by share of cases / share of population",
    close(u1.casesAverted, base1.casesAverted * c.under5ShareOfCases / c.under5ShareOfPopulation));
  check("under-5 risk: the over-5 rate applies after the fifth birthday",
    close(u7.livesSaved, baseAt5.livesSaved * young + (base7.livesSaved - baseAt5.livesSaved) * older, 1e-3));
  const r = E.getChildRates(c), w = c.under5ShareOfPopulation;
  check("under-5 and over-5 rates average back to the all-ages rate",
    close(r.under5.deaths * w + r.over5.deaths * (1 - w), deathsRate) && close(r.under5.cases * w + r.over5.cases * (1 - w), casesRate));

  // The efficacy curve reproduces the RTS,S trial (2015, table 1), which reports averages over
  // periods counted from dose 1 (dose 3 is at month 2). Guards against entering those
  // averages as if they were the level at the end of the period.
  // The trial's averages over the whole study (months 0-48) aren't used: they are above the average
  // of its own separate periods (32.2% for four doses against 36.3% reported, 23.8% against 28.3% for
  // three), so no curve can match both. The separate periods are the ones to match.
  const TRIAL = [[0, 20, 4, 0.451], [20, 32, 4, 0.374], [32, 48, 4, 0.123], [0, 32, 4, 0.439],
    [20, 32, 3, 0.161], [32, 48, 3, 0.029], [0, 32, 3, 0.352]];
  for (const [from, to, doses, trial] of TRIAL) {
    const model = averageEfficacy(E, "RTS,S", from, to, doses);
    check(`RTS,S curve, ${doses} doses, months ${from}-${to}: within 5 points of the trial`,
      Math.abs(model - trial) < 0.05, `${(100 * model).toFixed(1)}% against ${(100 * trial).toFixed(1)}%`);
  }
  // The two periods the curve is fitted to must match closely (scripts/fit-efficacy-curve.js)
  for (const [from, to, trial] of [[20, 32, 0.374], [32, 48, 0.123]]) {
    const model = averageEfficacy(E, "RTS,S", from, to, 4);
    check(`RTS,S curve is fitted to the trial, months ${from}-${to}`, Math.abs(model - trial) < 0.0005,
      `${(100 * model).toFixed(2)}%`);
  }
  const [rtss, r21] = ["RTS,S", "R21"].map(v => E.config.efficacy[v].points);
  check("R21 fades in step with RTS,S", rtss.every((p, i) => r21[i].years === p.years
    && Math.abs(r21[i].efficacy / r21[0].efficacy - p.efficacy / rtss[0].efficacy) < 0.0005));

  // The live counters: their speed should match how fast the totals grow. Growth is measured over
  // 60 days, because totals are summed in monthly steps and wobble a little from day to day.
  const DAY = 24 * 3600 * 1000;
  const totals = (t) => E.getTotals("Africa (total)", new Date(t));
  for (const day of ["2026-12-30", "2028-07-01"]) {
    const t = Date.parse(day), a = totals(t - 30 * DAY), b = totals(t + 30 * DAY), perYear = 365.25 / 60;
    const growth = (b.livesSavedTotal - a.livesSavedTotal) * perYear, shown = totals(t).livesSavedPerYear;
    check(`counter speed matches growth in lives saved, ${day}`, Math.abs(shown / growth - 1) < 0.04,
      `${Math.round(shown)} against ${Math.round(growth)} a year`);
    const growthC = (b.casesAvertedTotal - a.casesAvertedTotal) * perYear, shownC = totals(t).casesAvertedPerYear;
    check(`counter speed matches growth in cases averted, ${day}`, Math.abs(shownC / growthC - 1) < 0.04,
      `${Math.round(shownC)} against ${Math.round(growthC)} a year`);
  }

  // A date's total must not depend on which other dates were worked out first.
  const clear = () => E.setCompletionScenario(E.getCompletionScenario());
  clear();
  const fresh = totals(Date.parse("2027-01-01")).livesSavedTotal;
  clear();
  totals(Date.parse("2027-01-28"));
  check("totals don't depend on earlier calculations", totals(Date.parse("2027-01-01")).livesSavedTotal === fresh);

  // The trend chart's last point is today's total, not one for later in the month.
  const chart = E.seriesImpact("Africa (total)", "lives", 12).cum.at(-1), today = totals(Date.now()).livesSavedTotal;
  check("trend chart ends at the current total", chart <= today * 1.0001, `${chart.toFixed(0)} against ${today.toFixed(0)}`);

  console.log(failures ? `\n${failures} test(s) failed.` : "\nAll cohort tests passed.");
  process.exit(failures ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
