// XP and levels ([features, 12 Dec 2026], owner: "XP (points only for now; levels designed to unlock items later)").
// Pure — the app (js/app/xp-ui.js) gathers a ride's facts as it goes, shows the award on the summary, and saves it through
// the data layer (js/data/: saveXpAward / getXp) only when the ride is saved: a discarded ride earns nothing (the same rule
// as the segment efforts: js/data/ride-journal.js keeps the ride's award provisional until then).
//
// Every number to tune is in XP (what a ride earns) and LEVEL_CURVE (what a level costs); LEVEL_UNLOCKS is where a level's
// rewards will go (none have UI yet).

import { KIT_ITEMS } from './kit/catalog.js';   // [rider kit] what the levels unlock

/** What a ride earns ([1.2.1] the rescale, claude/xp-review-2026-12-14.md: ~500–600 XP a riding hour on any terrain). */
export const XP = {
  perMinute: 6,           // [1.2.1] each moving minute (paused time doesn't count): a climb's hour earns what a flat one does
  perKm: 3,               // + per whole km (demo rides: shown, never counted)
  routeFinish: 50,        // reaching a route's finish line (point to point, or the planned length's FINISH)
  routeFinishPerKm: 2,    // + per km of the finished route (a long stage is worth more than a short one)
  segment: 20,            // a timed segment completed (a KOM climb or a sprint), each time over it
  segmentFirst: 25,       // + the first time over it                        } [1.2.1] these bonuses once per segment per
  segmentPb: 30,          // + a new best on it (not the first time)          } ride (laps: the base only after that)
  segmentTop: 40,         // + the top time on its leaderboard over another profile's time (js/app/segments-ui.js)
  achievement: 100,       // an achievement unlocked (a map's: its tier, achievementXp; a General one: its own `xp`)
  workout: { finish: 100, perMinute: 2, ftpTest: 300 },   // [1.2.1] a workout ridden to its end; an FTP test instead
  race: {
    finish: 60,           // finishing a race against the bots (js/race/)
    beaten: 300,          // + this × the share of the field beaten ((field − place) / (field − 1)): the field's size doesn't pay
    podium: [150, 90, 60],   // + 1st, 2nd, 3rd
    minField: 5,          // under this many riders: the finish only
    difficulty: { easy: 0.6, medium: 1, hard: 1.4 },   // × the race's XP
    lengthKm: 20, length: [0.5, 1.5],   // × its km / 20, kept between 0.5 and 1.5
    stage: 1.25,          // [home, 14 Dec] a tour's stage: × the race's XP
    domestique: { base: 50, perPlace: 10 },   // riding for a bot leader: + per place your leader finishes above 10th
  },
  // [home, 14 Dec] (owner: "Big XP points and jerseys") a tour's end; [1.2.1] per stage of the tour
  tour: { finish: 100, gc: [150, 100, 60], jersey: 50, team: 40 },
};

/** [1.2.1] A map achievement's XP from its criteria (100 a sight or a first segment, 250 a named climb, a ride's or a
 *  total's distance, 500 all of a map's segments or sights, or 500 km — 300 mi — in all; `xp` on the achievement wins). */
export function achievementXp(a = {}) {
  if (Number.isFinite(a.xp)) return a.xp;
  const c = a.criteria || {};
  switch (c.type) {
    case 'visit': return (c.sets?.length || 1) >= 3 ? 500 : 100;
    case 'segments': return c.all ? 500 : (c.ids?.length || 0) >= 1 || (c.count || 1) >= 3 ? 250 : 100;
    case 'distance': return c.scope === 'total' && c.km >= 480 ? 500 : 250;
    default: return XP.achievement;
  }
}

/**
 * The level curve ([1.2.1]): reaching level n + 1 from level n costs base + step × (n − 1) XP, no more than cap (from
 * level 23 on), up to maxLevel: level 10 at 7,920, 20 at 28,120, 30 at 57,520, 50 at 117,520 — never more than the old
 * curve (400 + 200 × (n − 1)), so nobody's saved XP drops a level.
 */
export const LEVEL_CURVE = { base: 400, step: 120, cap: 3000, maxLevel: 50 };

/**
 * [features] What each level unlocks ({ kind: the kit slot, id, name }): [rider kit, 13 Dec] the kit catalog's level
 * rewards; a level with nothing is simply absent.
 */
export const LEVEL_UNLOCKS = (() => {   // ([rider kit, 13 Dec] the kit catalog's level rewards: js/kit/catalog.js)
  const by = new Map();
  for (const it of KIT_ITEMS) for (const r of it.unlock) if (r.type === 'level') (by.get(r.level) || by.set(r.level, []).get(r.level)).push({ kind: it.slot, id: it.id, name: it.name });
  return [...by.entries()].sort((a, b) => a[0] - b[0]).map(([level, unlocks]) => ({ level, unlocks }));
})();

/** Total XP needed to reach `level` (level 1: 0). */
export function xpForLevel(level, C = LEVEL_CURVE) {
  const L = Math.max(1, Math.min(C.maxLevel, Math.floor(level)));
  let t = 0;
  for (let n = 1; n < L; n++) t += Math.min(C.base + C.step * (n - 1), C.cap ?? Infinity);
  return t;
}

/** The level for a total: { level, xp, from: XP at this level, to: XP at the next (null at the top), progress 0–1 }. */
export function levelFor(xp, C = LEVEL_CURVE) {
  const x = Math.max(0, Math.floor(Number(xp) || 0));
  let level = 1;
  while (level < C.maxLevel && xpForLevel(level + 1, C) <= x) level++;
  const from = xpForLevel(level, C), to = level < C.maxLevel ? xpForLevel(level + 1, C) : null;
  return { level, xp: x, from, to, progress: to == null ? 1 : (x - from) / (to - from) };
}

/** The unlocks at exactly `level`, and every unlock up to and including it. */
export const unlocksAt = (level, list = LEVEL_UNLOCKS) => list.find((u) => u.level === level)?.unlocks || [];
export const unlockedBy = (level, list = LEVEL_UNLOCKS) => list.filter((u) => u.level <= level).flatMap((u) => u.unlocks);

/** A race's XP for placing `place` (1-based) of `field` riders (the user included) at a difficulty, over `km` (null: 20). */
export function raceXp(place, field, difficulty = 'medium', T = XP, km = null) {
  if (!(place >= 1) || !(field >= 1)) return 0;
  const R = T.race;
  let xp = R.finish;
  if (field >= R.minField) {
    xp += R.beaten * Math.max(0, field - place) / (field - 1);
    if (place <= 3) xp += R.podium[place - 1] || 0;
  }
  const len = km == null ? 1 : Math.min(R.length[1], Math.max(R.length[0], km / R.lengthKm));
  return Math.round(xp * (R.difficulty[difficulty] ?? 1) * len);
}

/** A race's length in km: its own, the finished route's, or the distance ridden (none: null, × 1). */
const raceKm = (f) => { const m = f.race?.distanceM ?? f.routeFinish?.distanceM ?? f.distanceM; return m > 0 ? m / 1000 : null; };

/** 1 → '1st', 2 → '2nd', 11 → '11th', 23 → '23rd'. */
function ordinal(n) {
  const t = n % 100, u = n % 10;
  return `${n}${t >= 11 && t <= 13 ? 'th' : u === 1 ? 'st' : u === 2 ? 'nd' : u === 3 ? 'rd' : 'th'}`;
}

/**
 * A ride's award from its facts:
 *   { distanceM, movingS, routeFinish: { distanceM } | null,
 *     efforts: [{ name, kind: 'climb' | 'sprint', first, pb, top }],
 *     achievements: [{ name, xp? }],
 *     workout: { name, minutes, ftpTest } | null   (ridden to its end)
 *     race: { place, field, difficulty, distanceM? } | null,
 *     tour: { id, name, stages, gcPlace, jerseys, teamWin, … } | null }
 * → { xp, items: [{ kind, label, xp }] } (items in the summary's order; zero-XP lines left out).
 */
export function rideAward(f = {}, T = XP) {
  const items = [];
  const add = (kind, label, xp) => { if (xp > 0) items.push({ kind, label, xp: Math.round(xp) }); };
  const km = Math.floor(Math.max(0, f.distanceM || 0) / 1000), min = Math.floor(Math.max(0, f.movingS || 0) / 60);
  add('distance', min ? `${min} min · ${km} km ridden` : `${km} km ridden`, min * T.perMinute + km * T.perKm);
  if (f.routeFinish) add('finish', 'Route finished', T.routeFinish + T.routeFinishPerKm * Math.floor(Math.max(0, f.routeFinish.distanceM || 0) / 1000));
  const bonused = new Set();   // ([1.2.1] a segment's first / PB / top bonuses: once a ride)
  for (const e of f.efforts || []) {
    const word = e.kind === 'climb' ? 'KOM' : 'Sprint', key = `${e.kind}:${e.id || e.name}`, bonus = !bonused.has(key);
    let xp = T.segment, tags = [];
    if (bonus && e.first) { xp += T.segmentFirst; tags.push('first time'); } else if (bonus && e.pb) { xp += T.segmentPb; tags.push('PB'); }
    if (bonus && e.top) { xp += T.segmentTop; tags.push('top time'); }
    if (tags.length) bonused.add(key);
    add('segment', `${word} · ${e.name}${tags.length ? ` (${tags.join(', ')})` : ''}`, xp);
  }
  for (const a of f.achievements || []) add('achievement', `Achievement · ${a.name}`, Number.isFinite(a.xp) ? a.xp : T.achievement);
  if (f.workout) {
    const w = f.workout;
    if (w.ftpTest) add('workout', 'FTP test finished', T.workout.ftpTest);
    else add('workout', `Workout · ${w.name || 'finished'}`, T.workout.finish + T.workout.perMinute * Math.floor(Math.max(0, w.minutes || 0)));
  }
  if (f.race) {
    const st = f.race.stage != null;
    add('race', `${st ? `Stage ${f.race.stage + 1}` : 'Race'} · ${ordinal(f.race.place)} of ${f.race.field}`, raceXp(f.race.place, f.race.field, f.race.difficulty, T, raceKm(f)) * (st ? T.race.stage : 1));
    const it = items[items.length - 1];   // ([home, 14 Dec] the placing kept on the line: the General achievements and the kit read it)
    if (it?.kind === 'race') it.race = { place: f.race.place, field: f.race.field, difficulty: f.race.difficulty || 'medium', ...(f.race.role ? { role: f.race.role, leaderPlace: f.race.leaderPlace ?? null } : {}),
      ...(st ? { stage: f.race.stage, tourId: f.race.tourId ?? null } : {}) };
    if (f.race.role === 'domestique' && f.race.leaderPlace) add('domestique', `Domestique · your leader ${ordinal(f.race.leaderPlace)}`, T.race.domestique.base + T.race.domestique.perPlace * Math.max(0, 10 - f.race.leaderPlace));
  }
  if (f.tour) {
    const t = f.tour, before = items.length, n = Math.max(1, t.stages || (t.grand ? 8 : 3));   // ([1.2.1] per stage)
    add('tour', `${t.name} · finished`, T.tour.finish * n);
    if (t.gcPlace >= 1 && t.gcPlace <= 3) add('tour', `${t.name} · ${ordinal(t.gcPlace)} overall`, T.tour.gc[t.gcPlace - 1] * n);
    for (const j of t.jerseys || []) add('tour', `${t.name} · the ${j.name} jersey`, T.tour.jersey * n);
    if (t.teamWin) add('tour', `${t.name} · best team`, T.tour.team * n);
    if (items.length > before) items[before].tour = { id: t.id, gcPlace: t.gcPlace, jerseys: (t.jerseys || []).map((j) => j.id), teamWin: !!t.teamWin, custom: !!t.custom, stageWins: t.stageWins || 0, ...(t.grand ? { grand: true } : {}) };
  }
  return { xp: items.reduce((t, i) => t + i.xp, 0), items };
}

export { ordinal };
