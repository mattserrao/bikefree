// The Horseman of Sleepy Hollow (js/world/toolbox/life/pursuer.js): fair to every rider, never in his way, never a jump. [sleepy hollow, 28 Dec 2026]
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { workOf, placeAt, think, strideOf, footAt } from '../js/world/toolbox/life/pursuer.js';
const cfg = JSON.parse(fs.readFileSync(new URL('../routes/scenes/sleepyhollow.json', import.meta.url))).pursuer, K = cfg.keys, h = 1 / 30, LANE = .22 * 7;
const ride = (kmh, share, { others = 0, stopAt = null, ftp = 250 } = {}) => { const st = { t: 400, avgP: 145, avgV: kmh / 3.6, e: .5, ev: 0, race: others ? 1 : 0 }, out = []; let s = K[0].m, v = kmh / 3.6, halt = 0; for (let i = 0; i < 60000 && s < K.at(-1).m; i++) { const go = stopAt && s >= stopAt && halt < 20 ? 0 : kmh / 3.6; if (!go) halt += h; v += (go - v) * h * 1.5; s += v * h; const p = v > .3 ? share(s) * ftp : 0, q = think(st, cfg, h, { s, speed: v, power: p, ftp, others }); if (q) out.push({ s, v, ...q }); } return out; };
test('effort is measured against the rider himself', () => {
  assert.equal(workOf({ power: 0, ftp: 250, avgPower: 150, speed: 9 }), 0); assert.equal(workOf({ power: 200, ftp: 250, avgPower: 150, speed: 9 }), 1); assert.equal(workOf({ power: 100, ftp: 250, avgPower: 80, speed: 6 }), 1, 'a gentle rider who gives more than he has so far');
  const own = workOf({ power: 150, ftp: 250, avgPower: 150, speed: 9 }); assert.ok(own > .3 && own < .7, 'his own pace: close, not level'); assert.equal(workOf({ power: 0, ftp: 250, avgPower: 0, speed: 10, avgSpeed: 7 }), 1, 'no power reading: his speed'); assert.equal(workOf({ speed: 0 }), 0);
});
test('he keeps 3 m off, never jumps, never steps back, at any speed and however the rider works', () => {
  for (const kmh of [15, 30, 45]) for (const [name, f, o] of [['coasting', () => .1], ['pushing', () => 1], ['on and off', (s) => (Math.floor(s / 60) % 2 ? 1 : .2)], ['a stop', () => .6, { stopAt: 7600 }], ['a race', () => .9, { others: 5 }]]) {
    const P = ride(kmh, f, o); let was = null; for (const q of P) { const past = q.m >= cfg.haltM - .1; if (!past || q.s < q.m + 3) assert.ok(Math.hypot(q.m - q.s, q.lat - LANE) > 3, `${name} ${kmh}: ${q.s.toFixed(0)} ${(q.m - q.s).toFixed(1)} ${q.lat.toFixed(1)}`); if (o?.others) assert.ok(Math.abs(q.lat) >= 7.9 || Math.abs(q.m - q.s) > 11, `in the bunch at ${q.s.toFixed(0)}`);
      if (was) { const v = (q.m - was.m) / h; assert.ok(v > -.15, `${name} ${kmh}: backwards at ${q.s.toFixed(0)} ${v.toFixed(2)}`); assert.ok(v < Math.max(9, q.v * 1.75 + 3), `${name} ${kmh}: too fast at ${q.s.toFixed(0)} ${v.toFixed(1)}`); assert.ok(Math.abs(q.lat - was.lat) / h < 7, `${name} ${kmh}: slides sideways at ${q.s.toFixed(0)}`); } was = q; }
  }
});
test('level when the rider eases off, well behind when he works', () => { const at = (P, m) => P.find((q) => q.s > m), m = K.find((q) => q.k === 11).m + 300, easy = at(ride(30, () => .2), m), hard = at(ride(30, () => 1), m); assert.ok(easy.m - easy.s > 0); assert.ok(hard.m - hard.s < -9); });
test('a foot on the ground goes back as fast as the horse goes on', () => { for (const v of [1.5, 4, 8, 12]) { const S = strideOf(v), r = .5 * S.duty * S.L, dt = .01, dp = v * dt / S.L, a = footAt(.05, S.duty, r, .3), b = footAt(.05 + dp, S.duty, r, .3); assert.ok(Math.abs((a.z - b.z) / dt - v) < .01); assert.equal(a.y, 0); } });
test('he overtakes every rider and waits beside the bridge, out of the lane', () => { for (const kmh of [15, 30, 45]) for (const f of [.1, 1]) { const P = ride(kmh, () => f), q = P.find((q) => q.s > cfg.rearM); assert.ok(Math.abs(q.m - cfg.haltM) < .1, `${kmh} ${f}: ${q.m}`); assert.ok(q.lat < -5); } });
test('outside his keys he is nowhere', () => { assert.equal(placeAt(K, 100), null); });
