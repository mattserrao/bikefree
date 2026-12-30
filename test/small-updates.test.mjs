// [small updates, 29 Dec 2026] the riders on the road at their own pace, the last second's watts, the numbers on the ride photo.
import { test } from 'node:test'; import assert from 'node:assert/strict';
import { Company, COMPANY } from '../js/world/toolbox/life/company.js'; import { lapsRidden, photoStats } from '../js/ride-photo.js'; import { stepSpeed } from '../js/physics.js'; import { makeRide } from '../tools/ride_feel_trace.mjs';

function ride(n, { share = .75, ftp = 250, secs = 1800, closed = true, total = 20000, grade = (m) => 3 * Math.sin(m / 700) } = {}) {
  const c = new Company(n, 0); let s = 0, v = 6; const near = new Set(), rel = new Map(), passed = new Set(); let clash = 0, apart = Infinity, met = 0;
  for (let i = 0; i < secs * 30; i++) {
    const dt = 1 / 30; v = Math.max(1, stepSpeed(v, share * ftp, grade(s), dt)); s += v * dt; if (closed) s %= total; else if (s > total) break;
    const l = c.step(dt, { s, total, closed, ftp, gradeAt: grade, push: stepSpeed });
    for (const r of l) { assert.ok(Number.isFinite(r.pos) && r.pos >= 0 && r.pos <= total && r.x >= -.96 && r.x <= 1.26, JSON.stringify(r)); let g = r.pos - s; if (closed) { if (g > total / 2) g -= total; if (g < -total / 2) g += total; }
      const was = rel.get(r.id); if (was != null && Math.sign(was) !== Math.sign(g) && Math.abs(g - was) < 5) passed.add(r.id); rel.set(r.id, g); if (Math.abs(g) < 40) near.add(r.id);
      if (Math.abs(g) < 1.6) { met++; apart = Math.min(apart, Math.abs(r.x)); } }
    for (let a = 0; a < c.list.length; a++) for (let b = a + 1; b < c.list.length; b++) { const p = c.list[a], q = c.list[b]; if (Math.abs(p.at - q.at) < 1.5 && Math.abs(p.x1 - q.x1) < .45) clash++; }
  }
  return { c, passed, near, clash, apart, met };
}
test('some stay with you, others pass or are caught, and nobody rides through anybody', () => {
  for (const n of [3, 4, 5, 7]) for (const share of [.45, .6, .75, 1]) {
    const r = ride(n, { share }); assert.ok(r.c.near.every((q) => Math.abs(q.at) < 60), 'with you'); assert.ok(r.passed.size >= 1, `${n} at ${share}: nobody passed`);
    assert.ok(r.met === 0 || r.apart > .5, `${n} at ${share}: rode through you, ${r.apart} m`); assert.ok(r.clash < 30, `${n} at ${share}: ${r.clash} frames inside each other`);
  }
});
test('they wait while the ride is paused; none before the start or past the end of a one-way road', () => {
  const c = new Company(5, 0), at = c.own.map((r) => r.at); for (let i = 0; i < 300; i++) assert.ok(c.step(1 / 30, { s: 0, total: 5000, running: false }).filter((r) => c.own.some((q) => q.id === r.id)).every((r) => r.speed === 0 && r.cadence === 0));
  assert.deepEqual(c.own.map((r) => r.at), at); c.own[0].at = -20; c.own[1].at = 6000; assert.equal(c.step(1 / 30, { s: 0, total: 5000, running: false }).length, 3); assert.ok(COMPANY.passX < COMPANY.midX[0] && COMPANY.sideX > COMPANY.midX[1]);
});
test('the watts on the screen are the last second\'s', async () => {
  const { session: s } = await makeRide({}); s._power3s = [[0, 100], [250, 100], [2000, 200], [2250, 300], [2500, 300], [2750, 300], [3000, 300]]; assert.equal(s.power1s, 300); s._power3s = []; assert.equal(s.power1s, 0);
});
test('the photo\'s numbers: distance, speed, power, and laps where the route is a lap', () => {
  const loop = { closed: true, total: 5000 }, sum = { avgSpeed: 10, avgPower: 187.4 };
  assert.equal(lapsRidden(loop, 10000), 2); assert.equal(lapsRidden(loop, 9990), 1); assert.equal(lapsRidden(loop, 10000, 200), 1); assert.equal(lapsRidden({ total: 5000 }, 5000), 0); assert.equal(lapsRidden({ closed: true, total: 5000, turnS: 2500 }, 5000), 0); assert.equal(lapsRidden(null, 5), 0);
  assert.deepEqual(photoStats(sum, { imperial: true, dist: '12.4', unit: 'mi', laps: 2 }), [['12.4', 'mi'], ['22.4', 'mph'], ['187', 'W'], ['2', 'laps']]); assert.equal(photoStats(sum, { dist: '20', unit: 'km' }).length, 3);
});
