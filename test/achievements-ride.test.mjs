// In-one-ride achievements (js/achievements.js scope 'ride', 11 Dec 2026, owner: "both lakes in one ride", "three cols in
// one ride", "Three Rivers in one ride"): a visit or segments achievement counted within a single ride — spread over two
// rides it doesn't unlock, in one it does; the best ride's count is kept as progress; and the maps' files carry them.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { AchievementTracker, validateAchievements } from '../js/achievements.js';

const doc = {
  format: 'bikefree-achievements-1', map: 'm',
  sets: { lakes: [{ id: 'l1', name: 'Lake 1', lat: 44, lon: -3, r: 50 }, { id: 'l2', name: 'Lake 2', lat: 44.01, lon: -3, r: 50 }],
    'river-a': [{ id: 'ra', name: 'A', lat: 44.02, lon: -3, r: 50 }], 'river-b': [{ id: 'rb1', name: 'B1', lat: 44.03, lon: -3, r: 50 }, { id: 'rb2', name: 'B2', lat: 44.04, lon: -3, r: 50 }] },
  achievements: [
    { id: 'lakes', name: 'Two Lakes', description: '', criteria: { type: 'visit', sets: ['lakes'] } },
    { id: 'lakes-ride', name: 'Two Lakes in a Day', description: '', criteria: { type: 'visit', sets: ['lakes'], scope: 'ride' } },
    { id: 'rivers-ride', name: 'Rivers in a Day', description: '', criteria: { type: 'visit', sets: ['river-a', 'river-b'], any: true, scope: 'ride' } },
    { id: 'cols-ride', name: 'Three cols', description: '', criteria: { type: 'segments', kind: 'climb', count: 3, scope: 'ride' } },
  ],
};
const segments = ['c1', 'c2', 'c3', 'c4'].map((id) => ({ id, kind: 'climb' })).concat([{ id: 's1', kind: 'sprint' }]);
const ids = (list) => list.map((a) => a.id);

test('a one-ride visit: both points in two rides unlocks the any-rides one only; both in one ride unlocks it', () => {
  const t = new AchievementTracker(doc, { segments });
  assert.deepEqual(ids(t.onPosition(44, -3)), []);
  t.newRide();
  assert.deepEqual(ids(t.onPosition(44.01, -3)), ['lakes'], 'the any-rides one: both lakes over two rides');
  assert.equal(t.isUnlocked('lakes-ride'), false);
  const st = t.status(t.defs.find((a) => a.id === 'lakes-ride'));
  assert.equal(st.ride, 1); assert.equal(st.done, 1); assert.equal(st.total, 2);
  assert.equal(t.progressOf('lakes-ride').best, 1, 'the best ride so far: one lake');
  t.newRide();
  assert.equal(t.status(t.defs.find((a) => a.id === 'lakes-ride')).ride, 0, 'a new ride starts from none');
  assert.deepEqual(ids(t.onPosition(44, -3)), []);
  assert.deepEqual(ids(t.onPosition(44.01, -3)), ['lakes-ride']);
});

test('a one-ride visit with `any` (a point of each set) and a one-ride segments count', () => {
  const t = new AchievementTracker(doc, { segments });
  t.onPosition(44.02, -3);
  t.newRide();
  assert.deepEqual(ids(t.onPosition(44.04, -3)), [], 'river A was another ride');
  assert.deepEqual(ids(t.onPosition(44.02, -3)), ['rivers-ride']);
  t.newRide();
  t.onSegment('c1'); t.onSegment('c2'); t.onSegment('s1'); t.onSegment('c2');
  assert.equal(t.isUnlocked('cols-ride'), false);
  t.newRide();
  t.onSegment('c3'); t.onSegment('c4');
  assert.equal(t.isUnlocked('cols-ride'), false, 'four climbs over two rides is not three in one');
  assert.deepEqual(ids(t.onSegment('c1')), ['cols-ride']);
});

test('a one-ride achievement\'s best is saved progress (with the ride\'s base for the commit), and restored', () => {
  const t = new AchievementTracker(doc, { segments, state: [{ achievementId: 'cols-ride', unlockedAt: null, progress: { best: 2 } }] });
  const a = t.defs.find((x) => x.id === 'cols-ride');
  assert.equal(t.status(a).done, 2, 'shows the best ride');
  assert.equal(t.status(a).ride, 0);
  t.onSegment('c1'); t.onSegment('c2');
  assert.deepEqual(t.takeDirty(), [], 'two again: not a new best');
  t.onSegment('c3');
  const dirty = t.takeDirty();
  assert.deepEqual(dirty.find((d) => d.achievementId === 'cols-ride'), { achievementId: 'cols-ride', progress: { best: 3 }, base: { best: 2 } });
  assert.equal(t.isUnlocked('cols-ride'), true);
  const t2 = new AchievementTracker(doc, { segments });
  t2.onSegment('c1');
  assert.deepEqual(t2.takeDirty(), [{ achievementId: 'cols-ride', progress: { best: 1 }, base: null }]);
});

test('the maps\' files: valid, with the reviews\' one-ride goals', () => {
  assert.deepEqual(validateAchievements({ ...doc, achievements: [{ id: 'x', criteria: { type: 'visit', sets: ['lakes'], scope: 'day' } }] }), ['x: scope day']);
  const want = { longvalley: ['lv-three-cols-ride', 'lv-pic-mur-ride'], skan: ['skan-two-lakes-ride'], pghchristmas: ['pghchristmas-bridges'], alpedhuez: ['alpedhuez-three-cols-ride'],
    goingtothesun: ['goingtothesun-logan-both-ride'], bigsur: ['bigsur-hurricane-both-ride'] };
  for (const [map, list] of Object.entries(want)) {
    const d = JSON.parse(readFileSync(new URL(`../routes/cities/${map}-achievements.json`, import.meta.url), 'utf8'));
    const segs = JSON.parse(readFileSync(new URL(`../routes/cities/${map}-segments.json`, import.meta.url), 'utf8')).segments;
    assert.deepEqual(validateAchievements(d, segs), [], map);
    for (const id of list) assert.equal(d.achievements.find((a) => a.id === id)?.criteria.scope, 'ride', `${map}: ${id}`);
  }
});
