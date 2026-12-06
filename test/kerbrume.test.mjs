// Long Valley · Kerbrume (user, 5 Dec 2026: "a town with cobblestone roads for a classic sprint"; Project doc
// claude/long-valley-kerbrume.md): the town's clearance from its ways, its rides and their sprint line, the pavé surface
// in the city data, and the ride's timing at the line (js/session.js _updateSprints).
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { Session } from '../js/session.js';

const ROOT = fileURLToPath(new URL('../', import.meta.url));
const read = (p) => JSON.parse(readFileSync(ROOT + p, 'utf8'));

test('Kerbrume: nothing the town places stands in a way (pieces, walls, gates, lamps, barriers, every house)', () => {
  const r = spawnSync('node', ['tools/longvalley/qc_kerbrume.mjs'], { cwd: ROOT, encoding: 'utf8' });
  // (the plain houses are read from the build's OSM cache; without it the check covers the placements only)
  assert.equal(r.status, 0, r.stdout + r.stderr);
});

test('Kerbrume: the three rides, the races four laps to the line, the line marked on each', () => {
  const G = read('routes/cities/longvalley.json');
  const P = Object.fromEntries(G.presets.map((p) => [p.id, p]));
  for (const id of ['lv-kerbrume-sprint', 'lv-kerbrume-classic', 'lv-kerbrume-circuit']) assert.ok(P[id], id);
  const sprint = P['lv-kerbrume-sprint'], circuit = P['lv-kerbrume-circuit'];
  assert.ok(Math.abs(sprint.lengthM - 25700) < 600, `the sprint is ${sprint.lengthM} m`);
  assert.ok(Math.abs(circuit.lengthM - 5330) < 150, `a lap is ${circuit.lengthM} m`);
  const atM = sprint.sprints[0].atM;
  assert.equal(atM.length, 5, 'the run-in and four laps cross the line five times');
  for (let k = 2; k < atM.length; k++) assert.ok(Math.abs(atM[k] - atM[k - 1] - circuit.lengthM) < 2, 'a lap apart');
  assert.ok(sprint.lengthM - atM[atM.length - 1] > 5 && sprint.lengthM - atM[atM.length - 1] < 40, 'the ride ends just past the line');
});

test('Kerbrume: the pavé lane is its own surface in the city data, the old town lanes narrow', () => {
  const C = read('routes/cities/longvalley-city.json');
  assert.ok(C.surfaces.includes('pave'));
  const code = C.surfaces.indexOf('pave');
  assert.ok(Object.values(C.edges).some((e) => (e.s || []).some((r) => r[2] === code)), 'some way carries the pavé');
  assert.ok(Object.values(C.edges).some((e) => e.w === 4.5) && Object.values(C.edges).some((e) => e.w === 5), 'the narrow lanes');
});

test('the session times the last 1 km and 300 m to a line, once per crossing, on a loop every lap', () => {
  const ev = [];
  const s = { mode: 'route', route: { sprints: [{ name: 'K', atM: [1500], lengths: [1000, 300] }], lapM: 2000, netRide: {}, netOpen: false },
    routeStart: 0, power: 300, log() {}, recorder: { active: false }, dispatchEvent: (e) => ev.push(e.detail), _updateSprints: Session.prototype._updateSprints };
  // 10 m/s for 400 s: 4000 m — the line at 1500 and 3500
  for (let t = 0; t < 4000; t++) { s.routeRidden = t * 1; s._updateSprints(.1); }
  assert.equal(ev.length, 2);
  for (const e of ev) {
    assert.equal(e.splits.length, 2);
    assert.ok(Math.abs(e.splits[0].s - 100) < .5, `1 km in ${e.splits[0].s} s`);
    assert.ok(Math.abs(e.splits[1].s - 30) < .5, `300 m in ${e.splits[1].s} s`);
    assert.ok(Math.abs(e.splits[0].w - 300) < 1);
  }
});
