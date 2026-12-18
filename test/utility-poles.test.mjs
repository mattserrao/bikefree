// Power lines (route polish 1, 17 Dec 2026): no wire without a pole; a line stands by houses and fields, not in wild country.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { POLE_STYLES, poleStyle, poleGeometry, livedPoles } from '../js/world/toolbox/structures/utility-poles.js';

test('every scene with a power line has a pole, as tall as its wires', () => {
  const dir = new URL('../routes/scenes/', import.meta.url); let n = 0;
  for (const f of readdirSync(dir).filter((x) => x.endsWith('.json'))) {
    const c = JSON.parse(readFileSync(new URL(f, dir))); if (!c.poles) continue;
    n++; if (c.poles.style) assert.ok(POLE_STYLES[c.poles.style], `${f}: poles.style "${c.poles.style}"`);
    assert.ok(POLE_STYLES[poleStyle(c)], f);
  }
  assert.ok(n > 20, `${n} scenes with poles`);
  for (const [k, S] of Object.entries(POLE_STYLES)) { const g = poleGeometry(k); g.computeBoundingBox(); assert.ok(g.boundingBox.max.y >= S.wireY - .1, `${k}: wires above the pole`); }
});

test('a line keeps to houses and fields: short breaks bridged, strays left out', () => {
  const line = Array.from({ length: 60 }, (_, i) => ({ x: i * 45, z: 0 }));
  const houses = [{ x: 0, z: 40 }, { x: 270, z: 40 }, { x: 540, z: 40 }];
  const keep = livedPoles(line, { buildings: houses });
  assert.ok(keep.slice(0, 15).every(Boolean), 'the village keeps its line'); assert.ok(keep.slice(16).every((k) => !k), 'the wild country has none');
  assert.ok(livedPoles(line, { buildings: [], fieldAt: (x) => x > 1000 }).slice(23).every(Boolean), 'farmland keeps it');
  assert.ok(!livedPoles(line, { buildings: [{ x: 1300, z: 140 }], houseM: 145 }).some(Boolean), 'one or two poles alone are left out');
  const holed = line.map((p, i) => i === 3 ? null : p); assert.equal(livedPoles(holed, { buildings: houses })[3], false, 'a place already ruled out stays empty');
});
