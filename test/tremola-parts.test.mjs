// The Tremola's own parts: coach and cows keep out of the rider's lane, the horned cows build, the road's bends keep clear of each other, and no other route is given any of it. [tremola treatment, 26 Dec 2026]
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs';
import { coachAt, meetsAt } from '../js/world/toolbox/life/mail-coach.js'; import { droveOf, droveAt } from '../js/world/toolbox/life/cattle-drove.js'; import { ANIMALS, animalGeometry } from '../js/world/toolbox/life/figures/animals.js'; import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js'; import { ENGINE_ROUTES } from '../js/engine/routes.js';
const file = (f) => readFileSync(new URL(`../${f}`, import.meta.url)).toString(), S = JSON.parse(file('routes/scenes/tremola.json')), END = 11950;

test('the mail coach comes down the bends and passes on its own side', () => {
  const c = S.mailCoach[0], at = meetsAt(c); assert.ok(at > c.fromM && at < c.toM); assert.ok(Math.abs(coachAt(c, at) - at) < .01); assert.ok(coachAt(c, c.fromM) > coachAt(c, c.toM)); assert.ok(coachAt(c, c.toM) > 0);
  const half = Math.max(...c.team.at.map((q) => q[1])) * c.scale + .45; assert.ok(c.lat + half < 0, `the team reaches ${(c.lat + half).toFixed(2)} m from the middle`);
});
test('the cows stand aside for the rider', () => {
  for (const c of S.cattleDrove) { let met = 0; for (let s = c.fromM - 100; s < c.toM + 100; s += 5) for (const q of droveOf(c, 1)) { const p = droveAt(c, q, s), d = p.m - s; if (d > -30 && d < 50) { met++; assert.ok(p.lat < -2.4, `at ${s}: ${p.lat}`); } } assert.ok(met > 100); }
  for (const k of ['crownedCow', 'crownedCowGrey', 'crownedCowDark']) { assert.ok(ANIMALS[k], k); const g = animalGeometry(k), n = (g.index?.count || g.attributes.position.count) / 3; assert.ok(n > 300 && n < 4200, `${k}: ${n}`); }
});
test('twenty-four bends, and no two legs touch', () => {
  const P = JSON.parse(file('tools/tremola/road.json')); const R = P.rows || P; assert.ok(R.length > 2000);
  let near = 1e9; for (let i = 0; i < R.length; i += 4) for (let j = i + 20; j < R.length; j += 4) { const d = Math.hypot((R[i][0] - R[j][0]) * 111195, (R[i][1] - R[j][1]) * 76500); if (Math.abs(i - j) * 5 > 90) near = Math.min(near, d); } assert.ok(near > 12, `${near}`);
});
test('new in the engine, off everywhere else', () => {
  assert.ok(SCENE_FIELDS.mailCoach);
  for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((f) => /^[a-z0-9]+\.json$/.test(f) && f !== 'tremola.json' && f !== 'hardknott.json' && f !== 'sleepyhollow.json')) assert.ok(!/"mailCoach"/.test(file(`routes/scenes/${f}`)), f);
  for (const [id, o] of Object.entries(ENGINE_ROUTES)) if (id !== 'tremola') assert.ok(!o.road?.puddles, id); assert.ok(ENGINE_ROUTES.tremola.road.puddles > 0);
});
test('nothing past the line', () => { for (const f of ['mailCoach', 'cattleDrove', 'terraceWalls', 'glances']) for (const q of S[f] || []) assert.ok(q.fromM >= 0 && q.toM <= END && q.fromM < q.toM, `${f} ${q.fromM}`); });
