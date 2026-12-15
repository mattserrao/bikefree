// [1.5.0] The velodrome's laps, events and records (js/velodrome/laps.js) and its achievements (owner's plan:
// claude/velodrome2-plan-2026-12-14.md).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { LapTracker, TRACK_EVENTS, EVENT_BY_ID, better, fmtLap, eventPaceMps, steadySpeed } from '../js/velodrome/laps.js';
import { powerRequired } from '../js/physics.js';
import { generalStatus } from '../js/general-achievements.js';

test('laps: timed line to line, the first crossing only starts the clock, the splits kept for the ghost', () => {
  const L = new LapTracker(1000, 100), v = 10;
  const done = [];
  for (let t = 0; t <= 260; t += .25) { const d = L.update((50 + v * t) % 1000, t); if (d) done.push(d); }
  assert.equal(done.length, 2, 'two whole laps (the first crossing at 5 s)');
  assert.ok(Math.abs(done[0].s - 100) < .3 && Math.abs(done[1].s - 100) < .3);
  assert.equal(done[0].n, 1);
  const tr = done[0].track;
  assert.deepEqual(tr[0], [0, 0]); assert.equal(tr.at(-1)[1], 1000);
  assert.ok(tr.length > 150 && tr.every((p, i) => !i || p[0] >= tr[i - 1][0]));
  assert.deepEqual(L.inLap(260, (50 + v * 260) % 1000), { s: 55, m: 550 });
});

test('records: lower is better, except the Hour (further); lap times as m:ss.s', () => {
  assert.ok(better('lap', 84, 90) && !better('lap', 95, 90) && better('lap', 84, null));
  assert.ok(better('hour', 41000, 40000) && !better('hour', 39000, 40000));
  assert.ok(!better('kilo', 0, null) && !better('kilo', NaN, 70));
  assert.equal(fmtLap(84.62), '1:24.6'); assert.equal(fmtLap(38.5), '38.5 s');
});

test('the events: 4 km, 1 km and the Hour; the pacer lights run at your best, else the default', () => {
  assert.deepEqual(TRACK_EVENTS.map((e) => e.id), ['pursuit', 'kilo', 'hour']);
  assert.equal(EVENT_BY_ID.pursuit.distM, 4000); assert.equal(EVENT_BY_ID.kilo.distM, 1000); assert.equal(EVENT_BY_ID.hour.timeS, 3600);
  assert.equal(eventPaceMps(EVENT_BY_ID.pursuit, { s: 320 }), 12.5);
  assert.equal(eventPaceMps(EVENT_BY_ID.hour, { m: 36000 }), 10);
  assert.ok(Math.abs(eventPaceMps(EVENT_BY_ID.hour, null) - 30 / 3.6) < 1e-9);
});

test('a workout\'s target watts → the flat speed the pacer lights run at', () => {
  const v = steadySpeed(250, (x) => powerRequired(x, 0));
  assert.ok(Math.abs(powerRequired(v, 0) - 250) < 1, `${v} m/s`);
  assert.ok(v > 9 && v < 13);
  assert.equal(steadySpeed(0, (x) => x), 0);
});

test('the arena\'s achievements: laps, a lap under 1:30, each event, all three, 30 days in a row', () => {
  const doc = JSON.parse(readFileSync(new URL('../routes/general-achievements.json', import.meta.url), 'utf8'));
  const day = 864e5, rides = Array.from({ length: 30 }, (_, i) => ({ startedAt: Date.UTC(2026, 10, 1) + i * day, distanceM: 5000, place: 'velodrome' }));
  const st = (velo, r = []) => Object.fromEntries(generalStatus(doc, { rides: r, velo }).map((x) => [x.a.id, x]));
  const a = st({ laps: 120, bestLapS: 88, events: ['pursuit', 'kilo', 'hour'] }, rides);
  for (const id of ['general-velo-laps-100', 'general-velo-sub90', 'general-velo-pursuit', 'general-velo-kilo', 'general-velo-hour-done', 'general-velo-allround', 'general-velo-streak-30']) assert.ok(a[id]?.done, id);
  const b = st({ laps: 40, bestLapS: 95, events: ['kilo'] });
  assert.equal(b['general-velo-laps-100'].have, 40); assert.ok(!b['general-velo-sub90'].done); assert.equal(b['general-velo-allround'].have, 1);
  assert.ok(doc.achievements.every((x) => [100, 250, 500, 1000].includes(x.xp)));
});
