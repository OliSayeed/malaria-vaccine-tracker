/**
 * Gavi 6.0 future-cost model draft (NOT WIRED INTO THE LIVE SITE)
 *
 * Purpose:
 * - Experimental policy layer for country/year-specific support scope and
 *   co-financing burden calculations.
 * - Intended for iterative editing before replacing the current production logic.
 *
 * Status:
 * - Standalone draft module only.
 * - Not imported by index.html, app.js, or engine.js.
 *
 * Cohort basis:
 * - Per-started-child throughout, matching the live engine. Callers should
 *   pass eligibleChildren / coveredChildren in starter units. If translating
 *   from engine.childrenVaccinated (which is in completer units), divide by
 *   the dose-4 completion rate before passing in.
 */

'use strict';

const COUNTRY_ALIASES = {
  "democratic republic of congo": 'DRC',
  'drc': 'DRC',
  "cote d'ivoire": "Côte d'Ivoire",
  "côte d'ivoire": "Côte d'Ivoire",
  "cote d’ivoire": "Côte d'Ivoire",  // curly apostrophe variant
  "côte d’ivoire": "Côte d'Ivoire",
  'congo republic': 'Congo Republic',
  'republic of congo': 'Congo Republic',
  'congo-brazzaville': 'Congo Republic', // countries.json canonical name
  'the gambia': 'Gambia'                 // countries.json canonical name
};

// Already supported above 70% when the 70% cap came in, so exempt from it in 2026
// (Board, Dec 2025, Doc 05a Annex D). Every other country was capped at 70% in 2026.
const GAVI6_COUNTRIES_ABOVE_70_IN_2026 = new Set([
  'Sierra Leone',
  'Central African Republic',
  'Burkina Faso',
  "Côte d'Ivoire",
  'Ghana',
  'Liberia',
  'South Sudan',
  'Togo',
  'Uganda',
  'Mozambique',
  'Zambia',
  'Guinea-Bissau',
  'Kenya'
]);

// Supported in 100% of moderate- and high-transmission areas to the end of Gavi 6.0
// (Board, Dec 2026, Decision 10c).
const GAVI6_COUNTRIES_AT_100 = new Set([
  'Sierra Leone',
  'Central African Republic'
]);

const MIN_COFINANCING_PER_DOSE = 0.20;

// Share of the dose price for a vaccine introduced in a given year of accelerated
// transition (co-financing policy, Table 1). Year 1 uses the country's existing share.
const AT_INTRODUCTION_SHARE = { 2: 0.40, 3: 0.50, 4: 0.60, 5: 0.70, 6: 0.80, 7: 0.90, 8: 0.90 };

// Engine's Average-scenario default: 1 + dose-2 + dose-3 + dose-4 completion rates
// (0.73 + 0.61 + 0.3944 = 1.7344, plus the dose-1 everyone starts with = 2.7344).
// Override per-scenario by passing avgDosesPerStartedChild into projectCountryFutureCosts.
const DEFAULT_AVG_DOSES_PER_STARTED_CHILD = 2.7344;

function normalizeCountryName(country) {
  const raw = String(country || '').trim();
  if (!raw) return '';
  const key = raw.toLowerCase();
  return COUNTRY_ALIASES[key] || raw;
}

/**
 * Support scope: the most a country can have supported, as a share of its AREAS of
 * moderate and high transmission. It is not a share of all eligible children, and it
 * says nothing about coverage within those areas.
 *
 * - Before 2026: 85%
 * - 2026: 70%, except countries already above 70%, which kept their scope (Board, Dec 2025)
 * - 2027 to 2030: 85% for all countries (Board, 9-10 Dec 2026, Decisions 9 and 10). This
 *   replaced a planned taper from 85% to 70% over 2027-28. Starting it in 2027 is our
 *   reading: Gavi tells countries their new budgets in early 2027
 * - Sierra Leone and the Central African Republic: 100% to the end of 2030
 * - After 2030: no policy yet. Assumes 85% continues
 *
 * 100% for every country is approved only if more philanthropic money is confirmed
 * (Decision 11), so it isn't included. Recheck during 2027.
 *
 * https://www.gavi.org/news/document-library/gavi-alliance-board-review-decisions-9-10-december-2026
 * https://www.gavi.org/news/document-library/gavi-alliance-board-review-decisions-3-4-december-2025
 */
function getSupportScope(country, year) {
  const name = normalizeCountryName(country);
  const y = Number(year);
  if (!Number.isFinite(y) || y < 2026) return 0.85;

  if (y <= 2030 && GAVI6_COUNTRIES_AT_100.has(name)) return 1;
  if (y < 2027) return GAVI6_COUNTRIES_ABOVE_70_IN_2026.has(name) ? 0.85 : 0.70;
  return 0.85;
}

function resolveCountryPhase(country, year, defaultPhase) {
  const name = normalizeCountryName(country);
  const y = Number(year);

  // Nigeria returned to preparatory transition on 1 January 2026 (Board, Dec 2025, Decision 12).
  if (name === 'Nigeria' && Number.isFinite(y) && y >= 2026) {
    return 'Preparatory transition';
  }

  return defaultPhase || 'Preparatory transition';
}

/**
 * Domestic co-financing share of the dose price, by phase.
 *
 * Sources: Gavi 6.0 funding guidelines (2026) and co-financing policy (July 2026 Board,
 * Doc 11 Annex D):
 * - Initial self-financing: flat $0.20 per dose
 * - Preparatory transition: $0.20 per dose in the year malaria vaccine was introduced,
 *   rising 30% a year, capped at 80% of the price. Needs yearsSinceIntroduction (0 in the
 *   first year). The guidelines don't spell out a country that introduced the vaccine
 *   before entering this phase; this applies the same rule
 * - Accelerated transition (8 years, then 100%). Needs phaseYear (1 to 8):
 *   - vaccine already in use on entry: needs shareBeforePhase, the country's share in its
 *     last preparatory year. Year 1 is 15% above that, then it rises in equal steps to
 *     100% in year 9
 *   - introduced during the phase: needs introducedInPhaseYear. Starts at the share in
 *     AT_INTRODUCTION_SHARE, then rises in equal steps to 100% in year 9 (the steps after
 *     introduction are our reading of the policy). If introduced in year 1, it uses the
 *     share the country pays for its other vaccines, so shareBeforePhase is needed
 *
 * Returns null if an input the rule needs is missing, rather than guessing it.
 */
function getDomesticShare({
  phase, pricePerDose, yearsSinceIntroduction, phaseYear, shareBeforePhase, introducedInPhaseYear
}) {
  const p = Number(pricePerDose);
  if (!(p > 0)) return null;
  const floor = Math.min(1, MIN_COFINANCING_PER_DOSE / p);

  if (phase === 'Fully self-financing') return 1;
  if (phase === 'Initial self-financing') return floor;

  if (phase === 'Preparatory transition') {
    if (!(yearsSinceIntroduction >= 0)) return null;
    return Math.min(0.80, floor * Math.pow(1.30, yearsSinceIntroduction));
  }

  if (phase === 'Accelerated transition') {
    if (!(phaseYear >= 1)) return null;
    if (phaseYear > 8) return 1;

    const introYear = introducedInPhaseYear ?? 1;
    if (phaseYear < introYear) return null; // not introduced yet
    let startShare = AT_INTRODUCTION_SHARE[introYear];
    if (introYear === 1) {
      if (!(shareBeforePhase >= 0)) return null;
      startShare = shareBeforePhase * 1.15;
    }
    if (startShare === undefined) return null;
    startShare = Math.min(1, Math.max(floor, startShare));
    return startShare + (1 - startShare) * (phaseYear - introYear) / (9 - introYear);
  }

  return null;
}

/**
 * Draft country-year cost projection for needs (catch-up + annual flow).
 *
 * Input children counts are in starter units (children who begin the
 * vaccination schedule). avgDosesPerStartedChild captures the realistic
 * average doses delivered per starter, accounting for dose-2/3/4 dropouts.
 *
 * modHighTransmissionShare is the share of the country's children living in areas of
 * moderate or high transmission (see map-target-population-draft.js). Support scope applies
 * only to those areas, so there is no default. Applying scope to children assumes they are
 * spread evenly across those areas.
 *
 * Costs cover supported areas only. Anything beyond the support scope is outside Gavi's
 * programme, and the country would have to fund it in full.
 */
function projectCountryFutureCosts(input) {
  const {
    country,
    year,
    defaultPhase,
    yearsSinceIntroduction,
    phaseYear,
    shareBeforePhase,
    introducedInPhaseYear,
    eligibleChildren = 0,
    coveredChildren = 0,
    birthsPerYear = 0,
    avgDosesPerStartedChild = DEFAULT_AVG_DOSES_PER_STARTED_CHILD,
    pricePerDose = 2.99,
    modHighTransmissionShare
  } = input || {};

  if (!(modHighTransmissionShare >= 0 && modHighTransmissionShare <= 1)) {
    throw new Error('modHighTransmissionShare (0 to 1) is required');
  }

  const supportScope = getSupportScope(country, year);
  const phase = resolveCountryPhase(country, year, defaultPhase);

  const eligibleScoped = Math.max(0, Number(eligibleChildren) * modHighTransmissionShare * supportScope);
  const birthsScoped = Math.max(0, Number(birthsPerYear) * modHighTransmissionShare * supportScope);

  const gapChildren = Math.max(0, eligibleScoped - Math.max(0, Number(coveredChildren)));
  const catchUpDoses = gapChildren * Number(avgDosesPerStartedChild);
  const annualDoses = birthsScoped * Number(avgDosesPerStartedChild);

  const catchUpProcurementCost = catchUpDoses * Number(pricePerDose);
  const annualProcurementCost = annualDoses * Number(pricePerDose);

  const domesticShare = getDomesticShare({
    phase, pricePerDose, yearsSinceIntroduction, phaseYear, shareBeforePhase, introducedInPhaseYear
  });
  if (domesticShare === null) {
    throw new Error(`Missing co-financing inputs for ${country} (${phase}); see getDomesticShare`);
  }
  const gaviShare = Math.max(0, 1 - domesticShare);

  return {
    country: normalizeCountryName(country),
    year,
    phase,
    supportScope,
    domesticShare,
    gaviShare,

    eligibleScoped,
    birthsScoped,
    gapChildren,
    catchUpDoses,
    annualDoses,

    catchUpProcurementCost,
    annualProcurementCost,
    catchUpDomesticCost: catchUpProcurementCost * domesticShare,
    catchUpGaviCost: catchUpProcurementCost * gaviShare,
    annualDomesticCost: annualProcurementCost * domesticShare,
    annualGaviCost: annualProcurementCost * gaviShare
  };
}

const Gavi6CostModelDraft = {
  getSupportScope,
  resolveCountryPhase,
  getDomesticShare,
  projectCountryFutureCosts,
  constants: {
    GAVI6_COUNTRIES_ABOVE_70_IN_2026,
    GAVI6_COUNTRIES_AT_100,
    AT_INTRODUCTION_SHARE,
    DEFAULT_AVG_DOSES_PER_STARTED_CHILD
  }
};

if (typeof module !== 'undefined' && module.exports) {
  module.exports = Gavi6CostModelDraft;
}
