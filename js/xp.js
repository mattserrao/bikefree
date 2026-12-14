// XP and levels ([features, 12 Dec 2026], owner: "XP (points only for now; levels designed to unlock items later)").
// Pure — the app (js/app/xp-ui.js) gathers a ride's facts as it goes, shows the award on the summary, and saves it through
// the data layer (js/data/: saveXpAward / getXp) only when the ride is saved: a discarded ride earns nothing (the same rule
// as the segment efforts: js/data/ride-journal.js keeps the ride's award provisional until then).
//
// Every number to tune is in XP (what a ride earns) and LEVEL_CURVE (what a level costs); LEVEL_UNLOCKS is where a level's
// rewards will go (none have UI yet).

import { KIT_ITEMS } from './kit/catalog.js';   // [rider kit] what the levels unlock

/** What a ride earns. */
export const XP = {
  perKm: 10,              // distance ridden, per whole km (demo rides: shown, never counted)
  routeFinish: 50,        // reaching a route's finish line (point to point, or the planned length's FINISH)
  routeFinishPerKm: 2,    // + per km of the finished route (a long stage is worth more than a short one)
  segment: 20,            // a timed segment completed (a KOM climb or a sprint)
  segmentFirst: 10,       // + the first time over it
  segmentPb: 30,          // + a new best on it (not the first time)
  segmentTop: 40,         // + the top time on its leaderboard (the KOM / the sprint win; the first ever time counts)
  achievement: 100,       // an achievement unlocked
  race: {
    finish: 40,           // finishing a race against the bots (js/race/)
    perBeaten: 4,         // + per rider beaten
    podium: [150, 100, 70],   // + 1st, 2nd, 3rd
    top10: 25,            // + a top-10 in a field of 15 or more (not on the podium)
    difficulty: { easy: 0.75, medium: 1, hard: 1.5 },   // × the race's XP
    stage: 1.25,          // [home, 14 Dec] a tour's stage: × the race's XP
    domestique: { base: 50, perPlace: 10 },   // riding for a bot leader: + per place your leader finishes above 10th
  },
  // [home, 14 Dec] (owner: "Big XP points and jerseys") a tour's end
  tour: { finish: 200, gc: [600, 400, 250], jersey: 250, team: 200 },
};

/**
 * The level curve: reaching level n + 1 from level n costs base + step × (n − 1) XP (level 2 at 400, 3 at 1,000, 5 at
 * 2,800, 10 at 10,800 …), up to maxLevel. A one-hour ride of ~30 km with a finish and a few segments earns ~500–700 XP.
 */
export const LEVEL_CURVE = { base: 400, step: 200, maxLevel: 50 };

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
  const n = Math.max(1, Math.min(C.maxLevel, Math.floor(level))) - 1;   // steps taken from level 1
  return n * C.base + C.step * (n * (n - 1)) / 2;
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

/** A race's XP for placing `place` (1-based) of `field` riders (the user included) at a difficulty. */
export function raceXp(place, field, difficulty = 'medium', T = XP) {
  if (!(place >= 1) || !(field >= 1)) return 0;
  const R = T.race;
  let xp = R.finish + R.perBeaten * Math.max(0, field - place);
  if (place <= 3) xp += R.podium[place - 1] || 0;
  else if (place <= 10 && field >= 15) xp += R.top10;
  return Math.round(xp * (R.difficulty[difficulty] ?? 1));
}

/** 1 → '1st', 2 → '2nd', 11 → '11th', 23 → '23rd'. */
function ordinal(n) {
  const t = n % 100, u = n % 10;
  return `${n}${t >= 11 && t <= 13 ? 'th' : u === 1 ? 'st' : u === 2 ? 'nd' : u === 3 ? 'rd' : 'th'}`;
}

/**
 * A ride's award from its facts:
 *   { distanceM, routeFinish: { distanceM } | null,
 *     efforts: [{ name, kind: 'climb' | 'sprint', first, pb, top }],
 *     achievements: [{ name }],
 *     race: { place, field, difficulty } | null }
 * → { xp, items: [{ kind, label, xp }] } (items in the summary's order; zero-XP lines left out).
 */
export function rideAward(f = {}, T = XP) {
  const items = [];
  const add = (kind, label, xp) => { if (xp > 0) items.push({ kind, label, xp: Math.round(xp) }); };
  const km = Math.floor(Math.max(0, f.distanceM || 0) / 1000);
  add('distance', `${km} km ridden`, km * T.perKm);
  if (f.routeFinish) add('finish', 'Route finished', T.routeFinish + T.routeFinishPerKm * Math.floor(Math.max(0, f.routeFinish.distanceM || 0) / 1000));
  for (const e of f.efforts || []) {
    const word = e.kind === 'climb' ? 'KOM' : 'Sprint';
    let xp = T.segment, tags = [];
    if (e.first) { xp += T.segmentFirst; tags.push('first time'); } else if (e.pb) { xp += T.segmentPb; tags.push('PB'); }
    if (e.top) { xp += T.segmentTop; tags.push('top time'); }
    add('segment', `${word} · ${e.name}${tags.length ? ` (${tags.join(', ')})` : ''}`, xp);
  }
  for (const a of f.achievements || []) add('achievement', `Achievement · ${a.name}`, T.achievement);
  if (f.race) {
    const st = f.race.stage != null;
    add('race', `${st ? `Stage ${f.race.stage + 1}` : 'Race'} · ${ordinal(f.race.place)} of ${f.race.field}`, raceXp(f.race.place, f.race.field, f.race.difficulty, T) * (st ? T.race.stage : 1));
    const it = items[items.length - 1];   // ([home, 14 Dec] the placing kept on the line: the General achievements and the kit read it)
    if (it?.kind === 'race') it.race = { place: f.race.place, field: f.race.field, difficulty: f.race.difficulty || 'medium', ...(f.race.role ? { role: f.race.role, leaderPlace: f.race.leaderPlace ?? null } : {}),
      ...(st ? { stage: f.race.stage, tourId: f.race.tourId ?? null } : {}) };
    if (f.race.role === 'domestique' && f.race.leaderPlace) add('domestique', `Domestique · your leader ${ordinal(f.race.leaderPlace)}`, T.race.domestique.base + T.race.domestique.perPlace * Math.max(0, 10 - f.race.leaderPlace));
  }
  if (f.tour) {
    const t = f.tour, before = items.length;
    add('tour', `${t.name} · finished`, T.tour.finish * (t.grand ? 2 : 1));   // ([brumes tours] the grand tour's finish: doubled)
    if (t.gcPlace >= 1 && t.gcPlace <= 3) add('tour', `${t.name} · ${ordinal(t.gcPlace)} overall`, T.tour.gc[t.gcPlace - 1]);
    for (const j of t.jerseys || []) add('tour', `${t.name} · the ${j.name} jersey`, T.tour.jersey);
    if (t.teamWin) add('tour', `${t.name} · best team`, T.tour.team);
    if (items.length > before) items[before].tour = { id: t.id, gcPlace: t.gcPlace, jerseys: (t.jerseys || []).map((j) => j.id), teamWin: !!t.teamWin, custom: !!t.custom, stageWins: t.stageWins || 0, ...(t.grand ? { grand: true } : {}) };
  }
  return { xp: items.reduce((t, i) => t + i.xp, 0), items };
}

export { ordinal };
