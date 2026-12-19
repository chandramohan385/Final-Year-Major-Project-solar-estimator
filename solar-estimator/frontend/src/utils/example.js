import { computeMetrics } from './solar.js';

/** A 115 m² house in Chilkur village, shown until the user has measured a roof */
export const EXAMPLE = computeMetrics({
  totalArea: 115.3,
  lat: 17.3502,
  lng: 78.2864,
  ghi: 1957.3,
  settings: { panelEfficiency: 0.2, performanceRatio: 0.75, electricityRate: 7.5, costPerKwp: 55000 }
});
