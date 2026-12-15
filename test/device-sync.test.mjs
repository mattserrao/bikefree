// [1.5.1] Syncing a rider across devices (js/data/device-sync.js): owner — "sign up with email, create PW … sync data across
// multiple devices"; "need ability to import a local profile into a Supabase sync'd profile". Two devices against a fake
// PostgREST (the tables of supabase/sync.sql).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createDeviceSync, mergeValue, hashOf, syncedKeys, SYNC, canon } from '../js/data/device-sync.js';
import { Profiles } from '../js/profiles.js';
import { createAuth } from '../js/data/auth.js';

class Mem {
  constructor() { this.m = new Map(); }
  get length() { return this.m.size; }
  key(i) { return [...this.m.keys()][i] ?? null; }
  getItem(k) { return this.m.has(k) ? this.m.get(k) : null; }
  setItem(k, v) { this.m.set(k, String(v)); }
  removeItem(k) { this.m.delete(k); }
}
/** A fake Supabase: auth (password sign-up/in) and the two sync tables, each user's rows apart. */
function fakeSupabase() {
  const users = new Map(), kv = new Map(), rides = new Map(); let n = 0;
  const jwt = (sub, email) => `x.${Buffer.from(JSON.stringify({ sub, email, exp: Math.floor(Date.now() / 1000) + 3600 })).toString('base64url')}.y`;
  const who = (h) => { const t = h.Authorization?.split(' ')[1]; return t ? JSON.parse(Buffer.from(t.split('.')[1], 'base64url').toString()).sub : null; };
  const reply = (status, body) => ({ ok: status < 300, status, text: async () => (body == null ? '' : JSON.stringify(body)) });
  const fetch = async (url, { method = 'GET', headers = {}, body } = {}) => {
    const u = new URL(url), b = body ? JSON.parse(body) : null, uid = who(headers);
    if (u.pathname === '/auth/v1/signup') { if ([...users.values()].some((x) => x.email === b.email)) return reply(422, { msg: 'User already registered' }); const id = `u${++n}`; users.set(id, { id, email: b.email, password: b.password }); return reply(200, { access_token: jwt(id, b.email), refresh_token: 'r', expires_in: 3600, user: { id, email: b.email } }); }
    if (u.pathname === '/auth/v1/token') { const x = [...users.values()].find((y) => y.email === b.email && y.password === b.password); return x ? reply(200, { access_token: jwt(x.id, x.email), refresh_token: 'r', expires_in: 3600, user: { id: x.id, email: x.email } }) : reply(400, { error_description: 'Invalid login credentials' }); }
    if (!uid) return reply(401, { message: 'JWT' });
    const table = u.pathname.split('/').pop(), T = table === 'sync_kv' ? kv : rides, pk = table === 'sync_kv' ? 'key' : 'id';
    const jsonb = (v) => (v && typeof v === 'object' && !Array.isArray(v) ? Object.fromEntries(Object.keys(v).sort((p, q) => p.length - q.length || (p < q ? -1 : 1)).map((k) => [k, jsonb(v[k])])) : Array.isArray(v) ? v.map(jsonb) : v);   // (like Postgres: keys by length, then name)
    if (method === 'POST') { for (const r of b) T.set(`${uid}|${r[pk]}`, { ...(T.get(`${uid}|${r[pk]}`) || {}), ...r, value: jsonb(r.value), summary: jsonb(r.summary), user_id: uid, updated_at: new Date().toISOString() }); return reply(201, null); }
    let rows = [...T.entries()].filter(([k]) => k.startsWith(`${uid}|`)).map(([, v]) => v);
    for (const [k, v] of u.searchParams) if (v.startsWith('eq.')) rows = rows.filter((r) => String(r[k]) === v.slice(3));
    const sel = u.searchParams.get('select')?.split(','), lim = Number(u.searchParams.get('limit')) || Infinity;
    return reply(200, rows.slice(0, lim).map((r) => (sel ? Object.fromEntries(sel.map((c) => [c, r[c] ?? null])) : r)));
  };
  return { fetch, kv, rides };
}
/** A device: its storage, profiles, ride store and sync. */
function device(sb, name) {
  const storage = new Mem(), profiles = new Profiles(storage, 75, 250);
  const R = new Map(), L = new Map();
  const rides = {
    listRides: async () => [...R.values()].map(({ samples, ...m }) => m).sort((a, b) => b.startedAt - a.startedAt), getRide: async (id) => R.get(id),
    saveRide: async (r) => { R.set(r.id, r); }, deleteRide: async (id) => { R.delete(id); },
    listLibrary: async () => [...L.values()], saveLibraryItem: async (x) => { L.set(x.id, x); }, deleteLibraryItem: async (id) => { L.delete(id); },
  };
  const auth = createAuth({ url: 'https://x.supabase.co', anonKey: 'anon', fetch: sb.fetch, storage });
  const sync = createDeviceSync({ url: 'https://x.supabase.co', anonKey: 'anon', auth, storage, profiles, rides, fetch: sb.fetch });
  profiles.active.name = name; profiles._save();
  return { storage, profiles, R, L, rides, auth, sync, pid: profiles.active.id };
}

test('merging: records unioned by id, objects key by key, a plain value to the side preferred', () => {
  assert.deepEqual(mergeValue([{ id: 'a', at: 1 }, { id: 'b', at: 3 }], [{ id: 'c', at: 2 }, { id: 'a', at: 1, x: 1 }]).map((x) => x.id), ['a', 'c', 'b']);
  assert.deepEqual(mergeValue({ a: 1, n: { x: 1 } }, { a: 2, b: 3, n: { y: 2 } }), { a: 1, b: 3, n: { x: 1, y: 2 } });
  assert.deepEqual(mergeValue({ a: 1 }, { a: 2 }, 'remote'), { a: 2 });
  assert.equal(mergeValue(null, 5), 5);
  assert.equal(hashOf('abc'), hashOf('abc')); assert.notEqual(hashOf('abc'), hashOf('abd'));
});

test('sign up with an email and a password; a second device signs in; a wrong password is refused', async () => {
  const sb = fakeSupabase(), a = device(sb, 'Matt'), b = device(sb, '');
  await assert.rejects(a.auth.signUp('matt@example.com', 'short'), /at least 8/);
  assert.equal(await a.auth.signUp('matt@example.com', 'correct horse'), 'signed-in');
  assert.ok(a.auth.signedIn);
  await assert.rejects(b.auth.signIn('matt@example.com', 'wrong pass'), /Invalid login/);
  await b.auth.signIn('matt@example.com', 'correct horse');
  assert.equal(b.auth.user.id, a.auth.user.id);
});

test('import a local profile, then a second device makes it from the account: rides, progress, kit and settings arrive', async () => {
  const sb = fakeSupabase(), a = device(sb, 'Matt'), b = device(sb, '');
  // device A: a ride, XP, kit, a velodrome record, settings (one device-only), a custom workout
  a.storage.setItem('bikefree.settings.v1', JSON.stringify({ units: 'metric', ftp: 260, worldQuality: 'high' }));
  a.storage.setItem(`bikefree.kit.${a.pid}`, JSON.stringify({ choice: { jersey: 'jersey-boards' } }));
  a.storage.setItem(`bikefree.velodrome.${a.pid}`, JSON.stringify({ lap: { s: 84.2 }, laps: 12 }));
  a.storage.setItem(`bikefree.data.v1.xp.${a.pid}`, JSON.stringify([{ id: 'xp-r1', userId: a.pid, xp: 300, at: 1 }]));
  await a.rides.saveRide({ id: 'r1', profileId: a.pid, startedAt: 1, name: 'Velodrome', distanceM: 20000, samples: [[0, 1], [1, 2]] });
  await a.rides.saveLibraryItem({ id: 'w1', kind: 'workout', name: 'Mine', text: '...' });
  await a.auth.signUp('m@x.io', 'password1');
  const r = await a.sync.importProfile(a.pid);
  assert.ok(r.pushed >= 4 && r.rides.up === 1);
  assert.ok([...sb.kv.keys()].some((k) => k.endsWith(`|bikefree.kit.${SYNC.me}`)), 'the profile id written as @me');
  assert.ok(![...sb.kv.values()].some((v) => JSON.stringify(v.value).includes(a.pid)), 'no device id in the account');
  assert.ok(!('worldQuality' in sb.kv.get(`${a.auth.user.id}|settings`).value), 'device-only settings stay on the device');

  // device B: its own quality; signs in, makes the profile from the account
  b.storage.setItem('bikefree.settings.v1', JSON.stringify({ units: 'imperial', worldQuality: 'low' }));
  await b.auth.signIn('m@x.io', 'password1');
  assert.equal(await b.sync.accountHasData(), true);
  const pid = await b.sync.newProfileFromAccount();
  const S = JSON.parse(b.storage.getItem('bikefree.settings.v1'));
  assert.equal(S.units, 'metric'); assert.equal(S.ftp, 260); assert.equal(S.worldQuality, 'low');
  assert.equal(b.profiles.all.find((p) => p.id === pid).name, 'Matt');
  assert.deepEqual(JSON.parse(b.storage.getItem(`bikefree.kit.${pid}`)), { choice: { jersey: 'jersey-boards' } });
  assert.equal(JSON.parse(b.storage.getItem(`bikefree.data.v1.xp.${pid}`))[0].userId, pid, 'the account\'s @me back as this device\'s id');
  const ride = await b.rides.getRide('r1');
  assert.equal(ride.profileId, pid); assert.deepEqual(ride.samples, [[0, 1], [1, 2]]);
  assert.ok(b.L.has('w1'));
});

test('later syncs: one side\'s change goes over; both sides\' records merge; a deleted ride is deleted on the other device', async () => {
  const sb = fakeSupabase(), a = device(sb, 'Matt'), b = device(sb, '');
  await a.rides.saveRide({ id: 'r1', profileId: a.pid, startedAt: 1, samples: [] });
  await a.auth.signUp('m@x.io', 'password1'); await a.sync.importProfile(a.pid);
  await b.auth.signIn('m@x.io', 'password1'); const pid = await b.sync.newProfileFromAccount();
  // B: a new ride and an XP award; A: another award and a kit change
  await b.rides.saveRide({ id: 'r2', profileId: pid, startedAt: 2, samples: [] });
  b.storage.setItem(`bikefree.data.v1.xp.${pid}`, JSON.stringify([{ id: 'xp-r2', userId: pid, xp: 100, at: 2 }]));
  a.storage.setItem(`bikefree.data.v1.xp.${a.pid}`, JSON.stringify([{ id: 'xp-r1', userId: a.pid, xp: 300, at: 1 }]));
  await b.sync.syncNow(); await a.sync.syncNow(); await b.sync.syncNow();
  const xa = JSON.parse(a.storage.getItem(`bikefree.data.v1.xp.${a.pid}`)), xb = JSON.parse(b.storage.getItem(`bikefree.data.v1.xp.${pid}`));
  assert.deepEqual(xa.map((x) => x.id), ['xp-r1', 'xp-r2']); assert.deepEqual(xb.map((x) => x.id), ['xp-r1', 'xp-r2']);
  assert.ok(await a.rides.getRide('r2'), 'B\'s ride on A');
  // A deletes r1 → B loses it too
  await a.rides.deleteRide('r1'); await a.sync.syncNow(); await b.sync.syncNow();
  assert.equal(await b.rides.getRide('r1'), undefined);
  assert.equal(sb.rides.get(`${a.auth.user.id}|r1`).deleted, true);
  // unchanged: nothing goes either way
  const again = await a.sync.syncNow();
  assert.equal(again.pushed, 0); assert.equal(again.pulled, 0);
  const bAgain = await b.sync.syncNow(); assert.equal(bAgain.pushed + bAgain.pulled, 0, 'and B settles too'); assert.deepEqual(again.rides, { up: 0, down: 0, deleted: 0 });
  assert.equal(await a.rides.getRide('r1'), undefined, 'not brought back');
});

test('the synced keys: settings, the profile\'s own keys, the data layer\'s that name it (not the queue, the indexes or others\')', () => {
  const st = new Mem();
  for (const k of ['bikefree.data.v1.efforts.p1.seg-a', 'bikefree.data.v1.efforts.p2.seg-a', 'bikefree.data.v1.queue', 'bikefree.data.v1.effortKeys', 'bikefree.data.v1.xp.p1']) st.setItem(k, '[]');
  const ks = syncedKeys(st, 'p1').map((k) => k.remote);
  assert.ok(ks.includes('settings') && ks.includes('bikefree.kit.@me') && ks.includes('bikefree.data.v1.efforts.@me.seg-a') && ks.includes('bikefree.data.v1.xp.@me'));
  assert.ok(!ks.some((k) => k.includes('p2') || k.endsWith('queue') || k.endsWith('effortKeys')));
});

test('[1.5.1, live] the database reorders an object\'s keys: the same value hashes the same (no ping-pong between devices)', () => {
  assert.equal(canon({ units: 'metric', ftp: 245, n: { b: 1, a: [2, { y: 1, x: 0 }] } }), canon({ n: { a: [2, { x: 0, y: 1 }], b: 1 }, ftp: 245, units: 'metric' }));
  assert.notEqual(canon([1, 2]), canon([2, 1]), 'a list keeps its order');
});
