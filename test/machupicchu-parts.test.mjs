// Machu Picchu's parts (machupicchu treatment, 25 Dec 2026): bare water over a rock of its own, level ground nearer the road, the citadel's weight and places; the shared options off unless a route asks.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs'; import { gzipSync } from 'node:zlib';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';
const url = (p) => new URL(`../${p}`, import.meta.url), text = (p) => readFileSync(url(p), 'utf8'), S = JSON.parse(text('routes/scenes/machupicchu.json')), scenes = readdirSync(url('routes/scenes/')).filter((f) => /^[a-z0-9]+\.json$/.test(f) && f !== 'machupicchu.json');

test('the shared options are off unless a scene asks', () => {
  assert.ok(SCENE_FIELDS.groundMesh.keys.includes('coreM') && SCENE_FIELDS.linesideTrain.keys.includes('slope')); assert.equal(S.groundMesh.coreM, 8); assert.ok(S.stepFalls.some((f) => f.rock === false));
  for (const f of scenes) { const q = JSON.parse(text(`routes/scenes/${f}`)); assert.ok(q.groundMesh?.coreM === undefined, f); assert.ok(f === 'sleepyhollow.json' || f === 'nuwaraeliya.json' || f === 'rastro.json' || (q.linesideTrain?.slope === undefined || f === 'hardknott.json' || f === 'furka.json' || f === 'snaefell.json'), f); assert.ok(f === 'rastro.json' || q.ledgeRock?.minM === undefined, f); assert.ok(f === 'nuwaraeliya.json' || f === 'hardknott.json' || f === 'aoraki.json' || f === 'dynjandi.json' || f === 'vik.json' || f === 'transfagarasan.json' || f === 'transfagarasan.json' || f === 'transfagarasan.json' || ![].concat(q.stepFalls || []).some((w) => w.rock === false), f); }
});
test('every placed model of the route is in one of its kits, and what is new to download stays light', () => {
  const have = new Set(); let kb = 0; for (const k of S.kits) { const t = text(k); for (const a of Object.keys(JSON.parse(t).assets)) have.add(a); }
  for (const f of readdirSync(url('models/machupicchu/'))) kb += gzipSync(readFileSync(url(`models/machupicchu/${f}`))).length / 1024;
  const own = S.place.filter((p) => /^mp_/.test(p.asset)); assert.ok(own.length > 300); for (const p of own) assert.ok(have.has(p.asset), p.asset); assert.ok(kb < 2048, `${kb.toFixed(0)} kB`);
});
test('the citadel lies beyond the finish and the road runs on to it through the gate', () => {
  const gate = S.place.find((p) => p.asset === 'mp_puerta_ashlar'), end = S.road.zones.at(-1).toM; assert.ok(gate.atM < end - 250); assert.ok(S.sights.some((q) => q.name === 'The citadel')); assert.ok(S.raceDay.crowd.every((c) => c.toM < end - 40), 'the last metres are open to the view');
});
