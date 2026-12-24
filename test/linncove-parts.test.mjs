// The parts Linn Cove Viaduct brought (24 Dec 2026): woods seen from across a valley, a fog bank that lies thicker on a stretch, October's trees, a hang glider. Off for every route that does not ask.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs';
import { crownUniforms, crownGround } from '../js/engine/crown-mosaic.js'; import { bankAt } from '../js/engine/fog-sky.js'; import { ENGINE_ROUTES } from '../js/engine/routes.js'; import { kindOf } from '../js/engine/species.js';
import { APPALACHIA_KINDS, APPALACHIA_BARK, APPALACHIA_CROWNS } from '../js/engine/appalachian-trees.js'; import { kitFileOf } from '../js/world/toolbox/life/map-life.js';

test('crowns on the far ground: nothing without the field, four colours with it', () => {
  assert.deepEqual(crownUniforms({}), {}); assert.deepEqual(crownGround({}), { key: '', pars: '', late: '' });
  const u = crownUniforms({ crowns: { colors: ['#9a7030', '#25331f'] } }); assert.equal(u.uCrC.value.length, 4); assert.ok(u.uCrown.value.z < u.uCrown.value.w); assert.match(crownGround(u).late, /uCrC\[3\]/);
  assert.deepEqual(Object.entries(ENGINE_ROUTES).filter(([, r]) => r.ground?.crowns).map(([id]) => id), ['linncove']);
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
  assert.ok(v.girder && v.toM - v.fromM > 370); assert.equal(g.length, 2); assert.ok(g.every((q) => q.toM < v.fromM)); assert.equal(s.raceDay.finishM > v.toM && s.raceDay.finishM < v.toM + 200, true); assert.equal(s.road.markings, 'us'); assert.ok(s.road.zones.every((z) => z.edges === false));
});
