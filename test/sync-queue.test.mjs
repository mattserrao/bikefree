// The offline write queue to Supabase (js/data/sync-queue.js, 11 Dec 2026), over a mocked fetch and a fake clock: writes
// go to the device first and wait in a persistent queue; sent in order when online; a failure is retried with backoff and
// holds the rest behind it; a row the server refuses for good is dropped; sending twice is harmless (the device's ids are
// the client ids: on_conflict); a newer progress replaces the one waiting; the synced store reads from the device.
import test from 'node:test';
import assert from 'node:assert/strict';
import { createSyncQueue, createSyncedStore, writeKey } from '../js/data/sync-queue.js';
import { createLocalAdapter, memoryStorage } from '../js/data/local-adapter.js';
import { createSupabaseAdapter } from '../js/data/supabase-adapter.js';
import { assertContract } from '../js/data/contract.js';

function server() {
  const rows = new Map(), calls = [];
  let mode = 'ok';
  const fetch = async (url, init = {}) => {
    const u = new URL(String(url)), body = init.body ? JSON.parse(init.body) : undefined;
    calls.push({ path: u.pathname, method: init.method || 'GET', query: Object.fromEntries(u.searchParams), body, prefer: init.headers?.Prefer });
    if (mode === 'offline') throw new TypeError('Failed to fetch');
    if (mode === '503') return new Response('{"message":"unavailable"}', { status: 503 });
    if (mode === '400') return new Response('{"message":"bad row"}', { status: 400 });
    if (init.method === 'POST' && u.pathname.endsWith('/segment_efforts')) {
      // (on_conflict user_id,client_id + ignore-duplicates: a second copy changes nothing)
      const key = `${body.user_id}|${body.client_id}`;
      if (!rows.has(key)) rows.set(key, { ...body, id: `srv${rows.size + 1}` });
      return new Response(JSON.stringify([rows.get(key)]), { status: 201 });
    }
    if (u.pathname.endsWith('/user_achievements') && (init.method || 'GET') === 'GET') return new Response('[]', { status: 200 });
    return new Response(null, { status: 204 });
  };
  return { fetch, rows, calls, set mode(m) { mode = m; } };
}

const setup = ({ online = () => true } = {}) => {
  let t = 10000;
  const srv = server(), storage = memoryStorage();
  const remote = createSupabaseAdapter({ url: 'https://p.supabase.co', anonKey: 'anon', getAccessToken: async () => 'jwt', userId: 'auth-user', fetch: srv.fetch });
  const timers = [];
  const queue = createSyncQueue({ remote, storage, online, now: () => t, setTimer: (fn, ms) => { timers.push({ fn, ms }); return timers.length; }, clearTimer: () => {}, baseDelayMs: 1000, maxDelayMs: 8000 });
  const local = createLocalAdapter({ storage, now: () => t, loadSegments: async () => [] });
  return { srv, queue, local, storage, remote, timers, tick: (ms) => { t += ms; }, store: createSyncedStore({ local, remote, queue }) };
};

test('writes go to the device at once and wait in the queue; flushed in order when online', async () => {
  const s = setup();
  assertContract(s.store);
  const e = await s.store.saveEffort({ userId: 'profile-1', segmentId: 'seg', elapsedS: 300, splits: [100, 200] });
  await s.store.saveAchievementProgress('profile-1', 'lv-chapels', { visited: ['a'] });
  await s.store.unlockAchievement('profile-1', 'lv-pic', { rideId: 77 });
  assert.equal((await s.store.getBest('profile-1', 'seg')).id, e.id, 'the device has it');
  assert.equal(s.srv.calls.length, 0, 'nothing sent yet');
  assert.equal(s.queue.size, 3);
  assert.ok(s.timers.length, 'a flush is scheduled');
  const r = await s.queue.flush();
  assert.deepEqual(r, { sent: 3, failed: 0, dropped: 0, left: 0 });
  const post = s.srv.calls[0];
  assert.equal(post.path, '/rest/v1/segment_efforts');
  assert.equal(post.body.client_id, e.id, 'the device\'s id is the client id');
  assert.equal(post.body.user_id, 'auth-user', 'the signed-in user, not the profile');
  assert.deepEqual(post.body.splits, [100, 200]);
  assert.equal(post.query.on_conflict, 'user_id,client_id');
  assert.match(post.prefer, /ignore-duplicates/);
  assert.equal(s.srv.calls[1].body.achievement_id, 'lv-chapels');
  assert.ok(s.srv.calls.some((c) => c.method === 'POST' && c.body?.achievement_id === 'lv-pic' && c.body.unlocked_at));
  assert.equal(s.storage.getItem('bikefree.data.v1.queue'), null, 'empty: the key is gone');
});

test('offline: kept (and kept across a reload); failures back off and hold the rest; a refused row is dropped', async () => {
  let up = false;
  const s = setup({ online: () => up });
  await s.store.saveEffort({ id: 'e1', userId: 'p', segmentId: 's', elapsedS: 100 });
  await s.store.saveRideSummary({ id: 1234, userId: 'p', name: 'Ride', startedAt: 1234, timerS: 60, distanceM: 500, ascentM: 3 });
  assert.deepEqual(await s.queue.flush(), { sent: 0, failed: 0, dropped: 0, left: 2 });
  assert.equal(s.srv.calls.length, 0, 'the browser says offline: no request');
  // a reload: the same queue from storage
  const again = createSyncQueue({ remote: s.remote, storage: s.storage, online: () => true, now: () => 10000, setTimer: () => 0 });
  assert.deepEqual(again.items.map((x) => x.key), [writeKey('saveEffort', [{ userId: 'p', id: 'e1' }]), 'ride:p:1234']);
  up = true;
  s.srv.mode = 'offline';   // (online by the browser's word, but the requests fail)
  assert.deepEqual(await s.queue.flush(), { sent: 0, failed: 1, dropped: 0, left: 2 });
  assert.equal(s.srv.calls.length, 1, 'the rest waits behind the first');
  assert.equal(s.queue.items[0].tries, 1); assert.equal(s.queue.items[0].nextAt, 11000);
  assert.equal((await s.queue.flush()).sent, 0, 'not due yet');
  assert.equal(s.srv.calls.length, 1);
  s.tick(1000); s.srv.mode = '503';
  await s.queue.flush();
  assert.equal(s.queue.items[0].nextAt, 11000 + 2000, 'backoff doubles');
  s.tick(2000); s.srv.mode = '400';
  assert.deepEqual(await s.queue.flush(), { sent: 0, failed: 0, dropped: 2, left: 0 }, 'refused for good: dropped');
});

test('idempotent: an effort sent twice (a lost reply) is one row; a newer progress replaces the one waiting', async () => {
  const s = setup();
  const e = await s.store.saveEffort({ userId: 'p', segmentId: 's', elapsedS: 100 });
  await s.queue.flush();
  s.queue.enqueue('saveEffort', [e]);   // (the same effort again: its reply was lost, say)
  await s.queue.flush();
  assert.equal(s.srv.rows.size, 1);
  assert.equal(s.srv.calls.filter((c) => c.path.endsWith('/segment_efforts')).length, 2);
  await s.store.saveAchievementProgress('p', 'a', { m: 100 });
  await s.store.saveAchievementProgress('p', 'a', { m: 250 });
  assert.equal(s.queue.size, 1);
  assert.deepEqual(s.queue.items[0].args[2], { m: 250 });
});

test('the synced store reads leaderboards from Supabase, and the device\'s when it can\'t be reached', async () => {
  const s = setup();
  await s.local.saveProfile({ id: 'p', name: 'Ann' });
  await s.local.saveEffort({ userId: 'p', segmentId: 's', elapsedS: 99 });
  s.srv.mode = 'offline';
  const lb = await s.store.getLeaderboard('s');
  assert.equal(lb[0].name, 'Ann');
  assert.equal(s.srv.calls.at(-1).path, '/rest/v1/segment_leaderboard');
  await s.store.getLeaderboard('s', { period: 'month' });
  assert.equal(s.srv.calls.at(-1).path, '/rest/v1/segment_leaderboard_month');
  await s.store.getAchievementCounts('longvalley');
  assert.equal(s.srv.calls.at(-1).path, '/rest/v1/rpc/achievement_counts');
  assert.deepEqual(s.srv.calls.at(-1).body, { p_map: 'longvalley', p_limit: 10 });
});
