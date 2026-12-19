import test from 'node:test';
import assert from 'node:assert/strict';
import { clock, powerAt, skyAt, sunDirection } from './sun.js';

test('rises in the east, sets in the west, and is highest at noon', () => {
  assert.ok(sunDirection(17.4, 7)[0] > 0.9);
  assert.ok(sunDirection(17.4, 17)[0] < -0.9);
  assert.ok(sunDirection(17.4, 12)[1] > sunDirection(17.4, 10)[1]);
});

test('stands south of Hyderabad and north of Sydney at noon', () => {
  assert.ok(sunDirection(17.4, 12)[2] < 0);
  assert.ok(sunDirection(-33.9, 12)[2] > 0);
});

test('a whole day adds up to a 365th of the year', () => {
  let kwh = 0;
  for (let h = 6; h < 18; h += 0.01) kwh += powerAt(4110, h) * 0.01;
  assert.ok(Math.abs(kwh - 4110 / 365) < 0.01);
});

test('formats the time and always has a sky colour', () => {
  assert.equal(clock(6), '6:00 am');
  assert.equal(clock(12.5), '12:30 pm');
  assert.equal(clock(11.999), '12:00 pm');
  for (let h = 6; h <= 18; h += 0.25) assert.match(skyAt(h), /^rgb\(\d+ \d+ \d+\)$/);
});
