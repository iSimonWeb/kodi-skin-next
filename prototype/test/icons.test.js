// node --test: the prototype's codepoints match the glyphs the skin's fonts carry.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { ICONS, ICON_SIZES, iconSizeFor } from '../src/cards.js';

const listed = readFileSync(new URL('../../tools/brand/icons.txt', import.meta.url), 'utf8')
  .split('\n')
  .filter((line) => line.trim() && !line.startsWith('#'))
  .map((line) => line.trim().split(/\s+/));

test('ICONS matches tools/brand/icons.txt', () => {
  assert.deepEqual(ICONS, Object.fromEntries(listed.map(([name, hex]) => [name, parseInt(hex, 16)])));
});

test('an icon takes the allowed size nearest half its container', () => {
  assert.equal(iconSizeFor(72), 32); // 36 ties between 32 and 40: the smaller wins
  assert.equal(iconSizeFor(60), 32);
  assert.equal(iconSizeFor(80), 40);
  assert.equal(iconSizeFor(88), 40); // the OSD's play/pause
  assert.equal(iconSizeFor(400), 88);
  for (const d of [10, 50, 100, 200]) assert.ok(ICON_SIZES.includes(iconSizeFor(d)));
});
