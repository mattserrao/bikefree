// [velodrome treatment, 26 Dec 2026] The hall round the figure 8 (js/velodrome/ring.js) and the light that follows the session (js/velodrome/show.js).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { ringAt, barrierH, standBase, wallZ, roofY, underBridge, RING, TUNNEL, LOOP_X } from '../js/velodrome/ring.js';
import { showFor, easeShow, SHOW } from '../js/velodrome/show.js';
import { trackAt, surfaceAt, TRACK, LAP_M, BRIDGE_S } from '../js/velodrome/track.js';
import { seats, INNER, FOOT, foot, LEVELS, NEAR_MAX, SLACK } from '../js/world/velodrome/crowd.js';

test('the ring closes round the hall, always as far outside the track as it says', () => {
  for (const d of [RING.front, RING.wall]) { let p = { ...ringAt(0, d) }; for (let i = 1; i <= 2000; i++) { const q = { ...ringAt(i / 2000, d) }, t = trackAt(q.s); assert.ok(Math.hypot(q.x - p.x, q.z - p.z) < .8, `a gap at ${i}`); assert.ok(Math.abs(Math.hypot(q.x - t.x, q.z - t.z) - d) < .02); p = q; } }
});
test('nobody sits on the boards, and everyone is under the roof', () => {
  const S = seats(), track = []; for (let s = 0; s < LAP_M; s += 2) track.push(trackAt(s)); assert.ok(S.length > 18000);
  for (let i = 0; i < S.length; i += 7) { const p = S[i]; assert.ok(Math.abs(p.z) < wallZ(p.x) && p.y + 2 < roofY(p.x, p.z), `${p.zone} ${p.x} ${p.z}`); if (p.zone === 'gate') continue; const d = Math.min(...track.map((t) => Math.hypot(t.x - p.x, t.z - p.z))); assert.ok(d > TRACK.width / 2 + .4, `${p.zone}: ${d.toFixed(2)} m from the middle of the track`); }
});
test('the way under the bridge is clear: no fan, no step of the ramps in it, and head room', () => {
  assert.ok(TUNNEL.halfW > TRACK.width / 2 + .5 && TUNNEL.ceiling > 4 && TUNNEL.top < TRACK.bridgeH);
  for (const p of seats()) if (underBridge(p.x, p.z)) assert.ok(p.y > TUNNEL.ceiling, `${p.zone} at ${p.y}`);
  for (const e of [-1, 1]) for (let t = FOOT.from; t <= FOOT.to; t += 3) { const q = foot(e, t, FOOT.rows + 1); for (let s = LAP_M - 128; s < LAP_M + 128; s += 2) { const c = trackAt(s); assert.ok(Math.hypot(c.x - q.x, c.z - q.z) > TRACK.width / 2 + .5); } }
  assert.ok(INNER.r1 < TRACK.R - 20 && LOOP_X > INNER.r1);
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
