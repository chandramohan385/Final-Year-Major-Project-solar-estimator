import { getRegionalProfile } from './geo.js';

/**
 * Same model as calculate_potential() in backend/app/services/geo_engine.py, so the panel
 * can update while a roof corner is dragged or a setting changes.
 * solar_cases.json holds shared test cases that both versions must pass.
 */
const MODULE_AREA_M2 = 2;
const RESIDENTIAL_MAX_M2 = 250;
const LARGE_ROOF_USABLE_RATIO = 0.7;
const DEGRADATION = 0.007;
const USABLE_AREA_CURVE = [[0, 0], [40, 8], [80, 12], [120, 16], [250, 24], [1000, 700]];

const round = (value, digits) => {
  const f = 10 ** digits;
  return Math.round(value * f) / f;
};

export function usableAreaFor(totalArea) {
  const curve = USABLE_AREA_CURVE;
  if (totalArea >= curve[curve.length - 1][0]) return totalArea * LARGE_ROOF_USABLE_RATIO;
  for (let i = 1; i < curve.length; i++) {
    const [x0, y0] = curve[i - 1];
    const [x1, y1] = curve[i];
    if (totalArea <= x1) return y0 + ((y1 - y0) * (Math.max(totalArea, 0) - x0)) / (x1 - x0);
  }
  return 0;
}

export function pmSuryaGharSubsidy(capacityKw) {
  return round(Math.min(capacityKw, 2) * 30000 + Math.min(Math.max(capacityKw - 2, 0), 1) * 18000, 2);
}

/** settings.electricityRate and settings.costPerKwp are in INR and apply to Indian sites only. */
export function computeMetrics({ totalArea, lat, lng, ghi, settings }) {
  const profile = getRegionalProfile(lat, lng);
  const rate = profile.isIndia ? settings.electricityRate : profile.electricityRate;
  const unitCost = profile.isIndia ? settings.costPerKwp : profile.costPerKwp;

  const usable = usableAreaFor(totalArea);
  const panels = Math.max(1, Math.floor(usable / MODULE_AREA_M2 + 1e-9));
  const capacityKw = round(panels * MODULE_AREA_M2 * settings.panelEfficiency, 2);

  const isResidential = totalArea <= RESIDENTIAL_MAX_M2;
  const capex = round(capacityKw * unitCost, 2);
  let subsidy = 0;
  if (isResidential) subsidy = profile.isIndia ? pmSuryaGharSubsidy(capacityKw) : round(capex * 0.3, 2);
  const netCost = round(Math.max(capex - subsidy, 0), 2);

  const annualEnergy = capacityKw * ghi * settings.performanceRatio;
  const carbonTons = (annualEnergy * profile.co2Factor) / 1000;
  const annualSavings = annualEnergy * rate;
  let lifetimeSavings = 0;
  for (let yr = 0; yr < 25; yr++) lifetimeSavings += annualSavings * 0.92 * (1 - DEGRADATION) ** yr;

  return {
    total_area_m2: round(totalArea, 1),
    usable_area_m2: round(usable, 1),
    solar_irradiance_kwh_m2: ghi,
    annual_energy_kwh: round(annualEnergy, 1),
    carbon_offset_tons: round(carbonTons, 2),
    co2_factor_used: profile.co2Factor,
    state_applied: profile.gridName,
    currency_symbol: profile.currencySymbol,
    currency_code: profile.currencyCode,
    subsidy_name: profile.subsidyName,
    trees_equivalent: Math.round(carbonTons * 45),
    estimated_cost: capex,
    subsidy_amount: subsidy,
    net_cost: netCost,
    building_category: isResidential ? 'Residential House' : 'Commercial / Industrial Complex',
    annual_savings: round(annualSavings, 2),
    payback_years: round(netCost / Math.max(annualSavings, 1), 1),
    roi_percentage: round(((lifetimeSavings - netCost) / Math.max(netCost, 1)) * 100, 1),
    estimated_panels: panels,
    system_capacity_kw: capacityKw,
    electricity_rate: rate,
    cost_per_kwp: unitCost,
    panel_efficiency: settings.panelEfficiency,
    performance_ratio: settings.performanceRatio
  };
}
