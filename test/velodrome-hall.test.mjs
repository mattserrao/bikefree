// [velodrome treatment, 26 Dec 2026] The hall round the figure 8 (js/velodrome/ring.js) and the light that follows the session (js/velodrome/show.js).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { ringAt, barrierH, standBase, wallZ, roofY, underBridge, RING, TUNNEL, LOOP_X } from '../js/velodrome/ring.js';
import { showFor, easeShow, nextFlash, heatOf, FLASH, SHOW } from '../js/velodrome/show.js';
import { trackAt, surfaceAt, TRACK, LAP_M, BRIDGE_S } from '../js/velodrome/track.js';
import { PENS, inPen, PEN_PITCH } from '../js/velodrome/pens.js';
import { seats, LEVELS, NEAR_MAX, SLACK } from '../js/world/velodrome/crowd.js';
import { SCREENS } from '../js/world/velodrome/hall.js';
import { HEADS, TRUSSES, RIG } from '../js/world/velodrome/rig.js';
import { bandWords } from '../js/world/velodrome/band.js';
import { nextShot } from '../js/world/velodrome/director.js';
import { ROWS } from '../js/world/velodrome/crowd-cards.js';

test('the ring closes round the hall, always as far outside the track as it says', () => {
  for (const d of [RING.front, RING.wall]) { let p = { ...ringAt(0, d) }; for (let i = 1; i <= 2000; i++) { const q = { ...ringAt(i / 2000, d) }, t = trackAt(q.s); assert.ok(Math.hypot(q.x - p.x, q.z - p.z) < .8, `a gap at ${i}`); assert.ok(Math.abs(Math.hypot(q.x - t.x, q.z - t.z) - d) < .02); p = q; } }
});
test('nobody sits on the boards, and everyone is under the roof', () => {
  const S = seats(), track = []; for (let s = 0; s < LAP_M; s += 2) track.push(trackAt(s)); assert.ok(S.length > 18000);
  for (let i = 0; i < S.length; i += 7) { const p = S[i]; assert.ok(Math.abs(p.z) < wallZ(p.x) && p.y + 2 < roofY(p.x, p.z), `${p.zone} ${p.x} ${p.z}`); if (p.zone === 'gate') continue; const d = Math.min(...track.map((t) => Math.hypot(t.x - p.x, t.z - p.z))); assert.ok(d > TRACK.width / 2 + .4, `${p.zone}: ${d.toFixed(2)} m from the middle of the track`); }
});
test('the way under the bridge is clear: no fan in it, and head room', () => {
  assert.ok(TUNNEL.halfW > TRACK.width / 2 + .5 && TUNNEL.ceiling > 4 && TUNNEL.top < TRACK.bridgeH);
  for (const p of seats()) if (underBridge(p.x, p.z)) assert.ok(p.y > TUNNEL.ceiling, `${p.zone} at ${p.y}`);
});
test('the fans: each changes his level of detail by himself, and there is room for everyone in reach all round the lap', () => {
  for (const [q, L] of Object.entries(LEVELS)) { const S = seats({ low: q === 'low' }); assert.ok(L.every((m, i) => !i || m >= L[i - 1]) && L[0] === 0, q);
    for (let s = 0; s < LAP_M; s += 12) for (const d of [-3, 3]) { const c = surfaceAt(s, d, {}); for (const f of [0, 1]) { if (L[f + 1] <= L[f]) continue; const lo = Math.max(0, L[f] / 1.1 - SLACK), hi = L[f + 1] / .9 + SLACK; let n = 0; for (const p of S) { const e = Math.hypot(p.x - c.x, p.y - c.y - 2.2, p.z - c.z); if (e >= lo && e <= hi) n++; } assert.ok(n <= NEAR_MAX[f], `${q}, level ${f}, ${s} m: ${n}`); } } }
});
test('barriers: low towards the infield, full on the bridge; the first row looks over them', () => {
  assert.ok(barrierH(1, 240) < .7 && barrierH(-1, 240) > 1); assert.ok(barrierH(1, BRIDGE_S) > 1 && barrierH(-1, BRIDGE_S) > 1);
  for (let s = 0; s < LAP_M; s += 10) { const edge = Math.max(surfaceAt(s, 3.5, {}).y, surfaceAt(s, -3.5, {}).y) - trackAt(s).y; assert.ok(standBase(s) + 1.6 > edge + 1.05); }
});
test('the light: calm in the warm-up, down in the hard steps, the full show on the last lap; a change takes seconds', () => {
  assert.equal(showFor({}).mood, 'calm'); assert.equal(showFor({ workout: true, kind: 'erg Warm-up', share: 1.2 }).mood, 'calm');
  assert.equal(showFor({ workout: true, kind: 'erg', share: 1.05 }).mood, 'hard'); assert.equal(showFor({ workout: true, kind: 'erg', share: .7 }).mood, 'calm');
  assert.equal(showFor({ togo: 1 }).mood, 'last'); assert.equal(showFor({ togo: 3, event: true }).mood, 'steady'); assert.equal(showFor({ workout: true, test: true, share: 1 }).mood, 'test');
  const now = { ...SHOW.calm }; let t = 0, most = 0; while (now.gala < 1 && t < 60) { const g = now.gala; easeShow(now, showFor({ togo: 1 }), 1 / 60); most = Math.max(most, now.gala - g); t += 1 / 60; }
  assert.ok(t > 4 && t < 6, `${t} s`); assert.ok(most < .02); easeShow(now, SHOW.calm, 5); assert.ok(now.gala > .75, 'a long frame is no jump');
});
// [velodrome broadcast, 28 Dec 2026]
test('lap by lap the hall builds towards the last lap, never past it', () => {
  assert.equal(heatOf(10, 10), 0); assert.equal(heatOf(1, 10), 1); assert.equal(heatOf(null, null), 0); assert.equal(heatOf(1, 1), 0);
  let was = -1; for (let togo = 12; togo > 1; togo--) { const w = showFor({ togo, laps: 12, event: true }); assert.ok(w.gala >= was && w.gala < SHOW.last.gala && w.house >= SHOW.last.house); was = w.gala; } assert.equal(showFor({ workout: true, kind: 'erg', share: .7, togo: 3, laps: 12 }).gala, 0);
});
test('camera lights: last lap and records alone, never in a workout or when switched off, never more than three in a second', () => {
  assert.equal(nextFlash(showFor({ togo: 3 })), null); assert.equal(nextFlash(showFor({ togo: 1 }), { workout: true }), null); assert.equal(nextFlash(showFor({ togo: 1 }), { off: true }), null);
  for (const r of [0, .5, 1]) for (const cheer of [false, true]) { const g = nextFlash(showFor({ togo: 1 }), { cheer }, r); assert.ok(g >= FLASH.gapS && Math.floor(1 / g) + 1 <= FLASH.most, `${g} s`); assert.ok(g > FLASH.lastS * 2, 'never two together'); }
});
test('the pens inside the track: clear of the boards and of the warm-up lane', () => {
  const T = []; for (let s = 0; s < LAP_M; s += 1) T.push(trackAt(s)); for (const p of PENS) for (const r of [-p.w / 2, 0, p.w / 2]) for (const f of [0, -p.rows * PEN_PITCH]) { const [x, z] = inPen(p, r, f), d = Math.min(...T.map((t) => Math.hypot(t.x - x, t.z - z))); assert.ok(d > 11.6, `${d.toFixed(1)} m`); }
});
// [28 Dec 2026, the owner: "scoreboards clip into bleacher stands", "people transitioning from sitting to other positions is jarring"]
test('the great screens: clear of every fan with his arms up, of the roof, and of the riders below', () => {
  const S = seats(); for (const q of SCREENS) { const lo = q.y - q.h / 2 - .45, hi = q.y + q.h / 2 + .45; for (const p of S) { const x = p.x - q.x, z = p.z - q.z, across = Math.abs(x * q.nz - z * q.nx), off = Math.abs(x * q.nx + z * q.nz); if (across < q.w / 2 + .9 && off < 1.2) assert.ok(p.y + 2.35 < lo, `a fan at ${p.y.toFixed(1)} m, the screen from ${lo.toFixed(1)}`); }
    for (const e of [-1, 0, 1]) assert.ok(roofY(q.x + q.nz * e * q.w / 2, q.z - q.nx * e * q.w / 2) > hi + .4); for (let s = 0; s < LAP_M; s += 2) { const t = trackAt(s), x = t.x - q.x, z = t.z - q.z; if (Math.abs(x * q.nx + z * q.nz) < 1.5 && Math.abs(x * q.nz - z * q.nx) < q.w / 2) assert.ok(surfaceAt(s, TRACK.width / 2, {}).y + 3.2 < lo); } }
});
test('a fan far off gets up in small steps: no photograph is far from the one before', () => {
  const way = [0, 4, 5, 6, 7, 8, 12, 13, 14, 16]; for (let i = 1; i < way.length; i++) { const a = ROWS[way[i - 1]], b = ROWS[way[i]]; assert.ok(b[0] - a[0] <= .21 && b[1] - a[1] <= .26 && b[0] >= a[0] && b[1] >= a[1]); }
});
// [28 Dec 2026, "2, 3, 4, 5, 6, 7 on this branch please"]
test('the lighting rig: under the roof, over everyone, clear of the great screens and the giant bike', () => {
  const S = seats(); for (const T of TRUSSES) for (let a = T.from; a <= T.to; a += 2) { const x = T.px + T.ax * a, z = T.pz + T.az * a; assert.ok(roofY(x, z) > RIG.y + RIG.half + .3, `roof at ${a}`); for (const p of S) if (Math.hypot(p.x - x, p.z - z) < 1.6) assert.ok(p.y + 2.4 < RIG.headY - .6); for (const q of SCREENS) assert.ok(Math.hypot(x - q.x, z - q.z) > q.w / 2 + 2); }
  assert.ok(HEADS.length > 60 && HEADS.length < 130 && HEADS.filter((q) => q.beam).length < 56); assert.ok(RIG.ringR > 12);
});
test('the band of light: lap, clock, gap and best; a call takes all of it; a lap without a best has no gap', () => {
  const w = bandWords({ band: { lap: '3 TO GO', clock: '0:41.2', gapS: -.31, best: '1:22.9' } }).map((q) => q.slice(0, 2).join(' ').trim()); assert.deepEqual(w, ['LAP 3 TO GO', '0:41.2', 'GAP −0.3', 'BEST 1:22.9']);
  assert.equal(bandWords({ call: 'Last lap!', band: { lap: 'LAST' } }).length, 1); assert.ok(!bandWords({ band: { lap: '1', clock: '0:03.0', gapS: null, best: null } }).some((q) => q[0] === 'GAP'));
});
test('the television: never the same picture twice running, none from above under the bridge', () => {
  let last = null; for (let k = 0, s = 0; k < 400; k++, s = (s + 77) % LAP_M) { const q = nextShot(s, last, k); assert.notEqual(q, last); if (q === 'over') assert.ok(Math.min(Math.abs(s - BRIDGE_S), s, LAP_M - s) >= 95); last = q; }
});
