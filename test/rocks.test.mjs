// The shared rock (materials/rock.js, landscape/crags.js, tools/rocks.py). [shared rocks, 19 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { ROCK_KINDS } from '../js/world/toolbox/materials/rock.js';
import { planCrags } from '../js/world/toolbox/landscape/crags.js';

const at = (p) => new URL(`../${p}`, import.meta.url);
test('every kind has its picture, every family its four stones', () => {
  const R = JSON.parse(readFileSync(at('models/rocks/rocks.json'))).assets;
  for (const [k, f] of Object.entries(ROCK_KINDS)) { assert.ok(existsSync(at(`models/rocks/rock-${k}.webp`)), k); assert.equal(Object.keys(R).filter((n) => n.startsWith(`${f}_`)).length, 4, f); }
});
test('every scene names a kind that exists', () => {
  let n = 0; for (const f of readdirSync(at('routes/scenes')).filter((q) => q.endsWith('.json') && !/far|places/.test(q))) { const r = JSON.parse(readFileSync(at(`routes/scenes/${f}`))).rocks; if (r) { n++; assert.ok(ROCK_KINDS[r.kind], `${f}: ${r.kind}`); } }
  assert.ok(n >= 50, `${n} scenes`);
});
test('the stones stay off the road, out of houses and off level ground', () => {
  const index = { nearest: (x, z, r) => Math.abs(z) < r ? { d: Math.abs(z), i: Math.round(x / 10) } : null };   // (a straight road along x)
  const heightAt = (x, z) => z > 9 ? (z - 9) * 1.1 : z < -9 ? (z + 9) * .02 : 0, frameAt = (s) => ({ x: s, y: 0, z: 0, fx: 1, fz: 0 }), house = { x: 1000, z: 24, r: 12 };
  const L = planCrags({ kind: 'granite', crags: 1 }, { end: 2000, index, frameAt, heightAt, solid: [house] });
  assert.ok(L.length > 30 && L.length < 1200, `${L.length} stones`); for (const q of L) { assert.ok(Math.abs(q.z) > 6, `${q.asset} at ${q.z.toFixed(1)} m`); assert.ok(Math.hypot(q.x - house.x, q.z - house.z) > 9); assert.ok(q.z > 0, 'on the level side'); }
  assert.equal(planCrags({ kind: 'granite', crags: 0 }, { end: 2000, index, frameAt, heightAt }).length, 0);
});
