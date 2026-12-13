// The data layer on Supabase (js/data/contract.js; 11 Dec 2026, owner: "prepare for eventual Supabase hosting"). It talks
// to the tables of supabase/schema.sql over Supabase's REST API (PostgREST) with plain fetch: no SDK, no dependency.
// js/app/account-ui.js makes one only when a project is configured (js/data/config.js): signed in, behind the write queue
// (js/data/sync-queue.js); signed out, for the leaderboards' reads. Without a URL and key every call throws before any
// request is made (docs/supabase.md).
//
//   createSupabaseAdapter({ url: 'https://<ref>.supabase.co', anonKey, getAccessToken?: async () => jwt | null,
//                           userId?: the signed-in user's id (the default for the calls' userId), fetch? })
//
// Writes need a signed-in user (getAccessToken: the session's access token; row-level security checks user_id against
// it). Reads of public things (segments, achievements, leaderboards) work with the anon key alone.
import { normEffort, normXpAward, assertContract } from './contract.js';

const iso = (ms) => (ms == null ? null : new Date(ms).toISOString());
const ms = (t) => (t == null ? null : typeof t === 'number' ? t : Date.parse(t));
const num = (v) => (v == null ? null : Number(v));

// rows ↔ the contract's records
export const toEffortRow = (e) => ({
  client_id: e.id != null ? String(e.id) : null, user_id: e.userId, segment_id: e.segmentId, map: e.map,
  ride_client_id: e.rideId != null ? String(e.rideId) : null, elapsed_s: e.elapsedS, avg_w: e.avgW, length_m: e.lengthM,
  splits: Array.isArray(e.splits) && e.splits.length ? e.splits : null, started_at: iso(e.startedAt), created_at: iso(e.createdAt), demo: !!e.demo,
});
export const fromEffortRow = (r) => ({
  id: r.client_id ?? r.id, serverId: r.id, userId: r.user_id, segmentId: r.segment_id, map: r.map ?? null,
  rideId: r.ride_client_id ?? null, elapsedS: num(r.elapsed_s), avgW: num(r.avg_w), lengthM: num(r.length_m),
  splits: Array.isArray(r.splits) && r.splits.length ? r.splits.map(Number) : null, startedAt: ms(r.started_at), createdAt: ms(r.created_at), demo: !!r.demo,
});
export const fromSegmentRow = (r) => ({
  id: r.id, name: r.name, sub: r.sub ?? null, kind: r.kind, map: r.map, start: [r.start_lat, r.start_lon], end: [r.end_lat, r.end_lon],
  lengthM: num(r.length_m), gainM: num(r.gain_m), avgGradePct: num(r.avg_grade_pct), maxGradePct: num(r.max_grade_pct),
  edges: r.edges || [], path: r.path || [],
});
/** A segment definition → its row (for the script that loads a map's segments with the service key). */
export const toSegmentRow = (s) => ({
  id: s.id, map: s.map, name: s.name, sub: s.sub ?? null, kind: s.kind, length_m: s.lengthM, gain_m: s.gainM ?? 0,
  avg_grade_pct: s.avgGradePct ?? 0, max_grade_pct: s.maxGradePct ?? null, start_lat: s.start[0], start_lon: s.start[1],
  end_lat: s.end[0], end_lon: s.end[1], edges: s.edges || [], path: s.path,
});
export const toRideRow = (s) => ({
  client_id: String(s.id), user_id: s.userId, map: s.map ?? null, route_id: s.routeId ?? null, name: s.name || '',
  started_at: iso(s.startedAt), timer_s: s.timerS || 0, distance_m: s.distanceM || 0, ascent_m: s.ascentM || 0,
  avg_power: s.avgPower ?? null, demo: !!s.demo,
});
export const fromRideRow = (r) => ({
  id: r.client_id, serverId: r.id, userId: r.user_id, map: r.map, routeId: r.route_id, name: r.name, startedAt: ms(r.started_at),
  timerS: num(r.timer_s), distanceM: num(r.distance_m), ascentM: num(r.ascent_m), avgPower: num(r.avg_power), demo: !!r.demo,
});

// [features, 12 Dec] XP awards (supabase/schema.sql xp_awards)
export const toXpRow = (a) => ({
  client_id: String(a.id), user_id: a.userId, ride_client_id: a.rideId != null ? String(a.rideId) : null, xp: a.xp,
  items: a.items || [], map: a.map ?? null, awarded_at: iso(a.at), demo: !!a.demo,
});
export const fromXpRow = (r) => ({
  id: r.client_id, serverId: r.id, userId: r.user_id, rideId: r.ride_client_id ?? null, xp: Number(r.xp), items: r.items || [],
  map: r.map ?? null, at: ms(r.awarded_at), demo: !!r.demo,
});

export function createSupabaseAdapter({ url = '', anonKey = '', getAccessToken = null, userId = null, fetch: fetchFn = null } = {}) {
  const base = String(url).replace(/\/+$/, '');
  const configured = () => {
    if (!base || !anonKey) throw new Error('Supabase is not configured (no project URL or anon key)');
  };
  const doFetch = (...a) => (fetchFn || globalThis.fetch)(...a);
  const uid = (u) => userId ?? u;

  /** One PostgREST request: path under /rest/v1/, query params, method, body, Prefer. */
  async function rest(path, { query = {}, method = 'GET', body, prefer } = {}) {
    configured();
    const qs = new URLSearchParams(Object.entries(query).filter(([, v]) => v != null).map(([k, v]) => [k, String(v)])).toString();
    const token = (await getAccessToken?.()) || anonKey;
    const headers = { apikey: anonKey, Authorization: `Bearer ${token}`, Accept: 'application/json' };
    if (body !== undefined) headers['Content-Type'] = 'application/json';
    if (prefer) headers.Prefer = prefer;
    const res = await doFetch(`${base}/rest/v1/${path}${qs ? `?${qs}` : ''}`, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) });
    if (!res.ok) {
      let msg = `${res.status}`;
      try { const j = await res.json(); msg = `${res.status} ${j.message || j.error || ''}`.trim(); } catch { /* not JSON */ }
      throw Object.assign(new Error(`Supabase ${method} ${path}: ${msg}`), { status: res.status });
    }
    if (res.status === 204) return null;
    const text = await res.text();
    return text ? JSON.parse(text) : null;
  }
  const eq = (v) => `eq.${v}`;
  const demoFilter = (demo) => (demo ? 'is.true' : 'is.false');

  const adapter = {
    kind: 'supabase',
    rest,   // (for tools: a raw request)

    async getSegments(map) {
      const rows = await rest('segments', { query: { select: '*', map: eq(map), active: 'is.true', order: 'id.asc' } });
      return (rows || []).map(fromSegmentRow);
    },

    async saveEffort(effort) {
      const e = normEffort({ ...effort, userId: uid(effort.userId) });
      // (upsert on the device's id: a retried sync doesn't make a second effort)
      const rows = await rest('segment_efforts', { method: 'POST', body: toEffortRow(e), query: e.id != null ? { on_conflict: 'user_id,client_id' } : {},
        prefer: e.id != null ? 'resolution=ignore-duplicates,return=representation' : 'return=representation' });
      return rows?.[0] ? fromEffortRow(rows[0]) : e;
    },

    async getSegmentEfforts(userId, segmentId, { limit = 50, demo = false } = {}) {
      const rows = await rest('segment_efforts', { query: { select: '*', user_id: eq(uid(userId)), segment_id: eq(segmentId), demo: demoFilter(demo), order: 'created_at.desc', limit } });
      return (rows || []).map(fromEffortRow);
    },

    async getBest(userId, segmentId, { demo = false } = {}) {
      const rows = await rest('segment_efforts', { query: { select: '*', user_id: eq(uid(userId)), segment_id: eq(segmentId), demo: demoFilter(demo), order: 'elapsed_s.asc,created_at.asc', limit: 1 } });
      return rows?.[0] ? fromEffortRow(rows[0]) : null;
    },

    async getLast(userId, segmentId, { demo = false, before = null } = {}) {
      const query = { select: '*', user_id: eq(uid(userId)), segment_id: eq(segmentId), demo: demoFilter(demo), order: 'created_at.desc', limit: 1 };
      if (before != null && Number.isFinite(before)) query.created_at = `lt.${iso(before)}`;
      const rows = await rest('segment_efforts', { query });
      return rows?.[0] ? fromEffortRow(rows[0]) : null;
    },

    async getLeaderboard(segmentId, { limit = 10, period = 'all' } = {}) {
      const rows = await rest(period === 'month' ? 'segment_leaderboard_month' : 'segment_leaderboard', { query: { select: '*', segment_id: eq(segmentId), order: 'rank.asc', limit } });
      return (rows || []).map((r) => ({ rank: Number(r.rank), userId: r.user_id, name: r.display_name || null, elapsedS: num(r.elapsed_s), effortId: r.effort_id, startedAt: ms(r.started_at) }));
    },

    async getAchievementCounts(map, { limit = 10 } = {}) {
      // (a function, not a table read: each rider's achievements are private to them, so only the counts come out)
      const rows = await rest('rpc/achievement_counts', { method: 'POST', body: { p_map: map ?? null, p_limit: limit } });
      return (rows || []).map((r) => ({ rank: Number(r.rank), userId: r.user_id, name: r.display_name || null, unlocked: Number(r.unlocked) }));
    },

    async getAchievements(userId) {
      const rows = await rest('user_achievements', { query: { select: '*', user_id: eq(uid(userId)) } });
      return (rows || []).map((r) => ({ achievementId: r.achievement_id, unlockedAt: ms(r.unlocked_at), rideId: r.ride_client_id ?? null, progress: r.progress ?? null }));
    },

    async saveAchievementProgress(userId, achievementId, progress) {
      await rest('user_achievements', { method: 'POST', query: { on_conflict: 'user_id,achievement_id' }, prefer: 'resolution=merge-duplicates,return=minimal',
        body: { user_id: uid(userId), achievement_id: achievementId, progress, updated_at: iso(Date.now()) } });
    },

    async unlockAchievement(userId, achievementId, { at = Date.now(), rideId = null } = {}) {
      const u = uid(userId);
      const had = await rest('user_achievements', { query: { select: 'unlocked_at', user_id: eq(u), achievement_id: eq(achievementId) } });
      if (had?.[0]?.unlocked_at) return { achievementId, unlockedAt: ms(had[0].unlocked_at), isNew: false };
      await rest('user_achievements', { method: 'POST', query: { on_conflict: 'user_id,achievement_id' }, prefer: 'resolution=merge-duplicates,return=minimal',
        body: { user_id: u, achievement_id: achievementId, unlocked_at: iso(at), ride_client_id: rideId != null ? String(rideId) : null, updated_at: iso(Date.now()) } });
      return { achievementId, unlockedAt: at, isNew: true };
    },

    async saveRideSummary(summary) {
      const s = { ...summary, userId: uid(summary.userId) };
      if (!s.userId || s.id == null) throw new Error('A ride summary needs a userId and an id');
      const rows = await rest('rides', { method: 'POST', query: { on_conflict: 'user_id,client_id' }, prefer: 'resolution=merge-duplicates,return=representation', body: toRideRow(s) });
      return rows?.[0] ? fromRideRow(rows[0]) : s;
    },

    async getRideSummaries(userId, { map = null, limit = 100 } = {}) {
      const query = { select: '*', user_id: eq(uid(userId)), order: 'started_at.desc', limit };
      if (map) query.map = eq(map);
      return ((await rest('rides', { query })) || []).map(fromRideRow);
    },

    async getStats(userId, { map = null } = {}) {
      const query = { select: '*', user_id: eq(uid(userId)), map: eq(map || 'all') };
      const r = (await rest('user_stats', { query }))?.[0];
      return { rides: r ? Number(r.rides) : 0, distanceM: num(r?.distance_m) || 0, timeS: num(r?.timer_s) || 0, ascentM: num(r?.ascent_m) || 0 };
    },

    async saveXpAward(award) {
      const a = normXpAward({ ...award, userId: uid(award.userId) });
      const rows = await rest('xp_awards', { method: 'POST', query: { on_conflict: 'user_id,client_id' }, prefer: 'resolution=merge-duplicates,return=representation', body: toXpRow(a) });
      return rows?.[0] ? fromXpRow(rows[0]) : a;
    },

    async getXp(userId) {
      const r = (await rest('user_xp', { query: { select: '*', user_id: eq(uid(userId)) } }))?.[0];
      return { xp: r ? Number(r.xp) : 0, awards: r ? Number(r.awards) : 0 };
    },

    async getXpAwards(userId, { limit = 500 } = {}) {
      const rows = await rest('xp_awards', { query: { select: '*', user_id: eq(uid(userId)), demo: 'eq.false', order: 'awarded_at.desc', limit: String(limit) } });
      return (rows || []).map(fromXpRow);
    },

    async saveProfile(profile) {
      const id = profile?.id ?? userId;
      if (!id) throw new Error('A profile needs an id');
      const rows = await rest('profiles', { method: 'POST', query: { on_conflict: 'id' }, prefer: 'resolution=merge-duplicates,return=representation',
        body: { id, display_name: (profile.name || '').slice(0, 40), updated_at: iso(Date.now()) } });
      return rows?.[0] ? { id: rows[0].id, name: rows[0].display_name } : { id, name: profile.name || '' };
    },
  };
  return assertContract(adapter);
}
