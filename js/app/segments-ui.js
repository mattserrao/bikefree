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
import { routeAt } from '../gpx.js';
import { SegmentTracker, segmentLabel, liveGap, fmtSegTime, fmtGap, segmentMapOf, segmentsOnLine, timeAt } from '../segments.js';
import { AchievementTracker } from '../achievements.js';
import { dataStore, createRideJournal } from '../data/index.js';
import { collectClimbMarkers, MarkerTracker, markerMessage } from '../markers.js';
import { $, toast, log, profiles, session, settings, imperial, fmtDist, distUnit, escapeHtml } from './core.js';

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
const RESULT_S = 10;           // the finish's result stays up this long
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
  return achDocs.get(map);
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
  result: null,        // { html, until } the last finish's result on the banner
  rideEfforts: [],     // this ride's finished segments, for the summary
  lastDist: 0, lastPosAt: 0, lastSaveAt: 0,
};

async function useMap(map) {
  if (S.map === map && S.achUser === userId()) return;
  S.map = map; S.tracker = null; S.ach = null; S.markers = null; S.live.clear(); S.achUser = userId();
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

// ---------- The banner (ride screen, top centre) ----------
function bannerHtml(def, elapsedS, frac, best) {
  const gap = liveGap(best, frac, elapsedS);
  const toGo = Math.max(0, def.lengthM * (1 - frac));
  const pct = Math.max(0, Math.min(100, frac * 100)), ghost = ghostFrac(best, elapsedS);
  return `<div class="kom-head"><span class="kom-kind ${def.kind}">${def.kind === 'climb' ? 'KOM' : 'Sprint'}</span>${escapeHtml(segmentLabel(def, { imperial: imperial() }).split(' · ').slice(1).join(' · '))}</div>
    <div class="kom-line"><b>${fmtSegTime(elapsedS)}</b>${gap == null ? '<small>first attempt</small>' : `<small class="${gap <= 0 ? 'ahead' : 'behind'}">${fmtGap(gap)} vs best</small>`}<small>${fmtDist(toGo, 1)} ${distUnit()} to go</small></div>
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
function renderBanner() {
  const el = $('hKom');
  if (!el) return;
  const now = performance.now();
  const active = S.tracker?.active || [];
  if (active.length) {
    // (the one furthest along: segments seldom overlap)
    const a = active.reduce((x, y) => (y.frac > x.frac ? y : x));
    el.className = 'glass kom-banner';
    el.innerHTML = bannerHtml(a.seg, a.elapsedS, a.frac, S.live.get(a.seg.id)?.best || null);
    el.hidden = false;
  } else if (S.result && now < S.result.until) {
    el.className = `glass kom-banner done${S.result.pb ? ' pb' : ''}${S.result.left ? ' left' : ''}`;
    if (el.innerHTML !== S.result.html) el.innerHTML = S.result.html;
    el.hidden = false;
  } else if (S.soon) {
    // ([menu review] a segment coming up: its name and how far, from 800 m out)
    const html = `<div class="kom-head"><span class="kom-kind ${S.soon.kind}">${S.soon.kind === 'climb' ? 'KOM' : 'Sprint'}</span>${escapeHtml(S.soon.name)}</div><div class="kom-line"><small>starts in ${fmtDist(S.soon.inM, 1)} ${distUnit()}</small>${S.soon.best ? `<small>best ${fmtSegTime(S.soon.best)}</small>` : ''}</div>`;
    el.className = 'glass kom-banner soon';
    if (el.innerHTML !== html) el.innerHTML = html;
    el.hidden = false;
  } else {
    S.result = null;
    el.hidden = true;
  }
}

function resultHtml(def, r) {
  const parts = [];
  if (r.deltaBest != null) parts.push(`<small class="${r.deltaBest <= 0 ? 'ahead' : 'behind'}">${fmtGap(r.deltaBest)} vs best</small>`);
  if (r.deltaLast != null) parts.push(`<small class="${r.deltaLast <= 0 ? 'ahead' : 'behind'}">${fmtGap(r.deltaLast)} vs last</small>`);
  return `<div class="kom-head"><span class="kom-kind ${def.kind}">${def.kind === 'climb' ? 'KOM' : 'Sprint'}</span>${escapeHtml(def.name)}${r.pb && r.deltaBest != null ? ' <em class="kom-pb">PB</em>' : ''}</div>
    <div class="kom-line"><b>${fmtSegTime(r.elapsedS)}</b>${parts.join('') || '<small>first attempt</small>'}${r.avgW ? `<small>${Math.round(r.avgW)} W</small>` : ''}</div>`;
}

// ---------- Segment events ----------
async function onStart(def) {
  const demo = isDemo(), u = userId();
  const entry = { def, best: null, last: null };
  S.live.set(def.id, entry);
  log('app', `Segment: ${segmentLabel(def)}`, 'ok');
  try {
    const [best, last] = await Promise.all([dataStore().getBest(u, def.id, { demo }), dataStore().getLast(u, def.id, { demo })]);
    // (and this ride's own efforts, still provisional: a second time up the same climb is against the first)
    Object.assign(entry, rideIdNow() != null ? rideJournal.withRide(rideIdNow(), u, def.id, { best, last, demo }) : { best, last });
  } catch (err) { log('app', `Segment history: ${err?.message || err}`, 'debug'); }
}

async function onFinish(ev) {
  const def = ev.seg, entry = S.live.get(def.id) || { best: null, last: null };
  S.live.delete(def.id);
  const { best, last } = entry, demo = isDemo();
  const r = { elapsedS: ev.elapsedS, avgW: ev.avgW, deltaBest: best ? ev.elapsedS - best.elapsedS : null, deltaLast: last ? ev.elapsedS - last.elapsedS : null };
  r.pb = !best || ev.elapsedS < best.elapsedS;
  S.rideEfforts.push({ def, ...r, first: !best, demo });
  // ([menu review] a route with several segments: how many of them this ride has done)
  const onR = session.mode === 'route' ? segmentsOnRoute(session.route) || [] : [];
  const ids = new Set(onR.map((x) => x.def.id)), doneN = new Set(S.rideEfforts.filter((e) => ids.has(e.def.id)).map((e) => e.def.id)).size;
  const tally = ids.size > 1 ? `<div class="kom-tally">${doneN} of ${ids.size} segments on this route</div>` : '';
  S.result = { html: resultHtml(def, r) + tally, until: performance.now() + RESULT_S * 1000, pb: r.pb && !!best };
  log('app', `${def.name}: ${fmtSegTime(ev.elapsedS)}${r.pb ? (best ? ' — new PB' : ' — first time') : ''}${r.deltaBest != null ? ` (${fmtGap(r.deltaBest)} vs best)` : ''}`, 'ok');
  if (r.pb && best) toast(`New PB · ${def.name} · ${fmtSegTime(ev.elapsedS)} (${fmtGap(r.deltaBest)})`);
  // (provisional until the ride is saved: js/data/ride-journal.js; a ride not being recorded keeps nothing)
  const rid = rideIdNow();
  if (rid != null) {
    try {
      rideJournal.addEffort(rid, { userId: userId(), segmentId: def.id, map: def.map, elapsedS: ev.elapsedS, avgW: ev.avgW, lengthM: def.lengthM,
        splits: ev.splits?.length ? ev.splits : null, startedAt: Date.now() - ev.elapsedS * 1000, demo });
    } catch (err) { log('app', `Could not keep the segment time: ${err?.message || err}`, 'error'); }
  }
  if (S.ach) unlocked(S.ach.onSegment(def.id));
}

function unlocked(list) {
  for (const a of list || []) {
    toast(`Achievement unlocked · ${a.name} — ${a.description}`);
    log('app', `Achievement unlocked: ${a.name}`, 'ok');
    if (rideIdNow() != null) rideJournal.unlock(rideIdNow(), S.achUser || userId(), a.id);   // (saved with the ride)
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
  if (distM < S.lastDist - 1) { S.ach?.newRide(); S.tracker?.reset(); S.markers?.reset(); S.live.clear(); }   // (a new ride)
  if (S.tracker) {
    for (const ev of S.tracker.update({ lat: spot.lat, lon: spot.lon, distM, timeS: session.movingS, power: session.power })) {
      if (ev.type === 'start') onStart(ev.seg);
      else if (ev.type === 'finish') onFinish(ev);
      else if (ev.type === 'abort') {
        S.live.delete(ev.seg.id); log('app', `Segment ${ev.seg.name}: left it (${ev.reason})`, 'debug');
        // ([menu review] not gone without a word: a line for a few seconds; a ride's restart says nothing)
        if (ev.reason !== 'reset') S.result = { html: `<div class="kom-head"><span class="kom-kind ${ev.seg.kind}">${ev.seg.kind === 'climb' ? 'KOM' : 'Sprint'}</span>${escapeHtml(ev.seg.name)}</div><div class="kom-line"><small>${ev.reason === 'back' ? 'Turned back' : 'Left the segment'} · not timed</small></div>`, until: performance.now() + 3500, pb: false, left: true };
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
/** The profile's bands for a route (views.js drawProfile `bands`), the ride's own results marking the ones done. */
export function segmentBands(r, pos = null) {
  const list = segmentsOnRoute(r) || [];
  const done = new Map(S.rideEfforts.map((e) => [e.def.id, e]));
  return list.map((x) => {
    const e = pos != null && x.toM <= pos + 5 ? done.get(x.def.id) : null;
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
  const next = list.find((x) => x.fromM > pos && x.fromM - pos < 800);
  if (!next) return;
  S.soon = { name: next.def.name, kind: next.def.kind, inM: next.fromM - pos, best: S.bestCache?.get(next.def.id) ?? null };
  if (!S.bestCache?.has(next.def.id)) {
    (S.bestCache ||= new Map()).set(next.def.id, null);
    dataStore().getBest(userId(), next.def.id, { demo: isDemo() }).then((b) => S.bestCache.set(next.def.id, b?.elapsedS ?? null)).catch(() => {});
  }
}

// ---------- The summary and the end of a ride ----------
/** The ride's segments for the summary: a table, or '' when there were none. */
export function segmentSummaryHtml() {
  if (!S.rideEfforts.length) return '';
  const rows = S.rideEfforts.map((e) => `<tr><td><span class="kom-kind ${e.def.kind}">${e.def.kind === 'climb' ? 'KOM' : 'Sprint'}</span> ${escapeHtml(e.def.name)}</td>` +
    `<td>${fmtSegTime(e.elapsedS)}${e.pb ? ` <em class="kom-pb">${e.first ? 'first' : 'PB'}</em>` : ''}</td>` +
    `<td>${e.deltaBest == null ? '—' : fmtGap(e.deltaBest)}</td><td>${e.deltaLast == null ? '—' : fmtGap(e.deltaLast)}</td>` +
    `<td>${e.avgW ? `${Math.round(e.avgW)} W` : '—'}</td></tr>`).join('');
  return `<table><thead><tr><th>Segment</th><th>Time</th><th>vs best</th><th>vs last</th><th>Avg</th></tr></thead><tbody>${rows}</tbody></table>`;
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
  S.live.clear(); S.result = null; S.rideEfforts = []; S.bestCache = null;
  renderBanner();
  if (rideId != null && outcome === 'saved') {
    try { await rideJournal.commit(rideId, dataStore()); } catch (err) { log('app', `Could not save the ride's segment times and achievements: ${err?.message || err}`, 'error'); }
  } else if (rideId != null && outcome === 'discarded') rideJournal.rollback(rideId);
  // (the achievements' state again from what's saved: a discarded ride's unlocks and progress gone)
  S.map = null; S.achUser = null; S.ach = null; S.tracker = null; S.markers = null;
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
async function renderAchievements() {
  const box = $('achList'), u = userId();
  $('achTitle').textContent = `${profiles.active?.name || 'Your'}${profiles.active?.name ? '’s' : ''} achievements`;
  const parts = [];
  const maps = (await segmentMaps()) || [{ id: 'longvalley', name: 'Côte des Brumes' }];
  for (const m of maps) {
    const [doc, defs, state] = await Promise.all([loadAchievementsDoc(m.id), dataStore().getSegments(m.id).catch(() => []), dataStore().getAchievements(u).catch(() => [])]);
    if (!doc && !defs.length) continue;
    const t = new AchievementTracker(doc, { state, segments: defs });
    const items = t.defs.map((a) => ({ a, st: t.status(a), at: t.state.get(a.id)?.unlockedAt }))
      .sort((x, y) => (y.st.unlocked - x.st.unlocked) || (y.st.done / (y.st.total || 1) - x.st.done / (x.st.total || 1)));
    const got = items.filter((x) => x.st.unlocked).length;
    parts.push(`<h3 class="ach-map">${escapeHtml(m.name)} <small>${got} / ${items.length}</small></h3><div class="ach-grid">` + items.map(({ a, st, at }) => {
      const prog = a.criteria.type === 'distance' ? `${fmtDist(st.done, 0)} / ${fmtDist(st.total, 0)} ${distUnit()}` : `${st.done} / ${st.total}`;
      return `<div class="ach${st.unlocked ? ' on' : ''}"><b>${escapeHtml(a.name)}</b><span>${escapeHtml(a.description)}</span>` +
        `<small>${st.unlocked ? `Unlocked ${at ? new Date(at).toLocaleDateString([], { dateStyle: 'medium' }) : ''}` : prog}</small>` +
        `${st.unlocked ? '' : `<i class="ach-bar"><i style="width:${st.total ? Math.round((st.done / st.total) * 100) : 0}%"></i></i>`}</div>`;
    }).join('') + '</div>');
    // the segments: your best and your last on each
    const rows = await Promise.all(defs.map(async (d) => {
      const [best, last] = await Promise.all([dataStore().getBest(u, d.id).catch(() => null), dataStore().getLast(u, d.id).catch(() => null)]);
      return `<tr><td><span class="kom-kind ${d.kind}">${d.kind === 'climb' ? 'KOM' : 'Sprint'}</span> ${escapeHtml(d.name)}</td><td>${fmtDist(d.lengthM, 1)} ${distUnit()}${d.kind === 'climb' ? ` · ${d.avgGradePct.toFixed(1)} %` : ''}</td>` +
        `<td>${best ? fmtSegTime(best.elapsedS) : '—'}</td><td>${last ? fmtSegTime(last.elapsedS) : '—'}</td></tr>`;
    }));
    if (rows.length) parts.push(`<div class="sum-laps"><table><thead><tr><th>Segment</th><th>Length</th><th>Best</th><th>Last</th></tr></thead><tbody>${rows.join('')}</tbody></table></div>`);
  }
  box.innerHTML = parts.join('') || '<p class="muted">No achievements yet.</p>';
}
$('achBtn')?.addEventListener('click', async () => {
  $('achList').innerHTML = '<p class="muted">Loading…</p>';
  $('achievements').showModal();
  try { await renderAchievements(); } catch (err) { $('achList').innerHTML = `<p class="muted">Could not load the achievements (${escapeHtml(err?.message || err)}).</p>`; }
});

export { renderAchievements };
