// The data layer on this device (the default; js/data/contract.js): segment efforts, achievements, ride summaries and
// profiles in localStorage (like the profiles: js/profiles.js), one key per rider and segment so a save writes a little.
//   bikefree.data.v1.efforts.<userId>.<segmentId>   [effort…] oldest first, the newest MAX_EFFORTS kept (and the bests)
//   bikefree.data.v1.effortKeys                      ["<userId>|<segmentId>"…] (the leaderboard's index)
//   bikefree.data.v1.achievements.<userId>           { <achievementId>: { unlockedAt, rideId, progress } }
//   bikefree.data.v1.rides.<userId>                  [summary…] oldest first, the newest MAX_RIDES kept
//   bikefree.data.v1.profiles                        { <id>: { id, name } }
//   bikefree.data.v1.achievementUsers                ["<userId>"…] (the achievement counts' index)
//   bikefree.data.v1.xp.<userId>                     [award…] ([features, 12 Dec] js/xp.js: one per saved ride, by id)
//   bikefree.data.v1.pending / .queue                a ride's provisional records (js/data/ride-journal.js), the sync
//                                                    queue to Supabase (js/data/sync-queue.js)
// Segment definitions come from the map's file (routes/cities/<map>-segments.json), fetched once per map.
import { normEffort, normXpAward, fastest, assertContract, monthStart } from './contract.js';

const P = 'bikefree.data.v1.';
export const MAX_EFFORTS = 200;   // per rider and segment
export const MAX_RIDES = 2000;    // per rider

/** A storage that forgets (no localStorage: a private window that refuses it, the tests). */
export function memoryStorage() {
  const m = new Map();
  return { getItem: (k) => (m.has(k) ? m.get(k) : null), setItem: (k, v) => { m.set(k, String(v)); }, removeItem: (k) => { m.delete(k); }, _map: m };
}

/** Fetches a map's segments file: [] when it has none. */
export async function fetchSegments(map, { fetch = globalThis.fetch, base = '' } = {}) {
  if (!map || typeof fetch !== 'function') return [];
  const res = await fetch(`${base}routes/cities/${map}-segments.json`);
  if (!res.ok) return [];
  const doc = await res.json();
  return Array.isArray(doc?.segments) ? doc.segments : [];
}

export function createLocalAdapter({ storage = null, loadSegments = fetchSegments, now = () => Date.now() } = {}) {
  const st = storage || (() => { try { return globalThis.localStorage || memoryStorage(); } catch { return memoryStorage(); } })();
  const read = (k, fallback) => { try { const v = st.getItem(P + k); return v == null ? fallback : JSON.parse(v); } catch { return fallback; } };
  const write = (k, v) => { try { st.setItem(P + k, JSON.stringify(v)); return true; } catch { return false; } };   // (full / refused: best effort)
  const segCache = new Map();
  let seq = 0;
  const newId = (pre) => `${pre}${now().toString(36)}${(seq++).toString(36)}${Math.random().toString(36).slice(2, 6)}`;
  const effortsOf = (userId, segmentId) => read(`efforts.${userId}.${segmentId}`, []);
  const pick = (list, demo) => list.filter((e) => !!e.demo === !!demo);

  const adapter = {
    kind: 'local',

    async getSegments(map) {
      if (!segCache.has(map)) segCache.set(map, Promise.resolve(loadSegments(map)).catch(() => { segCache.delete(map); return []; }));
      return segCache.get(map);
    },

    async saveEffort(effort) {
      const e = normEffort({ ...effort, id: effort.id ?? newId('e') }, now());
      let list = effortsOf(e.userId, e.segmentId);
      list.push(e);
      if (list.length > MAX_EFFORTS) {
        // the newest MAX_EFFORTS, and each kind's best (a PB is never forgotten)
        const keep = new Set([fastest(pick(list, false)), fastest(pick(list, true))].filter(Boolean));
        const cut = list.length - MAX_EFFORTS;
        list = list.filter((x, i) => i >= cut || keep.has(x));
      }
      write(`efforts.${e.userId}.${e.segmentId}`, list);
      const keys = read('effortKeys', []), key = `${e.userId}|${e.segmentId}`;
      if (!keys.includes(key)) { keys.push(key); write('effortKeys', keys); }
      return e;
    },

    async getSegmentEfforts(userId, segmentId, { limit = 50, demo = false } = {}) {
      return pick(effortsOf(userId, segmentId), demo).sort((a, b) => b.createdAt - a.createdAt).slice(0, limit);
    },

    async getBest(userId, segmentId, { demo = false } = {}) {
      return fastest(pick(effortsOf(userId, segmentId), demo));
    },

    async getLast(userId, segmentId, { demo = false, before = Infinity } = {}) {
      let last = null;
      for (const e of pick(effortsOf(userId, segmentId), demo)) if (e.createdAt < before && (!last || e.createdAt >= last.createdAt)) last = e;
      return last;
    },

    async getLeaderboard(segmentId, { limit = 10, period = 'all' } = {}) {
      // (on this device: its riders — the profiles — each with their best)
      const names = read('profiles', {}), from = period === 'month' ? monthStart(now()) : -Infinity;
      const rows = [];
      for (const key of read('effortKeys', [])) {
        const [userId, seg] = key.split('|');
        if (seg !== segmentId) continue;
        const b = fastest(pick(effortsOf(userId, segmentId), false).filter((e) => (e.startedAt ?? e.createdAt) >= from));
        if (b) rows.push({ userId, name: names[userId]?.name || null, elapsedS: b.elapsedS, effortId: b.id, startedAt: b.startedAt });
      }
      rows.sort((a, b) => a.elapsedS - b.elapsedS);
      return rows.slice(0, limit).map((r, i) => ({ rank: i + 1, ...r }));
    },

    async getAchievementCounts(map, { limit = 10, ids = null } = {}) {
      // (on this device: its riders — the profiles, and any rider with achievements kept here — counted over `ids`, else
      // over the achievement ids that start with the map's prefix: 'lv-' for Long Valley, '<map>-' for the others)
      const names = read('profiles', {}), want = ids ? new Set(ids) : null;
      const prefix = map === 'longvalley' ? 'lv-' : `${map}-`;
      const users = new Set([...Object.keys(names), ...read('achievementUsers', [])]);
      const rows = [];
      for (const userId of users) {
        const unlocked = Object.entries(read(`achievements.${userId}`, {})).filter(([id, a]) => a?.unlockedAt && (want ? want.has(id) : !map || id.startsWith(prefix))).length;
        if (unlocked) rows.push({ userId, name: names[userId]?.name || null, unlocked });
      }
      rows.sort((a, b) => b.unlocked - a.unlocked);
      return rows.slice(0, limit).map((r, i) => ({ rank: i + 1, ...r }));
    },

    async getAchievements(userId) {
      return Object.entries(read(`achievements.${userId}`, {})).map(([achievementId, a]) => ({
        achievementId, unlockedAt: a.unlockedAt ?? null, rideId: a.rideId ?? null, progress: a.progress ?? null }));
    },

    async saveAchievementProgress(userId, achievementId, progress) {
      const all = read(`achievements.${userId}`, {});
      all[achievementId] = { ...(all[achievementId] || {}), progress };
      write(`achievements.${userId}`, all);
    },

    async unlockAchievement(userId, achievementId, { at = now(), rideId = null } = {}) {
      const all = read(`achievements.${userId}`, {});
      const was = all[achievementId];
      if (was?.unlockedAt) return { achievementId, unlockedAt: was.unlockedAt, isNew: false };
      all[achievementId] = { ...(was || {}), unlockedAt: at, rideId };
      write(`achievements.${userId}`, all);
      const users = read('achievementUsers', []);
      if (!users.includes(String(userId))) { users.push(String(userId)); write('achievementUsers', users); }
      return { achievementId, unlockedAt: at, isNew: true };
    },

    async saveRideSummary(summary) {
      if (!summary?.userId) throw new Error('A ride summary needs a userId');
      const s = { id: summary.id ?? newId('r'), map: null, routeId: null, demo: false, ...summary };
      let list = read(`rides.${s.userId}`, []).filter((r) => r.id !== s.id);
      list.push(s);
      if (list.length > MAX_RIDES) list = list.slice(list.length - MAX_RIDES);
      write(`rides.${s.userId}`, list);
      return s;
    },

    async getRideSummaries(userId, { map = null, limit = 100 } = {}) {
      return read(`rides.${userId}`, []).filter((r) => !map || r.map === map).sort((a, b) => b.startedAt - a.startedAt).slice(0, limit);
    },

    async getStats(userId, { map = null } = {}) {
      const out = { rides: 0, distanceM: 0, timeS: 0, ascentM: 0 };
      for (const r of read(`rides.${userId}`, [])) {
        if (map && r.map !== map) continue;
        out.rides++; out.distanceM += r.distanceM || 0; out.timeS += r.timerS || 0; out.ascentM += r.ascentM || 0;
      }
      return out;
    },

    // [features, 12 Dec] XP: a saved ride's award (the same id again replaces it: a retried commit counts once)
    async saveXpAward(award) {
      const a = normXpAward(award, now());
      const list = read(`xp.${a.userId}`, []).filter((x) => x.id !== a.id);
      list.push(a);
      write(`xp.${a.userId}`, list.length > MAX_RIDES ? list.slice(list.length - MAX_RIDES) : list);
      return a;
    },

    async getXp(userId) {
      const list = read(`xp.${userId}`, []).filter((a) => !a.demo);
      return { xp: list.reduce((t, a) => t + (a.xp || 0), 0), awards: list.length };
    },

    async getXpAwards(userId, { limit = 500 } = {}) {
      return read(`xp.${userId}`, []).filter((a) => !a.demo).sort((a, b) => (b.at || 0) - (a.at || 0)).slice(0, limit);
    },

    async saveProfile(profile) {
      if (!profile?.id) throw new Error('A profile needs an id');
      const all = read('profiles', {});
      all[profile.id] = { id: profile.id, name: profile.name || '' };
      write('profiles', all);
      return all[profile.id];
    },
  };
  return assertContract(adapter);
}
