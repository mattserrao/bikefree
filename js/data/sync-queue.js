// Writing to Supabase through a queue on the device (11 Dec 2026: built now, switched on with a project and a signed-in
// rider — docs/supabase.md). The device's own store (js/data/local-adapter.js) stays the source of truth for everything the
// app shows; each write goes to it first, then into a persistent queue that is sent to Supabase when there is a network,
// in order, with retries.
//
//   createSyncQueue({ remote, storage?, online?, now?, setTimer?, baseDelayMs?, maxDelayMs? })
//     enqueue(method, args)   keep a write for later (and try to send it soon)
//     flush()                 send what's due, in order; stop at the first failure and retry it later (backoff)
//     size / items            what's waiting
//   createSyncedStore({ local, remote, queue })   the data contract over both: reads from the device, writes to the
//                                                 device and the queue, leaderboards from Supabase (the device's when it
//                                                 can't be reached)
//
// Idempotent: an effort and a ride carry the device's id (client_id on Supabase: on_conflict ignores / merges a second
// copy), an unlock is a no-op once unlocked, progress and a profile are the latest whole value — so a write sent twice
// (a reply lost on the way back) changes nothing. Progress and profile writes still waiting are replaced by a newer one.
// Kept in localStorage 'bikefree.data.v1.queue': [{ key, method, args, tries, nextAt }].
// Errors: offline / a server error (5xx) / 401 (a token about to be refreshed) / 408 / 429: retried after a backoff
// (baseDelayMs × 2^tries, at most maxDelayMs); any other 4xx (a row the server will never take): dropped and logged.
import { memoryStorage } from './local-adapter.js';
import { assertContract } from './contract.js';

const KEY = 'bikefree.data.v1.queue';
export const SYNCED_WRITES = ['saveEffort', 'saveAchievementProgress', 'unlockAchievement', 'saveRideSummary', 'saveProfile', 'saveXpAward'];

/** The queue's key for a write: the same key = the same record (a later one replaces it, or is the same). */
export function writeKey(method, args) {
  const [a, b] = args;
  switch (method) {
    case 'saveEffort': return `effort:${a?.userId}:${a?.id}`;
    case 'saveRideSummary': return `ride:${a?.userId}:${a?.id}`;
    case 'saveProfile': return `profile:${a?.id}`;
    case 'saveXpAward': return `xp:${a?.userId}:${a?.id}`;   // [features, 12 Dec]
    case 'saveAchievementProgress': return `progress:${a}:${b}`;
    case 'unlockAchievement': return `unlock:${a}:${b}`;
    default: return `${method}:${JSON.stringify(args)}`;
  }
}

const retryable = (err) => { const s = err?.status; return !s || s >= 500 || s === 401 || s === 408 || s === 429; };

export function createSyncQueue({ remote, storage = null, online = () => globalThis.navigator?.onLine !== false, now = () => Date.now(),
  setTimer = (fn, ms) => { const t = setTimeout(fn, ms); t?.unref?.(); return t; }, clearTimer = (t) => clearTimeout(t),
  baseDelayMs = 2000, maxDelayMs = 5 * 60 * 1000, log = () => {} } = {}) {
  const st = storage || (() => { try { return globalThis.localStorage || memoryStorage(); } catch { return memoryStorage(); } })();
  const load = () => { try { const v = JSON.parse(st.getItem(KEY) || '[]'); return Array.isArray(v) ? v : []; } catch { return []; } };
  const save = (list) => { try { if (list.length) st.setItem(KEY, JSON.stringify(list)); else st.removeItem(KEY); } catch { /* full: kept in memory only until the next save */ } };
  let flushing = null, timer = null;
  const listeners = new Set();
  const changed = () => { for (const fn of listeners) { try { fn(load().length); } catch { /* */ } } };

  const schedule = () => {
    if (timer) { clearTimer(timer); timer = null; }
    const list = load();
    if (!list.length) return;
    const at = list[0].nextAt || 0;
    timer = setTimer(() => { timer = null; q.flush(); }, Math.max(0, at - now()));
  };

  const q = {
    get size() { return load().length; },
    get items() { return load(); },
    onChange(fn) { listeners.add(fn); return () => listeners.delete(fn); },

    /** Keep a write (method of the contract, its arguments) to send to Supabase. */
    enqueue(method, args) {
      const list = load(), key = writeKey(method, args), i = list.findIndex((x) => x.key === key);
      const item = { key, method, args: JSON.parse(JSON.stringify(args)), tries: 0, nextAt: 0 };
      if (i >= 0) list[i] = { ...item, tries: list[i].tries, nextAt: list[i].nextAt };   // (the latest value, the same place in line)
      else list.push(item);
      save(list);
      changed();
      schedule();
      return key;
    },

    /** Send what's due, in order. → { sent, failed, dropped, left }. */
    flush() {
      if (flushing) return flushing;
      flushing = (async () => {
        const out = { sent: 0, failed: 0, dropped: 0, left: 0 };
        if (!online()) { out.left = load().length; return out; }
        for (;;) {
          const item = load()[0];   // (in order: one waiting out its backoff holds the rest behind it)
          if (!item || (item.nextAt || 0) > now()) break;
          try {
            await remote[item.method](...item.args);
            out.sent++;
            save(load().filter((x) => !(x.key === item.key && x.tries === item.tries && JSON.stringify(x.args) === JSON.stringify(item.args))));
          } catch (err) {
            if (!retryable(err)) {
              out.dropped++;
              log(`Sync: dropped ${item.method} (${err?.message || err})`);
              save(load().filter((x) => x.key !== item.key));
              continue;
            }
            out.failed++;
            const tries = item.tries + 1, delay = Math.min(maxDelayMs, baseDelayMs * 2 ** (tries - 1));
            save(load().map((x) => (x.key === item.key ? { ...x, tries, nextAt: now() + delay } : x)));
            break;   // (in order: the rest waits for this one)
          }
        }
        out.left = load().length;
        return out;
      })().finally(() => { flushing = null; changed(); schedule(); });
      return flushing;
    },

    /** Forget everything waiting (signing out). */
    clear() { save([]); if (timer) { clearTimer(timer); timer = null; } changed(); },
  };
  return q;
}

/** The data contract over the device's store and Supabase: see the header. */
export function createSyncedStore({ local, remote, queue }) {
  const write = (method) => async (...args) => {
    const r = await local[method](...args);
    // (the effort and the ride as the device saved them: their ids are the client ids)
    queue.enqueue(method, method === 'saveEffort' || method === 'saveRideSummary' || method === 'saveXpAward' ? [r] : args);
    return r;
  };
  const remoteFirst = (method) => async (...args) => {
    try { return await remote[method](...args); } catch { return local[method](...args); }
  };
  const store = {
    kind: 'synced', local, remote, queue,
    getSegments: (...a) => local.getSegments(...a),   // (the map's own file: the same everywhere)
    saveEffort: write('saveEffort'),
    getSegmentEfforts: (...a) => local.getSegmentEfforts(...a),
    getBest: (...a) => local.getBest(...a),
    getLast: (...a) => local.getLast(...a),
    getLeaderboard: remoteFirst('getLeaderboard'),
    getAchievementCounts: remoteFirst('getAchievementCounts'),
    getAchievements: (...a) => local.getAchievements(...a),
    saveAchievementProgress: write('saveAchievementProgress'),
    unlockAchievement: async (userId, achievementId, opts = {}) => {
      const r = await local.unlockAchievement(userId, achievementId, opts);
      queue.enqueue('unlockAchievement', [userId, achievementId, { ...opts, at: r.unlockedAt }]);
      return r;
    },
    saveRideSummary: write('saveRideSummary'),
    getRideSummaries: (...a) => local.getRideSummaries(...a),
    getStats: (...a) => local.getStats(...a),
    saveProfile: write('saveProfile'),
    saveXpAward: write('saveXpAward'),            // [features, 12 Dec] XP: kept on the device, queued for Supabase
    getXp: (...a) => local.getXp(...a),
    getXpAwards: (...a) => local.getXpAwards(...a),
  };
  return assertContract(store);
}
