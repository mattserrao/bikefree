// [features, 12 Dec 2026] XP (js/xp.js): what a ride earns from one table, the level curve, the unlocks' structure, and
// the discarded-ride rule through the data layer (js/data/ride-journal.js setXp / commit / rollback, saveXpAward / getXp
// on the device's store, the sync queue's key, the Supabase rows).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { XP, LEVEL_CURVE, LEVEL_UNLOCKS, xpForLevel, levelFor, unlocksAt, unlockedBy, raceXp, rideAward, ordinal } from '../js/xp.js';
import { createLocalAdapter, memoryStorage, createRideJournal, DATA_METHODS } from '../js/data/index.js';
import { writeKey, SYNCED_WRITES, createSyncedStore, createSyncQueue } from '../js/data/sync-queue.js';
import { toXpRow, fromXpRow } from '../js/data/supabase-adapter.js';

test('a ride\'s award: distance, the finish, segments (first, PB, top time), achievements, a race placing — from the one table', () => {
  const a = rideAward({ distanceM: 23400, routeFinish: { distanceM: 23400 },
    efforts: [{ name: 'Montée du Pic', kind: 'climb', first: true }, { name: 'Quai', kind: 'sprint', pb: true, top: true }, { name: 'Combe', kind: 'climb' }],
    achievements: [{ name: 'Pèlerin' }], race: { place: 2, field: 20, difficulty: 'medium' } });
  const by = Object.fromEntries(a.items.map((i) => [i.label, i.xp]));
  assert.equal(by['23 km ridden'], 23 * XP.perKm);
  assert.equal(by['Route finished'], XP.routeFinish + 23 * XP.routeFinishPerKm);
  assert.equal(by['KOM · Montée du Pic (first time)'], XP.segment + XP.segmentFirst);
  assert.equal(by['Sprint · Quai (PB, top time)'], XP.segment + XP.segmentPb + XP.segmentTop);
  assert.equal(by['KOM · Combe'], XP.segment);
  assert.equal(by['Achievement · Pèlerin'], XP.achievement);
  assert.equal(by['Race · 2nd of 20'], raceXp(2, 20, 'medium'));
  assert.equal(a.xp, a.items.reduce((t, i) => t + i.xp, 0));
  assert.deepEqual(rideAward({ distanceM: 400 }), { xp: 0, items: [] }, 'under a km: nothing');
});

test('race XP: a finish, more per rider beaten, the podium, a top 10 in a big field, × difficulty', () => {
  assert.equal(raceXp(20, 20), XP.race.finish);
  assert.equal(raceXp(1, 20), XP.race.finish + 19 * XP.race.perBeaten + XP.race.podium[0]);
  assert.equal(raceXp(8, 20), XP.race.finish + 12 * XP.race.perBeaten + XP.race.top10);
  assert.equal(raceXp(8, 10), XP.race.finish + 2 * XP.race.perBeaten, 'a top 10 of 10 is no bonus');
  assert.equal(raceXp(1, 20, 'hard'), Math.round(raceXp(1, 20) * XP.race.difficulty.hard));
  assert.ok(raceXp(1, 20, 'easy') < raceXp(1, 20) && raceXp(1, 20) < raceXp(1, 20, 'hard'));
  assert.equal(raceXp(null, 20), 0, 'a DNF: none');
  for (const [n, s] of [[1, '1st'], [2, '2nd'], [3, '3rd'], [4, '4th'], [11, '11th'], [12, '12th'], [13, '13th'], [21, '21st'], [22, '22nd'], [111, '111th']]) assert.equal(ordinal(n), s);
});

test('levels: a curve that gets steeper, the level for a total, its progress; unlocks by level (placeholders, no UI)', () => {
  assert.equal(xpForLevel(1), 0);
  assert.equal(xpForLevel(2), LEVEL_CURVE.base);
  assert.equal(xpForLevel(3), 2 * LEVEL_CURVE.base + LEVEL_CURVE.step);
  for (let n = 2; n < LEVEL_CURVE.maxLevel; n++) assert.ok(xpForLevel(n + 1) - xpForLevel(n) > xpForLevel(n) - xpForLevel(n - 1));
  assert.deepEqual(levelFor(0), { level: 1, xp: 0, from: 0, to: 400, progress: 0 });
  assert.equal(levelFor(399).level, 1);
  assert.equal(levelFor(400).level, 2);
  const L = levelFor(1300);
  assert.equal(L.level, 3); assert.ok(L.progress > 0 && L.progress < 1);
  const top = levelFor(1e12);
  assert.equal(top.level, LEVEL_CURVE.maxLevel); assert.equal(top.to, null); assert.equal(top.progress, 1);
  assert.equal(levelFor(-5).level, 1);
  // the unlocks: ascending levels, each a list of { kind, id, name } (placeholders for now)
  const levels = LEVEL_UNLOCKS.map((u) => u.level);
  assert.deepEqual(levels, [...levels].sort((a, b) => a - b));
  for (const u of LEVEL_UNLOCKS) for (const x of u.unlocks) assert.ok(x.kind && x.id && x.name);   // ([rider kit] real items now, not placeholders)
  assert.deepEqual(unlocksAt(2), []);
  assert.deepEqual(unlockedBy(1), []);
  assert.equal(unlockedBy(LEVEL_CURVE.maxLevel).length, LEVEL_UNLOCKS.flatMap((u) => u.unlocks).length);
});

test('the data layer: an award saved once per id (a retried commit counts once), demo awards not counted', async () => {
  assert.ok(DATA_METHODS.includes('saveXpAward') && DATA_METHODS.includes('getXp'));
  const store = createLocalAdapter({ storage: memoryStorage(), loadSegments: async () => [] });
  assert.deepEqual(await store.getXp('u1'), { xp: 0, awards: 0 });
  await store.saveXpAward({ id: 'xp-1', userId: 'u1', rideId: 1, xp: 120, items: [{ kind: 'distance', label: '12 km ridden', xp: 120 }] });
  await store.saveXpAward({ id: 'xp-1', userId: 'u1', rideId: 1, xp: 120, items: [] });
  await store.saveXpAward({ id: 'xp-2', userId: 'u1', rideId: 2, xp: 80, items: [] });
  await store.saveXpAward({ id: 'xp-3', userId: 'u1', rideId: 3, xp: 500, items: [], demo: true });
  assert.deepEqual(await store.getXp('u1'), { xp: 200, awards: 2 });
  assert.deepEqual(await store.getXp('u2'), { xp: 0, awards: 0 });
  await assert.rejects(() => store.saveXpAward({ userId: 'u1', xp: 5 }), /id/);
  // synced: the device first, then the queue (keyed by the award)
  assert.ok(SYNCED_WRITES.includes('saveXpAward'));
  assert.equal(writeKey('saveXpAward', [{ id: 'xp-9', userId: 'u1' }]), 'xp:u1:xp-9');
  const sent = [];
  const queue = createSyncQueue({ remote: { saveXpAward: async (a) => sent.push(a) }, storage: memoryStorage(), setTimer: () => 0, clearTimer: () => {} });
  const synced = createSyncedStore({ local: store, remote: {}, queue });
  await synced.saveXpAward({ id: 'xp-4', userId: 'u1', xp: 10, items: [] });
  assert.equal(queue.size, 1);
  assert.equal((await synced.getXp('u1')).xp, 210);
  await queue.flush();
  assert.equal(sent[0].id, 'xp-4');
  // the Supabase rows
  const row = toXpRow({ id: 'xp-5', userId: 'u1', rideId: 5, xp: 40, items: [{ kind: 'race', label: 'Race', xp: 40 }], map: 'longvalley', at: 0, demo: false });
  assert.equal(row.client_id, 'xp-5'); assert.equal(row.ride_client_id, '5'); assert.equal(row.awarded_at, new Date(0).toISOString());
  assert.deepEqual(fromXpRow({ ...row, id: 'uuid' }).items, row.items);
});

test('the discarded-ride rule: a ride\'s XP waits in its journal; saved → written once, discarded → nothing', async () => {
  const storage = memoryStorage();
  const store = createLocalAdapter({ storage: memoryStorage(), loadSegments: async () => [] });
  const j = createRideJournal({ storage });
  j.setXp(101, 'u1', { xp: 300, items: [{ kind: 'distance', label: '30 km ridden', xp: 300 }] });
  j.setXp(101, 'u1', { xp: 340, items: [{ kind: 'distance', label: '30 km ridden', xp: 300 }, { kind: 'segment', label: 'KOM', xp: 40 }] });   // (the latest replaces it)
  assert.equal(j.get(101).xp.xp, 340);
  assert.equal((await store.getXp('u1')).xp, 0, 'provisional: not counted yet');
  j.setXp(102, 'u1', { xp: 900, items: [] });
  j.rollback(102);   // discarded
  assert.equal(j.has(102), false);
  const r = await j.commit(101, store);
  assert.equal(r.xp, 340);
  assert.equal(j.has(101), false, 'the journal entry gone with its XP');
  assert.deepEqual(await store.getXp('u1'), { xp: 340, awards: 1 });
  await j.commit(101, store);   // (again: nothing left to write)
  assert.deepEqual(await store.getXp('u1'), { xp: 340, awards: 1 });
  // the next start settles an unfinished ride's XP the way the ride goes
  j.setXp(103, 'u1', { xp: 50, items: [] }); j.setXp(104, 'u1', { xp: 70, items: [] });
  await j.settle(store, { keep: 103 });
  assert.deepEqual(await store.getXp('u1'), { xp: 390, awards: 2 });
  assert.deepEqual(j.rides(), []);
});

test('supabase/schema.sql has the xp_awards table, its policy and the user_xp view; docs/supabase.md says so', () => {
  const sql = readFileSync(new URL('../supabase/schema.sql', import.meta.url), 'utf8');
  assert.match(sql, /create table if not exists public\.xp_awards/);
  assert.match(sql, /unique \(user_id, client_id\)[\s\S]*xp_awards_user/);
  assert.match(sql, /alter table public\.xp_awards enable row level security/);
  assert.match(sql, /create policy "xp: own" on public\.xp_awards/);
  assert.match(sql, /create or replace view public\.user_xp/);
  const doc = readFileSync(new URL('../docs/supabase.md', import.meta.url), 'utf8');
  assert.match(doc, /xp_awards/); assert.match(doc, /user_xp/);
});
