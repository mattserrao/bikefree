// [olympus treatment, 26 Dec 2026] the parts Mount Olympus brought: lightning, the winged horse, the storm kit; and what must not change on its route.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { branches, pulse } from '../js/world/toolbox/effects/sky-bolt.js';
import { flightAt, gaitAt } from '../js/world/toolbox/life/winged-horse.js';
import { wing, HELD, THROW } from '../js/world/rider-storm.js';
import { KIT_ITEMS, resolveKit, unlockedKit, kitFacts } from '../js/kit/catalog.js';
import { onePars, oneKey } from '../js/engine/one-road.js';

const read = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'));

test('a bolt runs from the cloud to its place, and its light is one gentle pulse', () => {
  let q = 7; const rand = () => (q = (q * 16807) % 2147483647) / 2147483647, B = branches(400, 80, rand);
  assert.equal(B.length, 8); assert.deepEqual(B[0][0].at(-1), [0, 0, 0]); assert.equal(B[0][0][0][1], 400); assert.ok(B.flat(3).every(Number.isFinite));
  let up = 0, was = 0; for (let t = 0; t < 1.6; t += .01) { const f = pulse(t).flash; if (f > was + 1e-6 && was <= up) up = f; else assert.ok(f <= was + 1e-6 || was === up, 'it does not brighten twice'); was = f; }
  assert.equal(pulse(-1).bolt, 0); assert.equal(pulse(2).flash, 0);
});

test('the winged horse is there between its keys only, and keeps out of the lane', () => {
  const K = read('routes/scenes/olympus.json').wingedHorse.keys;
  assert.equal(flightAt(K, K[0][0] - 1), null); assert.equal(flightAt(K, K.at(-1)[0] + 1), null);
  for (let s = K[0][0]; s <= K.at(-1)[0]; s += 5) { const [, right, up] = flightAt(K, s); assert.ok(Math.abs(right) > 8 || up > 20, `${s} m`); }
  assert.ok(Object.values(gaitAt(3.3)).flat(3).every(Number.isFinite));
});

test('the Zeus set comes whole, with one ride to the palace, and nothing else earns it', () => {
  const set = KIT_ITEMS.filter((i) => i.unlock.some((u) => u.ids?.includes('olympus-palace'))).map((i) => i.id);
  assert.equal(set.length, 11); assert.ok(set.includes('emote-thunder'));
  const facts = kitFacts({ achievements: [{ id: 'olympus-palace' }] }), before = kitFacts({ achievements: [{ id: 'olympus-stage' }] });
  assert.ok(set.every((id) => !unlockedKit(before).has(id)), 'a finish at Prionia, before the last climb was built, does not');
  assert.equal(typeof facts, 'object');
  const k = resolveKit({ jersey: 'jersey-zeus', shorts: 'shorts-zeus', wheels: 'wheels-zeus', helmet: 'helmet-zeus' }); assert.deepEqual(k.storm, { shorts: true, sparks: true, wings: true }); assert.equal(resolveKit({}).storm, undefined);
  for (const s of [-1, 1]) { const w = wing(s); assert.equal(w.pos.length, w.col.length); assert.ok(w.pos.every((v, i) => i % 3 || v * s > -.03), 'each wing on its own side'); assert.ok(Math.max(...w.idx) < w.pos.length / 3); }
  assert.equal(HELD.length, 2); assert.ok(THROW.hold < THROW.at && THROW.at < THROW.strike);
});

test('what was earned on Olympus stays: the ids and the three old climbs as they were', () => {
  const S = read('routes/cities/olympus-segments.json').segments, A = read('routes/cities/olympus-achievements.json').achievements.map((a) => a.id);
  for (const [id, from, to] of [['mount-olympus', 710, 13250], ['the-upper-loops', 7820, 13300], ['prionia', 16220, 17830]]) assert.deepEqual(S.find((s) => s.id === `olympus-climb-${id}`).route, { fromM: from, toM: to });
  for (const id of ['pantheon', 'loops', 'anavasi', 'anavasi-60', 'stage', 'first-kom', 'all-koms', 'ride-17', 'total-100', 'total-500', 'palace']) assert.ok(A.includes(`olympus-${id}`), id);
});

test('ashlar has a shader of its own, and a road that asks for nothing keeps its text', () => {
  const m = { road: { marble: 1 } }, a = { road: { marble: 1, ashlar: 900 } }; assert.notEqual(oneKey(m), oneKey(a)); assert.ok(onePars(a).includes('900.0')); assert.ok(!onePars(m).includes('900.0'));
});
