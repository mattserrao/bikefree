// Tokyo after the shower: what the wet road mirrors, the gust through the cherries, no car among the race's people. [tokyo treatment, 24 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { signHue, signSource, shopSource, streetSources } from '../js/world/toolbox/city/wet-mirror.js';
import { PetalStorm } from '../js/world/toolbox/effects/petal-storm.js';

const scene = JSON.parse(readFileSync(new URL('../routes/scenes/tokyo.json', import.meta.url))), light = () => { const src = [], spots = []; return { src, spots, source: (...a) => src.push(a), spot: (...a) => spots.push(a) }; };

test('a sign throws the more colourful of its two hues', () => { const h = signHue(['#f5f2ea', '#a81f28']), n = parseInt(h.slice(1), 16); assert.ok((n >> 16) > ((n >> 8) & 255) * 1.6, h); });
test('signs, shops and lamps are mirrored only where a scene asks', () => {
  const L = light(), kit = { get: () => null, glow: { own: [9, '#ffffff', 1, 2] } }, list = [{ asset: 'lamp', x: 0, y: 0, z: 0 }, { asset: 'jihans', x: 1, y: 0, z: 0 }, { asset: 'own', x: 2, y: 0, z: 0 }, { asset: 'bench', x: 3, y: 0, z: 0 }];
  signSource(L, 0, ['#fff', '#000'], 0, 0, 0, 3); shopSource(L, 0, { L: 20 }, 0, '#fff'); assert.equal(streetSources(L, {}, { list, kit }), 0); assert.equal(L.src.length, 0);
  assert.equal(streetSources(L, { lamps: 1, things: 1 }, { list, kit }), 3); assert.equal(streetSources(light(), { lamps: 1, things: 1 }, { list, kit, live: true }), 2);
  const S = light(); shopSource(S, 1, { x: 0, z: 0, u: 21, w: 0, nx: 0, nz: 1, L: 21 }, 0, '#fff'); assert.equal(S.src.length, 3);
});
test('the gust rises, blows and dies away', () => { const s = new PetalStorm({ add() {} }, scene.petals.storm, { low: true }), { fromM: a, toM: b } = scene.petals.storm; assert.equal(s.strength(a - 1), 0); assert.equal(s.strength((a + b) / 2), 1); assert.equal(s.strength(b + 1), 0); assert.ok(s.strength(a + 20) < s.strength(a + 60)); });
test('no parked car or rank where the race has its barriers', () => { for (const z of scene.street.cars) for (const b of scene.raceDay.barriers) assert.ok(z.toM <= b.fromM || z.fromM >= b.toM, `${z.fromM}-${z.toM} in ${b.fromM}-${b.toM}`); });
