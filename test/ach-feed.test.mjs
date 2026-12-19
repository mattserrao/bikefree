// [1.5.2] The recent feed (js/app/ach-feed.js): owner — the home's achievements "scroll through up to 5 of the most recent";
// categories "Type, Place, Levels, Kit unlocks".
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { catOf, levelTimes, buildFeed, CATEGORIES } from '../js/app/ach-feed.js';
import { xpForLevel } from '../js/xp.js';

test('an achievement\'s type: a map\'s by its icon, a General one by its group and criterion', () => {
  assert.equal(catOf({ icon: 'kom' }), 'climb'); assert.equal(catOf({ icon: 'sprint' }), 'sprint');
  for (const i of ['landmark', 'view', 'bridge', 'river', 'chapel', 'map']) assert.equal(catOf({ icon: i }), 'sights');
  assert.equal(catOf({ icon: 'distance' }), 'distance');
  assert.equal(catOf({ criteria: { type: 'race' } }, 'Races'), 'races');
  assert.equal(catOf({ criteria: { type: 'streak' } }, 'Habits & training'), 'habits');
  assert.equal(catOf({ icon: 'velodrome', criteria: { type: 'velodrome' } }, 'Places'), 'places');
  assert.equal(catOf({ criteria: { type: 'lifetime', metric: 'climbM' } }, 'Lifetime'), 'climb');
  assert.equal(catOf({ criteria: { type: 'lifetime', metric: 'km' } }, 'Lifetime'), 'distance');
  assert.ok(CATEGORIES.some(([k]) => k === 'level') && CATEGORIES.some(([k]) => k === 'kit'));
});

test('levels reached: the saved rides\' XP added up, each level at the ride that crossed it (demo rides not counted)', () => {
  const need2 = xpForLevel(2), need3 = xpForLevel(3);
  const L = levelTimes([{ xp: need2 - 10, at: 100 }, { xp: 5000, at: 50, demo: true }, { xp: 20, at: 200 }, { xp: need3, at: 300 }]);
  assert.deepEqual(L.slice(0, 2).map((x) => [x.level, x.at]), [[2, 200], [3, 300]]);
  assert.ok(L.every((x) => x.at >= 200));
});

test('the feed: achievements, levels and kit unlocks, newest first; unknown times left out', () => {
  const defs = new Map([['a1', { name: 'KOM', icon: 'kom', cat: 'climb', place: 'Côte des Brumes', placeId: 'longvalley' }], ['a2', { name: '100 km', cat: 'distance' }]]);
  const f = buildFeed({ state: [{ achievementId: 'a1', unlockedAt: 300 }, { achievementId: 'a2', unlockedAt: new Date(100).toISOString() }, { achievementId: 'zz', unlockedAt: 999 }, { achievementId: 'a2', unlockedAt: null }],
    defs, levels: [{ level: 2, at: 200, xp: 400 }], seen: { 'jersey-boards': 400, 'jersey-hour': 0 } });
  assert.deepEqual(f.map((x) => x.kind + ':' + x.id), ['kit:jersey-boards', 'ach:a1', 'level:level-2', 'ach:a2']);
  assert.equal(f[1].place, 'Côte des Brumes'); assert.equal(f[1].cat, 'climb');
  assert.equal(f[0].cat, 'kit'); assert.equal(f[2].cat, 'level');
});

test('[1.28.0] every achievement has a name of its own, across the maps and the General list', async () => {
  const { readdirSync, readFileSync } = await import('node:fs');
  const dir = new URL('../routes/cities/', import.meta.url), by = new Map();
  const docs = [...readdirSync(dir).filter((f) => f.endsWith('-achievements.json')).map((f) => new URL(f, dir)), new URL('../routes/general-achievements.json', import.meta.url)];
  for (const f of docs) for (const a of JSON.parse(readFileSync(f, 'utf8')).achievements) by.set(a.name, [...(by.get(a.name) || []), a.id]);
  assert.deepEqual([...by].filter(([, ids]) => ids.length > 1), []);
});
