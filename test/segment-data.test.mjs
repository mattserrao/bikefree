// The data layer (js/data/, 11 Dec 2026): the contract both adapters keep, the device's own adapter (best and last
// bookkeeping, demo efforts kept apart, the cap that never forgets a PB, achievements, ride summaries and stats, the
// leaderboard over the device's riders), the Supabase adapter over a mocked fetch (no request until it's used, none at
// all without a project; the PostgREST requests it makes), the achievements' criteria (js/achievements.js) and
// Long Valley's achievements file, and the segments' gantries (lv_segarches) built on a stand-in landscape.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { DATA_METHODS, assertContract, createLocalAdapter, createSupabaseAdapter, memoryStorage, dataStore, setDataStore } from '../js/data/index.js';
import { MAX_EFFORTS } from '../js/data/local-adapter.js';
import { toSegmentRow, fromSegmentRow } from '../js/data/supabase-adapter.js';
import { AchievementTracker, validateAchievements } from '../js/achievements.js';

const local = (opts = {}) => {
  let t = 1000;
  return createLocalAdapter({ storage: memoryStorage(), now: () => (t += 10), loadSegments: async (map) => (map === 'm' ? [{ id: 's1', kind: 'climb' }] : []), ...opts });
};

test('the contract: both adapters have every method; an incomplete one is refused', () => {
  for (const a of [local(), createSupabaseAdapter({ url: 'https://x.supabase.co', anonKey: 'k', fetch: async () => { throw new Error('no'); } })]) {
    assert.doesNotThrow(() => assertContract(a));
    for (const m of DATA_METHODS) assert.equal(typeof a[m], 'function', `${a.kind}.${m}`);
  }
  assert.throws(() => setDataStore({ kind: 'half', getBest() {} }), /missing/);
  assert.equal(dataStore().kind, 'local');   // (the default)
});

test('local: best and last, demo efforts apart, newest first', async () => {
  const db = local();
  assert.equal(await db.getBest('u', 's1'), null);
  assert.equal(await db.getLast('u', 's1'), null);
  const a = await db.saveEffort({ userId: 'u', segmentId: 's1', map: 'm', elapsedS: 300, avgW: 250 });
  const b = await db.saveEffort({ userId: 'u', segmentId: 's1', map: 'm', elapsedS: 280 });
  const c = await db.saveEffort({ userId: 'u', segmentId: 's1', map: 'm', elapsedS: 310 });
  await db.saveEffort({ userId: 'u', segmentId: 's1', map: 'm', elapsedS: 100, demo: true });
  await db.saveEffort({ userId: 'other', segmentId: 's1', map: 'm', elapsedS: 200 });
  assert.ok(a.id && a.createdAt);
  assert.equal((await db.getBest('u', 's1')).id, b.id);
  assert.equal((await db.getLast('u', 's1')).id, c.id);
  assert.equal((await db.getLast('u', 's1', { before: c.createdAt })).id, b.id);
  assert.equal((await db.getBest('u', 's1', { demo: true })).elapsedS, 100);
  assert.deepEqual((await db.getSegmentEfforts('u', 's1')).map((e) => e.elapsedS), [310, 280, 300]);
  await assert.rejects(db.saveEffort({ userId: 'u', segmentId: 's1', elapsedS: 0 }), /time/);
  assert.deepEqual(await db.getSegments('m'), [{ id: 's1', kind: 'climb' }]);
});

test('local: the cap keeps the newest efforts and never the PB out', async () => {
  const db = local();
  await db.saveEffort({ userId: 'u', segmentId: 's', elapsedS: 50 });   // the PB, first and oldest
  for (let i = 0; i < MAX_EFFORTS + 20; i++) await db.saveEffort({ userId: 'u', segmentId: 's', elapsedS: 100 + i });
  const all = await db.getSegmentEfforts('u', 's', { limit: 1000 });
  assert.ok(all.length <= MAX_EFFORTS + 1);
  assert.equal((await db.getBest('u', 's')).elapsedS, 50);
  assert.equal((await db.getLast('u', 's')).elapsedS, 100 + MAX_EFFORTS + 19);
});

test('local: the leaderboard over the device\'s riders, their names, no demo times', async () => {
  const db = local();
  await db.saveProfile({ id: 'ann', name: 'Ann' });
  await db.saveEffort({ userId: 'ann', segmentId: 's', elapsedS: 300 });
  await db.saveEffort({ userId: 'ann', segmentId: 's', elapsedS: 290 });
  await db.saveEffort({ userId: 'bob', segmentId: 's', elapsedS: 295 });
  await db.saveEffort({ userId: 'cy', segmentId: 's', elapsedS: 10, demo: true });
  const lb = await db.getLeaderboard('s');
  assert.deepEqual(lb.map((r) => [r.rank, r.userId, r.name, r.elapsedS]), [[1, 'ann', 'Ann', 290], [2, 'bob', null, 295]]);
});

test('local: achievements unlock once; progress kept; ride summaries and stats', async () => {
  const db = local();
  await db.saveAchievementProgress('u', 'a1', { visited: ['x'] });
  let r = await db.unlockAchievement('u', 'a1', { at: 5, rideId: 9 });
  assert.deepEqual(r, { achievementId: 'a1', unlockedAt: 5, isNew: true });
  r = await db.unlockAchievement('u', 'a1', { at: 7 });
  assert.equal(r.isNew, false); assert.equal(r.unlockedAt, 5);
  assert.deepEqual(await db.getAchievements('u'), [{ achievementId: 'a1', unlockedAt: 5, rideId: 9, progress: { visited: ['x'] } }]);
  assert.deepEqual(await db.getAchievements('nobody'), []);
  await db.saveRideSummary({ id: 1, userId: 'u', map: 'm', name: 'A', startedAt: 1, timerS: 100, distanceM: 1000, ascentM: 10 });
  await db.saveRideSummary({ id: 2, userId: 'u', map: null, name: 'B', startedAt: 2, timerS: 50, distanceM: 500, ascentM: 0 });
  await db.saveRideSummary({ id: 1, userId: 'u', map: 'm', name: 'A again', startedAt: 1, timerS: 100, distanceM: 1000, ascentM: 10 });   // (the same ride: replaced)
  assert.deepEqual((await db.getRideSummaries('u')).map((x) => x.name), ['B', 'A again']);
  assert.deepEqual(await db.getStats('u'), { rides: 2, distanceM: 1500, timeS: 150, ascentM: 10 });
  assert.deepEqual(await db.getStats('u', { map: 'm' }), { rides: 1, distanceM: 1000, timeS: 100, ascentM: 10 });
});

// ---------- Supabase over a mocked fetch ----------
function mockFetch(replies = []) {
  const calls = [];
  const f = async (url, init = {}) => {
    calls.push({ url: String(url), method: init.method || 'GET', headers: init.headers || {}, body: init.body ? JSON.parse(init.body) : undefined });
    const r = replies.shift() ?? [];
    return new Response(r === null ? null : JSON.stringify(r), { status: r === null ? 204 : 200, headers: { 'Content-Type': 'application/json' } });
  };
  f.calls = calls;
  return f;
}

test('supabase: no request at all until used, and none without a project', async () => {
  const f = mockFetch();
  const a = createSupabaseAdapter({ fetch: f });
  assert.equal(f.calls.length, 0);
  await assert.rejects(a.getBest('u', 's'), /not configured/);
  await assert.rejects(a.saveEffort({ userId: 'u', segmentId: 's', elapsedS: 5 }), /not configured/);
  assert.equal(f.calls.length, 0);
  createSupabaseAdapter({ url: 'https://p.supabase.co', anonKey: 'anon', fetch: f });
  assert.equal(f.calls.length, 0);
});

test('supabase: the PostgREST requests — best, last, save, leaderboard, achievements, rides, stats', async () => {
  const f = mockFetch([
    [{ id: 'uuid1', client_id: 'e1', user_id: 'u', segment_id: 's', elapsed_s: '280.5', avg_w: 250, created_at: '2026-12-11T10:00:00Z', started_at: '2026-12-11T09:55:00Z', demo: false }],
    [],
    [{ id: 'uuid2', client_id: 'e2', user_id: 'u', segment_id: 's', elapsed_s: 300, created_at: '2026-12-11T11:00:00Z', demo: false }],
    [{ segment_id: 's', user_id: 'u', display_name: 'Ann', elapsed_s: 280.5, effort_id: 'uuid1', started_at: '2026-12-11T09:55:00Z', rank: 1 }],
    [], null,
    [{ client_id: '77', id: 'r', user_id: 'u', name: 'Ride', started_at: '2026-12-11T09:00:00Z', timer_s: 10, distance_m: 100, ascent_m: 1 }],
    [{ user_id: 'u', map: 'all', rides: 3, distance_m: '42000', timer_s: 5000, ascent_m: 700 }],
  ]);
  const a = createSupabaseAdapter({ url: 'https://p.supabase.co/', anonKey: 'anon', getAccessToken: async () => 'jwt', fetch: f });
  const best = await a.getBest('u', 's');
  assert.equal(best.elapsedS, 280.5); assert.equal(best.id, 'e1'); assert.equal(best.createdAt, Date.parse('2026-12-11T10:00:00Z'));
  let c = f.calls[0];
  assert.equal(c.method, 'GET');
  const u0 = new URL(c.url);
  assert.equal(u0.origin + u0.pathname, 'https://p.supabase.co/rest/v1/segment_efforts');
  assert.equal(u0.searchParams.get('user_id'), 'eq.u'); assert.equal(u0.searchParams.get('segment_id'), 'eq.s');
  assert.equal(u0.searchParams.get('demo'), 'is.false'); assert.equal(u0.searchParams.get('order'), 'elapsed_s.asc,created_at.asc'); assert.equal(u0.searchParams.get('limit'), '1');
  assert.equal(c.headers.apikey, 'anon'); assert.equal(c.headers.Authorization, 'Bearer jwt');

  assert.equal(await a.getLast('u', 's', { before: Date.parse('2026-12-11T12:00:00Z') }), null);
  assert.equal(new URL(f.calls[1].url).searchParams.get('created_at'), 'lt.2026-12-11T12:00:00.000Z');

  const saved = await a.saveEffort({ id: 'e2', userId: 'u', segmentId: 's', map: 'longvalley', elapsedS: 300, rideId: 77, startedAt: 0, createdAt: 0 });
  c = f.calls[2];
  assert.equal(c.method, 'POST');
  assert.equal(new URL(c.url).searchParams.get('on_conflict'), 'user_id,client_id');
  assert.match(c.headers.Prefer, /return=representation/);
  assert.equal(c.body.client_id, 'e2'); assert.equal(c.body.segment_id, 's'); assert.equal(c.body.elapsed_s, 300); assert.equal(c.body.ride_client_id, '77'); assert.equal(c.body.demo, false);
  assert.equal(saved.serverId, 'uuid2');

  const lb = await a.getLeaderboard('s');
  assert.deepEqual(lb, [{ rank: 1, userId: 'u', name: 'Ann', elapsedS: 280.5, effortId: 'uuid1', startedAt: Date.parse('2026-12-11T09:55:00Z') }]);
  assert.match(f.calls[3].url, /\/rest\/v1\/segment_leaderboard\?/);

  const un = await a.unlockAchievement('u', 'lv-chapels', { at: 1000, rideId: 77 });
  assert.equal(un.isNew, true);
  assert.equal(f.calls[5].method, 'POST'); assert.match(f.calls[5].url, /user_achievements\?on_conflict=user_id%2Cachievement_id/);
  assert.equal(f.calls[5].body.unlocked_at, new Date(1000).toISOString());

  const rides = await a.getRideSummaries('u', { map: 'longvalley' });
  assert.equal(rides[0].id, '77'); assert.equal(new URL(f.calls[6].url).searchParams.get('map'), 'eq.longvalley');
  assert.deepEqual(await a.getStats('u'), { rides: 3, distanceM: 42000, timeS: 5000, ascentM: 700 });
  assert.equal(new URL(f.calls[7].url).searchParams.get('map'), 'eq.all');
});

test('supabase: an error reply becomes an error with its message', async () => {
  const f = async () => new Response(JSON.stringify({ message: 'new row violates row-level security policy' }), { status: 403 });
  const a = createSupabaseAdapter({ url: 'https://p.supabase.co', anonKey: 'anon', fetch: f });
  await assert.rejects(a.saveEffort({ userId: 'u', segmentId: 's', elapsedS: 5 }), /403 new row violates/);
});

test('supabase: a segment definition round-trips through its row', () => {
  const doc = JSON.parse(readFileSync(new URL('../routes/cities/longvalley-segments.json', import.meta.url), 'utf8'));
  const s = doc.segments[0], back = fromSegmentRow(toSegmentRow(s));
  for (const k of ['id', 'name', 'kind', 'map', 'start', 'end', 'lengthM', 'avgGradePct', 'path', 'edges']) assert.deepEqual(back[k], s[k], k);
});

// ---------- Achievements ----------
const achDoc = {
  format: 'bikefree-achievements-1', map: 'm',
  sets: { chapels: [{ id: 'c1', name: 'C1', lat: 44.30, lon: -3.50, r: 80 }, { id: 'c2', name: 'C2', lat: 44.31, lon: -3.50, r: 80 }], mill: [{ id: 'w', name: 'Mill', lat: 44.32, lon: -3.50, r: 80 }] },
  achievements: [
    { id: 'chapels', name: 'Pilgrim', description: '', criteria: { type: 'visit', sets: ['chapels'] } },
    { id: 'tour', name: 'Tour', description: '', criteria: { type: 'visit', sets: ['chapels', 'mill'] } },
    { id: 'kom1', name: 'First', description: '', criteria: { type: 'segments', kind: 'climb', count: 1 } },
    { id: 'koms', name: 'All', description: '', criteria: { type: 'segments', kind: 'climb', all: true } },
    { id: 'mur', name: 'Mur', description: '', criteria: { type: 'segments', ids: ['s2'] } },
    { id: 'd10', name: '10 km', description: '', criteria: { type: 'distance', km: 10, scope: 'total' } },
    { id: 'r5', name: '5 km ride', description: '', criteria: { type: 'distance', km: 5, scope: 'ride' } },
  ],
};
const segs = [{ id: 's1', kind: 'climb' }, { id: 's2', kind: 'climb' }, { id: 'sp', kind: 'sprint' }];
const ids = (list) => list.map((a) => a.id);

test('achievements: visiting all the points of a set (within their radius), over any number of rides', () => {
  const t = new AchievementTracker(achDoc, { segments: segs });
  assert.deepEqual(ids(t.onPosition(44.30 + 200 / 111000, -3.50)), []);   // 200 m off: not yet
  assert.deepEqual(ids(t.onPosition(44.30 + 50 / 111000, -3.50)), []);    // c1 (one of two)
  assert.deepEqual(t.status(t.defs[0]), { done: 1, total: 2, unlocked: false });
  const saved = t.takeDirty();
  assert.deepEqual(saved.map((x) => x.achievementId).sort(), ['chapels', 'tour']);
  // the next ride: the saved progress carries on
  const t2 = new AchievementTracker(achDoc, { segments: segs, state: saved });
  assert.deepEqual(ids(t2.onPosition(44.31, -3.50)), ['chapels']);
  assert.deepEqual(ids(t2.onPosition(44.32, -3.50)), ['tour']);
  assert.deepEqual(ids(t2.onPosition(44.32, -3.50)), []);   // (once)
  assert.ok(t2.isUnlocked('chapels') && t2.isUnlocked('tour'));
});

test('achievements: segments (any one, all of a kind, a named one) and distance (in total, in one ride)', () => {
  const t = new AchievementTracker(achDoc, { segments: segs });
  assert.deepEqual(ids(t.onSegment('sp')), []);
  assert.deepEqual(ids(t.onSegment('s1')), ['kom1']);
  assert.deepEqual(ids(t.onSegment('s2')), ['koms', 'mur']);
  assert.deepEqual(ids(t.onDistance(4000)), []);
  assert.deepEqual(ids(t.onDistance(1500)), ['r5']);
  t.newRide();
  assert.deepEqual(ids(t.onDistance(4000)), []);
  assert.deepEqual(ids(t.onDistance(600)), ['d10']);
  assert.deepEqual(t.status(t.defs.find((a) => a.id === 'd10')), { done: 10000, total: 10000, unlocked: true });
  // unlocked ones stay so (from the saved state), and aren't unlocked twice
  const t2 = new AchievementTracker(achDoc, { segments: segs, state: [{ achievementId: 'kom1', unlockedAt: 5, progress: null }] });
  assert.deepEqual(ids(t2.onSegment('s1')), []);
});

test('Long Valley\'s achievements file: valid against its segments; the chapels, the landmarks and the climbs', () => {
  const doc = JSON.parse(readFileSync(new URL('../routes/cities/longvalley-achievements.json', import.meta.url), 'utf8'));
  const sdoc = JSON.parse(readFileSync(new URL('../routes/cities/longvalley-segments.json', import.meta.url), 'utf8'));
  assert.deepEqual(validateAchievements(doc, sdoc.segments), []);
  assert.ok(doc.sets.chapels.length >= 5, 'the chapels');
  for (const s of ['windmill', 'abbey', 'keep', 'chateau', 'caravanserai', 'menhirs', 'lighthouse', 'pic-summit']) assert.ok(doc.sets[s]?.length, s);
  const t = new AchievementTracker(doc, { segments: sdoc.segments });
  assert.equal(t.status(t.defs.find((a) => a.id === 'lv-all-koms')).total, 9);
  // visiting each chapel's point unlocks the chapels
  let got = [];
  for (const p of doc.sets.chapels) got = got.concat(ids(t.onPosition(p.lat, p.lon)));
  assert.ok(got.includes('lv-chapels'), got.join(' '));
});

// ---------- The gantries (lv_segarches) on a stand-in landscape ----------
test('the segments\' gantries: two per segment, posts and beam into the solid builder, the banners\' faces kept', async () => {
  const { segmentArchModels } = await import('../js/world/toolbox/landmarks/longvalley/segment-arches.js');
  const { MeshBuilder } = await import('../js/world/toolbox/core/mesh-builder.js');
  const sdoc = JSON.parse(readFileSync(new URL('../routes/cities/longvalley-segments.json', import.meta.url), 'utf8'));
  const S = new MeshBuilder();
  const kx = 111320 * Math.cos(44.3 * Math.PI / 180);
  const ctx = { S, local: (la, lo) => ({ x: (lo + 3.5) * kx, z: -(la - 44.3) * 110540 }), L: { heightAt: () => 10 }, host: { group: { add() {} } } };
  const m = segmentArchModels(ctx);
  // (the placement file's own output: the arches from the segments file)
  const arches = sdoc.segments.flatMap((s) => [
    { kind: s.kind, end: 'start', title: 'KOM', sub: s.name, at: s.path[0], from: s.path[0], to: s.path[2] },
    { kind: s.kind, end: 'finish', title: 'SOMMET', sub: s.name, at: s.path.at(-1), from: s.path.at(-3), to: s.path.at(-1) }]);
  m.models.lv_segarches({ arches });
  m.finish();
  assert.equal(ctx.host.lvSegmentArches.built, sdoc.segments.length * 2);
  assert.ok(S.i.length / 3 <= sdoc.segments.length * 2 * 60, `${S.i.length / 3} triangles`);
});
