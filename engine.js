/* Malaria Vaccine Impact Calculation Engine
 * Uses "six-month roll-out + waning efficacy" scenario only
 * Build: 2026-01-17
 */

const VaccineEngine = (function() {
  'use strict';

  // Data containers (loaded async)
  let shipments = [];
  let countries = {};
  let config = {};
  let dataLoaded = false;

  // Constants
  const SECS_YEAR = 365.25 * 24 * 3600;
  const DOSES_PER_CHILD = 4;  // Full course: 3 primary doses + 1 booster

  // Configurable parameters
  let currentCompletionScenario = 'Average';
  let currentRolloutMonths = 6;  // Can be set to 6 or 12
  let currentEligibilityMode = 'all';  // 'all' = all children in malaria areas; 'gavi' = Gavi target (85% of moderate/high transmission)

  // Cache for getTotals results (cleared when settings change)
  const totalsCache = new Map();

  // Cache for calculateShipmentImpact results (cleared when settings change)
  const impactCache = new Map();

  // Cache for series functions (cleared when settings change)
  const seriesCache = new Map();

  // Age group eligibility fractions (months eligible / 60 months under 5)
  const AGE_GROUP_FRACTIONS = {
    '6-60': 54 / 60,  // 6-60 months = 54 months of eligibility
    '5-36': 31 / 60   // 5-36 months = 31 months of eligibility
  };

  // Demographic projection defaults
  const DEMOGRAPHIC_BASE_YEAR = 2023;
  const DEMOGRAPHIC_MAX_YEAR = 2035;
  // Default fallback annual growth rate for under-5 population and births when country-specific yearly rows are unavailable.
  const DEFAULT_ANNUAL_GROWTH_RATE = 0.0;

  // ===== Completion Rate Functions =====

  // Get completion rates for current scenario
  function getCompletionRates() {
    return config.completionRates?.[currentCompletionScenario] || { dose2: 0.73, dose3: 0.61, dose4: 0.3944 };
  }

  // Get average doses used per child who starts vaccination
  function getAvgDosesPerChild() {
    const rates = getCompletionRates();
    return 1 + (rates.dose2 || 0) + (rates.dose3 || 0) + (rates.dose4 || 0);
  }

  // Get dose 4 completion rate
  function getCompletionRate() {
    return getCompletionRates().dose4 || 0.3944;
  }

  // Set the completion scenario
  function setCompletionScenario(scenario) {
    if (['Optimistic', 'Average', 'Pessimistic'].includes(scenario)) {
      currentCompletionScenario = scenario;
      totalsCache.clear();
      impactCache.clear();
      seriesCache.clear();
    }
  }

  // Set roll-out period (6 or 12 months)
  function setRolloutMonths(months) {
    if (months === 6 || months === 12) {
      currentRolloutMonths = months;
      totalsCache.clear();
      impactCache.clear();
      seriesCache.clear();
    }
  }

  // Set eligibility mode: 'all' (every child in malaria areas) or 'gavi' (85% target)
  function setEligibilityMode(mode) {
    if (mode === 'all' || mode === 'gavi') {
      currentEligibilityMode = mode;
      totalsCache.clear();
      impactCache.clear();
      seriesCache.clear();
    }
  }

  // ===== Cascade Reallocation Model =====
  // When children drop out, their unused doses are reallocated to start new children.
  // This creates a cascade of "generations" with progressively later start times.

  function getCascadeParams() {
    const rates = getCompletionRates();
    const d2 = rates.dose2, d3 = rates.dose3, d4 = rates.dose4;
    const avgDoses = getAvgDosesPerChild();
    const timing = config.doseTimingMonths || { dose1to2: 1, dose2to3: 1, dose3to4: 12 };

    // Fraction dropping at each stage
    const dropAt2 = 1 - d2;           // drop before dose 2
    const dropAt3 = d2 - d3;          // drop before dose 3
    const dropAt4 = d3 - d4;          // drop before dose 4

    // Doses freed at each stage (per child who starts)
    const freedAt2 = dropAt2 * 3;     // 3 doses freed (would have used doses 2,3,4)
    const freedAt3 = dropAt3 * 2;     // 2 doses freed (would have used doses 3,4)
    const freedAt4 = dropAt4 * 1;     // 1 dose freed (would have used dose 4)
    const totalFreed = freedAt2 + freedAt3 + freedAt4;

    // When drops occur (months after dose 1)
    const timeAt2 = timing.dose1to2;
    const timeAt3 = timing.dose1to2 + timing.dose2to3;
    const timeAt4 = timing.dose1to2 + timing.dose2to3 + timing.dose3to4;

    // Average delay for freed doses to start new children (weighted by freed doses)
    const avgDelay = totalFreed > 0
      ? (freedAt2 * timeAt2 + freedAt3 * timeAt3 + freedAt4 * timeAt4) / totalFreed
      : 0;

    // r_start: fraction of children that can start from freed doses
    const rStart = totalFreed / avgDoses;

    return { d2, d3, d4, avgDoses, rStart, avgDelay, totalFreed };
  }

  // Calculate cascade generations for a shipment
  // Returns array of { fraction, delayMonths } for each generation
  function getCascadeGenerations(maxGenerations = 20) {
    const { rStart, avgDelay, d4 } = getCascadeParams();
    const generations = [];

    if (rStart >= 1) {
      // Edge case: r_start >= 1 means model breaks down
      // Just use generation 1 with all children
      generations.push({ fraction: 1, delayMonths: 0 });
      return generations;
    }

    // First generation: fraction that starts immediately
    // Total children = N / (1 - rStart), so gen1 fraction = (1 - rStart)
    let remainingFraction = 1;
    let cumulativeDelay = 0;

    for (let g = 0; g < maxGenerations && remainingFraction > 0.001; g++) {
      const genFraction = g === 0 ? (1 - rStart) : remainingFraction * (1 - rStart);
      generations.push({
        fraction: genFraction,
        delayMonths: cumulativeDelay
      });
      remainingFraction -= genFraction;
      cumulativeDelay += avgDelay;
    }

    // Normalize fractions to sum to 1
    const total = generations.reduce((sum, g) => sum + g.fraction, 0);
    generations.forEach(g => g.fraction /= total);

    return generations;
  }

  // ===== Derived Calculations =====
  // These compute values that were formulas in the spreadsheet

  function getCasesPerMillion(country) {
    if (!country.populationAtRisk || country.populationAtRisk === 0) return 0;
    return (country.malariaCasesPerYear / country.populationAtRisk) * 1e6;
  }

  function getDeathsPerMillion(country) {
    if (!country.populationAtRisk || country.populationAtRisk === 0) return 0;
    return (country.malariaDeathsPerYear / country.populationAtRisk) * 1e6;
  }

  // Malaria cases and deaths per vaccinated child per year, before and after they turn 5.
  // The country's average rate is split using under-5s' share of cases or deaths and
  // their share of the population (reports/age-specific-risk.md).
  function getChildRates(country) {
    const cases = getCasesPerMillion(country) / 1e6;
    const deaths = getDeathsPerMillion(country) / 1e6;
    const pop = country.under5ShareOfPopulation;
    const caseShare = country.under5ShareOfCases, deathShare = country.under5ShareOfDeaths;
    return {
      under5: { cases: cases * caseShare / pop, deaths: deaths * deathShare / pop },
      over5: { cases: cases * (1 - caseShare) / (1 - pop), deaths: deaths * (1 - deathShare) / (1 - pop) }
    };
  }

  // Months from dose 3 to a child's fifth birthday
  function getMonthsToAgeFive() {
    return 60 - (config.childRisk?.ageAtDose1Months ?? 12) - getDoseTiming().dose3;
  }

  function clampProjectionYear(year) {
    const y = parseInt(year, 10);
    if (!Number.isFinite(y)) return DEMOGRAPHIC_BASE_YEAR;
    return Math.max(DEMOGRAPHIC_BASE_YEAR, Math.min(DEMOGRAPHIC_MAX_YEAR, y));
  }

  // Year whose population and births the site uses: the current one.
  function getDemographicYear() {
    return clampProjectionYear(new Date().getUTCFullYear());
  }

  function getDemographicData(country, year = getDemographicYear()) {
    const c = typeof country === 'string' ? countries[country] : country;
    if (!c) {
      return {
        populationUnderFive: 0,
        birthsPerYear: 0,
        projectionYear: clampProjectionYear(year),
        projectionMode: 'none'
      };
    }

    const projectionYear = clampProjectionYear(year);

    // Preferred: explicit yearly projections in data
    if (c.demographics && typeof c.demographics === 'object') {
      const keys = Object.keys(c.demographics).map(v => parseInt(v, 10)).filter(Number.isFinite).sort((a, b) => a - b);
      if (keys.length) {
        const nearest = keys.reduce((best, candidate) => {
          return Math.abs(candidate - projectionYear) < Math.abs(best - projectionYear) ? candidate : best;
        }, keys[0]);
        const row = c.demographics[String(nearest)] || c.demographics[nearest];
        if (row) {
          return {
            populationUnderFive: row.populationUnderFive ?? c.populationUnderFive ?? 0,
            birthsPerYear: row.birthsPerYear ?? c.birthsPerYear ?? 0,
            projectionYear: nearest,
            projectionMode: 'table'
          };
        }
      }
    }

    // Fallback: constant annual growth (can be customized per-country)
    const baseUnderFive = c.populationUnderFive || 0;
    const baseBirths = c.birthsPerYear || 0;
    const annualGrowthRate = Number.isFinite(c.annualGrowthRate) ? c.annualGrowthRate : DEFAULT_ANNUAL_GROWTH_RATE;
    const dt = projectionYear - DEMOGRAPHIC_BASE_YEAR;
    const factor = Math.pow(1 + annualGrowthRate, dt);

    return {
      populationUnderFive: baseUnderFive * factor,
      birthsPerYear: baseBirths * factor,
      projectionYear,
      projectionMode: 'growth'
    };
  }

  function getProjectionYears() {
    return [getDemographicYear()];
  }

  function getEligiblePopulation(country, ageGroup = '6-60', year = getDemographicYear()) {
    const fraction = AGE_GROUP_FRACTIONS[ageGroup] || AGE_GROUP_FRACTIONS['6-60'];
    const demo = getDemographicData(country, year);
    let pop = (demo.populationUnderFive || 0) * fraction;
    // In 'gavi' mode, apply Gavi's target of 85% of children in moderate/high transmission areas.
    // Per-country transmission-level data would refine this; for now a flat 85% multiplier.
    if (currentEligibilityMode === 'gavi') {
      const gaviTarget = config.gaviTargetPct ?? 0.85;
      pop *= gaviTarget;
    }
    return pop;
  }

  // ===== Data Loading =====
  // Helper: check if a shipment should be considered "delivered"
  // Either explicitly marked as Delivered, OR the date has passed
  function isDelivered(shipment) {
    if (shipment.status === 'Delivered') return true;
    // Treat past-dated shipments as delivered (date has passed)
    const shipmentDate = new Date(shipment.date);
    const now = new Date();
    return shipmentDate <= now;
  }

  // Status shown on the site. A planned shipment counts as arriving in its planned
  // month, so our Forecast and Purchased labels only matter until then. See
  // docs/SHIPMENT-LABELS.md.
  function getShipmentStatus(shipment) {
    if (isDelivered(shipment)) return 'Delivered';
    return shipment.status ? `Scheduled (${shipment.status.toLowerCase()})` : 'Scheduled';
  }

  // Date to show, no more exact than UNICEF's report: the day for confirmed arrivals,
  // the month for planned shipments (stored as the 1st), or the year alone (stored as
  // 31 December, so they stay scheduled until a report dates them).
  function getShipmentDateLabel(shipment) {
    const d = new Date(shipment.date);
    if (shipment.yearOnly) return String(d.getUTCFullYear());
    // UTC, or the 1st becomes the previous month west of Greenwich
    const format = { month: 'short', year: 'numeric', timeZone: 'UTC' };
    if (shipment.status === 'Delivered') format.day = 'numeric';
    return d.toLocaleDateString('en-GB', format);
  }

  async function loadData() {
    if (dataLoaded) return;

    try {
      const fetchJsonWithFallback = async (filename) => {
        const candidates = [
          `data/${filename}`,
          `./data/${filename}`,
          `../data/${filename}`,
          `/data/${filename}`
        ];

        let lastError = null;

        for (const path of candidates) {
          try {
            const response = await fetch(path, { cache: 'no-store' });
            if (!response.ok) {
              throw new Error(`${response.status} ${response.statusText}`);
            }
            return await response.json();
          } catch (err) {
            lastError = err;
          }
        }

        throw new Error(`Failed to load ${filename} from known paths: ${lastError?.message || 'unknown error'}`);
      };

      const [shipmentsData, countriesData, configData] = await Promise.all([
        fetchJsonWithFallback('shipments.json'),
        fetchJsonWithFallback('countries.json'),
        fetchJsonWithFallback('config.json')
      ]);

      shipments = shipmentsData;

      // Index countries by name for fast lookup
      countries = {};
      for (const c of countriesData) {
        countries[c.name] = c;
      }

      config = configData;
      dataLoaded = true;
      console.log(`Engine loaded: ${shipments.length} shipments, ${Object.keys(countries).length} countries`);
    } catch (e) {
      console.error('Failed to load data:', e);
      throw e;
    }
  }

  // ===== Efficacy Curve =====
  // Interpolates vaccine efficacy at a given time (years since third dose)
  //
  // Model assumptions:
  // - Efficacy is FLAT from dose 3 until year 1 (when dose 4 is given)
  // - After year 1, efficacy decays through the data points. Each is the LEVEL at that
  //   time, fitted so that the curve's averages match the trial's
  //   (scripts/fit-efficacy-curve.js, reports/efficacy-curve.md)
  // - For 3-dose children (no booster): same until year 1, then shifted curve
  //   E_3dose(t) = E_4dose(t + 1) for t >= 1
  //
  function getEfficacy(vaccine, yearsElapsed, doses = 4) {
    const curve = config.efficacy[vaccine];
    if (!curve) return 0;

    const points = curve.points;
    const initialEfficacy = points[0].efficacy;  // efficacy at year 1

    // Before year 1: flat at initial efficacy (no waning yet)
    if (yearsElapsed <= 1) {
      return yearsElapsed >= 0 ? initialEfficacy : 0;
    }

    // For 3-dose children: shift time by 1 year (they're "ahead" on waning)
    // Their efficacy at time t equals 4-dose efficacy at time t+1
    const effectiveYears = doses === 3 ? yearsElapsed + 1 : yearsElapsed;

    // Find surrounding points for interpolation
    for (let i = 0; i < points.length - 1; i++) {
      if (effectiveYears >= points[i].years && effectiveYears <= points[i + 1].years) {
        // Linear interpolation
        const t = (effectiveYears - points[i].years) / (points[i + 1].years - points[i].years);
        return points[i].efficacy + t * (points[i + 1].efficacy - points[i].efficacy);
      }
    }

    // Beyond last point - use exponential decay
    const last = points[points.length - 1];
    const secondLast = points[points.length - 2];
    const decayRate = Math.log(secondLast.efficacy / last.efficacy) / (last.years - secondLast.years);
    const extrapolated = last.efficacy * Math.exp(-decayRate * (effectiveYears - last.years));

    // Floor at 0 (efficacy can't go negative)
    return Math.max(0, extrapolated);
  }

  // Get efficacy for 3-dose children (convenience wrapper)
  function getEfficacy3Dose(vaccine, yearsElapsed) {
    return getEfficacy(vaccine, yearsElapsed, 3);
  }

  // ===== Time Calculations =====
  function parseDate(dateStr) {
    const d = new Date(dateStr);
    return isNaN(d.getTime()) ? null : d;
  }

  // Months are counted in UTC, like the stored dates. In local time, a shipment
  // dated the 1st would fall in the previous month west of Greenwich.
  function monthKeyOf(date) {
    return date.getUTCFullYear() * 12 + date.getUTCMonth();
  }

  function yearsBetween(date1, date2) {
    return (date2 - date1) / (SECS_YEAR * 1000);
  }

  function monthsBetween(date1, date2) {
    return yearsBetween(date1, date2) * 12;
  }

  // Get dose timing in months after first dose
  function getDoseTiming() {
    const timing = config.doseTimingMonths || { dose1to2: 1, dose2to3: 1, dose3to4: 12 };
    return {
      dose3: timing.dose1to2 + timing.dose2to3,  // 2 months after dose 1
      dose4: timing.dose1to2 + timing.dose2to3 + timing.dose3to4  // 14 months after dose 1
    };
  }

  // ===== Linear Ramp-up Model =====
  //
  // With roll-out period R months:
  // - First doses spread uniformly from month 0 to R after shipment
  // - Third dose = first dose + 2 months (per dose timing)
  // - So third doses spread from month 2 to month R+2
  //
  // At calendar time T months since shipment:
  // - Child who got dose 1 at month m has dose 3 at month m+2
  // - Time since dose 3 = (T - m - 2) months
  //
  // Average efficacy requires integrating over the roll-out distribution:
  // E_avg(T) = (1/R) ∫₀^min(R, T-2) E((T - m - 2)/12) dm
  //

  // Calculate average efficacy at time T months since shipment,
  // accounting for linear ramp-up of doses
  function calculateRampUpEfficacy(vaccine, monthsSinceShipment, doses = 4) {
    const R = currentRolloutMonths;
    const doseTiming = getDoseTiming();
    const dose3Offset = doseTiming.dose3;  // months from dose 1 to dose 3

    // T is months since shipment
    const T = monthsSinceShipment;

    // No children have dose 3 yet if T < dose3Offset
    if (T <= dose3Offset) return 0;

    // Integration bounds: m ranges from 0 to R (first dose times)
    // But we only include children who have received dose 3
    // Child with dose 1 at month m has dose 3 at month m + dose3Offset
    // They have dose 3 if T >= m + dose3Offset, i.e., m <= T - dose3Offset
    const upperBound = Math.min(R, T - dose3Offset);

    if (upperBound <= 0) return 0;

    // Numerical integration using trapezoidal rule
    const steps = Math.max(10, Math.ceil(upperBound));
    const dm = upperBound / steps;
    let sum = 0;

    for (let i = 0; i <= steps; i++) {
      const m = i * dm;  // month of first dose
      // Never below 0: rounding could otherwise make a child who has just had dose 3 count as unprotected
      const monthsSinceDose3 = Math.max(0, T - m - dose3Offset);
      const yearsSinceDose3 = monthsSinceDose3 / 12;
      const efficacy = getEfficacy(vaccine, yearsSinceDose3, doses);
      const weight = (i === 0 || i === steps) ? 0.5 : 1;
      sum += weight * efficacy;
    }

    // Average over children who have received dose 3
    // Fraction with dose 3 = upperBound / R
    const fractionWithDose3 = upperBound / R;
    const avgEfficacyOfVaccinated = (sum * dm) / upperBound;

    // Overall average considering some children haven't received dose 3 yet
    return avgEfficacyOfVaccinated * fractionWithDose3;
  }

  // Calculate cumulative average efficacy from month 0 to month T
  // This is for computing total cases/lives averted
  function calculateCumulativeAvgEfficacy(vaccine, monthsSinceShipment, doses = 4) {
    const T = monthsSinceShipment;
    if (T <= 0) return 0;

    // Numerical integration: average of ramp-up efficacy from 0 to T
    const steps = Math.max(12, Math.ceil(T));
    const dt = T / steps;
    let sum = 0;

    for (let i = 0; i <= steps; i++) {
      const t = i * dt;
      const efficacy = calculateRampUpEfficacy(vaccine, t, doses);
      const weight = (i === 0 || i === steps) ? 0.5 : 1;
      sum += weight * efficacy;
    }

    return (sum * dt) / T;
  }

  // Months from the start of a roll-out until its average child turns 5
  function getRampUpMonthsToAgeFive() {
    return getDoseTiming().dose3 + currentRolloutMonths / 2 + getMonthsToAgeFive();
  }

  // Years of full protection per child `months` after a roll-out starts, split at age 5
  function getProtectionYears(vaccine, months, doses) {
    const total = calculateCumulativeAvgEfficacy(vaccine, months, doses) * (months / 12);
    const cutoff = getRampUpMonthsToAgeFive();
    if (months <= cutoff) return { under5: total, over5: 0 };
    const under5 = calculateCumulativeAvgEfficacy(vaccine, cutoff, doses) * (cutoff / 12);
    return { under5, over5: total - under5 };
  }

  // ===== Impact Calculations =====

  // Calculate impact for a single shipment using the full model:
  // - Linear ramp-up of doses over roll-out period
  // - Cascade reallocation with timing delays
  // - Separate tracking of 3-dose and 4-dose children
  //
  function calculateShipmentImpact(shipment, now = new Date()) {
    const country = countries[shipment.country];
    if (!country) return { casesAverted: 0, livesSaved: 0, childrenFullyVaccinated: 0 };

    const d = parseDate(shipment.date);
    if (!d || d > now) return { casesAverted: 0, livesSaved: 0, childrenFullyVaccinated: 0 };

    // Check cache - key by everything about the shipment that matters, and the exact time
    const cacheKey = `${shipment.country}|${shipment.vaccine}|${shipment.date}|${shipment.doses}|${now.getTime()}`;
    if (impactCache.has(cacheKey)) {
      return impactCache.get(cacheKey);
    }

    const monthsSinceShipment = monthsBetween(d, now);
    const rates = getCompletionRates();
    const avgDosesUsed = getAvgDosesPerChild();

    // Total children who start vaccination (with reallocation)
    const childrenStarted = shipment.doses / avgDosesUsed;

    // Split by dose completion
    const children4Dose = childrenStarted * rates.dose4;                    // completed all 4
    const children3DoseOnly = childrenStarted * (rates.dose3 - rates.dose4); // completed 3, not 4

    // Get cascade generations for timing
    const generations = getCascadeGenerations();

    // Calculate impact from each generation
    let totalCases = 0, totalLives = 0;
    let casesPerYear = 0, livesPerYear = 0;  // how fast the totals are growing now

    // Malaria burden rates
    const { under5, over5 } = getChildRates(country);

    for (const gen of generations) {
      const genMonths = monthsSinceShipment - gen.delayMonths;
      if (genMonths <= 0) continue;

      const genChildren4Dose = children4Dose * gen.fraction;
      const genChildren3Dose = children3DoseOnly * gen.fraction;

      // 4-dose children use the full efficacy curve; 3-dose children the shifted one
      const p4 = getProtectionYears(shipment.vaccine, genMonths, 4);
      const p3 = getProtectionYears(shipment.vaccine, genMonths, 3);
      const yearsUnder5 = genChildren4Dose * p4.under5 + genChildren3Dose * p3.under5;
      const yearsOver5 = genChildren4Dose * p4.over5 + genChildren3Dose * p3.over5;
      totalCases += yearsUnder5 * under5.cases + yearsOver5 * over5.cases;
      totalLives += yearsUnder5 * under5.deaths + yearsOver5 * over5.deaths;

      // This generation's protection at this moment, at the risk for its current age
      const protectedNow = genChildren4Dose * calculateRampUpEfficacy(shipment.vaccine, genMonths, 4)
        + genChildren3Dose * calculateRampUpEfficacy(shipment.vaccine, genMonths, 3);
      const rateNow = genMonths > getRampUpMonthsToAgeFive() ? over5 : under5;
      casesPerYear += protectedNow * rateNow.cases;
      livesPerYear += protectedNow * rateNow.deaths;
    }

    // Sanity check: cases averted cannot exceed the country's total
    const yearsElapsed = monthsSinceShipment / 12;
    const maxCasesAverted = (country.malariaCasesPerYear || 0) * yearsElapsed;
    const maxLivesSaved = (country.malariaDeathsPerYear || 0) * yearsElapsed;
    totalCases = Math.min(totalCases, maxCasesAverted);
    totalLives = Math.min(totalLives, maxLivesSaved);

    // Current efficacy (for display) - use weighted average of first generation
    const currentMonths = monthsSinceShipment;
    const currentEfficacy4 = calculateRampUpEfficacy(shipment.vaccine, currentMonths, 4);
    const currentEfficacy3 = calculateRampUpEfficacy(shipment.vaccine, currentMonths, 3);
    const totalProtected = children4Dose + children3DoseOnly;
    const currentEfficacy = totalProtected > 0
      ? (currentEfficacy4 * children4Dose + currentEfficacy3 * children3DoseOnly) / totalProtected
      : 0;

    const result = {
      casesAverted: totalCases,
      livesSaved: totalLives,
      casesPerYear,
      livesPerYear,
      childrenFullyVaccinated: children4Dose,
      children3DoseOnly,
      childrenStarted,
      currentEfficacy,
      monthsSinceShipment,
      yearsElapsed,
      completionRate: rates.dose4
    };

    // Cache the result
    impactCache.set(cacheKey, result);
    return result;
  }

  // ===== Country-reported data: impact from monthly dose counts =====
  //
  // The country-reported view (docs/COUNTRY-DATA-TRACKER-DESIGN.md §1) replaces
  // the shipment model's assumptions with what the country reported. Children
  // reaching dose 3 in month m form a cohort, protected from the middle of m
  // along the same efficacy curves and burden rates as the shipment model.
  //
  // Splitting each cohort into 4-dose and 3-dose children uses dose-4 counts
  // `dose3to4` months later (12 in config), pooled over a window of months
  // around m to smooth out timing noise. Only reported pairs are used. If a
  // cohort's dose 4 isn't due yet, or wasn't reported, its children count as
  // 3-dose children (the less protective curve), so the result is a minimum.
  //
  // Blank figures are never estimated: a month with dose 3 blank adds nothing.
  // `series` is the per-country object from country-data/build_series.py:
  //   { figuresTo: 'YYYY-MM', vaccines: { R21: { months: [{ month, dose3, dose4, ... }] } } }

  function monthKey(month) {
    return parseInt(month.slice(0, 4), 10) * 12 + parseInt(month.slice(5, 7), 10) - 1;
  }

  // Time-integral of efficacy from 0 to `years` after dose 3, in efficacy-years.
  function integrateEfficacy(vaccine, years, doses) {
    if (years <= 0) return 0;
    const steps = Math.max(12, Math.ceil(years * 52));  // about weekly
    const dt = years / steps;
    let sum = 0;
    for (let i = 0; i <= steps; i++) {
      const w = (i === 0 || i === steps) ? 0.5 : 1;
      sum += w * getEfficacy(vaccine, i * dt, doses);
    }
    return sum * dt;
  }

  function calculateCohortImpact(countryName, series, now = new Date(), options = {}) {
    const country = countries[countryName];
    const none = (reason) => ({ available: false, reason, casesAverted: 0, livesSaved: 0 });
    if (!country) return none(`Unknown country: ${countryName}`);
    if (!series || !series.vaccines) return none('No monthly figures');

    const window = options.ratioWindowMonths ?? 2;  // ± months pooled for the dose-4 share
    const lag = (config.doseTimingMonths && config.doseTimingMonths.dose3to4) || 12;
    const { under5, over5 } = getChildRates(country);
    const yearsToAgeFive = getMonthsToAgeFive() / 12;

    let cases = 0, lives = 0, children3 = 0, children4 = 0;
    let anyDose3 = false, isMinimum = false, firstStart = null;
    const byVaccine = {};

    for (const [vaccine, v] of Object.entries(series.vaccines)) {
      const rows = new Map((v.months || []).map(r => [monthKey(r.month), r]));
      const months = [...rows.keys()].sort((a, b) => a - b);
      if (!months.length) continue;
      const last = series.figuresTo ? monthKey(series.figuresTo) : months[months.length - 1];
      const reported = (k, f) => rows.has(k) && rows.get(k)[f] !== null && rows.get(k)[f] !== undefined;

      // Share of a cohort that went on to dose 4, from reported pairs only.
      const dose4Share = (m) => {
        let s3 = 0, s4 = 0;
        for (let j = m - window; j <= m + window; j++) {
          if (j + lag > last || !reported(j, 'dose3') || !reported(j + lag, 'dose4')) continue;
          s3 += rows.get(j).dose3;
          s4 += rows.get(j + lag).dose4;
        }
        return s3 > 0 ? Math.min(1, s4 / s3) : 0;
      };

      let vCases = 0, vLives = 0, v3 = 0, v4 = 0;
      for (const m of months) {
        if (m > last) break;
        const r = rows.get(m);
        if (!reported(m, 'dose3')) { isMinimum = true; continue; }
        if (m + lag <= last && !reported(m + lag, 'dose4')) isMinimum = true;
        anyDose3 = true;
        if (!r.dose3) continue;
        const start = new Date(Date.UTC(Math.floor(m / 12), m % 12, 15));
        if (start >= now) continue;
        if (!firstStart || start < firstStart) firstStart = start;
        const years = yearsBetween(start, now);
        const share4 = dose4Share(m);
        const n4 = r.dose3 * share4;
        const n3 = r.dose3 - n4;
        const protection = (y) => n4 * integrateEfficacy(vaccine, y, 4) + n3 * integrateEfficacy(vaccine, y, 3);
        const total = protection(years);
        const before5 = years > yearsToAgeFive ? protection(yearsToAgeFive) : total;
        vCases += before5 * under5.cases + (total - before5) * over5.cases;
        vLives += before5 * under5.deaths + (total - before5) * over5.deaths;
        v3 += r.dose3;
        v4 += n4;
      }
      byVaccine[vaccine] = { casesAverted: vCases, livesSaved: vLives, childrenWithDose3: v3, childrenWithDose4: v4 };
      cases += vCases; lives += vLives; children3 += v3; children4 += v4;
    }

    if (!anyDose3) return none('No dose 3 figures reported');

    // Same sanity cap as the shipment model: no more than the country's burden.
    const yearsElapsed = firstStart ? yearsBetween(firstStart, now) : 0;
    cases = Math.min(cases, (country.malariaCasesPerYear || 0) * yearsElapsed);
    lives = Math.min(lives, (country.malariaDeathsPerYear || 0) * yearsElapsed);

    return {
      available: true,
      casesAverted: cases,
      livesSaved: lives,
      childrenWithDose3: children3,
      childrenWithDose4: children4,
      isMinimum,
      figuresTo: series.figuresTo || null,
      asOf: now.toISOString().slice(0, 10),
      byVaccine
    };
  }

  // ===== Aggregations =====

  // Get totals for Africa or a specific country
  function getTotals(region = 'Africa (total)', now = new Date()) {
    // Check cache first (key by region and exact time)
    const cacheKey = `${region}|${now.getTime()}`;
    if (totalsCache.has(cacheKey)) {
      return totalsCache.get(cacheKey);
    }

    const filteredShipments = (region === 'Africa (total)')
      ? shipments
      : shipments.filter(s => s.country === region);

    let totalCases = 0, totalLives = 0;
    let totalChildren4Dose = 0, totalChildren3Dose = 0, totalChildrenStarted = 0;
    let totalDoses = 0;
    let casesPerYear = 0, livesPerYear = 0;

    for (const s of filteredShipments) {
      const d = parseDate(s.date);
      if (!d || d > now) continue;

      const impact = calculateShipmentImpact(s, now);
      totalCases += impact.casesAverted;
      totalLives += impact.livesSaved;
      totalChildren4Dose += impact.childrenFullyVaccinated || 0;
      totalChildren3Dose += impact.children3DoseOnly || 0;
      totalChildrenStarted += impact.childrenStarted || 0;
      totalDoses += s.doses;
      casesPerYear += impact.casesPerYear || 0;
      livesPerYear += impact.livesPerYear || 0;
    }

    const result = {
      casesAvertedTotal: totalCases,
      livesSavedTotal: totalLives,
      casesAvertedPerYear: casesPerYear,
      livesSavedPerYear: livesPerYear,
      childrenFullyVaccinated: totalChildren4Dose,
      children3DoseOnly: totalChildren3Dose,
      childrenStarted: totalChildrenStarted,
      // For backward compatibility
      childrenVaccinated: totalChildren4Dose,
      dosesDelivered: totalDoses
    };

    // Cache the result
    totalsCache.set(cacheKey, result);
    return result;
  }

  // Get country list with active data
  function getCountryList() {
    const activeCountries = new Set();
    for (const s of shipments) {
      activeCountries.add(s.country);
    }
    return ['Africa (total)', ...Array.from(activeCountries).sort()];
  }

  // Get all countries with their data
  function getAllCountries() {
    return countries;
  }

  // ===== Monthly Series for Charts =====

  // Build monthly cohorts for doses administered (six-month roll-out model)
  function buildMonthlyCohorts(region = 'Africa (total)', vaccineFilter = 'both') {
    const filteredShipments = (region === 'Africa (total)')
      ? shipments
      : shipments.filter(s => s.country === region);

    const by = new Map();

    for (const s of filteredShipments) {
      // Apply vaccine filter
      if (vaccineFilter === 'r21' && !/r21/i.test(s.vaccine)) continue;
      if (vaccineFilter === 'rts' && !/rts/i.test(s.vaccine)) continue;

      const d = parseDate(s.date);
      if (!d) continue;

      const startKey = monthKeyOf(d);
      const perMonth = s.doses / currentRolloutMonths;

      // Spread doses over rollout period
      for (let i = 0; i < currentRolloutMonths; i++) {
        const key = startKey + i;
        const existing = by.get(key) || { total: 0, RTS: 0, R21: 0 };
        existing.total += perMonth;
        if (/RTS/i.test(s.vaccine)) existing.RTS += perMonth;
        else existing.R21 += perMonth;
        by.set(key, existing);
      }
    }

    return by;
  }

  // Get cumulative series for doses administered
  function seriesAdmin(region, vaccineFilter = 'both', rangeMonths = null) {
    const cacheKey = `admin|${region}|${vaccineFilter}|${rangeMonths}`;
    if (seriesCache.has(cacheKey)) return seriesCache.get(cacheKey);

    const by = buildMonthlyCohorts(region, vaccineFilter);
    const now = new Date();
    const nowKey = monthKeyOf(now);
    const keys = [...by.keys()].sort((a, b) => a - b);

    const n = rangeMonths === 'all' || !rangeMonths
      ? (nowKey - (keys[0] ?? nowKey) + 1)
      : rangeMonths;
    const start = nowKey - (n - 1);

    const months = [];
    const cum = [];
    let acc = 0;

    for (let k = start; k <= nowKey; k++) {
      months.push(new Date(Math.floor(k / 12), k % 12, 1));
      const v = by.get(k)?.total || 0;
      acc += v;
      cum.push(acc);
    }

    const result = { months, cum };
    seriesCache.set(cacheKey, result);
    return result;
  }

  // Get cumulative series for doses delivered (step function)
  function seriesDelivered(region, vaccineFilter = 'both', rangeMonths = null) {
    const cacheKey = `delivered|${region}|${vaccineFilter}|${rangeMonths}`;
    if (seriesCache.has(cacheKey)) return seriesCache.get(cacheKey);

    const filteredShipments = (region === 'Africa (total)')
      ? shipments
      : shipments.filter(s => s.country === region);

    const by = new Map();

    for (const s of filteredShipments) {
      if (vaccineFilter === 'r21' && !/r21/i.test(s.vaccine)) continue;
      if (vaccineFilter === 'rts' && !/rts/i.test(s.vaccine)) continue;

      const d = parseDate(s.date);
      if (!d) continue;

      const key = monthKeyOf(d);
      by.set(key, (by.get(key) || 0) + s.doses);
    }

    const now = new Date();
    const nowKey = monthKeyOf(now);
    const keys = [...by.keys()].sort((a, b) => a - b);

    const n = rangeMonths === 'all' || !rangeMonths
      ? (nowKey - (keys[0] ?? nowKey) + 1)
      : rangeMonths;
    const start = nowKey - (n - 1);

    const months = [];
    const cum = [];
    let acc = 0;

    for (let k = start; k <= nowKey; k++) {
      months.push(new Date(Math.floor(k / 12), k % 12, 1));
      const v = by.get(k) || 0;
      acc += v;
      cum.push(acc);
    }

    const result = { months, cum };
    seriesCache.set(cacheKey, result);
    return result;
  }

  // Get cumulative series for children fully vaccinated (4 doses)
  // Uses the full reallocation model
  function seriesChildren(region, rangeMonths = null) {
    const cacheKey = `children|${region}|${rangeMonths}`;
    if (seriesCache.has(cacheKey)) return seriesCache.get(cacheKey);

    const by = buildMonthlyCohorts(region, 'both');
    const now = new Date();
    const nowKey = monthKeyOf(now);
    const keys = [...by.keys()].sort((a, b) => a - b);

    const n = rangeMonths === 'all' || !rangeMonths
      ? (nowKey - (keys[0] ?? nowKey) + 1)
      : rangeMonths;
    const start = nowKey - (n - 1);

    // Use reallocation model: children fully vaccinated = doses / avgDoses * d4
    const avgDoses = getAvgDosesPerChild();
    const d4 = getCompletionRate();

    const months = [];
    const cum = [];
    let acc = 0;

    for (let k = start; k <= nowKey; k++) {
      months.push(new Date(Math.floor(k / 12), k % 12, 1));
      // Children fully vaccinated = doses administered * d4 / avgDoses
      const dosesThisMonth = by.get(k)?.total || 0;
      const childrenFullyVaccinated = (dosesThisMonth / avgDoses) * d4;
      acc += childrenFullyVaccinated;
      cum.push(acc);
    }

    const result = { months, cum };
    seriesCache.set(cacheKey, result);
    return result;
  }

  // Get cumulative impact series (cases or lives)
  // Uses the full impact model at each month for accurate non-linear trajectories
  function seriesImpact(region, which, rangeMonths = null) {
    const cacheKey = `impact|${region}|${which}|${rangeMonths}`;
    if (seriesCache.has(cacheKey)) return seriesCache.get(cacheKey);

    const filteredShipments = (region === 'Africa (total)')
      ? shipments
      : shipments.filter(s => s.country === region);

    const now = new Date();
    const nowKey = monthKeyOf(now);

    // Find first shipment
    let firstKey = null;
    for (const s of filteredShipments) {
      const d = parseDate(s.date);
      if (!d) continue;
      const k = monthKeyOf(d);
      if (firstKey === null || k < firstKey) firstKey = k;
    }

    const n = rangeMonths === 'all' || !rangeMonths
      ? (nowKey - (firstKey ?? nowKey) + 1)
      : rangeMonths;
    const start = nowKey - (n - 1);

    // Pre-parse shipment dates once
    const parsedShipments = [];
    for (const s of filteredShipments) {
      const d = parseDate(s.date);
      if (!d) continue;
      parsedShipments.push({ shipment: s, dateKey: monthKeyOf(d) });
    }

    // Build time series using the full impact model at each month
    const months = [];
    const cum = [];

    for (let k = start; k <= nowKey; k++) {
      // The 28th of each month, but never later than now
      const pointDate = new Date(Math.min(Date.UTC(Math.floor(k / 12), k % 12, 28), now.getTime()));
      months.push(new Date(Math.floor(k / 12), k % 12, 1));

      // Sum actual model impact from all shipments delivered by this point
      let total = 0;
      for (const ps of parsedShipments) {
        if (ps.dateKey <= k) {
          const impact = calculateShipmentImpact(ps.shipment, pointDate);
          total += which === 'cases' ? impact.casesAverted : impact.livesSaved;
        }
      }
      cum.push(total);
    }

    const result = { months, cum };
    seriesCache.set(cacheKey, result);
    return result;
  }

  // ===== Shipment Info =====

  // Shipments in the latest delivered month and the next scheduled one, using the
  // same rule as the Shipments table (isDelivered).
  function getShipmentsSummary(region = 'Africa (total)') {
    const filteredShipments = (region === 'Africa (total)')
      ? shipments
      : shipments.filter(s => s.country === region);

    // Group by month
    const delivered = {};
    const scheduled = {};
    for (const s of filteredShipments) {
      const d = parseDate(s.date);
      if (!d) continue;
      // Year-only shipments get their own bucket, after that year's December
      const k = monthKeyOf(d) + (s.yearOnly ? 0.5 : 0);
      const buckets = isDelivered(s) ? delivered : scheduled;
      if (!buckets[k]) buckets[k] = [];
      buckets[k].push({
        country: s.country,
        vaccine: s.vaccine,
        date: d,
        doses: s.doses,
        status: s.status,
        yearOnly: s.yearOnly
      });
    }

    const past = Object.keys(delivered).map(Number);
    const future = Object.keys(scheduled).map(Number);

    return {
      lastDelivery: past.length ? delivered[Math.max(...past)] : null,
      nextDelivery: future.length ? scheduled[Math.min(...future)] : null,
      totalShipments: filteredShipments.length
    };
  }

  // ===== Coverage Gap =====

  function getCoverageGap(region = 'Africa (total)', ageGroup = '6-60') {
    const projectionYear = getDemographicYear();
    const avgDosesPerChild = getAvgDosesPerChild();
    const completionRate = getCompletionRate();

    if (region === 'Africa (total)') {
      let totalEligible = 0, totalCovered = 0;
      for (const name in countries) {
        const c = countries[name];
        const eligible = getEligiblePopulation(c, ageGroup, projectionYear);
        totalEligible += eligible;
        // Children fully vaccinated, accounting for cascade reallocation and completion rates
        const countryShipments = shipments.filter(s => s.country === name && isDelivered(s));
        const doses = countryShipments.reduce((sum, s) => sum + s.doses, 0);
        totalCovered += (doses / avgDosesPerChild) * completionRate;
      }
      return {
        eligible: totalEligible,
        covered: totalCovered,
        gap: Math.max(0, totalEligible - totalCovered),
        percentCovered: totalEligible > 0 ? (totalCovered / totalEligible) * 100 : 0
      };
    }

    const c = countries[region];
    if (!c) return { eligible: 0, covered: 0, gap: 0, percentCovered: 0 };

    const eligible = getEligiblePopulation(c, ageGroup, projectionYear);
    const countryShipments = shipments.filter(s => s.country === region && isDelivered(s));
    const doses = countryShipments.reduce((sum, s) => sum + s.doses, 0);
    const covered = (doses / avgDosesPerChild) * completionRate;

    return {
      eligible,
      covered,
      gap: Math.max(0, eligible - covered),
      percentCovered: eligible > 0 ? (covered / eligible) * 100 : 0
    };
  }

  // ===== Cost Calculations =====

  function getCosts(region = 'Africa (total)') {
    const filteredShipments = (region === 'Africa (total)')
      ? shipments
      : shipments.filter(s => s.country === region);

    let totalCost = 0;
    let rtsCost = 0, r21Cost = 0;

    for (const s of filteredShipments) {
      const price = config.pricing[s.vaccine] || config.pricing['R21'];
      const cost = s.doses * price;
      totalCost += cost;
      if (/RTS/i.test(s.vaccine)) rtsCost += cost;
      else r21Cost += cost;
    }

    const totals = getTotals(region);

    return {
      totalCost,
      rtsCost,
      r21Cost,
      costPerCaseAverted: totals.casesAvertedTotal > 0 ? totalCost / totals.casesAvertedTotal : 0,
      costPerLifeSaved: totals.livesSavedTotal > 0 ? totalCost / totals.livesSavedTotal : 0
    };
  }

  // ===== Forward-Looking Projections =====
  // Doses and costs needed to vaccinate remaining eligible population (current stock)
  // and ongoing new births (annual flow)

  function getVaccinationNeeds(region = 'Africa (total)', options = {}) {
    const {
      ageGroup = '6-60',
      vaccine = 'R21',
      projectionYear = getDemographicYear(),
    } = options;

    const pricePerDose = config.pricing[vaccine] || config.pricing['R21'];
    const year = clampProjectionYear(projectionYear);
    const avgDosesUsed = getAvgDosesPerChild();
    const completionRate = getCompletionRate();

    if (region === 'Africa (total)') {
      let totalEligible = 0;
      let totalCovered = 0;
      let totalBirthsPerYear = 0;
      const countryDetails = [];

      for (const name in countries) {
        const c = countries[name];
        const demo = getDemographicData(c, year);
        const eligible = getEligiblePopulation(c, ageGroup, year);

        // Children already covered by delivered doses (with dose reallocation)
        const countryShipments = shipments.filter(s => s.country === name && isDelivered(s));
        const dosesDelivered = countryShipments.reduce((sum, s) => sum + s.doses, 0);
        const covered = (dosesDelivered / avgDosesUsed) * completionRate;

        // Remaining gap (doses needed accounts for reallocation)
        const gap = Math.max(0, eligible - covered);
        const dosesNeeded = gap * (avgDosesUsed / completionRate);
        const costNeeded = dosesNeeded * pricePerDose;

        // Annual flow (new births entering eligible age)
        const birthsPerYear = (demo.birthsPerYear || 0);
        const annualDoses = birthsPerYear * (avgDosesUsed / completionRate);
        const annualCost = annualDoses * pricePerDose;

        totalEligible += eligible;
        totalCovered += covered;
        totalBirthsPerYear += birthsPerYear;

        countryDetails.push({
          country: name,
          eligible,
          covered,
          gap,
          dosesNeeded,
          costNeeded,
          birthsPerYear,
          annualDoses,
          annualCost,
          projectionYear: year,
          gaviGroup: c.gaviGroup
        });
      }

      const totalGap = Math.max(0, totalEligible - totalCovered);
      const totalDosesNeeded = totalGap * (avgDosesUsed / completionRate);
      const totalCostNeeded = totalDosesNeeded * pricePerDose;
      const totalAnnualDoses = totalBirthsPerYear * (avgDosesUsed / completionRate);
      const totalAnnualCost = totalAnnualDoses * pricePerDose;

      return {
        // Current stock (catch-up)
        eligible: totalEligible,
        covered: totalCovered,
        gap: totalGap,
        percentCovered: totalEligible > 0 ? (totalCovered / totalEligible) * 100 : 0,
        dosesNeeded: totalDosesNeeded,
        costNeeded: totalCostNeeded,

        // Annual flow (maintenance)
        birthsPerYear: totalBirthsPerYear,
        annualDoses: totalAnnualDoses,
        annualCost: totalAnnualCost,

        // Metadata
        ageGroup,
        vaccine,
        pricePerDose,
        projectionYear: year,

        // Per-country breakdown
        countryDetails
      };
    }

    // Single country
    const c = countries[region];
    if (!c) {
      return {
        eligible: 0, covered: 0, gap: 0, percentCovered: 0,
        dosesNeeded: 0, costNeeded: 0,
        birthsPerYear: 0, annualDoses: 0, annualCost: 0,
        ageGroup, vaccine, pricePerDose, projectionYear: year,
        countryDetails: []
      };
    }

    const demo = getDemographicData(c, year);
    const eligible = getEligiblePopulation(c, ageGroup, year);
    const countryShipments = shipments.filter(s => s.country === region && isDelivered(s));
    const dosesDelivered = countryShipments.reduce((sum, s) => sum + s.doses, 0);
    const covered = (dosesDelivered / avgDosesUsed) * completionRate;
    const gap = Math.max(0, eligible - covered);
    const dosesNeeded = gap * (avgDosesUsed / completionRate);
    const costNeeded = dosesNeeded * pricePerDose;

    const birthsPerYear = (demo.birthsPerYear || 0);
    const annualDoses = birthsPerYear * (avgDosesUsed / completionRate);
    const annualCost = annualDoses * pricePerDose;

    return {
      eligible,
      covered,
      gap,
      percentCovered: eligible > 0 ? (covered / eligible) * 100 : 0,
      dosesNeeded,
      costNeeded,
      birthsPerYear,
      annualDoses,
      annualCost,
      ageGroup,
      vaccine,
      pricePerDose,
      projectionYear: year,
      gaviGroup: c.gaviGroup,
      countryDetails: []
    };
  }

  // Get cost-effectiveness metrics
  function getCostEffectiveness(region = 'Africa (total)', vaccine = 'R21', ageGroup = '6-60') {
    const pricePerDose = config.pricing[vaccine] || config.pricing['R21'];
    const avgDoses = getAvgDosesPerChild();
    const costPerChild = pricePerDose * avgDoses;

    // Use R21 efficacy at 1 year for annual impact estimate
    const efficacy1yr = getEfficacy(vaccine, 1);

    // Cost is spent per child who STARTS; efficacy reflects a FULLY vaccinated
    // child. Scale impact by the dose-4 completion rate so the ratio is on a
    // consistent per-starting-child basis.
    const completionRate = getCompletionRate();

    if (region === 'Africa (total)') {
      // Weighted average across countries
      let totalChildren = 0;
      let weightedCasesAverted = 0;
      let weightedLivesSaved = 0;

      for (const name in countries) {
        const c = countries[name];
        const { cases: casesPerChild, deaths: deathsPerChild } = getChildRates(c).under5;
        const eligible = getEligiblePopulation(c, ageGroup);

        weightedCasesAverted += eligible * casesPerChild * efficacy1yr * completionRate;
        weightedLivesSaved += eligible * deathsPerChild * efficacy1yr * completionRate;
        totalChildren += eligible;
      }

      const avgCasesAvertedPerChild = totalChildren > 0 ? weightedCasesAverted / totalChildren : 0;
      const avgLivesSavedPerChild = totalChildren > 0 ? weightedLivesSaved / totalChildren : 0;

      return {
        vaccine,
        pricePerDose,
        costPerChild,
        efficacyAt1Year: efficacy1yr,
        casesAvertedPerChildPerYear: avgCasesAvertedPerChild,
        livesSavedPerChildPerYear: avgLivesSavedPerChild,
        costPerCaseAverted: avgCasesAvertedPerChild > 0 ? costPerChild / avgCasesAvertedPerChild : 0,
        costPerLifeSaved: avgLivesSavedPerChild > 0 ? costPerChild / avgLivesSavedPerChild : 0
      };
    }

    const c = countries[region];
    if (!c) return null;

    const { cases: casesPerChild, deaths: deathsPerChild } = getChildRates(c).under5;
    const casesAvertedPerChild = casesPerChild * efficacy1yr * completionRate;
    const livesSavedPerChild = deathsPerChild * efficacy1yr * completionRate;

    return {
      vaccine,
      pricePerDose,
      costPerChild,
      efficacyAt1Year: efficacy1yr,
      casesAvertedPerChildPerYear: casesAvertedPerChild,
      livesSavedPerChildPerYear: livesSavedPerChild,
      costPerCaseAverted: casesAvertedPerChild > 0 ? costPerChild / casesAvertedPerChild : 0,
      costPerLifeSaved: livesSavedPerChild > 0 ? costPerChild / livesSavedPerChild : 0
    };
  }

  // Get all countries with their metrics for display
  function getAllCountryMetrics(ageGroup = '6-60', vaccine = 'R21', projectionYear = getDemographicYear()) {
    const results = [];
    const avgDosesPerChild = getAvgDosesPerChild();
    const completionRate = getCompletionRate();
    const year = clampProjectionYear(projectionYear);

    for (const name in countries) {
      const c = countries[name];

      // Get shipments for this country
      const countryShipments = shipments.filter(s => s.country === name && isDelivered(s));
      const dosesDelivered = countryShipments.reduce((sum, s) => sum + s.doses, 0);

      // Eligible population within age window
      const demo = getDemographicData(c, year);
      const eligiblePop = getEligiblePopulation(c, ageGroup, year);

      // Children fully vaccinated (with reallocation)
      const childrenVaccinated = (dosesDelivered / avgDosesPerChild) * completionRate;

      // % of eligible protected
      const pctProtected = eligiblePop > 0 ? Math.min(100, (childrenVaccinated / eligiblePop) * 100) : 0;

      // Cost-effectiveness for this country
      const costEff = getCostEffectiveness(name, vaccine, ageGroup);

      results.push({
        name,
        gaviGroup: c.gaviGroup,
        eligiblePopulation: eligiblePop,
        birthsPerYear: (demo.birthsPerYear || 0),
        childrenVaccinated,
        dosesDelivered,
        pctProtected,
        malariaCases: c.malariaCasesPerYear || 0,
        malariaDeaths: c.malariaDeathsPerYear || 0,
        populationAtRisk: c.populationAtRisk || 0,
        costPerLifeSaved: costEff?.costPerLifeSaved || 0,
        costPerCaseAverted: costEff?.costPerCaseAverted || 0,
        projectionYear: year
      });
    }

    return results.sort((a, b) => b.childrenVaccinated - a.childrenVaccinated);
  }

  // Get dose flow data for Sankey diagram
  function getDoseFlowData() {
    const params = getCascadeParams();
    const rates = getCompletionRates();

    // For every 100 children who start
    const started = 100;
    const gotDose2 = started * rates.dose2;
    const gotDose3 = started * rates.dose3;
    const gotDose4 = started * rates.dose4;

    // Dropouts at each stage
    const dropAt2 = started - gotDose2;
    const dropAt3 = gotDose2 - gotDose3;
    const dropAt4 = gotDose3 - gotDose4;

    // Doses freed at each stage
    const freedAt2 = dropAt2 * 3;  // would have used doses 2,3,4
    const freedAt3 = dropAt3 * 2;  // would have used doses 3,4
    const freedAt4 = dropAt4 * 1;  // would have used dose 4
    const totalFreed = freedAt2 + freedAt3 + freedAt4;

    // Children started from reallocation
    const avgDoses = params.avgDoses;
    const reallocatedStarts = totalFreed / avgDoses;

    return {
      started,
      gotDose2,
      gotDose3,
      gotDose4,
      dropAt2,
      dropAt3,
      dropAt4,
      freedAt2,
      freedAt3,
      freedAt4,
      totalFreed,
      reallocatedStarts,
      avgDoses,
      scenario: currentCompletionScenario,
      // For Sankey: nodes and links
      nodes: [
        { id: 'dose1', label: `Dose 1: ${started.toFixed(0)}` },
        { id: 'dose2', label: `Dose 2: ${gotDose2.toFixed(1)}` },
        { id: 'dose3', label: `Dose 3: ${gotDose3.toFixed(1)}` },
        { id: 'dose4', label: `Dose 4: ${gotDose4.toFixed(1)}` },
        { id: 'drop2', label: `Drop: ${dropAt2.toFixed(1)}` },
        { id: 'drop3', label: `Drop: ${dropAt3.toFixed(1)}` },
        { id: 'drop4', label: `Drop: ${dropAt4.toFixed(1)}` },
        { id: 'freed', label: `Freed: ${totalFreed.toFixed(1)} doses` },
        { id: 'realloc', label: `Realloc: ${reallocatedStarts.toFixed(1)} children` }
      ],
      links: [
        { source: 'dose1', target: 'dose2', value: gotDose2 },
        { source: 'dose1', target: 'drop2', value: dropAt2 },
        { source: 'dose2', target: 'dose3', value: gotDose3 },
        { source: 'dose2', target: 'drop3', value: dropAt3 },
        { source: 'dose3', target: 'dose4', value: gotDose4 },
        { source: 'dose3', target: 'drop4', value: dropAt4 },
        { source: 'drop2', target: 'freed', value: freedAt2 },
        { source: 'drop3', target: 'freed', value: freedAt3 },
        { source: 'drop4', target: 'freed', value: freedAt4 },
        { source: 'freed', target: 'realloc', value: totalFreed }
      ]
    };
  }

  // ===== Public API =====
  return {
    loadData,
    getTotals,
    getCountryList,
    getAllCountries,
    getShipmentsSummary,
    getCoverageGap,
    getCosts,
    getEfficacy,
    getEfficacy3Dose,
    calculateShipmentImpact,
    calculateCohortImpact,
    seriesAdmin,
    seriesDelivered,
    seriesChildren,
    seriesImpact,

    // Forward-looking projections
    getVaccinationNeeds,
    getCostEffectiveness,
    getAllCountryMetrics,
    getDoseFlowData,

    // Completion rate scenarios
    setCompletionScenario,
    getCompletionRate,
    getCompletionScenario: () => currentCompletionScenario,
    getCompletionRates: () => config.completionRates,

    // Roll-out period configuration
    setRolloutMonths,
    getRolloutMonths: () => currentRolloutMonths,

    // Eligibility mode ('all' = every child; 'gavi' = Gavi 85% target)
    setEligibilityMode,
    getEligibilityMode: () => currentEligibilityMode,

    getChildRates,

    // Model internals (for debugging/visualization)
    getCascadeParams,
    getCascadeGenerations,
    calculateRampUpEfficacy,

    // Reallocation helpers
    getAvgDosesPerChild,
    isDelivered,
    getShipmentStatus,
    getShipmentDateLabel,

    // Derived calculations (formulas from the spreadsheet)
    getCasesPerMillion,
    getDeathsPerMillion,
    getEligiblePopulation,
    getDemographicData,
    getProjectionYears,
    getDemographicYear,
    getDefaultAnnualGrowthRate: () => DEFAULT_ANNUAL_GROWTH_RATE,

    // For debugging
    get shipments() { return shipments; },
    get countries() { return countries; },
    get config() { return config; },
    get isLoaded() { return dataLoaded; }
  };
})();

// Export for module usage
if (typeof module !== 'undefined' && module.exports) {
  module.exports = VaccineEngine;
}
