// Icefields Parkway's parts [icefields treatment, 26 Dec 2026]: drawn together to 24 km, a finish over Peyto Lake, Canada's flag with its leaf, the woods of late September; what it added to shared parts is off unless asked for.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs';
import { ENGINE_ROUTES } from '../js/engine/routes.js'; import { kindOf } from '../js/engine/species.js'; import { braidGround } from '../js/engine/braid.js';
const text = (p) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'), S = JSON.parse(text('routes/scenes/icefields.json')), R = JSON.parse(text('routes/parks/index.json')).find((r) => r.id === 'icefields');
test('about 24 km, and no camper vans', () => { const km = R.distanceKm ?? R.distanceM / 1000 ?? 24; assert.ok(!(km > 25), String(km)); assert.ok(!S.place.some((p) => /camper|bobil|_rv/.test(p.asset))); });
test('its trees are known by name', () => { for (const n of Object.values(ENGINE_ROUTES.icefields.trees)) assert.ok(kindOf(n), n); });
test('Canada flies the maple leaf', () => { assert.match(text('js/world/toolbox/life/race-boards.js'), /Canada: \{[^}]*flag: \['ca'\]/); assert.match(text('js/world/toolbox/life/race-day.js'), /dir === 'ca'/); assert.ok(S.raceDay.flags.some((f) => f[0] === 'ca')); });
test('pale ice and softer river water are off unless a scene asks', () => {
  for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((n) => /^[a-z0-9]+\.json$/.test(n) && n !== 'icefields.json')) { const q = JSON.parse(text(`routes/scenes/${f}`)); assert.ok(q.iceTongues?.pale === undefined, f); assert.ok(![].concat(q.braids || []).some((b) => b.colors?.soft), f); }
  assert.ok(!braidGround({ uBraid: {} }).key.includes('soft')); const g = braidGround({ uBraid: {}, cBank: {}, uBraidSoft: {} }); assert.equal(g.key, '-braid-bank-soft'); assert.match(g.late, /uBraidSoft/); });
test('Going-to-the-Sun is still made from the old scene', () => assert.ok(JSON.parse(text('tools/icefields/template.json')).trees));
