// The parts made for Hell's Gate (25 Dec 2026): columnar rock, ground that steams, a stampede, wheel tracks in a dirt road.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { wallPath, wallShape } from '../js/world/toolbox/landscape/column-rock.js';
import { herdPath } from '../js/world/toolbox/life/stampede.js';
import { ENGINE_ROUTES } from '../js/engine/routes.js';
const S = JSON.parse(readFileSync(new URL('../routes/scenes/hellsgate.json', import.meta.url)));

test('a wall\'s line is walked in even steps and looks out of its rock, which lies on the walker\'s right', () => {
  const P = wallPath([[0, 0, 10], [100, 0, 30]], 1); assert.ok(Math.abs(P.at(-1).u - 100) < .5); const m = P[50]; assert.ok(Math.abs(m.h - 20) < 1); assert.ok(m.fz < -.99, 'walking east, the rock is south (+z), the way out north');
  for (let u = 0; u < 900; u += 7) { const w = wallShape(u, 5, 90); assert.ok(w.k > .3 && w.k < 1.15 && Math.abs(w.back) < 14); assert.deepEqual(w, wallShape(u, 5, 90)); }
});
test('nobody of the stampede is in the rider\'s lane', () => {
  for (const c of S.stampede) for (let s = c.fromM - 300; s < c.toM + 150; s += 3) { const h = herdPath(c, s), near = h.m - s - (c.longM ?? 46) / 2, half = (c.wideM ?? 13) / 2; if (Math.abs(h.lat) - half < 4.6) assert.ok(near > 34, `at ${s} the last of them is ${near.toFixed(0)} m ahead`); }
});
test('only Hell\'s Gate asks for them (a stampede: Cairo too, for its horsemen and its caravan; steam: the Erie Canal on a cold morning, Dynjandi for its hot pool; columns: Vík)', () => {
  for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((f) => /^[a-z0-9]+\.json$/.test(f) && f !== 'hellsgate.json')) assert.ok(!(f === 'songkul.json' ? /"columnRock"/ : f === 'vik.json' ? /"groundSteam"|"stampede"/ : f === 'nuwaraeliya.json' || f === 'rastro.json' || f === 'eriecanal.json' || f === 'iten.json' || f === 'dynjandi.json' || f === 'fuji.json' ? /"columnRock"|"stampede"/ : f === 'swartberg.json' || f === 'capepoint.json' || f === 'buttevalley.json' || f === 'dades.json' || f === 'cairo.json' ? /"columnRock"|"groundSteam"/ : f === 'teide.json' ? /"groundSteam"|"stampede"/ : /"columnRock"|"groundSteam"|"stampede"/).test(readFileSync(new URL(`../routes/scenes/${f}`, import.meta.url), 'utf8')), `${f}: name it here`);
  assert.deepEqual(Object.entries(ENGINE_ROUTES).filter(([, r]) => r.road?.ruts).map(([id]) => id), ['swartberg', 'songkul', 'hellsgate', 'buttevalley', 'sleepyhollow']);
});
test('Hell\'s Gate has its rock, its three great moments and no pipes', () => {
  assert.equal(S.columnRock.towers.length, 23); assert.ok(S.columnRock.stones.length > 100); assert.ok(S.columnRock.walls.length >= 11); for (const w of S.columnRock.walls) assert.ok(w.line.every((p) => p.length === 3 && p[2] >= 0));
  assert.ok(S.herdCrossing.some((h) => h.kind === 'giraffe')); assert.equal(S.groundSteam.bursts.length, 2); assert.ok(S.groundSteam.vents.length > 15); assert.ok(!/af_mvuke|af_kisima/.test(JSON.stringify(S.place))); assert.equal(S.paving.length, 0);
  assert.ok(S.place.length > 0, 'an empty list would hide every herd'); assert.ok(S.herdSpots.length >= 20);
});
