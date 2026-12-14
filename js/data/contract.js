// The data layer's contract (11 Dec 2026, owner: "prepare for eventual Supabase hosting of segments, achievements, users,
// stats"): what the app asks of wherever its records live. Two adapters implement it — js/data/local-adapter.js (this
// device: localStorage, the default) and js/data/supabase-adapter.js (a Supabase project over its REST API: written, not
// wired in) — and the app only ever talks to the contract (js/data/index.js dataStore()). docs/supabase.md: switching over.
//
// Every method is async. Records are plain objects in camelCase (the Supabase adapter maps them to the snake_case columns
// of supabase/schema.sql). Times: ms since the epoch. `userId`: the rider (on this device: the profile's id; on Supabase:
// the signed-in user's id).
//
//   getSegments(map)                                  → [segment definition] (routes/cities/<map>-segments.json's segments)
//   saveEffort(effort)                                → the effort saved, with its id and createdAt
//       effort: { userId, segmentId, map, elapsedS, avgW?, lengthM?, splits?, rideId?, startedAt?, demo? }
//       (splits: the times at k / n of the way, k = 1 … n − 1 — js/segments.js timeAt; older efforts have none)
//   getSegmentEfforts(userId, segmentId, { limit, demo })   → efforts, newest first
//   getBest(userId, segmentId, { demo })              → the fastest effort, or null
//   getLast(userId, segmentId, { demo, before })      → the latest effort (before `before`, a createdAt), or null
//   getLeaderboard(segmentId, { limit, period })      → [{ rank, userId, name, elapsedS, effortId, startedAt }] each rider's best
//                                                       (period 'all' (default) | 'month': efforts started this calendar month)
//   getAchievementCounts(map, { limit, ids })         → [{ rank, userId, name, unlocked }] who has unlocked the most on a map
//                                                       (ids: the map's achievement ids, for an adapter that can't tell)
//   getAchievements(userId)                           → [{ achievementId, unlockedAt (null: not yet), rideId, progress }]
//   saveAchievementProgress(userId, achievementId, progress)
//   unlockAchievement(userId, achievementId, { at, rideId })  → { achievementId, unlockedAt, isNew }
//   saveRideSummary(summary)                          → the summary saved
//       summary: { id, userId, map?, routeId?, name, startedAt, timerS, distanceM, ascentM, avgPower, demo? }
//   getRideSummaries(userId, { map, limit })          → summaries, newest first
//   getStats(userId, { map })                         → { rides, distanceM, timeS, ascentM }
//   saveProfile(profile)                              → { id, name, … } (a rider's public name for the leaderboards)
//   saveXpAward(award)                                → the award saved ([features, 12 Dec] js/xp.js: one per saved ride)
//       award: { id, userId, rideId?, xp, items: [{ kind, label, xp }], map?, at, demo? }   (the same id again replaces it)
//   getXp(userId)                                     → { xp, awards } the rider's total (demo rides' awards not counted)
//   getXpAwards(userId, { limit })                    → [award] the rider's saved awards, newest first, no demo ones
//                                                       ([rider kit, 13 Dec] the kit's race and segment unlocks read their lines)
//
// `demo` efforts (Demo mode: the rider holds a set speed) are kept apart: getBest / getLast / getSegmentEfforts see only
// real efforts unless asked for demo ones, and never mix the two; leaderboards never show them.

export const DATA_METHODS = [
  'getSegments', 'saveEffort', 'getSegmentEfforts', 'getBest', 'getLast', 'getLeaderboard', 'getAchievementCounts',
  'getAchievements', 'saveAchievementProgress', 'unlockAchievement',
  'saveRideSummary', 'getRideSummaries', 'getStats', 'saveProfile',
  'saveXpAward', 'getXp', 'getXpAwards',   // [features, 12 Dec] XP (js/xp.js); [rider kit] the awards themselves
];

/** Throws unless `adapter` has every method of the contract. Returns it. */
export function assertContract(adapter) {
  const missing = DATA_METHODS.filter((m) => typeof adapter?.[m] !== 'function');
  if (missing.length) throw new Error(`Data adapter ${adapter?.kind || '?'} is missing ${missing.join(', ')}`);
  return adapter;
}

/** An effort as the contract has it (fills defaults, checks the essentials). */
export function normEffort(e, now = Date.now()) {
  if (!e?.userId || !e?.segmentId) throw new Error('An effort needs a userId and a segmentId');
  if (!(Number.isFinite(e.elapsedS) && e.elapsedS > 0)) throw new Error('An effort needs a time');
  return {
    id: e.id ?? null, userId: String(e.userId), segmentId: String(e.segmentId), map: e.map ?? null,
    elapsedS: e.elapsedS, avgW: Number.isFinite(e.avgW) ? e.avgW : null, lengthM: Number.isFinite(e.lengthM) ? e.lengthM : null,
    splits: Array.isArray(e.splits) && e.splits.length && e.splits.every(Number.isFinite) ? e.splits : null,
    rideId: e.rideId ?? null, startedAt: e.startedAt ?? now, createdAt: e.createdAt ?? now, demo: !!e.demo,
  };
}

/** [features, 12 Dec] An XP award as the contract has it (fills defaults, checks the essentials). */
export function normXpAward(a, now = Date.now()) {
  if (!a?.userId || a.id == null) throw new Error('An XP award needs a userId and an id');
  const xp = Math.round(Number(a.xp));
  if (!(Number.isFinite(xp) && xp >= 0)) throw new Error('An XP award needs its XP');
  const items = Array.isArray(a.items) ? a.items.filter((i) => i && Number.isFinite(i.xp)).map((i) => ({ kind: String(i.kind || ''), label: String(i.label || ''), xp: Math.round(i.xp), ...(i.race && typeof i.race === 'object' ? { race: { place: +i.race.place || 0, field: +i.race.field || 0, difficulty: String(i.race.difficulty || 'medium'), ...(i.race.role ? { role: String(i.race.role), leaderPlace: i.race.leaderPlace ?? null } : {}), ...(i.race.stage != null ? { stage: +i.race.stage, tourId: i.race.tourId ?? null } : {}) } } : {}), ...(i.tour && typeof i.tour === 'object' ? { tour: JSON.parse(JSON.stringify(i.tour)) } : {}) })) : [];
  return { id: String(a.id), userId: String(a.userId), rideId: a.rideId ?? null, xp, items, map: a.map ?? null, at: a.at ?? now, demo: !!a.demo };
}

/** The start of the calendar month (local time) that `t` (ms) falls in, in ms. */
export function monthStart(t = Date.now()) {
  const d = new Date(t);
  return new Date(d.getFullYear(), d.getMonth(), 1).getTime();
}

/** The fastest of a list of efforts (ties: the earlier). */
export function fastest(list) {
  let best = null;
  for (const e of list) if (!best || e.elapsedS < best.elapsedS || (e.elapsedS === best.elapsedS && e.createdAt < best.createdAt)) best = e;
  return best;
}
