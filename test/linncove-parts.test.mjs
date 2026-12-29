// The parts Linn Cove Viaduct brought (24 Dec 2026): woods seen from across a valley, a fog bank that lies thicker on a stretch, October's trees, a hang glider. Off for every route that does not ask.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs';
import { mosaicUniforms, mosaicGround } from '../js/engine/crown-mosaic.js'; import { bankAt } from '../js/engine/fog-sky.js'; import { ENGINE_ROUTES } from '../js/engine/routes.js'; import { kindOf } from '../js/engine/species.js';
import { APPALACHIA_KINDS, APPALACHIA_BARK, APPALACHIA_CROWNS } from '../js/engine/appalachian-trees.js'; import { kitFileOf } from '../js/world/toolbox/life/map-life.js';

test('crowns on the far ground: nothing without the field, four colours with it', () => {
  assert.deepEqual(mosaicUniforms({}), {}); assert.deepEqual(mosaicGround({}), { key: '', pars: '', late: '' });
  const u = mosaicUniforms({ mosaic: { colors: ['#9a7030', '#25331f'] } }); assert.equal(u.uMosC.value.length, 4); assert.ok(u.uMosaic.value.z < u.uMosaic.value.w); assert.match(mosaicGround(u).late, /uMosC\[3\]/);
  assert.deepEqual(Object.entries(ENGINE_ROUTES).filter(([, r]) => r.ground?.mosaic).map(([id]) => id).sort(), ['linncove', 'machupicchu']);
});
test('a fog bank lies as before without "thick", and that many times as thick inside a stretch', () => {
  for (const s of [0, 900, 5000]) assert.equal(bankAt(s, { bank: 2, gaps: [[800, 1000]] }), bankAt(s, { bank: 2, gaps: [[800, 1000]], thick: [] }));
  const q = { bank: 1, thick: [[1000, 2000, 4]] }; assert.equal(bankAt(0, q), 1); assert.equal(bankAt(1500, q), 4); assert.ok(bankAt(920, q) > 1 && bankAt(920, q) < 4);
});
test('October’s trees: each has its form, its bark and a height; the route plants only names it knows', () => {
  for (const [n, [form, h, r, c]] of Object.entries(APPALACHIA_KINDS)) { assert.equal(kindOf(n)[0], n); assert.ok(h > 1 && r > 1 && c.length === 3, n); assert.ok(APPALACHIA_CROWNS[form] ? APPALACHIA_BARK[form] : ['birch', 'spire'].includes(form), `${n}: ${form}`); }
  for (const k of Object.values(ENGINE_ROUTES.linncove.trees)) assert.ok(APPALACHIA_KINDS[k], k);
});
test('the hang glider has its own small file, the boats keep theirs', () => {
  assert.equal(kitFileOf('mv_hangglider'), 'models/life/hangglider.json'); assert.equal(kitFileOf('mv_sail'), 'models/life/boats.json'); assert.equal(kitFileOf('mv_kite'), 'models/life/air.json');
  assert.ok(JSON.parse(readFileSync(new URL('../models/life/hangglider.json', import.meta.url))).assets['mv_hangglider-lod2']);
});
test('the ride: Thunder Hill to just past the viaduct, seen far, near and ridden, and the finish looks back at it', () => {
  const s = JSON.parse(readFileSync(new URL('../routes/scenes/linncove.json', import.meta.url))), v = s.bridges.find((b) => b.name === 'Linn Cove Viaduct'), g = s.glances.filter((q) => q.name === 'Linn Cove Viaduct');
  assert.ok(v.girder && v.toM - v.fromM > 370); assert.equal(g.length, 3); assert.ok(g.every((q) => q.toM < v.fromM + 5)); assert.equal(s.raceDay.finishM > v.toM && s.raceDay.finishM < v.toM + 200, true); assert.equal(s.road.markings, 'us'); assert.ok(s.road.zones.every((z) => z.edges === false));
});
test('kept grass along the road (pale.mown): the shaders of a route that does not ask stay as they were', async () => {
  const { paleUniforms, paleGround } = await import('../js/engine/pale-stone.js'); const a = paleUniforms({ pale: { floors: [[9000, '#75673a']] } }), b = paleUniforms({ pale: { floors: [[9000, '#75673a']], mown: [6, 9] } });
  assert.equal(a.uMown, undefined); assert.equal(paleGround(a).key, '-pale'); assert.doesNotMatch(paleGround(a).late + paleGround(a).verge + paleGround(a).pars, /mown/i);
  assert.equal(paleGround(b).key, '-pale-mown'); assert.match(paleGround(b).late, /mownS/); assert.match(paleGround(b).verge, /mownS/);
  for (const k of ['nameless', 'tarPads', 'oneShape']) assert.deepEqual(Object.entries(ENGINE_ROUTES).filter(([, r]) => r[k]).map(([id]) => id), k === 'oneShape' ? ['linncove', 'giants'] : k === 'tarPads' ? ['linncove', 'jebeljais', 'fuji'] : ['linncove', 'sleepyhollow']);
});
