// The General achievements in the app ([home, 14 Dec 2026]; the rules: js/general-achievements.js). Worked out from the
// rider's saved rides (store), XP awards (their race placings), tours (PR B: setTourFacts) and earned kit — at start (so
// past rides count, unlocked without a toast) and after each saved ride (a toast for each new one). Shown first in the
// Achievements panel and counted on the home screen.
// (Part of the app: js/app.js imports every module in js/app/.)
import { catOf } from './ach-feed.js';   // [1.5.2]
import { veloFacts } from './velodrome-ui.js';   // [1.5.0]
import * as store from '../store.js';
import { dataStore } from '../data/index.js';
import { generalStatus } from '../general-achievements.js';
import { targetsIn } from '../ach-units.js';
import { goOfGeneral } from './ach-go.js';   // [1.28.0]
import { $, toast, log, profiles, fmtDist, distUnit, fmtElev, elevUnit, escapeHtml, inUnits, imperial } from './core.js';
import { kitNow } from './kit-ui.js';
import { achievementToast } from './ach-toast.js';   // [1.4.0]

let docP = null;
/** The General list, its targets in your units ([1.28.1] js/ach-units.js). */
export const loadDoc = () => (docP ||= fetch('routes/general-achievements.json').then((r) => (r.ok ? r.json() : null)).catch(() => { docP = null; return null; })).then((d) => targetsIn(d, imperial()));
let placeIndex = null;
/** Ride name → place (a catalog route's id, a city's id): "CNY · Erie Canal Towpath" (a map that is gone) → eriecanal. */
async function places() {
  if (placeIndex) return placeIndex;
  const [parks, cities] = await Promise.all([fetch('routes/parks/index.json').then((r) => r.json()).catch(() => []), fetch('routes/cities/index.json').then((r) => r.json()).catch(() => ({ cities: [] }))]);
  const byName = new Map(parks.map((p) => [String(p.name).replace(' (built-in)', ''), p.id]));
  const byCity = new Map((cities.cities || []).map((c) => [c.name, c.id]));
  placeIndex = (name) => {
    const n = String(name || '').replace(/^Demo · /, '').replace(' (built-in)', '');
    if (byName.has(n)) return byName.get(n);
    const head = n.split(' · ')[0]; if (head === 'PGH' || head === 'Pittsburgh') return 'pghoakland'; if (head === 'NYC') return 'centralpark'; if (head === 'CNY') return 'eriecanal'; if (head === 'SKAN') return 'skaneateles'; if (head === 'Out West') return 'buttevalley';   // [central park, 19 Dec 2026] rides on the old free-ride map count for the route that took its place
    return byCity.get(head) ?? byName.get(head) ?? null;
  };
  return placeIndex;
}
let tourFacts = async () => [];
/** (PR B) where the tours' results come from. */
export const setTourFacts = (fn) => { tourFacts = fn; };

async function facts() {
  const u = profiles.active?.id || 'local';
  const [rides, awards, placeOf, tours] = await Promise.all([store.listRides().catch(() => []), dataStore().getXpAwards(u).catch(() => []), places(), tourFacts().catch(() => [])]);
  const mine = rides.filter((r) => !r.demo && (r.profileId == null ? profiles.all.length <= 1 || u === profiles.all[0]?.id : r.profileId === u));
  return {
    // ([passport] a ride's route by its id first (its name may have changed since), a workout's by the route it was on)
    rides: mine.map((r) => ({ startedAt: r.startedAt, distanceM: r.summary?.distanceM || 0, ascentM: r.summary?.ascentM || 0, mode: r.mode, name: r.name, place: r.place || /^builtin-park-(.+)$/.exec(r.itemId || '')?.[1] || placeOf(r.onRoute || r.name), itemId: r.itemId, onRoute: r.onRoute, timerS: r.summary?.timerS || 0 })),
    races: awards.flatMap((a) => (a.items || []).filter((i) => i.kind === 'race').map((i) => i.race || (() => { const m = /(\d+)\D+of (\d+)/.exec(i.label); return m ? { place: +m[1], field: +m[2], difficulty: 'medium' } : null; })()).filter(Boolean)),
    // ([home, 14 Dec] tours from the awards: a tour's end, and the stages you won)
    tours: [...tours, ...awards.flatMap((a) => (a.items || []).filter((i) => i.kind === 'tour' && i.tour).map((i) => ({ id: i.tour.id, finished: true, won: i.tour.gcPlace === 1, jerseys: i.tour.jerseys || [] }))),   // ([brumes tours] which tour: its own achievements)
      { stageWins: awards.flatMap((a) => a.items || []).filter((i) => i.kind === 'race' && i.race?.stage != null && i.race.place === 1).length }],
    kit: kitNow().earned,
    velo: veloFacts(),   // [1.5.0] the velodrome's laps, best lap, events done
  };
}

/** Work out the General achievements and store the newly done (announce: a toast each, after a ride). */
export async function checkGeneral({ announce = false } = {}) {
  const doc = await loadDoc();
  if (!doc) return [];
  const u = profiles.active?.id || 'local';
  const [f, state] = await Promise.all([facts(), dataStore().getAchievements(u).catch(() => [])]);
  const have = new Set(state.filter((s) => s.unlockedAt).map((s) => s.achievementId));
  const fresh = generalStatus(doc, f).filter((x) => x.done && !have.has(x.a.id));
  for (const x of fresh) {
    try { await dataStore().unlockAchievement(u, x.a.id, { at: Date.now() }); } catch (err) { log('app', `Achievement: ${err?.message || err}`, 'debug'); continue; }
    if (announce) achievementToast({ name: x.a.name, description: x.a.description, icon: x.a.icon || 'medal', xp: x.a.xp });   // ([1.4.0])
  }
  await payGeneral(u, doc, generalStatus(doc, f).filter((x) => x.done || have.has(x.a.id)).map((x) => x.a));
  if (fresh.length) { log('app', `General achievements: ${fresh.map((x) => x.a.name).join(', ')}`, 'ok'); document.dispatchEvent(new (document.defaultView?.CustomEvent || CustomEvent)('bf:home')); }
  return fresh;
}

/**
 * [1.2.1] A General achievement's XP (its `xp` in routes/general-achievements.json): an award of its own, 'xp-general-<id>',
 * saved once (the same id again replaces it) — so the ones held before 1.2.1 are paid the first time this runs.
 */
async function payGeneral(u, doc, done) {
  if (!done.length) return;
  let paid;
  try { paid = new Set((await dataStore().getXpAwards(u, { limit: 100000 })).map((a) => a.id)); } catch { return; }
  let n = 0;
  for (const a of done) {
    const id = `xp-general-${a.id}`, xp = Math.round(a.xp || 0);
    if (!(xp > 0) || paid.has(id)) continue;
    try { await dataStore().saveXpAward({ id, userId: u, rideId: null, xp, items: [{ kind: 'achievement', label: `Achievement · ${a.name}`, xp }] }); n++; }
    catch (err) { log('app', `Achievement XP: ${err?.message || err}`, 'debug'); }
  }
  if (n) import('./xp-ui.js').then((m) => m.refreshXp()).catch(() => {});
}

/** [1.3.0] The countries the rider has a saved ride in (js/app/flags.js): their codes (the Côte des Brumes: 'BR'). */
export async function countriesRidden() {
  const [doc, f, { PLACE_FLAG }] = await Promise.all([loadDoc(), facts(), import('./flags.js')]);
  const map = { ...(doc?.countries || {}), ...PLACE_FLAG };
  return new Set(f.rides.map((r) => map[r.place]).filter(Boolean));
}

/** [passport, 27 Dec 2026] The rider's saved rides with their places, and the General list (js/app/passport-ui.js). */
export async function passportFacts() {
  const [doc, f, { PLACE_FLAG }] = await Promise.all([loadDoc(), facts(), import('./flags.js')]);
  return { doc, rides: f.rides, codeOf: { ...(doc?.countries || {}), ...PLACE_FLAG } };
}

// [1.6.2] (owner: "the app's units everywhere") a milestone's distances and climbs in your units: its name, its words, its
// progress — "100 km" is 62 mi, Everesting's 8,848 m is 29,029 ft (the metric targets themselves unchanged)
const dist = (km) => Math.round(Number(fmtDist(km * 1000, 1))).toLocaleString();
const elev = (m) => fmtElev(m).toLocaleString();
const progressOf = (x) => {
  const n = (v) => Math.floor(v).toLocaleString();
  return x.a.criteria.metric === 'km' || x.a.criteria.metric === 'rideKm' ? `${dist(x.have)} / ${dist(x.need)} ${distUnit()}`
    : x.a.criteria.metric === 'climbM' ? `${elev(x.have)} / ${elev(x.need)} ${elevUnit()}` : `${n(x.have)} / ${n(x.need)}`;
};

/**
 * [1.28.0] The n goals to show: what's begun first (the furthest along; `started`: the maps' own, segments-ui.js
 * startedGoals), then what's not begun, the easiest of each group in turn (a new rider sees five kinds, not five distances).
 */
export async function nextGoals(n, started = []) {
  const doc = await loadDoc();
  if (!doc) return started.slice(0, n);
  const u = profiles.active?.id || 'local';
  const [f, state] = await Promise.all([facts(), dataStore().getAchievements(u).catch(() => [])]);
  const on = new Set(state.filter((s) => s.unlockedAt).map((s) => s.achievementId));
  const left = generalStatus(doc, f).filter((x) => !x.done && !on.has(x.a.id) && x.need > 0).sort((x, y) => (x.a.xp - y.a.xp) || (x.need - y.need));
  const goal = (x) => ({ name: inUnits(x.a.name), description: inUnits(x.a.description), icon: x.a.icon || 'medal', pct: Math.min(1, x.have / x.need), progress: progressOf(x), go: goOfGeneral(x.a, { ridden: new Set(f.rides.map((r) => r.place).filter(Boolean)), doc }) });
  const begun = [...started, ...left.filter((x) => x.have > 0).map(goal)].sort((x, y) => y.pct - x.pct);
  const nth = new Map(), fresh = left.filter((x) => !(x.have > 0)).map((x) => { const k = nth.get(x.a.group) || 0; nth.set(x.a.group, k + 1); return { x, k }; }).sort((a, b) => a.k - b.k).map(({ x }) => goal(x));
  return [...begun, ...fresh].slice(0, n);
}

/** [1.30.0] One General achievement, for the kit it earns: { a, have, need, text, ridden, doc } (goOfGeneral's facts too), or null. */
export async function goalStatus(id) {
  const doc = await loadDoc();
  if (!doc) return null;
  const f = await facts(), x = generalStatus(doc, f).find((y) => y.a.id === id);
  return x ? { a: x.a, have: x.have, need: x.need, text: progressOf(x), ridden: new Set(f.rides.map((r) => r.place).filter(Boolean)), doc } : null;
}
/** The Achievements panel's General section (cards like a map's). */
export async function generalCards() {
  const doc = await loadDoc();
  if (!doc) return null;
  const u = profiles.active?.id || 'local';
  const [f, state] = await Promise.all([facts(), dataStore().getAchievements(u).catch(() => [])]);
  const at = new Map(state.filter((s) => s.unlockedAt).map((s) => [s.achievementId, s.unlockedAt]));
  const ridden = new Set(f.rides.map((r) => r.place).filter(Boolean));
  const rows = generalStatus(doc, f).map((x) => ({ ...x, on: at.has(x.a.id) || x.done }));
  const fmt = progressOf;   // ([1.6.2] in your units)
  let html = '';
  for (const g of [...new Set(rows.map((x) => x.a.group))]) {
    const list = rows.filter((x) => x.a.group === g).sort((x, y) => (y.on - x.on) || (y.have / y.need - x.have / x.need));
    html += `<h4 class="ach-group">${escapeHtml(g)}</h4><div class="ach-grid">` + list.map((x) => `<div class="ach${x.on ? ' on' : ''}" data-cat="${catOf(x.a, x.a.group)}"${x.on ? '' : ` data-go="${goOfGeneral(x.a, { ridden, doc })}" role="button" tabindex="0"`}><b>${escapeHtml(inUnits(x.a.name))}</b><span>${escapeHtml(inUnits(x.a.description))}</span>` +
      `<small>${x.on ? `Unlocked${at.get(x.a.id) ? ` ${new Date(at.get(x.a.id)).toLocaleDateString([], { dateStyle: 'medium' })}` : ''}` : fmt(x)}</small>` +
      `${x.on ? '' : `<i class="ach-bar"><i style="width:${Math.round((x.have / x.need) * 100)}%"></i></i>`}</div>`).join('') + '</div>';
  }
  return { html, got: rows.filter((x) => x.on).length, total: rows.length };
}

// (past rides count: worked out once the kit is known)
setTimeout(() => checkGeneral().catch(() => {}), 1500);
