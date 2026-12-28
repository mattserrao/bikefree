// The Transfăgărășan's own switches: off unless a scene asks, and what the ride promises is there. [transfagarasan treatment, 26 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';
import { ENGINE_ROUTES } from '../js/engine/routes.js';
import { kindOf } from '../js/engine/species.js';
const read = (f) => JSON.parse(readFileSync(new URL(`../${f}`, import.meta.url), 'utf8')), S = read('routes/scenes/transfagarasan.json');

test('cabinEveryM, a cloud that lifts and a plain flock: only where a scene asks', () => {
  for (const [f, k] of [['cables', 'cabinEveryM'], ['cloudVeil', 'liftM'], ['herdCrossing', 'flock'], ['herdSpots', 'flock'], ['cables', 'cabinLook'], ['groundMesh', 'wallFeet'], ['terraceWalls', 'vergeLowM']]) assert.ok(SCENE_FIELDS[f].keys.includes(k), `${f}.${k}`);
  for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url))) if (/^[a-z0-9]+\.json$/.test(f) && f !== 'jebeljais.json' && f !== 'nuwaraeliya.json' && f !== 'rastro.json' && f !== 'transfagarasan.json' && f !== 'capepoint.json' && f !== 'songkul.json' && f !== 'swartberg.json' && f !== 'crownrange.json' && f !== 'alpedhuez.json' && f !== 'tourmalet.json' && f !== 'angliru.json') { const q = read(`routes/scenes/${f}`); assert.ok(!q.cables?.cabinEveryM && !q.cables?.cabinLook && !(f !== 'bealach.json' && f !== 'hardknott.json' && f !== 'tremola.json' && q.groundMesh?.wallFeet) && ![].concat(q.terraceWalls || []).some((w) => w.vergeLowM) && !q.cloudVeil?.liftM && !(f !== 'bealach.json' && f !== 'merzouga.json' && [].concat(q.herdCrossing || [], q.herdSpots || []).some((h) => h.flock)), f); }
});
test('the lake lies in the ground, the finish looks at it', () => {
  assert.ok(S.stillLake.toM >= 30640); assert.ok(S.finishView.bearingDeg > 120 && S.finishView.bearingDeg < 220);
});
test('both tunnels are kept clear of the ground, and every tree is one the engine knows', () => {
  const R = ENGINE_ROUTES.transfagarasan, B = R.bore; for (const [a, b] of [[B.fromM, B.toM], B.second]) assert.ok(S.mountainRoad.tunnels.some((t) => t.fromM === a && t.toM === b));
  for (const k of Object.values(R.trees)) assert.equal(kindOf(k)[0], k);
});
test('the flock crosses where no wall stands, and no house reaches the lane', () => {
  for (const h of S.herdCrossing) assert.ok(!S.terraceWalls.some((w) => h.atM > w.fromM - 30 && h.atM < w.toM + 30));
  for (const q of S.roadKit.items) if (/^tf_(casa|poarta|sura|catun)/.test(q.asset)) assert.ok(q.lat >= 10.5, `${q.asset} ${q.atM}`);
});
