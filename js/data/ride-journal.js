// A ride's provisional records (11 Dec 2026, owner on discarded rides: "Remove them"). The segment efforts a ride times
// and the achievement progress and unlocks it earns are kept here, tagged with the ride's id (its start time, the
// recorder's id), and only reach the data layer (js/data/index.js dataStore()) when the ride is saved; a discarded ride's
// are dropped. A ride left neither saved nor discarded (the tab closed, a crash) is settled the way the app settles its
// unfinished ride at the next start (js/app/summary.js checkRecovery): saved with it, or dropped with it.
//
// Kept in localStorage (one key, a few kB a ride) so a reload doesn't lose them:
//   bikefree.data.v1.pending   { <rideId>: { userId, efforts: [effort…], ach: { <achievementId>: { progress, base, unlockedAt } },
//                                            xp?: { xp, items, map, demo } } }
// [features, 12 Dec] `xp`: the ride's XP award so far (js/xp.js rideAward, kept up to date by js/app/xp-ui.js), written
// with saveXpAward (id 'xp-<rideId>') when the ride is saved — a discarded ride earns nothing.
// `base`: the achievement's progress when the ride first changed it — the commit merges the ride's gain into whatever is
// saved by then (mergeProgress), so a distance total isn't overwritten by an older copy.
import { memoryStorage } from './local-adapter.js';
import { fastest } from './contract.js';

const KEY = 'bikefree.data.v1.pending';

/** The saved progress `stored`, plus what a ride added to `base` to reach `progress`. */
export function mergeProgress(stored, base, progress) {
  if (!progress) return stored ?? null;
  const out = { ...(stored || {}), ...progress };
  const union = (k) => { if (progress[k] || stored?.[k]) out[k] = [...new Set([...(stored?.[k] || []), ...(progress[k] || [])])]; };
  union('visited'); union('done');
  if (progress.best != null || stored?.best != null) out.best = Math.max(stored?.best || 0, progress.best || 0);
  if (progress.m != null) out.m = Math.round(((stored?.m || 0) + Math.max(0, progress.m - (base?.m || 0))) * 10) / 10;
  return out;
}

export function createRideJournal({ storage = null, now = () => Date.now() } = {}) {
  const st = storage || (() => { try { return globalThis.localStorage || memoryStorage(); } catch { return memoryStorage(); } })();
  const load = () => { try { return JSON.parse(st.getItem(KEY) || '{}') || {}; } catch { return {}; } };
  const save = (all) => { try { if (Object.keys(all).length) st.setItem(KEY, JSON.stringify(all)); else st.removeItem(KEY); } catch { /* full: best effort */ } };
  let seq = 0;
  const entry = (all, rideId, userId) => (all[String(rideId)] ||= { userId: String(userId), efforts: [], ach: {} });

  return {
    /** The rides with provisional records. */
    rides() { return Object.keys(load()); },
    has(rideId) { return String(rideId) in load(); },
    get(rideId) { return load()[String(rideId)] || null; },

    /** A segment effort of a ride under way → the effort kept (with its id: the same id when it's committed). */
    addEffort(rideId, effort) {
      const all = load(), e = entry(all, rideId, effort.userId), t = now();
      const rec = { ...effort, id: effort.id ?? `e${t.toString(36)}${(seq++).toString(36)}${Math.random().toString(36).slice(2, 6)}`, rideId, createdAt: effort.createdAt ?? t };
      e.efforts.push(rec);
      save(all);
      return rec;
    },

    /** A ride's provisional efforts on a segment (the rider's, real or demo), oldest first. */
    efforts(rideId, userId, segmentId, { demo = false } = {}) {
      const e = load()[String(rideId)];
      if (!e || e.userId !== String(userId)) return [];
      return e.efforts.filter((x) => x.segmentId === segmentId && !!x.demo === !!demo);
    },

    /** The best of the saved best and the ride's own efforts (and the latest, for "vs last"). */
    withRide(rideId, userId, segmentId, { best = null, last = null, demo = false } = {}) {
      const mine = this.efforts(rideId, userId, segmentId, { demo });
      return { best: fastest([best, ...mine].filter(Boolean)), last: mine.length ? mine[mine.length - 1] : last };
    },

    /** An achievement's progress after this ride's change (`base`: before the ride first changed it). */
    setProgress(rideId, userId, achievementId, progress, base = null) {
      const all = load(), a = (entry(all, rideId, userId).ach[achievementId] ||= { base: base ?? null });
      a.progress = progress;
      save(all);
    },

    unlock(rideId, userId, achievementId, at = now()) {
      const all = load(), a = (entry(all, rideId, userId).ach[achievementId] ||= { base: null });
      a.unlockedAt ??= at;
      save(all);
    },

    /** [features, 12 Dec] The ride's XP award so far ({ xp, items, map?, demo? }: js/xp.js rideAward), replacing the last. */
    setXp(rideId, userId, award) {
      const all = load(), e = entry(all, rideId, userId);
      e.xp = { xp: Math.round(award?.xp || 0), items: award?.items || [], map: award?.map ?? null, demo: !!award?.demo };
      save(all);
    },

    /** Drop a ride's provisional records (a discarded ride). */
    rollback(rideId) {
      const all = load();
      delete all[String(rideId)];
      save(all);
    },

    /**
     * Write a ride's records to the data layer (`store`: the contract) and forget them. Each one written is dropped from
     * the journal at once, so a failure part-way keeps only what's left (retried at the next settle) and a retry doesn't
     * double an effort (the same id: the device's store and Supabase's client_id).
     */
    async commit(rideId, store) {
      const id = String(rideId), e = load()[id];
      if (!e) return { efforts: 0, achievements: 0, xp: 0 };
      let efforts = 0, achievements = 0;
      const drop = (fn) => { const all = load(); if (all[id]) { fn(all[id]); if (!all[id].efforts.length && !Object.keys(all[id].ach).length && !all[id].xp) delete all[id]; save(all); } };
      for (const ef of [...e.efforts]) {
        await store.saveEffort(ef);
        efforts++;
        drop((x) => { x.efforts = x.efforts.filter((y) => y.id !== ef.id); });
      }
      const saved = Object.keys(e.ach).length ? new Map((await store.getAchievements(e.userId)).map((r) => [r.achievementId, r])) : new Map();
      for (const [achId, a] of Object.entries(e.ach)) {
        if (a.progress) await store.saveAchievementProgress(e.userId, achId, mergeProgress(saved.get(achId)?.progress, a.base, a.progress));
        if (a.unlockedAt) await store.unlockAchievement(e.userId, achId, { at: a.unlockedAt, rideId: Number.isFinite(+rideId) ? +rideId : rideId });
        achievements++;
        drop((x) => { delete x.ach[achId]; });
      }
      let xp = 0;
      if (e.xp && typeof store.saveXpAward === 'function') {   // [features, 12 Dec]
        await store.saveXpAward({ id: `xp-${id}`, userId: e.userId, rideId: Number.isFinite(+rideId) ? +rideId : rideId, ...e.xp, at: now() });
        xp = e.xp.xp;
        drop((x) => { delete x.xp; });
      }
      return { efforts, achievements, xp };
    },

    /**
     * Settle every ride's records but the one under way: `keep` (a ride id) is committed, every other one dropped.
     * → { committed, dropped } (ride ids).
     */
    async settle(store, { keep = null, except = null } = {}) {
      const out = { committed: [], dropped: [] };
      for (const id of this.rides()) {
        if (except != null && id === String(except)) continue;
        if (keep != null && id === String(keep)) { await this.commit(id, store); out.committed.push(id); } else { this.rollback(id); out.dropped.push(id); }
      }
      return out;
    },
  };
}
