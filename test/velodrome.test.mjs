// [1.4.0] The velodrome (owner: "FTP course: figure 8 with banked tracks. Stadium?"; "Bridge over, however, this should be
// “flat” in game with no grade … the ramp down and up should be gradual"; "About 1 km"): js/velodrome/track.js.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { trackAt, surfaceAt, bridgeAt, bankAt, LAP_M, BRIDGE_S, TRACK, makeVelodromeRoute, velodromeOutline } from '../js/velodrome/track.js';
import { generalStatus } from '../js/general-achievements.js';
import { unlockedKit, kitFacts } from '../js/kit/catalog.js';
import { readFileSync } from 'node:fs';

test('a figure 8 of about 1 km: one unbroken line, the two straights crossing in the middle', () => {
  assert.ok(LAP_M > 950 && LAP_M < 1050, `lap ${LAP_M}`);
  let prev = trackAt(0);
  for (let s = .5; s <= LAP_M; s += .5) { const t = trackAt(s); assert.ok(Math.abs(Math.hypot(t.x - prev.x, t.z - prev.z) - .5) < .01, `a step at ${s}`); prev = t; }
  const a = trackAt(0), b = trackAt(BRIDGE_S);
  assert.ok(Math.hypot(a.x, a.z) < .01 && Math.hypot(b.x, b.z) < .01, 'both straights through the middle');
  assert.ok(Math.abs(a.hx * b.hx + a.hz * b.hz) < .8, 'crossing, not running together');
});

test('the bridge: one straight over the other, its ramps gradual (drawn only)', () => {
  assert.equal(bridgeAt(0), 0, 'the lower straight on the floor');
  assert.equal(bridgeAt(BRIDGE_S), TRACK.bridgeH, 'the deck over it');
  let steepest = 0;
  for (let s = 0; s < LAP_M; s += 1) steepest = Math.max(steepest, Math.abs(bridgeAt(s + 1) - bridgeAt(s)));
  assert.ok(steepest < .05, `the steepest ramp ${(steepest * 100).toFixed(1)} %`);
});

test('the bends banked (the outside up, the inside on the floor), the straights flat where they cross', () => {
  const bend = 250, b = bankAt(bend);
  assert.ok(Math.abs(b.bank - (TRACK.bankDeg * Math.PI) / 180) < 1e-9 && b.turn === 1);
  const inside = surfaceAt(bend, TRACK.width / 2), outside = surfaceAt(bend, -TRACK.width / 2);
  assert.ok(inside.y < .01 && outside.y > 3, `inside ${inside.y}, outside ${outside.y}`);
  assert.equal(bankAt(0).bank, 0); assert.equal(bankAt(BRIDGE_S).bank, 0);
  assert.equal(bankAt(750).turn, -1, 'the other bend turns the other way');
});

test('the ride\'s route: a flat lap loop — grade 0 all the way round, the bridge included', async () => {
  const r = await makeVelodromeRoute();
  assert.ok(r.closed && r.lapLoop && r.velodrome);
  assert.ok(Math.abs(r.total - LAP_M) < 2, `route ${r.total} vs track ${LAP_M}`);
  assert.equal(Math.max(...r.grade.map(Math.abs)), 0);
  assert.equal(r.ascent, 0);
  assert.ok(velodromeOutline(12).length > 80);
});

test('its achievements (a place\'s own) and kit', () => {
  const doc = JSON.parse(readFileSync(new URL('../routes/general-achievements.json', import.meta.url), 'utf8'));
  const rides = [
    { startedAt: 1, distanceM: 36000, mode: 'route', name: 'Velodrome', place: 'velodrome' },
    { startedAt: 2, distanceM: 20000, mode: 'workout', name: 'FTP Test (20 min)', place: 'velodrome' },
    { startedAt: 3, distanceM: 50000, mode: 'route', name: 'Big Sur', place: 'bigsur' },
  ];
  const st = Object.fromEntries(generalStatus(doc, { rides }).map((x) => [x.a.id, x]));
  assert.ok(st['general-velo-boards'].done && st['general-velo-ftp'].done && st['general-velo-hour'].done);
  assert.equal(st['general-velo-100'].have, 56, 'only the velodrome\'s km');
  assert.equal(st['general-velo-sessions'].have, 1);
  const kit = unlockedKit(kitFacts({ achievements: [{ achievementId: 'general-velo-boards', unlockedAt: 1 }, { achievementId: 'general-velo-hour', unlockedAt: 1 }] }));
  assert.ok(kit.has('jersey-boards') && kit.has('jersey-hour') && !kit.has('bike-track'));
});
