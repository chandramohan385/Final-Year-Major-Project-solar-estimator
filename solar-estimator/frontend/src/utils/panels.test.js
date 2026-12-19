import test from 'node:test';
import assert from 'node:assert/strict';
import { layoutPanels } from './panels.js';
import { calculateGeodesicArea } from './geo.js';

const LAT = 17.385;
const LNG = 78.4867;
// Corners in metres, turned by `deg`, as a closed lng/lat ring
const roof = (corners, deg = 0) => {
  const a = (deg * Math.PI) / 180;
  const ring = corners.map(([x, y]) => [
    LNG + (x * Math.cos(a) - y * Math.sin(a)) / 106260,
    LAT + (x * Math.sin(a) + y * Math.cos(a)) / 110660
  ]);
  return [...ring, ring[0]];
};
const L_SHAPE = [[0, 0], [12, 0], [12, 5], [5, 5], [5, 12], [0, 12]];

test('draws exactly the number asked for when they fit', () => {
  for (const deg of [0, 17, 90]) assert.equal(layoutPanels(roof(L_SHAPE, deg), 12).length, 12);
});

test('every panel is 2 m² in real size', () => {
  for (const p of layoutPanels(roof(L_SHAPE, 17), 20)) {
    assert.ok(Math.abs(calculateGeodesicArea([...p, p[0]], LAT) - 2) < 0.11);
  }
});

test('fills a plain roof well and never overfills it', () => {
  const n = layoutPanels(roof([[0, 0], [20, 0], [20, 10], [0, 10]], 30), 1000).length;
  assert.ok(n >= 80 && n <= 100, String(n));
});

test('keeps out of the missing corner of an L-shaped roof', () => {
  for (const p of layoutPanels(roof(L_SHAPE), 1000)) {
    for (const [lng, lat] of p) {
      assert.ok(!((lng - LNG) * 106260 > 5.05 && (lat - LAT) * 110660 > 5.05));
    }
  }
});

test('handles roofs too small for a panel', () => {
  assert.deepEqual(layoutPanels(roof([[0, 0], [1, 0], [1, 1]]), 5), []);
});
