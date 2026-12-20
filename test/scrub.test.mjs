// The open ground past the verge: where plants, stones and tufts may stand, and that the relief tool leaves the road alone. [scenery, 20 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { SCRUB, planner, stonePlanner, tuftPlanner } from '../js/world/toolbox/landscape/scrub.js';
import { parseTerrainGrid } from '../js/terrain-grid.js';

const at = (o = {}) => ({ road: (x) => Math.abs(x), vegetationAt: () => ({ lc: 6, slope: .3, ...o.v }), heightAt: () => o.y ?? 500, cover: () => 0, wet: o.wet || (() => false), blocked: o.blocked || (() => false) });
const count = (f, x0 = -120, x1 = 120) => { let n = 0; for (let x = x0; x < x1; x += 1.7) for (let z = 0; z < 240; z += 1.7) if (f(x, z)) n++; return n; };
const cfg = { kinds: { gorse: 2, heather: 1 }, stones: 1, tufts: 1 };

test('plants, stones and tufts keep off the road, the fields, the water and the houses', () => {
  for (const make of [(a) => planner(cfg, a), (a) => stonePlanner(cfg, a, '#888888'), (a) => tuftPlanner(cfg, a)]) {
    assert.ok(count(make(at())) > 50, 'something grows on open ground');
    assert.equal(count(make(at()), -4.9, 4.9), 0, 'nothing on the road');
    assert.equal(count(make(at({ wet: () => true }))), 0); assert.equal(count(make(at({ blocked: () => true }))), 0);
    assert.ok(count(make(at({ v: { lc: 10 } }))) < count(make(at())) * .7, 'among houses only some tufts of the gardens');
  }
});
test('the kinds change with height, and stop where the scene says', () => {
  const high = planner({ kinds: { gorse: 1 }, high: { fromM: 1000, kinds: { alpenrose: 1 } } }, at({ y: 1600 })), seen = new Set(); count((x, z) => { const o = high(x, z); if (o) seen.add(o.cell); return o; });
  assert.deepEqual([...seen], [SCRUB.alpenrose[0]]); assert.equal(count(planner({ kinds: { gorse: 1 }, maxM: 1500 }, at({ y: 1600 }))), 0);
});
test('every scene names plants that exist, and a scene with relief has its grid cut to match', () => {
  for (const f of readdirSync('routes/scenes').filter((n) => /^[a-z0-9]+\.json$/.test(n))) {
    const S = JSON.parse(readFileSync(`routes/scenes/${f}`, 'utf8')); if (S.scrub) for (const k of [...Object.keys(S.scrub.kinds || {}), ...Object.keys(S.scrub.high?.kinds || {})]) assert.ok(SCRUB[k], `${f}: ${k}`);
    if (!S.relief) continue; const R = parseTerrainGrid(gunzipSync(readFileSync(S.terrainGridFile))).relief; assert.ok(R?.from, `${f}: run tools/relief.py`); for (const [k, v] of Object.entries(S.relief)) assert.deepEqual(R[k], v, `${f}: relief.${k} changed: run tools/relief.py`);
  }
});
