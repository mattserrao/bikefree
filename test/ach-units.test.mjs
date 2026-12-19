// [1.28.1] Round milestones in miles; every General achievement's icon is one the app draws; no one-ride distance longer
// than its map's longest route (tools/segments/maps.mjs rideKm).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { targetsIn, ROUND_MI, ROUND_FT, KM_PER_MI, M_PER_FT } from '../js/ach-units.js';
import { AchievementTracker } from '../js/achievements.js';
import { generalStatus } from '../js/general-achievements.js';

const json = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'));
const general = json('routes/general-achievements.json');

test('a round figure is never more than its metric one, and at most a tenth less', () => {
  for (const [km, mi] of Object.entries(ROUND_MI)) assert.ok(mi * KM_PER_MI <= km && mi * KM_PER_MI >= km * 0.9, `${km} km / ${mi} mi`);
  for (const [m, ft] of Object.entries(ROUND_FT)) assert.ok(ft * M_PER_FT <= m && ft * M_PER_FT >= m * 0.9, `${m} m / ${ft} ft`);
});
test('the target moves with the words: 60 mi is enough in miles, not in kilometres; metric and the file itself unchanged', () => {
  const rides = [{ startedAt: 1, distanceM: 60 * 1609.344 + 1, ascentM: 0 }];
  const done = (doc) => generalStatus(doc, { rides }).find((x) => x.a.id === 'general-km-100').done;
  assert.equal(done(targetsIn(general, true)), true);
  assert.equal(done(targetsIn(general, false)), false);
  assert.equal(targetsIn(general, false), general);
  const kyoto = json('routes/cities/kyoto-achievements.json'), t = new AchievementTracker(targetsIn(kyoto, true));
  const a = t.defs.find((x) => x.id === 'kyoto-total-100');
  assert.ok(Math.abs(t.status(a).total - 60 * 1609.344) < 1e-6);
  assert.equal(kyoto.achievements.find((x) => x.id === 'kyoto-total-100').criteria.km, 100);
});
test('the General achievements\' icons are drawn ones', () => {
  const src = readFileSync(new URL('../js/app/ach-toast.js', import.meta.url), 'utf8');
  for (const a of general.achievements) assert.match(src, new RegExp(`\\n  ${a.icon}: I\\(`), `${a.id}: ${a.icon}`);
});
test('a circuit\'s or a stage\'s big day out is no longer than riding it once (its laps, there and back not asked)', () => {
  const parks = json('routes/parks/index.json');
  for (const id of ['uyuni', 'madrid', 'tokyo', 'meteora', 'athens']) {
    const p = parks.find((x) => x.id === id), a = json(`routes/cities/${id}-achievements.json`).achievements.find((x) => x.criteria.type === 'distance' && /big day out/i.test(x.name));
    assert.ok(a.criteria.km <= p.km * (p.raceLaps || 1) + 0.05, `${id}: ${a.criteria.km}`);
  }
});
