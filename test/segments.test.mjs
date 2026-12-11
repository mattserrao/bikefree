// Timed segments (js/segments.js, 11 Dec 2026): the detection on synthetic lines (a start across the line and round a
// junction's corner, the finish, the ride clock's pauses, leaving the line, turning back, a route plan's shortcut, a ride
// that starts part-way along, the other way round, a hairpin that comes back close), and on Long Valley's own segments
// ridden along its graph; the segments file itself.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { SegmentTracker, localFrame, prepareSegment, project, liveGap, fmtSegTime, fmtGap, segmentLabel, validateSegments } from '../js/segments.js';
import { decodeGraph } from '../js/graph.js';

const LAT0 = 44.3, LON0 = -3.5;
const F = localFrame(LAT0, LON0);
const ll = (x, y) => [LAT0 + y / (F.xy(LAT0 + 1, LON0).y), LON0 + x / (F.xy(LAT0, LON0 + 1).x)];
/** A segment along metre points [[x, y]…] (densified to ~10 m). */
function seg(id, pts, extra = {}) {
  const path = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const [ax, ay] = pts[i], [bx, by] = pts[i + 1], n = Math.max(1, Math.round(Math.hypot(bx - ax, by - ay) / 10));
    for (let k = 0; k < n; k++) path.push(ll(ax + (bx - ax) * k / n, ay + (by - ay) * k / n));
  }
  path.push(ll(...pts[pts.length - 1]));
  let L = 0; for (let i = 1; i < pts.length; i++) L += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
  return { id, name: id, kind: 'climb', map: 'test', start: path[0], end: path[path.length - 1], lengthM: L, avgGradePct: 5, path, ...extra };
}
/** Ride through metre points at `v` m/s in 0.25 s ticks; `pauseAt` (metres): the clock stops there for `pauseS`. */
function ride(tracker, pts, { v = 8, pauseAt = null, pauseS = 0, power = 200, dist0 = 0, t0 = 0 } = {}) {
  const ev = [];
  let d = dist0, t = t0, paused = false;
  for (let i = 0; i < pts.length - 1; i++) {
    const [ax, ay] = pts[i], [bx, by] = pts[i + 1], L = Math.hypot(bx - ax, by - ay);
    for (let u = 0; u < L; u += v * 0.25) {
      const [la, lo] = ll(ax + (bx - ax) * u / L, ay + (by - ay) * u / L);
      if (pauseAt != null && !paused && d >= pauseAt) {
        paused = true;
        // paused: the clock and the distance stand still for a while (ticks keep coming)
        for (let k = 0; k < pauseS * 4; k++) ev.push(...tracker.update({ lat: la, lon: lo, distM: d, timeS: t, power: 0 }));
      }
      ev.push(...tracker.update({ lat: la, lon: lo, distM: d, timeS: t, power }).map((e) => ({ ...e, d, t })));
      d += v * 0.25; t += 0.25;
    }
  }
  return { ev, d, t };
}
const types = (ev) => ev.map((e) => `${e.type}:${e.seg.id}${e.reason ? `:${e.reason}` : ''}`);

test('a straight segment: started across its start line, finished at its end, timed on the ride clock', () => {
  const S = seg('a', [[0, 0], [1000, 0]]);
  const tr = new SegmentTracker([S], { frame: F });
  const { ev } = ride(tr, [[-200, 3], [1300, 3]], { v: 10 });
  assert.deepEqual(types(ev), ['start:a', 'finish:a']);
  const fin = ev.find((e) => e.type === 'finish');
  assert.ok(Math.abs(fin.elapsedS - 100) < 0.6, `100 s at 10 m/s, got ${fin.elapsedS}`);
  assert.ok(Math.abs(fin.avgW - 200) < 5, `avg ${fin.avgW} W`);
});

test('a pause on the segment: the clock stops, so the time does too', () => {
  const S = seg('a', [[0, 0], [1000, 0]]);
  const tr = new SegmentTracker([S], { frame: F });
  const { ev } = ride(tr, [[-200, 0], [1300, 0]], { v: 10, pauseAt: 600, pauseS: 120 });
  const fin = ev.find((e) => e.type === 'finish');
  assert.ok(fin && Math.abs(fin.elapsedS - 100) < 0.6, `the 2 min pause isn't counted: ${fin?.elapsedS}`);
});

test('a start round a junction\'s corner (the rider comes along a road square to the segment)', () => {
  const S = seg('c', [[0, 0], [0, 800]]);   // north from (0, 0)
  const tr = new SegmentTracker([S], { frame: F });
  const { ev } = ride(tr, [[-300, 0], [0, 0], [0, 900]], { v: 8 });   // east along y = 0, then left up the segment
  assert.deepEqual(types(ev), ['start:c', 'finish:c']);
  const fin = ev.find((e) => e.type === 'finish');
  assert.ok(Math.abs(fin.elapsedS - 100) < 1.5, `800 m at 8 m/s: ${fin.elapsedS}`);
});

test('passing the start along the cross road (not turning onto the segment) starts nothing', () => {
  const S = seg('c', [[0, 0], [0, 800]]);
  const tr = new SegmentTracker([S], { frame: F });
  const { ev } = ride(tr, [[-300, 0], [400, 0]], { v: 8 });
  assert.deepEqual(types(ev), []);
});

test('leaving the line part-way: dropped (off); turning back: dropped (back)', () => {
  const S = seg('a', [[0, 0], [1000, 0]]);
  let tr = new SegmentTracker([S], { frame: F });
  let { ev } = ride(tr, [[-100, 0], [500, 0], [500, 400]]);
  assert.deepEqual(types(ev), ['start:a', 'abort:a:off']);
  tr = new SegmentTracker([S], { frame: F });
  ({ ev } = ride(tr, [[-100, 0], [500, 0], [300, 0]]));
  assert.deepEqual(types(ev), ['start:a', 'abort:a:back']);
});

test('a route plan\'s shortcut: the rider reappears further along the line than they rode — dropped', () => {
  const S = seg('a', [[0, 0], [1000, 0]]);
  const tr = new SegmentTracker([S], { frame: F });
  const ev = [];
  let d = 0, t = 0;
  const at = (x, y) => { const [lat, lon] = ll(x, y); ev.push(...tr.update({ lat, lon, distM: d, timeS: t })); };
  for (let x = -100; x <= 300; x += 2) { at(x, 0); d += 2; t += 0.25; }
  // (the plan jumps: 20 m ridden, 500 m further along the line)
  d += 20; t += 2.5; at(820, 0);
  for (let x = 822; x <= 1100; x += 2) { at(x, 0); d += 2; t += 0.25; }
  assert.deepEqual(types(ev), ['start:a', 'abort:a:off']);
});

test('a ride that starts part-way along, or rides the segment the other way, isn\'t timed', () => {
  const S = seg('a', [[0, 0], [1000, 0]]);
  let tr = new SegmentTracker([S], { frame: F });
  assert.deepEqual(types(ride(tr, [[300, 0], [1200, 0]]).ev), []);
  tr = new SegmentTracker([S], { frame: F });
  assert.deepEqual(types(ride(tr, [[1200, 0], [-200, 0]]).ev), []);
});

test('a ride that starts at the very foot: a standing start, timed', () => {
  const S = seg('a', [[0, 0], [1000, 0]]);
  const tr = new SegmentTracker([S], { frame: F });
  const { ev } = ride(tr, [[2, 0], [1100, 0]], { v: 10 });
  assert.deepEqual(types(ev), ['start:a', 'finish:a']);
});

test('a hairpin whose legs run 15 m apart: the window keeps the rider on their own leg', () => {
  // up 600 m, a tight hairpin, back down 15 m to the side: the second leg passes the first within the off limit
  const S = seg('h', [[0, 0], [0, 600], [15, 615], [30, 600], [30, 0]]);
  const tr = new SegmentTracker([S], { frame: F });
  const { ev } = ride(tr, [[0, -100], [0, 600], [15, 615], [30, 600], [30, -80]], { v: 6 });
  assert.deepEqual(types(ev), ['start:h', 'finish:h']);
  const fin = ev.find((e) => e.type === 'finish');
  assert.ok(Math.abs(fin.elapsedS - S.lengthM / 6) < 2, `${fin.elapsedS} vs ${S.lengthM / 6}`);
});

test('a new ride (the distance goes back): what was under way is dropped', () => {
  const S = seg('a', [[0, 0], [1000, 0]]);
  const tr = new SegmentTracker([S], { frame: F });
  const { ev } = ride(tr, [[-100, 0], [400, 0]]);
  assert.deepEqual(types(ev), ['start:a']);
  assert.equal(tr.active.length, 1);
  assert.ok(tr.active[0].frac > 0.3 && tr.active[0].frac < 0.45);
  const [lat, lon] = ll(-500, 0);
  assert.deepEqual(types(tr.update({ lat, lon, distM: 0, timeS: 0 })), ['abort:a:reset']);
  assert.equal(tr.active.length, 0);
});

test('project: the window keeps the nearest point within it', () => {
  const p = prepareSegment(seg('a', [[0, 0], [1000, 0]]), F);
  const q = F.xy(...ll(500, 10));
  assert.ok(Math.abs(project(p, q).s - 500) < 0.5);
  assert.ok(Math.abs(project(p, q).d - 10) < 0.5);
  assert.ok(Math.abs(project(p, q, 0, 300).s - 300) < 0.5);
  assert.ok(Math.abs(project(p, q, 0, 300).d - Math.hypot(200, 10)) < 1);
});

test('formatting: the banner\'s line, times and gaps', () => {
  assert.equal(segmentLabel({ kind: 'climb', name: 'Montée du Pic', lengthM: 5400, avgGradePct: 6.8 }), 'KOM · Montée du Pic · 5.4 km · 6.8 %');
  assert.equal(segmentLabel({ kind: 'sprint', name: 'Quai des Lanternes', lengthM: 600 }), 'Sprint · Quai des Lanternes · 600 m');
  assert.equal(fmtSegTime(75.25), '1:15.3');
  assert.equal(fmtSegTime(3725), '1:02:05');
  assert.equal(fmtGap(-4), '−0:04.0');
  assert.equal(fmtGap(12.5), '+0:12.5');
  assert.equal(liveGap({ elapsedS: 600 }, 0.5, 290), -10);
  assert.equal(liveGap(null, 0.5, 290), null);
});

// ---------- Long Valley's own ----------
const doc = JSON.parse(readFileSync(new URL('../routes/cities/longvalley-segments.json', import.meta.url), 'utf8'));
const G = decodeGraph(JSON.parse(readFileSync(new URL('../routes/cities/longvalley.json', import.meta.url), 'utf8')));

test('Long Valley\'s segments file: valid, the nine climbs and a few flat sprints', () => {
  assert.deepEqual(validateSegments(doc), []);
  const climbs = doc.segments.filter((s) => s.kind === 'climb').map((s) => s.name);
  for (const n of ['Route de la Forêt', 'Le Mur', 'Route des Vignes', 'Route de la Brume', 'Combe de Fer', 'Montée du Haut-Col', 'Montée du Pic', 'Montée du Cratère', 'Chemin du Moulin']) assert.ok(climbs.includes(n), n);
  const sprints = doc.segments.filter((s) => s.kind === 'sprint');
  assert.ok(sprints.length >= 3 && sprints.length <= 4);
  for (const s of sprints) { assert.ok(s.lengthM >= 300 && s.lengthM <= 820, `${s.name} ${s.lengthM}`); assert.ok(Math.abs(s.avgGradePct) < 1.5, s.name); }
  for (const s of doc.segments.filter((x) => x.kind === 'climb')) { assert.ok(s.eleEnd > s.eleStart, `${s.name} climbs`); assert.ok(s.avgGradePct > 1, s.name); }
  for (const s of doc.segments) for (const r of s.edges) assert.ok(G.byId.has(r.edge), `${s.id}: edge ${r.edge} in the graph`);
});

/** Ride a run of graph edges ('e53+') in 2.5 m steps at v m/s. */
function rideGraph(tracker, keys, v = 6) {
  const ev = [];
  let d = 0, t = 0;
  for (const k of keys) {
    const e = G.byId.get(k.slice(0, -1)), fwd = k.endsWith('+');
    for (let j = 0; j < e.n; j++) {
      const i0 = fwd ? j : e.n - j, i1 = fwd ? j + 1 : e.n - j - 1;
      for (let q = 0; q < 4; q++) {
        const f = q / 4;
        ev.push(...tracker.update({ lat: e.lat[i0] + (e.lat[i1] - e.lat[i0]) * f, lon: e.lon[i0] + (e.lon[i1] - e.lon[i0]) * f, distM: d, timeS: t, power: 250 }));
        d += 2.5; t += 2.5 / v;
      }
    }
  }
  return ev;
}

test('Long Valley: the Montée du Pic and Le Mur ridden up are timed; ridden down, nothing', () => {
  const tr = new SegmentTracker(doc.segments);
  const pic = doc.segments.find((s) => s.name === 'Montée du Pic'), mur = doc.segments.find((s) => s.name === 'Le Mur');
  let ev = rideGraph(tr, ['e52+', 'e53+', 'e57+']);
  assert.deepEqual(types(ev), [`start:${pic.id}`, `finish:${pic.id}`]);
  const fin = ev.find((e) => e.type === 'finish');
  assert.ok(Math.abs(fin.elapsedS - pic.lengthM / 6) < 6, `${fin.elapsedS.toFixed(1)} s vs ${(pic.lengthM / 6).toFixed(1)}`);
  const tr2 = new SegmentTracker(doc.segments);
  ev = rideGraph(tr2, ['e42+', 'e43+']);
  assert.ok(types(ev).includes(`finish:${mur.id}`), types(ev).join(' '));
  const tr3 = new SegmentTracker(doc.segments);
  assert.deepEqual(types(rideGraph(tr3, ['e57-', 'e53-', 'e52-'])), []);
});
