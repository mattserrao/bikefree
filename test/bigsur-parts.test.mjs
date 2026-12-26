// The parts Big Sur brought (24 Dec 2026): the coast's own trees, metres that count on past the turn, a finish view for the way home, redwoods low down, grazed ground, bare lookouts. Off for every route that does not ask.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs';
import { ENGINE_ROUTES } from '../js/engine/routes.js'; import { kindOf } from '../js/engine/species.js'; import { rider, thereAndBack } from '../js/world/toolbox/core/ride-spot.js';
const scene = (id) => JSON.parse(readFileSync(new URL(`../routes/scenes/${id}.json`, import.meta.url))), S = scene('bigsur');

test('its trees: every name the route plants has a form', () => { for (const k of new Set(Object.values(ENGINE_ROUTES.bigsur.trees))) assert.ok(kindOf(k), k); });
test('the ride’s own metre only on a road ridden there and back', () => {
  rider.ride = 50300; assert.equal(thereAndBack({ turnS: 32990, total: 65975 }), 50300); assert.equal(thereAndBack({ turnS: 0, total: 65975 }), null); assert.equal(thereAndBack({ turnS: 32990, total: 65975, retrace: true }), null);
  rider.ride = null; assert.equal(thereAndBack({ turnS: 32990, total: 65975 }), null);
});
test('new switches: only this route has them', () => {
  for (const k of ['barePads']) assert.deepEqual(Object.entries(ENGINE_ROUTES).filter(([, r]) => r[k]).map(([id]) => id), ['bigsur']); assert.deepEqual(Object.entries(ENGINE_ROUTES).filter(([, r]) => r.under?.grazed).map(([id]) => id), ['bigsur']);
<<<<<<< HEAD
  const all = readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((f) => /^[a-z0-9]+\.json$/.test(f)).map((f) => f.slice(0, -5)); assert.deepEqual(all.filter((id) => { if (id === 'ninhbinh') return false; /* it asked for keepClear too (25 Dec) */ const s = scene(id); return (s.keepClear && id !== 'masca' && id !== 'teide') || s.finishView?.home || s.vegetation?.zones?.evergreen; }), ['bigsur', 'dynjandi', 'giants', 'haivan', 'kyoto']);
=======
  const all = readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((f) => /^[a-z0-9]+\.json$/.test(f)).map((f) => f.slice(0, -5)); assert.deepEqual(all.filter((id) => { if (id === 'ninhbinh') return false; /* it asked for keepClear too (25 Dec) */ const s = scene(id); return (s.keepClear && id !== 'masca') || s.finishView?.home || s.vegetation?.zones?.evergreen; }), ['bigsur', 'dynjandi', 'giants', 'haivan', 'kyoto', 'transfagarasan']);
>>>>>>> origin/main
});
test('the scene: redwoods have their pack, both finishes have a view, the fog lies in Bixby only on the way home, the lit inn takes over at dusk', () => {
  assert.ok(S.packs.includes('grove')); assert.ok(S.finishView.bearingDeg !== S.finishView.home.bearingDeg); assert.ok(S.cloudFall[0].path.length <= 10 && S.cloudFall[0].keys[0][0] > 32990);
  const inn = S.place.filter((q) => /^bs_highlands/.test(q.asset)); assert.equal(inn.length, 2); assert.equal(inn[0].rideM[1], inn[1].rideM[0]);
  const kit = JSON.parse(readFileSync(new URL('../models/bigsur/coast.json', import.meta.url))).assets; for (const q of S.place) assert.ok(kit[q.asset] || /_bridge$/.test(q.asset) || q.asset.startsWith('ca_'), q.asset); assert.ok(kit['bs_highlands_lit-glow'].triangles > 20);
  for (const g of S.glances) assert.ok(g.toM - g.fromM >= 2 * Math.min(g.easeM, 30), g.name);
});
