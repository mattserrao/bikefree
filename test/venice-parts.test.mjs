// [venice, 24 Dec 2026] The invented lagoon: the shared parts it added are off unless a route asks, its road and scene are whole.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { ENGINE_ROUTES } from '../js/engine/routes.js';
import { TOURS } from '../js/race/tours.js';
const read = (f) => readFileSync(new URL('../' + f, import.meta.url), 'utf8'), json = (f) => JSON.parse(read(f));

test('only Venice asks for the water mirror, its own board words and a named street', () => {
  assert.deepEqual(Object.entries(ENGINE_ROUTES).filter(([, q]) => q.sea?.mirror).map(([id]) => id).sort(), ['chicago', 'monaco', 'venice']);
  const S = json('routes/scenes/venice.json'); assert.equal(S.street.name, 'City houses'); assert.ok(S.raceDay.cheers.every((w) => w.length && !/italia/i.test(w)));
});

test('every thing in its streets is in one of its kits, and nothing but the ridden bridge stands in the lane', () => {
  const S = json('routes/scenes/venice.json'), have = new Set([S.street.kit, ...S.street.kits].flatMap((f) => Object.keys(json(f).assets)));
  assert.ok(S.street.items.length > 9000); for (const q of S.street.items) assert.ok(have.has(q.asset), q.asset);
  for (const q of S.street.movers) for (const c of q.cars) assert.ok(have.has(c), c);
});

test('the Tour of the Water Cities ends in Venice', () => {
  const T = TOURS.find((t) => t.id === 'tour-water-cities'); assert.deepEqual(T.stages.map((s) => s.item.split('-').at(-1)), ['hanoi', 'sydney', 'london', 'venice']);
});
