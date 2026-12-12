// A ride's provisional records (js/data/ride-journal.js, 11 Dec 2026, owner on discarded rides: "Remove them"): a ride's
// segment efforts and achievement progress / unlocks wait in the journal until the ride is saved (committed to the data
// layer) or discarded (dropped); rides left unfinished are settled with the app's crash recovery; the commit merges the
// ride's gain into what's saved by then; a commit that fails part-way keeps only what's left.
import test from 'node:test';
import assert from 'node:assert/strict';
import { createLocalAdapter, memoryStorage, createRideJournal, mergeProgress } from '../js/data/index.js';

const setup = () => {
  let t = 1000;
  const storage = memoryStorage();
  const db = createLocalAdapter({ storage, now: () => (t += 10), loadSegments: async () => [] });
  const j = createRideJournal({ storage, now: () => (t += 10) });
  return { db, j, storage };
};

test('discarded: the ride\'s efforts, progress and unlocks are dropped; nothing reaches the store', async () => {
  const { db, j } = setup();
  const e = j.addEffort(111, { userId: 'u', segmentId: 's', map: 'm', elapsedS: 300 });
  assert.ok(e.id && e.rideId === 111);
  j.setProgress(111, 'u', 'a-visit', { visited: ['p1'] }, null);
  j.unlock(111, 'u', 'a-visit', 5000);
  assert.deepEqual(j.rides(), ['111']);
  // (the ride's own efforts count against the saved best while it's under way)
  assert.equal(j.withRide(111, 'u', 's', { best: null }).best.elapsedS, 300);
  assert.equal(await db.getBest('u', 's'), null, 'not saved while provisional');
  j.rollback(111);
  assert.deepEqual(j.rides(), []);
  assert.equal(await db.getBest('u', 's'), null);
  assert.deepEqual(await db.getAchievements('u'), []);
});

test('saved: committed to the store (the same effort id), progress merged, unlocks kept with the ride id', async () => {
  const { db, j } = setup();
  await db.saveAchievementProgress('u', 'a-total', { m: 1000 });   // (saved before: another ride)
  await db.saveAchievementProgress('u', 'a-visit', { visited: ['p0'] });
  const e = j.addEffort(222, { userId: 'u', segmentId: 's', map: 'm', elapsedS: 250, splits: [100, 200] });
  // the tracker started this ride from an older copy (m 600): the ride added 400 m
  j.setProgress(222, 'u', 'a-total', { m: 1000 }, { m: 600 });
  j.setProgress(222, 'u', 'a-visit', { visited: ['p1'] }, null);
  j.unlock(222, 'u', 'a-visit', 7000);
  assert.deepEqual(await j.commit(222, db), { efforts: 1, achievements: 2, xp: 0 });   // ([features, 12 Dec] and the ride's XP: none here)
  assert.deepEqual(j.rides(), []);
  const best = await db.getBest('u', 's');
  assert.equal(best.id, e.id); assert.deepEqual(best.splits, [100, 200]); assert.equal(best.rideId, 222);
  const ach = Object.fromEntries((await db.getAchievements('u')).map((a) => [a.achievementId, a]));
  assert.equal(ach['a-total'].progress.m, 1400);
  assert.deepEqual(ach['a-visit'].progress.visited.sort(), ['p0', 'p1']);
  assert.equal(ach['a-visit'].unlockedAt, 7000); assert.equal(ach['a-visit'].rideId, 222);
});

test('unfinished rides: the recovered one is committed, the others dropped, the ride under way left alone', async () => {
  const { db, j } = setup();
  j.addEffort(1, { userId: 'u', segmentId: 's', elapsedS: 100 });
  j.addEffort(2, { userId: 'u', segmentId: 's', elapsedS: 200 });
  j.addEffort(3, { userId: 'u', segmentId: 's', elapsedS: 300 });
  const r = await j.settle(db, { keep: 2, except: 3 });
  assert.deepEqual(r, { committed: ['2'], dropped: ['1'] });
  assert.deepEqual(j.rides(), ['3']);
  assert.deepEqual((await db.getSegmentEfforts('u', 's')).map((x) => x.elapsedS), [200]);
  // (declined: nothing kept)
  await j.settle(db, { keep: null });
  assert.deepEqual(j.rides(), []);
  assert.deepEqual((await db.getSegmentEfforts('u', 's')).map((x) => x.elapsedS), [200]);
});

test('a reload keeps the journal (it lives in storage); a commit that fails part-way keeps only what\'s left', async () => {
  const { db, j, storage } = setup();
  j.addEffort(9, { userId: 'u', segmentId: 's', elapsedS: 100 });
  j.addEffort(9, { userId: 'u', segmentId: 's', elapsedS: 110 });
  const again = createRideJournal({ storage });
  assert.equal(again.get(9).efforts.length, 2);
  let n = 0;
  const flaky = { ...db, saveEffort: async (e) => { if (n++ === 1) throw new Error('disk full'); return db.saveEffort(e); } };
  await assert.rejects(again.commit(9, flaky), /disk full/);
  assert.equal(again.get(9).efforts.length, 1, 'the first one written is gone from the journal');
  await again.commit(9, db);
  assert.deepEqual((await db.getSegmentEfforts('u', 's')).map((x) => x.elapsedS).sort(), [100, 110]);
});

test('mergeProgress: lists united, a best kept at its highest, a total distance gains the ride\'s part', () => {
  assert.deepEqual(mergeProgress({ visited: ['a'] }, null, { visited: ['b'] }), { visited: ['a', 'b'] });
  assert.deepEqual(mergeProgress({ done: ['x'] }, { done: [] }, { done: ['x', 'y'] }), { done: ['x', 'y'] });
  assert.deepEqual(mergeProgress({ best: 3 }, null, { best: 2 }), { best: 3 });
  assert.deepEqual(mergeProgress({ m: 5000 }, { m: 1000 }, { m: 1500 }), { m: 5500 });
  assert.deepEqual(mergeProgress(null, null, { m: 300 }), { m: 300 });
});
