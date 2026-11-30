// node --test: the helper's accent.py agrees with accent.js, presets and variants.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { test } from 'node:test';
import { PRESETS, ROOM, accentFor } from '../src/accent.js';

const helper = fileURLToPath(new URL('../../script.next.helper', import.meta.url));
// Presets plus custom picks at the edges: greys, primaries, a mid blue.
const CUSTOM = ['#123456', '#FFFFFF', '#000000', '#808080', '#FF0000', '#00FF00', '#0000FF', '#ABCDEF'];

function python(code) {
  return execFileSync('python3', ['-c', code], { cwd: helper, encoding: 'utf8' });
}

test('accent.py carries the same presets, names and room colours', () => {
  const py = JSON.parse(
    python('import json; from resources.lib import accent; print(json.dumps([accent.PRESETS, accent.ROOM, accent.DEFAULT, accent.NAMES]))'),
  );
  assert.deepEqual(py[0], Object.fromEntries(PRESETS.map((p) => [p.id, p.hex.slice(1)])));
  assert.deepEqual(py[1], Object.fromEntries(Object.entries(ROOM).map(([m, hex]) => [m, hex.slice(1)])));
  assert.equal(py[2], PRESETS[0].id);
  assert.deepEqual(py[3], Object.fromEntries(PRESETS.map((p) => [p.id, p.name])));
});

test("accent.py's variants match accentFor in both modes", () => {
  const hexes = [...PRESETS.map((p) => p.hex), ...CUSTOM];
  const py = JSON.parse(
    python(
      `import json; from resources.lib import accent
hexes = ${JSON.stringify(hexes.map((h) => h.slice(1)))}
print(json.dumps([[accent.variant(h, m) for m in ("dark", "light")] for h in hexes]))`,
    ),
  );
  hexes.forEach((hex, i) => {
    assert.deepEqual(py[i], ['dark', 'light'].map((m) => accentFor(hex, m).slice(1)), hex);
  });
});
