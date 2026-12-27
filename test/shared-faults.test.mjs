// The shared faults of the first thirty reviews (27 Dec 2026): what every route has without asking, and the mends that must not come back.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { settingsOf } from '../js/engine/defaults.js';
import { ENGINE_ROUTES } from '../js/engine/routes.js';
import { looksFor } from '../js/engine/place.js';
import { MAPS } from '../tools/segments/maps.mjs';
import { ANIMALS } from '../js/world/toolbox/life/figures/animals.js';
const src = (f) => readFileSync(new URL('../js/' + f, import.meta.url), 'utf8'), scene = (id) => JSON.parse(readFileSync(new URL(`../routes/scenes/${id}.json`, import.meta.url), 'utf8'));

test('every route has the soft edge, the seated land and the way past the finish; its own word goes first; a street from kerb to kerb has none of them', () => {
  const a = settingsOf('silverton', scene('silverton')); assert.equal(a.settle, true); assert.equal(a.seat, true); assert.equal(a.softVerge, 'fine'); assert.equal(a.roadPast, true); assert.equal(settingsOf('silverton', scene('silverton')).softVerge, 'fine');
  assert.equal(settingsOf('atlantic', scene('atlantic')).softVerge, true); assert.equal(settingsOf('atlantic', scene('atlantic')).roadPast, undefined, 'its own roadOn');
  const p = settingsOf('paris', scene('paris')); assert.equal(p.settle, true); assert.equal(p.softVerge, undefined); assert.equal(p.roadPast, undefined); assert.equal(settingsOf('cairo', scene('cairo')).roadPast, undefined, 'a stub cut short');
  assert.equal(settingsOf('nowhere').softVerge, 'fine'); const S = scene('iten'); assert.equal(settingsOf('iten', S), settingsOf('iten', S), 'the same object each time');
});
test('rain falls at the route\'s own hour: no low sun rises for it, no dusk turns to day', () => {
  for (const id of Object.keys(ENGINE_ROUTES)) { const own = ENGINE_ROUTES[id], L = looksFor(scene(id), own); if (!L.rain || own.rainLook || own.rideLight) continue;
    if (L.own.sun[0] < 17 || L.own.dusk > .25 || L.own.night) assert.equal(L.rain.sun[0], L.own.sun[0], id); if (L.own.dusk > .25) { assert.equal(L.rain.dusk, 1, id); assert.equal(L.rain.lamps, 1, id); } if (L.own.night) assert.equal(L.rain.night, L.own.night, id); assert.ok(L.rain.wet >= .8 && L.rain.storm >= .42, id); }
});
test('no climb begins under the word for its summit; Italy cheers without a party\'s name; one zebra', () => {
  for (const [id, m] of Object.entries(MAPS)) if (m.banner?.kom) assert.notEqual(m.banner.kom, m.banner.summit, id);
  assert.doesNotMatch(src('world/toolbox/life/race-boards.js'), /FORZA ITALIA/); assert.equal(ANIMALS.zebra, ANIMALS.plainszebra);
});
test('a sign looks at the coming rider, its posts behind it; a shadow starts at its foot', () => {
  assert.match(src('world/toolbox/roadside/boards.js'), /b\.front === false \? 1 : -1/); assert.match(src('world/toolbox/roadside/boards.js'), /const off = \.05 \* own/); assert.match(src('engine/world.js'), /sh\.bias = -\.00008 \* 3072 \/ L\.shadow/);
});
test('every finish view has a roll-out: with none it never came up (Alpe d\'Huez, 27 Dec 2026)', () => {
  for (const id of Object.keys(ENGINE_ROUTES)) { const f = scene(id).finishView; if (f) assert.ok((f.coastM ?? 45) >= 1, id); } assert.match(src('world/world.js'), /const c = Math\.max\(1, fv\.coastM/);
});
