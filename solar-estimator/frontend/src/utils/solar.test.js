import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { computeMetrics } from './solar.js';

const cases = JSON.parse(readFileSync(new URL('../../../solar_cases.json', import.meta.url), 'utf8'));

for (const { name, in: i, out } of cases) {
  test(`matches the backend: ${name}`, () => {
    const got = computeMetrics({
      totalArea: i.area, lat: i.lat, lng: i.lng, ghi: i.ghi,
      settings: { panelEfficiency: i.eff, performanceRatio: i.pr, electricityRate: i.rate, costPerKwp: i.cost }
    });
    for (const [key, want] of Object.entries(out)) {
      if (typeof want === 'string') assert.equal(got[key], want, key);
      else assert.ok(Math.abs(got[key] - want) < 0.051, `${key}: got ${got[key]}, want ${want}`);
    }
  });
}
