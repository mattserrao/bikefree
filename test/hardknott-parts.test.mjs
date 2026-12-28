// Hardknott's own parts (25 Dec 2026): the British walls and signs, the fell's plants and trees, the clear becks, slate walls, and what the route promises.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs';
import { BRITISH_KINDS, BRITISH_BARK, BRITISH_CROWNS } from '../js/engine/british-trees.js';
import { MORE_FELL } from '../js/engine/fell-plants.js';
import { planRoadKit } from '../js/world/toolbox/roadside/road-kit.js';
import { ENGINE_ROUTES } from '../js/engine/routes.js';
const read = (f) => JSON.parse(readFileSync(new URL(`../${f}`, import.meta.url), 'utf8')), S = read('routes/scenes/hardknott.json'), kit = read('models/britain/fellroad.json');

test('every British tree has a crown and a bark', () => { for (const [k, [crown]] of Object.entries(BRITISH_KINDS)) assert.ok(typeof crown === 'string' && crown.length > 2, k); for (const k of Object.keys(BRITISH_BARK)) assert.ok(BRITISH_CROWNS[k] || Object.values(BRITISH_KINDS).some(([c]) => c === k), k); });
test('the fell plants stand by name', () => assert.deepEqual(Object.keys(MORE_FELL).sort(), ['bracken', 'cottongrass', 'foxglove']));
test('a wall held at a height leans as it is told, others do not', () => { const at = { frameAt: () => ({ x: 0, z: 0, fx: 1, fz: 0 }), heightAt: () => 5, toLocal: () => ({ x: 1, z: 2 }) }, [a, b] = planRoadKit([{ asset: 'w', ll: [0, 0], yaw: 0, y: 7, lean: .16 }, { asset: 'w', atM: 0, side: 'left' }], at); assert.equal(a.lean, .16); assert.equal(a.y, 7); assert.ok(!('lean' in b) && b.y === 5); });
test('everything the road kit asks for is in the kit', () => { for (const q of S.roadKit.items) assert.ok(kit.assets[q.asset], q.asset); });
test('the ride: two stacks of hairpins, the gather in its valley, the fort, the becks', () => {
  assert.ok(S.herdRun.reduce((a, q) => a + (q.kind === 'collie' ? 0 : q.count), 0) >= 100); for (const q of S.herdRun) assert.ok(q.fromM === 13900 && q.toM === 15420);
  const names = S.sights.map((q) => q.name); for (const n of ['The Scafells', 'The fort', 'Hardknott']) assert.ok(names.includes(n), n); assert.ok(S.streams.every((q) => q.beck != null)); assert.equal(S.rockCuts.length, 11);
  assert.ok(!/camper/i.test(JSON.stringify(S.roadKit.items)) && S.homes.slate); assert.equal(ENGINE_ROUTES.hardknott.ground.fell.topM, 430); });
test('no other route has them unless it asks', () => { for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url))) if (/^[a-z]+\.json$/.test(f) && f !== 'hardknott.json' && f !== 'songkul.json' && f !== 'tourmalet.json' && f !== 'sleepyhollow.json') { const q = read(`routes/scenes/${f}`); assert.ok(!q.homes?.slate && !(f !== 'jebeljais.json' && f !== 'nuwaraeliya.json' && f !== 'lemmon.json' && f !== 'bealach.json' && f !== 'angliru.json' && f !== 'dalsnibba.json' && f !== 'crownrange.json' && f !== 'swartberg.json' && f !== 'rastro.json' && f !== 'dades.json' && f !== 'dynjandi.json' && f !== 'transfagarasan.json' && f !== 'transfagarasan.json' && f !== 'transfagarasan.json' && (q.streams || []).some?.((s) => s.beck != null)), f); } });
