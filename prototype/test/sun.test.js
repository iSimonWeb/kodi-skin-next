// node --test: the sunrise equation against published times.
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { PLACE, autoMode, sunTimes } from '../src/sun.js';

const TOLERANCE_MS = 3 * 60_000; // almanacs round, and refraction varies

function near(actual, expected) {
  const off = Math.abs(actual - new Date(expected));
  assert.ok(off <= TOLERANCE_MS, `${actual.toISOString()} is not within 3 min of ${expected}`);
}

test('Greenwich, late November', () => {
  const { rise, set } = sunTimes(new Date('2026-11-30T12:00:00Z'), PLACE);
  near(rise, '2026-11-30T07:42:00Z');
  near(set, '2026-11-30T15:55:00Z');
});

test('a far-east longitude takes the local day: Sydney at the solstice', () => {
  const sydney = { lat: -33.8688, lon: 151.2093 };
  const { rise, set } = sunTimes(new Date('2026-12-21T00:00:00Z'), sydney);
  near(rise, '2026-12-20T18:40:00Z');
  near(set, '2026-12-21T09:05:00Z');
});

test('Auto is light between sunrise and sunset', () => {
  assert.equal(autoMode(new Date('2026-11-30T12:00:00Z')).mode, 'light');
  assert.equal(autoMode(new Date('2026-11-30T20:00:00Z')).mode, 'dark');
});

test('a polar day has no sunrise or sunset', () => {
  const s = sunTimes(new Date('2026-06-21T12:00:00Z'), { lat: 80, lon: 0 });
  assert.deepEqual([s.rise, s.set, s.polar], [null, null, 'day']);
});
