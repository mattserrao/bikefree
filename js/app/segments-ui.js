// Timed segments and achievements on the ride (11 Dec 2026, owner: "KOMs and sprints", "landmark achievements"): the map's
// segments (js/segments.js) timed as you ride over them, a small banner while you're on one (its name, length and grade,
// the time and the gap to your best), its result at the finish (the time, a PB or not, the gap to your best and to your last
// attempt), the ride's segments in the summary, the achievements (js/achievements.js) unlocked with a toast, and the
// Achievements panel on the menu (your achievements and your segment bests). Everything is kept through the data layer
// (js/data/: this device by default).
// [11 Dec, owner: discarded rides "Remove them"] A ride's efforts and the achievement progress and unlocks it earns are
// provisional (js/data/ride-journal.js, tagged with the ride's id) until the ride is saved; a discarded ride's are dropped,
// and an unfinished one's go with it (saved or dropped at the next start: js/app/summary.js checkRecovery).
// [11 Dec] Efforts keep split times (js/segments.js timeAt: the live gap follows your best's own pace), and passing a
// climb's km marker shows a message (js/markers.js; Settings › Climb marker messages).
// (Part of the app: js/app.js imports every module in js/app/.)
import { sound } from '../sound.js';
import { CATEGORIES, catOf, buildFeed, levelTimes } from './ach-feed.js';   // [1.5.2]
import { ACH_ICONS } from './ach-toast.js';
import { settled } from './flip.js';
import { goOfMap, routeFor } from './ach-go.js';   // [1.28.0]
import { swatchCss, kitSeen } from './kit-ui.js';
import { routeAt } from '../gpx.js';
import { SegmentTracker, segmentLabel, liveGap, fmtSegTime, fmtGap, segmentMapOf, segmentsOnLine, segmentOnTraversal, timeAt } from '../segments.js';
import { AchievementTracker } from '../achievements.js';
import { targetsIn } from '../ach-units.js';
import { dataStore, createRideJournal } from '../data/index.js';
import { collectClimbMarkers, MarkerTracker, markerMessage } from '../markers.js';
import { $, toast, log, profiles, session, settings, imperial, fmtDist, distUnit, escapeHtml, inUnits } from './core.js';
import { noteEffort, noteAchievement, xpRideEnded } from './xp-ui.js';
import { achievementToast } from './ach-toast.js';   // [1.4.0]   // [features, 12 Dec] XP

/** The rides' provisional records (js/data/ride-journal.js). */
export const rideJournal = createRideJournal();
/** The ride under way's id (the recorder's: its start time), or null before it starts. */
const rideIdNow = () => session.recorder?.startedAt ?? null;

/** The maps with segments or achievements: routes/cities/segment-maps.json ("bikefree-segment-maps-1", written by
 *  tools/segments/build_segments.mjs from the routes/cities/<map>-segments.json and -achievements.json files present —
 *  graph maps and scene routes alike): [{ id, name, kind: 'graph' | 'scene', segments, achievements }]. */
let mapsIndex = null;
export function segmentMaps() {
  mapsIndex ||= fetch('routes/cities/segment-maps.json').then((r) => (r.ok ? r.json() : null)).then((d) => (Array.isArray(d?.maps) ? d.maps : null))
    .catch(() => null).then((list) => { if (!list) mapsIndex = null; return list; });   // (a failed load is tried again next time)
  return mapsIndex;
}
const RESULT_S = 10;           // the finish's result stays up this long (under the next segment's banner if one starts)
const COUNT_M = 100;           // [segments fix, owner: "countdown in the last 100 m"] the "starts in" banner counts down from here
const SAVE_EVERY_MS = 20000;   // the achievements' progress is saved this often (and at the end of a ride)

const achDocs = new Map();     // map → Promise<achievements file | null>
const markerDocs = new Map();  // map → Promise<[climb km marker] | null>
/** A map's climb km markers (js/markers.js), from its heroes file — graph maps have one (Long Valley's bornes today). */
function loadMarkers(map, kind) {
  if (kind && kind !== 'graph') return Promise.resolve(null);
  if (!markerDocs.has(map)) {
    markerDocs.set(map, fetch(`routes/cities/${map}-heroes.json`).then((r) => (r.ok ? r.json() : null)).then((d) => { const m = collectClimbMarkers(d); return m.length ? m : null; })
      .catch(() => { markerDocs.delete(map); return null; }));
  }
  return markerDocs.get(map);
}
function loadAchievementsDoc(map) {
  if (!achDocs.has(map)) {
    achDocs.set(map, fetch(`routes/cities/${map}-achievements.json`).then((r) => (r.ok ? r.json() : null)).catch(() => { achDocs.delete(map); return null; }));
  }
  return achDocs.get(map).then((d) => targetsIn(d, imperial()));   // ([1.28.1] its distances in your units)
}

/** The map a route rides on (js/segments.js segmentMapOf: a graph map's id, else its scene's), or null. */
export const mapOf = segmentMapOf;
/** The route the rider is on now (a route, or a free ride's / workout's network scenery) and where on it. */
function riderSpot() {
  const r = session.mode === 'route' ? session.route : session.sceneryRoute;
  if (!r?.lat?.length) return null;
  const pos = session.mode === 'route' ? session.routePos : session.sceneryPos;
  return { route: r, map: mapOf(r), ...routeAt(r, pos) };
}

const userId = () => profiles.active?.id || 'local';
const isDemo = () => session.demoSpeedMps != null;

// ---------- The ride's state ----------
const S = {
  map: null, loading: null, tracker: null, ach: null, achUser: null, markers: null,
  live: new Map(),     // seg id → { def, best, last } (looked up at the start)
  hist: new Map(),     // [segments fix] seg id → { best, last, loaded }: looked up as you come to it (no "first attempt" flicker)
  result: null,        // { html, until } the last finish's result on the banner
  rideEfforts: [],     // this ride's finished segments, for the summary
  lastDist: 0, lastPosAt: 0, lastSaveAt: 0,
};

async function useMap(map) {
  if (S.map === map && S.achUser === userId()) return;
  S.map = map; S.tracker = null; S.ach = null; S.markers = null; S.live.clear(); S.hist.clear(); S.achUser = userId();
  if (!map) return;
  const want = map, user = S.achUser;
  S.loading = (async () => {
    // (only the maps that have data: no request for one that hasn't — the list unknown (offline), try anyway)
    const list = await segmentMaps();
    const entry = list?.find((m) => m.id === map);
    if (list && !entry) return;
    const [defs, doc, state, markers] = await Promise.all([
      dataStore().getSegments(map).catch(() => []),
      loadAchievementsDoc(map),
      dataStore().getAchievements(user).catch(() => []),
      settings.kmMarkers === false ? null : loadMarkers(map, entry?.kind),
    ]);
    if (S.map !== want || S.achUser !== user) return;
    S.tracker = defs.length ? new SegmentTracker(defs) : null;
    S.ach = doc ? new AchievementTracker(doc, { state: withPending(state, user), segments: defs }) : null;
    S.markers = markers ? new MarkerTracker(markers) : null;
    S.lastDist = session.distanceM;
    if (defs.length || doc) log('app', `${map}: ${defs.length} timed segments, ${doc?.achievements?.length || 0} achievements`, 'debug');
  })().finally(() => { S.loading = null; });
}

/** The saved achievement records with the ride under way's provisional ones on top (a reload mid-ride keeps them). */
function withPending(state, user) {
  const p = rideIdNow() != null ? rideJournal.get(rideIdNow()) : null;
  if (!p || p.userId !== String(user)) return state;
  const byId = new Map((state || []).map((r) => [r.achievementId, { ...r }]));
  for (const [id, a] of Object.entries(p.ach)) {
    const r = byId.get(id) || { achievementId: id, unlockedAt: null, rideId: null, progress: null };
    if (a.progress) r.progress = a.progress;
    if (a.unlockedAt && !r.unlockedAt) r.unlockedAt = a.unlockedAt;
    byId.set(id, r);
  }
  return [...byId.values()];
}

/** [segments fix] Your best and last on a segment (this ride's provisional efforts included), looked up once and kept:
 *  { best, last, loaded } — `loaded` false while the lookup runs. */
function history(def) {
  let h = S.hist.get(def.id);
  if (h) return h;
  h = { best: null, last: null, loaded: false };
  S.hist.set(def.id, h);
  const demo = isDemo(), u = userId();
  Promise.all([dataStore().getBest(u, def.id, { demo }), dataStore().getLast(u, def.id, { demo })]).then(([best, last]) => {
    Object.assign(h, rideIdNow() != null ? rideJournal.withRide(rideIdNow(), u, def.id, { best, last, demo }) : { best, last });
  }).catch((err) => log('app', `Segment history: ${err?.message || err}`, 'debug')).finally(() => { h.loaded = true; });
  return h;
}

/** [segments fix] What a screen reader hears: the start, the finish and leaving a segment — not every tick's redraw. */
function say(text) { const el = $('hKomSay'); if (el) el.textContent = text; }
const kindTag = (def) => `<span class="kom-kind ${def.kind}">${def.kind === 'climb' ? 'KOM' : 'Sprint'}</span>`;
const kindWord = (def) => (def.kind === 'climb' ? 'KOM' : 'Sprint');

// ---------- The banner (ride screen, top centre) ----------
function bannerHtml(def, elapsedS, frac, best, loaded = true) {
  const gap = liveGap(best, frac, elapsedS);
  const toGo = Math.max(0, def.lengthM * (1 - frac));
  const pct = Math.max(0, Math.min(100, frac * 100)), ghost = ghostFrac(best, elapsedS);
  return `<div class="kom-head"><span class="kom-kind ${def.kind}">${def.kind === 'climb' ? 'KOM' : 'Sprint'}</span><span class="kom-name">${escapeHtml(segmentLabel(def, { imperial: imperial() }).split(' · ').slice(1).join(' · '))}</span></div>
    <div class="kom-line"><b>${fmtSegTime(elapsedS)}</b>${gap == null ? (!loaded ? '<small>&nbsp;</small>' : best ? `<small>best ${fmtSegTime(best.elapsedS)}</small>` : '<small>first attempt</small>') : `<small class="${gap <= 0 ? 'ahead' : 'behind'}">${fmtGap(gap)} vs best</small>`}<small>${fmtDist(toGo, 1)} ${distUnit()} to go</small></div>
    <div class="kom-bar"><i style="width:${pct.toFixed(1)}%"></i>${ghost == null ? '' : `<b class="kom-ghost" style="left:${(ghost * 100).toFixed(1)}%" title="Your best"></b>`}</div>`;
}
/** [menu review] Where your best was at this time into the segment (0–1), or null. */
function ghostFrac(best, elapsedS) {
  if (!best || !(best.elapsedS > 0)) return null;
  if (elapsedS >= best.elapsedS) return 1;
  let a = 0, b = 1;
  for (let k = 0; k < 18; k++) { const m = (a + b) / 2; if (timeAt(best, m) < elapsedS) a = m; else b = m; }
  return a;
}
function setBanner(el, cls, html) {
  if (el.className !== cls) el.className = cls;
  if (el.innerHTML !== html) el.innerHTML = html;   // (only on a change: no redraw for nothing)
  el.hidden = false;
}
function renderBanner() {
  const el = $('hKom');
  if (!el) return;
  const now = performance.now();
  const result = S.result && now < S.result.until ? S.result : null;
  if (!result) S.result = null;
  const active = S.tracker?.active || [], starting = S.tracker?.starting || [];
  if (active.length || starting.length) {
    // (the one furthest along: segments seldom overlap; an attempt under way before a start still being confirmed)
    const live = active.length ? active.reduce((x, y) => (y.frac > x.frac ? y : x)) : null;
    const go = live ? null : starting[0];
    const def = live ? live.seg : go.seg, h = history(def);
    const frac = live ? live.frac : Math.min(1, go.s / Math.max(1, def.lengthM || 1));
    // [segments fix] a result still on show (back-to-back segments): one line under the new banner, not gone
    const prev = result && result.segId !== def.id ? `<div class="kom-prev">${result.line}</div>` : '';
    // [segments fix, owner: "GO banner flash"] across the start line: GO, then the live banner once you're on it
    const goNow = go || (live && live.elapsedS < 2.5);
    setBanner(el, `glass kom-banner live${goNow ? ' go' : ''}`, (goNow ? '<div class="kom-go">GO</div>' : '') + bannerHtml(def, live ? live.elapsedS : go.elapsedS, frac, h.best, h.loaded) + prev);
  } else if (result) {
    setBanner(el, `glass kom-banner done${result.pb ? ' pb' : ''}${result.left ? ' left' : ''}`, result.html);
  } else if (S.soon) {
    // ([menu review] a segment coming up: its name and how far, from 800 m out; [segments fix] counting down the last 100 m)
    const near = S.soon.inM <= COUNT_M, step = imperial() ? 10 / 3.28084 : 10;
    const count = near ? `${imperial() ? Math.ceil(S.soon.inM * 3.28084 / 10) * 10 : Math.ceil(S.soon.inM / 10) * 10} ${imperial() ? 'ft' : 'm'}` : null;
    const html = `<div class="kom-head">${kindTag(S.soon)}<span class="kom-name">${escapeHtml(S.soon.name)}</span></div>` +
      (near ? `<div class="kom-count">${S.soon.inM < step / 2 ? 'GO' : count}</div>` : '') +
      `<div class="kom-line"><small>${near ? 'to the start' : `starts in ${fmtDist(S.soon.inM, 1)} ${distUnit()}`}</small>${S.soon.best ? `<small>best ${fmtSegTime(S.soon.best)}</small>` : ''}</div>`;
    setBanner(el, `glass kom-banner soon${near ? ' near' : ''}`, html);
  } else {
    el.hidden = true;
  }
}

/** One line for a result shown under the next segment's banner: "✓ Quai des Lanternes 1:02.3 · PB". */
function resultLine(def, r) {
  const tag = r.pb && r.deltaBest != null ? ' <em class="kom-pb">PB</em>' : r.deltaBest != null ? ` <small class="${r.deltaBest <= 0 ? 'ahead' : 'behind'}">${fmtGap(r.deltaBest)}</small>` : '';
  return `✓ ${escapeHtml(def.name)} <b>${fmtSegTime(r.elapsedS)}</b>${tag}`;
}
function resultHtml(def, r) {
  const parts = [];
  if (r.deltaBest != null) parts.push(`<small class="${r.deltaBest <= 0 ? 'ahead' : 'behind'}">${fmtGap(r.deltaBest)} vs best</small>`);
  if (r.deltaLast != null) parts.push(`<small class="${r.deltaLast <= 0 ? 'ahead' : 'behind'}">${fmtGap(r.deltaLast)} vs last</small>`);
  return `<div class="kom-head"><span class="kom-kind ${def.kind}">${def.kind === 'climb' ? 'KOM' : 'Sprint'}</span><span class="kom-name">${escapeHtml(def.name)}</span>${r.pb && r.deltaBest != null ? ' <em class="kom-pb">PB</em>' : ''}</div>
    <div class="kom-line"><b>${fmtSegTime(r.elapsedS)}</b>${parts.join('') || '<small>first attempt</small>'}${r.avgW ? `<small>${Math.round(r.avgW)} W</small>` : ''}</div>`;
}

// ---------- Segment events ----------
function onStart(def) {
  // (the history: looked up as you came to the start — history() — and this ride's own provisional efforts with it, so a
  //  second time up the same climb is against the first)
  S.live.set(def.id, history(def));
  document.dispatchEvent(new (document.defaultView?.CustomEvent || CustomEvent)('bf:segment', { detail: { phase: 'start', def, best: S.live.get(def.id)?.best || null } }));   // ([1.3.2] the PB's ghost: js/app/ghost-ui.js)
  log('app', `Segment: ${segmentLabel(def)}`, 'ok');
  say(`${kindWord(def)} ${def.name} started`);
  sound.cue('segment');   // [1.32.0]
}

async function onFinish(ev) {
  const def = ev.seg, entry = S.live.get(def.id) || { best: null, last: null };
  S.live.delete(def.id);
  S.hist.delete(def.id);   // (looked up again next time: this effort is in the ride's journal now)
  document.dispatchEvent(new (document.defaultView?.CustomEvent || CustomEvent)('bf:segment', { detail: { phase: 'end', def } }));
  const { best, last } = entry, demo = isDemo();
  // [workouts on routes, 14 Dec] (owner: segment times in a workout are kept, never PRs or leaderboard times) in ERG the
  // trainer set the power: the time shows and stays in this ride's list, but isn't saved as an effort, can't be a PB and
  // earns no effort XP; achievements still count
  if (session.inWorkout) {
    S.rideEfforts.push({ def, elapsedS: ev.elapsedS, avgW: ev.avgW, deltaBest: null, deltaLast: null, pb: false, first: false, demo, workout: true, pos: session.mode === 'route' ? session.routePos : null });
    const line = `✓ ${escapeHtml(def.name)} <b>${fmtSegTime(ev.elapsedS)}</b> <small>workout · not a PB</small>`;
    S.result = { segId: def.id, html: `<div class="kom-head"><span class="kom-kind ${def.kind}">${def.kind === 'climb' ? 'KOM' : 'Sprint'}</span><span class="kom-name">${escapeHtml(def.name)}</span></div><div class="kom-line"><b>${fmtSegTime(ev.elapsedS)}</b><small>workout · not a PB or leaderboard time</small></div>`, line, until: performance.now() + RESULT_S * 1000, pb: false };
    log('app', `${def.name}: ${fmtSegTime(ev.elapsedS)} (in a workout: not saved as a PB or leaderboard time)`, 'ok');
    sound.cue('segment-done');   // [1.32.0]
    if (S.ach) unlocked(S.ach.onSegment(def.id, Date.now(), ev.elapsedS));
    return;
  }
  const r = { elapsedS: ev.elapsedS, avgW: ev.avgW, deltaBest: best ? ev.elapsedS - best.elapsedS : null, deltaLast: last ? ev.elapsedS - last.elapsedS : null };
  r.pb = !best || ev.elapsedS < best.elapsedS;
  // ([segments fix] where on the route it finished: a lap's second time over it ticks its own band, not the first's)
  S.rideEfforts.push({ def, ...r, first: !best, demo, pos: session.mode === 'route' ? session.routePos : null });
  // ([menu review] a route with several segments: how many of them this ride has done)
  const onR = session.mode === 'route' ? segmentsOnRoute(session.route) || [] : [];
  const ids = new Set(onR.map((x) => x.def.id)), doneN = new Set(S.rideEfforts.filter((e) => ids.has(e.def.id)).map((e) => e.def.id)).size;
  const tally = ids.size > 1 ? `<div class="kom-tally">${doneN} of ${ids.size} segments on this route</div>` : '';
  S.result = { segId: def.id, html: resultHtml(def, r) + tally, line: resultLine(def, r), until: performance.now() + RESULT_S * 1000, pb: r.pb && !!best };
  say(`${def.name}: ${fmtSegTime(ev.elapsedS)}${r.pb ? (best ? ', new PB' : ', first time') : r.deltaBest != null ? `, ${fmtGap(r.deltaBest)} versus best` : ''}`);
  log('app', `${def.name}: ${fmtSegTime(ev.elapsedS)}${r.pb ? (best ? ' — new PB' : ' — first time') : ''}${r.deltaBest != null ? ` (${fmtGap(r.deltaBest)} vs best)` : ''}`, 'ok');
  // ([segments fix, owner: "banner only"] a PB is the banner's: no toast as well)
  // (provisional until the ride is saved: js/data/ride-journal.js; a ride not being recorded keeps nothing)
  const rid = rideIdNow();
  let heard = false;
  if (rid != null) {
    try {
      rideJournal.addEffort(rid, { userId: userId(), segmentId: def.id, map: def.map, elapsedS: ev.elapsedS, avgW: ev.avgW, lengthM: def.lengthM,
        splits: ev.splits?.length ? ev.splits : null, startedAt: Date.now() - ev.elapsedS * 1000, demo });
    } catch (err) { log('app', `Could not keep the segment time: ${err?.message || err}`, 'error'); }
  }
  if (S.ach) unlocked(S.ach.onSegment(def.id, Date.now(), ev.elapsedS));   // ([km18, 12 Dec] the time, for a timed achievement)
  // [features, 12 Dec] XP: the effort (a first time, a PB, the top time on the segment's leaderboard: the KOM / the win)
  if (rid != null) {
    const top = demo ? Promise.resolve(false) : dataStore().getLeaderboard(def.id, { limit: 1 }).then((rows) => !!rows?.[0] && String(rows[0].userId) !== String(userId()) && ev.elapsedS < rows[0].elapsedS).catch(() => false);   // ([1.2.1] over another profile's time: your own top is a PB; [1.32.0] the catch was inside this comment: no leaderboard, no XP)
    heard = true; effortSound(r, best, top);
    top.then((t) => { if (t && r.pb) document.dispatchEvent(new (document.defaultView?.CustomEvent || CustomEvent)('bf:celebrate', { detail: { kind: 'segment-top' } })); return t; }).then((t) => noteEffort({ id: def.id, name: def.name, kind: def.kind, first: !best, pb: r.pb && !!best, top: t && r.pb, map: def.map }));
  }
  if (!heard) effortSound(r, best, Promise.resolve(false));
}
/** [1.32.0] The top time on the segment: its fanfare; else a PB's; else (or the first time over it) that it's done. The
 *  leaderboard may be online: after 1 s without it, as if it had no answer. */
function effortSound(r, best, top) {
  const plain = () => sound.cue(r.pb && best ? 'best' : 'segment-done');
  if (!r.pb) { plain(); return; }
  let done = false;
  const go = () => { if (!done) { done = true; plain(); } };
  const wait = setTimeout(go, 1000);
  top.then((t) => { clearTimeout(wait); if (t) { done = true; sound.cue('kom'); } else go(); });
}

function unlocked(list) {
  for (const a of list || []) {
    achievementToast(a);   // ([1.4.0] a card with its icon, twice as long)
    log('app', `Achievement unlocked: ${a.name}`, 'ok');
    if (rideIdNow() != null) { rideJournal.unlock(rideIdNow(), S.achUser || userId(), a.id); noteAchievement({ ...a, name: inUnits(a.name) }); }   // (saved with the ride; [features] its XP too)
  }
  if (list?.length) saveProgress(true);
}

function saveProgress(force = false, rid = rideIdNow()) {
  const now = performance.now();
  if (!S.ach || (!force && now - S.lastSaveAt < SAVE_EVERY_MS)) return;
  if (rid == null) return;   // (no ride recorded yet: kept in the tracker until there is one)
  S.lastSaveAt = now;
  const u = S.achUser || userId();
  for (const { achievementId, progress, base } of S.ach.takeDirty()) {
    try { rideJournal.setProgress(rid, u, achievementId, progress, base); } catch (err) { log('app', `Could not keep achievement progress: ${err?.message || err}`, 'debug'); }
  }
}

// ---------- Each clock tick ----------
function onTick() {
  const spot = riderSpot();
  const map = spot?.map || null;
  if (map !== S.map || (map && S.achUser !== userId())) useMap(map);
  if (!spot || !map || S.loading) { renderBanner(); return; }
  const distM = session.distanceM;
  if (distM < S.lastDist - 1) { S.ach?.newRide(); S.tracker?.reset(); S.markers?.reset(); S.live.clear(); S.hist.clear(); }   // (a new ride)
  if (S.tracker) {
    for (const ev of S.tracker.update({ lat: spot.lat, lon: spot.lon, distM, timeS: session.rideS ?? session.movingS, power: session.power })) {
      if (ev.type === 'start') onStart(ev.seg);
      else if (ev.type === 'finish') onFinish(ev);
      else if (ev.type === 'abort') {
        S.live.delete(ev.seg.id); log('app', `Segment ${ev.seg.name}: left it (${ev.reason})`, 'debug');
        document.dispatchEvent(new (document.defaultView?.CustomEvent || CustomEvent)('bf:segment', { detail: { phase: 'end', def: ev.seg } }));
        // ([menu review] not gone without a word: a line for a few seconds; a ride's restart says nothing)
        if (ev.reason !== 'reset') {
          const why = ev.reason === 'back' ? 'Turned back' : 'Left the segment';
          S.result = { segId: ev.seg.id, html: `<div class="kom-head">${kindTag(ev.seg)}<span class="kom-name">${escapeHtml(ev.seg.name)}</span></div><div class="kom-line"><small>${why} · not timed</small></div>`,
            line: `${escapeHtml(ev.seg.name)} · not timed`, until: performance.now() + 3500, pb: false, left: true };
          say(`${ev.seg.name}: ${why.toLowerCase()}, not timed`);
        }
      }
    }
  }
  // a climb's km marker passed on the way up: its message (Settings › Climb marker messages)
  if (S.markers && session.running && settings.kmMarkers !== false) {
    for (const m of S.markers.update({ lat: spot.lat, lon: spot.lon, ele: spot.ele })) {
      toast(markerMessage(m, { imperial: imperial() }));
      log('app', `Marker: ${markerMessage(m)}`, 'debug');
    }
  }
  if (S.ach && session.running) {
    const dm = distM - S.lastDist;
    if (dm > 0 && dm < 2000) unlocked(S.ach.onDistance(dm));
    const now = performance.now();
    if (now - S.lastPosAt > 1000) { S.lastPosAt = now; unlocked(S.ach.onPosition(spot.lat, spot.lon)); }
    saveProgress();
  }
  S.lastDist = distM;
  updateSoon();
  renderBanner();
}
session.addEventListener('tick', onTick);

// ---------- [menu review, 11 Dec] where the segments are on a route ----------
// (the route's line every 20 m against the map's segments: js/segments.js segmentsOnLine; once per route and path
//  version, kept here for the ride's profile and the menu's preview)
const defsByMap = new Map();
/** A map's segment definitions (cached). */
export function segmentDefs(map) {
  if (!map) return Promise.resolve([]);
  if (!defsByMap.has(map)) defsByMap.set(map, dataStore().getSegments(map).catch(() => { defsByMap.delete(map); return []; }));
  return defsByMap.get(map);
}
const onRoute = new WeakMap();   // route → { key, list, pending }
const routeKey = (r) => `${r.dist?.length || 0}:${r.netRide?.version ?? ''}`;
/** The segments on a route: [{ def, fromM, toM }] in its own metres — at once from the cache (null while it's worked out;
 *  `onReady` is called when it is). */
export function segmentsOnRoute(r, onReady = null) {
  if (!r?.lat?.length || !r.dist?.length) return [];
  const map = mapOf(r); if (!map) return [];
  const key = routeKey(r), c = onRoute.get(r);
  if (c?.key === key) { if (c.list) return c.list; if (onReady) c.waiting.add(onReady); return null; }
  const entry = { key, list: null, waiting: new Set(onReady ? [onReady] : []) };
  onRoute.set(r, entry);
  segmentDefs(map).then((defs) => {
    const pts = [];
    for (let i = 0; i < r.dist.length; i += 2) pts.push({ lat: r.lat[i], lon: r.lon[i], m: r.dist[i] });
    entry.list = defs.length ? segmentsOnLine(defs, pts) : [];
    for (const f of entry.waiting) f(entry.list);
    entry.waiting.clear();
  });
  return null;
}
/**
 * [segments fix, owner: "name it on the junction prompt"] The segment a junction's way on leads onto: the map's segment
 * whose first edge is that arm (same edge, same direction) — { def, inM: metres from the junction to its start } or null.
 * `t`: the arm's traversal { e: { id, len }, dir: ±1 } (js/network.js optionsAt). From the cached definitions (null the
 * first time, while they load).
 */
const defsNow = new Map();   // map → definitions, once loaded
export function segmentOnArm(map, t) {
  if (!map || !t?.e) return null;
  if (!defsNow.has(map)) { defsNow.set(map, null); segmentDefs(map).then((d) => defsNow.set(map, d || [])); return null; }
  const defs = defsNow.get(map);
  if (!defs) return null;
  return segmentOnTraversal(defs, t);
}

/** The profile's bands for a route (views.js drawProfile `bands`), the ride's own results marking the ones done. */
export function segmentBands(r, pos = null) {
  const list = segmentsOnRoute(r) || [];
  return list.map((x) => {
    // ([segments fix] the effort that finished at this band's end: a lap's band isn't ticked by an earlier lap's effort)
    const e = pos != null && x.toM <= pos + 5 ? S.rideEfforts.findLast((f) => f.def.id === x.def.id && (f.pos == null || Math.abs(f.pos - x.toM) < 150)) : null;
    return { from: x.fromM, to: x.toM, kind: x.def.kind, name: x.def.name, state: e ? (e.pb && !e.first ? 'pb' : 'done') : null };
  });
}
/** Your best on a segment as "m:ss.s", or null. */
export async function bestOf(segId) {
  try { const b = await dataStore().getBest(userId(), segId, { demo: false }); return b?.elapsedS > 0 ? fmtSegTime(b.elapsedS) : null; } catch { return null; }
}
function updateSoon() {
  S.soon = null;
  const r = session.mode === 'route' ? session.route : null;
  if (!r || S.tracker?.active?.length) return;
  const pos = session.routePos, list = segmentsOnRoute(r) || [];
  // ([segments fix] kept up to the start line — and a little past it, till the tracker takes over — so the banner never
  //  goes blank at the gantry)
  const next = list.find((x) => x.fromM > pos - 15 && x.fromM - pos < 800);
  if (!next || S.tracker?.starting?.length) return;
  history(next.def);   // (looked up now: the banner has your best from the first metre)
  S.soon = { name: next.def.name, kind: next.def.kind, inM: Math.max(0, next.fromM - pos), best: S.bestCache?.get(next.def.id) ?? null };
  if (!S.bestCache?.has(next.def.id)) {
    (S.bestCache ||= new Map()).set(next.def.id, null);
    dataStore().getBest(userId(), next.def.id, { demo: isDemo() }).then((b) => S.bestCache.set(next.def.id, b?.elapsedS ?? null)).catch(() => {});
  }
}

// ---------- The summary and the end of a ride ----------
/** The ride's segments for the summary: a table, or '' when there were none. */
export function segmentSummaryHtml() {
  // ([segments fix] a segment you were on when the ride ended: listed, not timed)
  const open = S.tracker?.active || [];
  if (!S.rideEfforts.length && !open.length) return '';
  const unfinished = open.map((a) => `<tr class="muted"><td>${kindTag(a.seg)} ${escapeHtml(a.seg.name)}</td><td colspan="4">Ride ended · not timed (${Math.round(a.frac * 100)} % done)</td></tr>`).join('');
  const rows = S.rideEfforts.map((e) => `<tr><td><span class="kom-kind ${e.def.kind}">${e.def.kind === 'climb' ? 'KOM' : 'Sprint'}</span> ${escapeHtml(e.def.name)}</td>` +
    `<td>${fmtSegTime(e.elapsedS)}${e.pb ? ` <em class="kom-pb">${e.first ? 'first' : 'PB'}</em>` : ''}${e.workout ? ' <small>workout · not a PB</small>' : ''}</td>` +
    `<td>${e.deltaBest == null ? '—' : fmtGap(e.deltaBest)}</td><td>${e.deltaLast == null ? '—' : fmtGap(e.deltaLast)}</td>` +
    `<td>${e.avgW ? `${Math.round(e.avgW)} W` : '—'}</td></tr>`).join('');
  return `<table><thead><tr><th>Segment</th><th>Time</th><th>vs best</th><th>vs last</th><th>Avg</th></tr></thead><tbody>${rows}${unfinished}</tbody></table>`;
}

/**
 * The ride is over. `ride`: the finished ride when it was saved (null otherwise); `outcome`: 'saved' (its provisional
 * efforts and achievements committed to the data layer, its summary saved), 'discarded' (they're dropped) or 'kept' (the
 * save failed and the ride is the recovery copy: they wait for the next start's recovery to decide); `rideId`: the ride's
 * id (the recorder's start time). The trackers start again from the saved records.
 */
export async function segmentsRideEnded(ride, { outcome = ride ? 'saved' : 'discarded', rideId = ride?.id ?? null } = {}) {
  if (rideId != null) saveProgress(true, rideId);
  const map = S.map;
  S.ach?.newRide();
  S.tracker?.reset();
  S.markers?.reset();
  S.live.clear(); S.hist.clear(); S.result = null; S.rideEfforts = []; S.bestCache = null; say('');
  renderBanner();
  if (rideId != null && outcome === 'saved') {
    try { await rideJournal.commit(rideId, dataStore()); } catch (err) { log('app', `Could not save the ride's segment times and achievements: ${err?.message || err}`, 'error'); }
  } else if (rideId != null && outcome === 'discarded') rideJournal.rollback(rideId);
  // (the achievements' state again from what's saved: a discarded ride's unlocks and progress gone)
  S.map = null; S.achUser = null; S.ach = null; S.tracker = null; S.markers = null;
  renderAchFold();   // [features, 12 Dec] (the menu's fold: what the ride unlocked, or nothing after a discard)
  xpRideEnded();     // [features, 12 Dec] (the ride's XP was committed with the journal, or dropped: the menu's level again)
  if (!ride) return;
  const s = ride.summary || {};
  if (profiles.active) dataStore().saveProfile({ id: profiles.active.id, name: profiles.active.name || '' }).catch(() => {});   // (the leaderboards' names)
  try {
    await dataStore().saveRideSummary({ id: ride.id, userId: ride.profileId || userId(), map, routeId: null, name: ride.name || '',
      startedAt: ride.startedAt, timerS: s.timerS || 0, distanceM: s.distanceM || 0, ascentM: s.ascentM || 0, avgPower: s.avgPower ?? null, demo: !!ride.demo });
  } catch (err) { log('app', `Could not save the ride summary: ${err?.message || err}`, 'debug'); }
}

/**
 * At the start (js/app/summary.js checkRecovery): the provisional records of rides that never finished. `keep`: the
 * unfinished ride that was just saved (its records committed); every other one's dropped (discarded, or lost).
 */
export async function settleUnfinishedRides(keep = null) {
  try {
    const r = await rideJournal.settle(dataStore(), { keep, except: session.hasRide ? rideIdNow() : null });
    if (r.committed.length || r.dropped.length) log('app', `Unfinished rides' segment times: ${r.committed.length} saved, ${r.dropped.length} dropped`, 'debug');
    return r;
  } catch (err) { log('app', `Could not settle the unfinished rides' segment times: ${err?.message || err}`, 'error'); return null; }
}

// ---------- The Achievements panel (menu) ----------
// [features, 12 Dec] (menu review: "Achievements panel opens on PGH, not the map you're on") the map the menu has selected
// comes first in the panel, and the menu has its own closed fold with that map's achievements (renderAchFold).
let menuMap = null;   // the map the menu's preview is on (renderAchFold), or null
/** The map the menu has selected (the leaderboards open on it), or null. */
export const currentMenuMap = () => menuMap;
/** One map's achievements as the panel's and the fold's cards: { html, got, total }. */
function achCards(doc, defs, state) {
  const t = new AchievementTracker(doc, { state, segments: defs });
  const items = t.defs.map((a) => ({ a, st: t.status(a), at: t.state.get(a.id)?.unlockedAt }))
    .sort((x, y) => (y.st.unlocked - x.st.unlocked) || (y.st.done / (y.st.total || 1) - x.st.done / (x.st.total || 1)));
  const got = items.filter((x) => x.st.unlocked).length, open = !!routeFor(doc.map);   // ([1.28.0] a map with no route in the menu: nothing to open)
  // [central park, 19 Dec 2026] what a map no longer offers (doc.retired), shown to who earned it
  const had = new Map(state.map((q) => [q.achievementId, q.unlockedAt])); for (const a of doc.retired || []) if (had.get(a.id)) items.push({ a: { ...a, criteria: { type: 'retired' } }, st: { unlocked: true, done: 1, total: 1 }, at: had.get(a.id) });
  const won = items.filter((x) => x.st.unlocked).length;
  const html = items.map(({ a, st, at }) => {
    const prog = progressText(a, st);
    return `<div class="ach${st.unlocked ? ' on' : ''}" data-cat="${catOf(a)}"${st.unlocked || !open ? '' : ` data-go="${goOfMap(a, doc.map)}" role="button" tabindex="0"`}><b>${escapeHtml(inUnits(a.name))}</b><span>${escapeHtml(inUnits(a.description))}</span>` +   // ([1.6.2] your units)
      `<small>${st.unlocked ? `Unlocked ${at ? new Date(at).toLocaleDateString([], { dateStyle: 'medium' }) : ''}` : prog}</small>` +
      `${st.unlocked ? '' : `<i class="ach-bar"><i style="width:${st.total ? Math.round((st.done / st.total) * 100) : 0}%"></i></i>`}</div>`;
  }).join('');
  return { html, got: won, total: items.length };
}
/** [1.28.0] The maps' achievements begun and not yet earned (the home's goals): [{ name, description, icon, pct, progress, place }]. */
export async function startedGoals(maps, docs, state) {
  const begun = new Set(state.filter((s) => !s.unlockedAt && s.progress).map((s) => s.achievementId)), out = [];
  if (!begun.size) return out;
  for (const [i, m] of maps.entries()) {
    const doc = docs[i];
    if (!doc?.achievements?.some((a) => begun.has(a.id))) continue;
    const t = new AchievementTracker(doc, { state, segments: await dataStore().getSegments(m.id).catch(() => []) });
    for (const a of t.defs) {
      const st = begun.has(a.id) ? t.status(a) : null;
      if (st && !st.unlocked && st.done > 0 && st.total > 0) out.push({ name: inUnits(a.name), description: inUnits(a.description), icon: a.icon, pct: Math.min(1, st.done / st.total), progress: progressText(a, st), place: m.name, go: goOfMap(a, m.id) });
    }
  }
  return out;
}
const progressText = (a, st) => (a.criteria.type === 'distance' ? `${fmtDist(st.done, 0)} / ${fmtDist(st.total, 0)} ${distUnit()}` : `${st.done} / ${st.total}`);
/** The maps for the panel: the menu's map first (the rest in their usual order). */
export function mapsInOrder(maps, first = menuMap) {
  const i = first ? maps.findIndex((m) => m.id === first) : -1;
  return i <= 0 ? maps : [maps[i], ...maps.slice(0, i), ...maps.slice(i + 1)];
}
/** [1.5.2] The recent feed for the Achievements screen: every map's and the General list's, levels, kit unlocks. */
async function recentFeed(u) {
  const maps = (await segmentMaps()) || [];
  const docs = await Promise.all([...maps.filter((m) => m.achievements || m.retired).map((m) => loadAchievementsDoc(m.id).then((d) => [m, d]).catch(() => [m, null])),
    fetch('routes/general-achievements.json').then((r) => (r.ok ? r.json() : null)).then((d) => [null, d]).catch(() => [null, null])]);
  const defs = new Map();
  for (const [m, d] of docs) for (const a of [...(d?.achievements || []), ...(d?.retired || [])]) defs.set(a.id, { name: inUnits(a.name), description: inUnits(a.description), icon: a.icon, place: m?.name || null, placeId: m?.id || 'general', cat: catOf(a, a.group) });
  const ds = dataStore();
  const [state, awards] = await Promise.all([ds.getAchievements(u).catch(() => []), ds.getXpAwards ? ds.getXpAwards(u).catch(() => []) : []]);
  return buildFeed({ state, defs, levels: levelTimes(awards), seen: kitSeen(u) });
}
async function renderAchievements() {
  const box = $('achList'), u = userId();
  $('achTitle').textContent = `${profiles.active?.name || 'Your'}${profiles.active?.name ? '’s' : ''} achievements`;
  const parts = [];
  // [home, 14 Dec] the General achievements first (across every map)
  const gen = await import('./general-ui.js').then((m) => m.generalCards()).catch(() => null);
  // [1.5.2] the recent feed first: achievements, levels reached, kit unlocks (js/app/ach-feed.js), newest first
  const recent = await recentFeed(u).catch(() => []);
  if (recent.length) parts.push(`<section class="ach-sec" data-place="recent"><h3 class="ach-recent-h">Recent</h3><div class="ach-recent">${recent.slice(0, 12).map((n) => `<div class="ach on ach-r" data-cat="${n.cat}" data-place="${n.placeId || 'any'}"><span class="ach-ic${n.kind === 'kit' ? ' kit' : ''}"${n.kind === 'kit' && n.item ? ` style="background:${swatchCss(n.item)}"` : ''}>${n.kind === 'kit' ? '' : ACH_ICONS[n.icon] || ACH_ICONS.medal}</span><span><b>${escapeHtml(n.name)}</b><small>${escapeHtml([n.kind === 'level' ? 'Level reached' : n.kind === 'kit' ? 'Kit unlocked' : n.description, new Date(n.at).toLocaleDateString([], { dateStyle: 'medium' }), n.place].filter(Boolean).join(' · '))}</small></span></div>`).join('')}</div></section>`);
  if (gen) parts.push(`<section class="ach-sec" data-place="general"><h3 class="ach-gen">General <small>${gen.got} / ${gen.total}</small></h3>${gen.html}</section>`);
  const maps = mapsInOrder((await segmentMaps()) || [{ id: 'longvalley', name: 'Côte des Brumes' }]);
  const placesSeen = [];
  for (const m of maps) {
    const [doc, defs, state] = await Promise.all([loadAchievementsDoc(m.id), dataStore().getSegments(m.id).catch(() => []), dataStore().getAchievements(u).catch(() => [])]);
    if (!doc && !defs.length) continue;
    const c = achCards(doc, defs, state);
    if (m.retired && !c.got) continue;   // [retired routes, 26 Dec 2026] off the menu: only for who earned something there
    parts.push(`<section class="ach-sec" data-place="${escapeHtml(m.id)}"><h3 class="ach-map${m.id === menuMap ? ' here' : ''}">${escapeHtml(m.name)} <small>${m.retired ? `${c.got} earned · retired route` : `${c.got} / ${c.total}`}</small></h3><div class="ach-grid">${c.html}</div>`);
    // the segments: your best and your last on each
    const rows = await Promise.all(defs.map(async (d) => {
      const [best, last] = await Promise.all([dataStore().getBest(u, d.id).catch(() => null), dataStore().getLast(u, d.id).catch(() => null)]);
      return `<tr><td><span class="kom-kind ${d.kind}">${d.kind === 'climb' ? 'KOM' : 'Sprint'}</span> ${escapeHtml(d.name)}</td><td>${fmtDist(d.lengthM, 1)} ${distUnit()}${d.kind === 'climb' ? ` · ${d.avgGradePct.toFixed(1)} %` : ''}</td>` +
        `<td>${best ? fmtSegTime(best.elapsedS) : '—'}</td><td>${last ? fmtSegTime(last.elapsedS) : '—'}</td></tr>`;
    }));
    parts.push(rows.length ? `<details class="sum-laps ach-segs"><summary>${rows.length} timed segment${rows.length === 1 ? '' : 's'} <small>your best and last</small></summary><table><thead><tr><th>Segment</th><th>Length</th><th>Best</th><th>Last</th></tr></thead><tbody>${rows.join('')}</tbody></table></details></section>` : '</section>');
    placesSeen.push([m.id, m.name]);
  }
  box.innerHTML = parts.join('') || '<p class="muted">No achievements yet.</p>';
  // ([1.1.0] the sections to jump to; the filter kept)
  const heads = [...box.querySelectorAll('h3')];
  heads.forEach((h, i) => { h.id = `achSec${i}`; });
  // ([1.5.2] the categories: a type, a place, levels, kit unlocks)
  $('achCat').innerHTML = '<option value="">All categories</option><optgroup label="Type">' + CATEGORIES.filter(([k]) => k !== 'level' && k !== 'kit').map(([k, l]) => `<option value="cat:${k}">${escapeHtml(l)}</option>`).join('')
    + '</optgroup><optgroup label="Place"><option value="place:general">General</option>' + placesSeen.map(([id, n]) => `<option value="place:${escapeHtml(id)}">${escapeHtml(n)}</option>`).join('')
    + '</optgroup><optgroup label="Progress"><option value="cat:level">Levels</option><option value="cat:kit">Kit unlocks</option></optgroup>';
  $('achCat').value = achCat;
  if ($('achCat').value !== achCat) achCat = '';
  filterAchievements();
}
// [1.1.0] (owner: menu clarity) All / To do / Earned; a jump to a section
let achShow = 'all', achCat = '';
function filterAchievements() {
  const box = $('achList');
  const [kind, val] = achCat ? achCat.split(':') : [null, null];
  const fits = (a) => !kind || (kind === 'cat' ? a.dataset.cat === val : a.classList.contains('ach-r') ? a.dataset.place === val : a.closest('.ach-sec')?.dataset.place === val);
  for (const a of box.querySelectorAll('.ach')) a.hidden = !fits(a) || (achShow === 'done' ? !a.classList.contains('on') : achShow === 'todo' ? a.classList.contains('on') : false);
  // ([1.5.2] a section with nothing left showing hides, its heading and its segment table too)
  for (const sec of box.querySelectorAll('.ach-sec')) {
    const placeOut = kind === 'place' && sec.dataset.place !== 'recent' && sec.dataset.place !== val;
    sec.hidden = placeOut || ![...sec.querySelectorAll('.ach')].some((a) => !a.hidden);
    for (const t of sec.querySelectorAll('.ach-segs')) t.hidden = kind === 'cat' && !['climb', 'sprint'].includes(val);
  }
  for (const g of box.querySelectorAll('.ach-grid')) {
    const any = [...g.querySelectorAll('.ach')].some((a) => !a.hidden);
    g.hidden = !any;
    const h = g.previousElementSibling; if (h?.classList.contains('ach-group')) h.hidden = !any;
  }
}
$('achShow').addEventListener('click', (e) => {
  const b = e.target.closest('button[data-v]'); if (!b) return;
  achShow = b.dataset.v;
  for (const x of $('achShow').querySelectorAll('button')) { x.classList.toggle('on', x === b); x.setAttribute('aria-pressed', String(x === b)); }
  filterAchievements();
});
// ([1.6.2] one dropdown: the old "Go to…" folded in — a place picked is also scrolled to)
$('achCat').addEventListener('change', (e) => {
  achCat = e.target.value; filterAchievements();
  const [kind, val] = achCat.split(':');
  const sec = kind === 'place' ? $('achList').querySelector(`.ach-sec[data-place="${val}"]`) : null;
  (sec || $('achList')).scrollIntoView?.({ block: 'start', behavior: 'smooth' });
});
async function openAchievements() {
  $('achList').innerHTML = '<p class="muted">Loading…</p>';
  if (!$('achievements').open) $('achievements').showModal();
  await settled($('achievements'));   // ([1.30.0] the card turns over first: 760 rows drawn under it made it stutter)
  try { await renderAchievements(); } catch (err) { $('achList').innerHTML = `<p class="muted">Could not load the achievements (${escapeHtml(err?.message || err)}).</p>`; }
}
$('achBtn')?.addEventListener('click', openAchievements);

/**
 * [features, 12 Dec, owner: "an achievements fold on the main menu … with a count … for the map currently selected"] The
 * menu's Achievements fold (closed by default, like Ride options): the selected map's achievements and "n of m" unlocked.
 * `map`: the map id (js/segments.js segmentMapOf; a graph map's id), or undefined to redraw the last one (after a ride, a
 * profile change). Hidden for a map with no achievements.
 */
let foldRun = 0;
export async function renderAchFold(map) {
  const fold = $('achFold');
  if (!fold) return;
  // (the preview redraws often: the same map for the same rider is left as drawn; no map given = redraw)
  if (map !== undefined && (map || null) === menuMap && fold.dataset.user === String(userId())) return;
  if (map !== undefined) menuMap = map || null;
  fold.dataset.user = String(userId());
  const run = ++foldRun, want = menuMap, u = userId();
  const list = want ? await segmentMaps() : null;
  const entry = list?.find((m) => m.id === want);
  const doc = entry?.achievements || (!list && want) ? await loadAchievementsDoc(want) : null;
  if (run !== foldRun) return;
  if (!doc?.achievements?.length) { fold.hidden = true; return; }
  const [defs, state] = await Promise.all([dataStore().getSegments(want).catch(() => []), dataStore().getAchievements(u).catch(() => [])]);
  if (run !== foldRun) return;
  const c = achCards(doc, defs, state);
  $('achFoldCount').textContent = `· ${c.got} of ${c.total}`;
  $('achFoldSum').textContent = entry?.name || '';
  $('achFoldList').innerHTML = c.html;
  fold.dataset.map = want;
  fold.hidden = false;
}
$('achFoldAll')?.addEventListener('click', openAchievements);

export { renderAchievements, openAchievements, loadAchievementsDoc };
