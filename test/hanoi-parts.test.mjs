// [hanoi treatment, 23 Dec 2026] the Vietnamese city's fronts and boards, the lanterns afloat, and that no other route takes them unasked
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs';
import { TUBE_KINDS, TUBE_SHOPS, wideVn, uprightVn } from '../js/world/toolbox/city/tube-houses.js'; import { planLanterns } from '../js/world/toolbox/effects/water-lanterns.js';
const scene = (id) => JSON.parse(readFileSync(new URL(`../routes/scenes/${id}.json`, import.meta.url)));

test('every kind of house has its shops, and what stands behind it exists', () => {
  for (const [k, q] of Object.entries(TUBE_KINDS)) { assert.ok(TUBE_SHOPS[k]?.length, k); assert.ok(q.minM < q.maxM && q.walls.every((c) => /^#[0-9a-f]{6}$/.test(c))); if (q.back) assert.ok(TUBE_KINDS[q.back[0]]); assert.ok(TUBE_SHOPS[k].every((r) => r >= 0 && r < 13)); }
});
test('the boards: a trade and a name on each, none longer than fits', () => {
  const all = Array.from({ length: 104 }, (_, i) => wideVn(i)); assert.ok(all.every((t) => t.length > 4 && t.length < 20)); assert.ok(new Set(all).size > 70); for (let i = 0; i < 96; i++) assert.ok([...uprightVn(i)].length < 7);
});
test('lanterns float on their own side, within their reach, the same every time; fewer on Light', () => {
  const at = (s) => ({ x: s, z: 0, fx: 1, fz: 0 }), cfg = { zones: [{ fromM: 100, toM: 600, side: 'left', lat: [12, 80], per100: 20, y: 5 }] }, L = planLanterns(cfg, at);
  assert.equal(L.length, 100); assert.ok(L.every((q) => q.z <= -12 && q.z >= -80 && q.y === 5)); assert.deepEqual(L, planLanterns(cfg, at)); assert.equal(planLanterns(cfg, at, true).length, 50); assert.equal(planLanterns({}, at).length, 0);
});
test('Hanoi: nothing stands in the road but what hangs over it; other routes ask for none of this', () => {
  const S = scene('hanoi'), Z = S.avenue.stretches; for (const q of S.street.items) { const s = q.atM, z = Z.find((v) => s >= v.fromM && s < v.toM); if (/^(denlong|congcho|cauvuot)/.test(q.asset) || !z) continue; assert.ok(q.lat > (q.side === 'left' ? z.left : z.right), `${q.asset} at ${s}: ${q.lat} m`); }
  for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url))) if (/^[a-z]+\.json$/.test(f) && f !== 'hanoi.json') { const o = scene(f.slice(0, -5)); assert.ok(!o.waterLanterns || o.waterLanterns.zones, f); assert.ok(!JSON.stringify(o.cityBlocks?.zones || []).includes('"vn-') || o.cityBlocks.boards === 'vn', f); }
});
