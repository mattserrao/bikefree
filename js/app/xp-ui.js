// XP and levels in the app ([features, 12 Dec 2026], owner: "XP (points only for now; levels designed to unlock items
// later)"): the ride's facts gathered as it goes (segments, achievements, the route's finish, a race's placing — js/xp.js
// rideAward turns them into lines and a total), kept provisional in the ride journal (js/data/ride-journal.js setXp) and
// written to the data layer only when the ride is saved — a discarded ride earns nothing, as with the segment efforts.
// The menu shows the level and total (#xpLine, the profile button), the summary the ride's "+N XP" and its lines.
// (Part of the app: js/app.js imports every module in js/app/.)
import { sound } from '../sound.js';
import { rideAward, levelFor, achievementXp } from '../xp.js';
import { dataStore, createRideJournal } from '../data/index.js';
import { $, log, profiles, session, escapeHtml } from './core.js';

const journal = createRideJournal();   // (the same localStorage records as js/app/segments-ui.js rideJournal)
const userId = () => profiles.active?.id || 'local';
const rideIdNow = () => session.recorder?.startedAt ?? null;
const isDemo = () => session.demoSpeedMps != null;
const fmtXp = (n) => Math.round(n).toLocaleString('en-US');

// ---------- The ride's facts ----------
let F = null;   // { rideId, efforts: [], achievements: [], race, lastKm }
function facts() {
  const rid = rideIdNow();
  if (!F || (rid != null && F.rideId !== rid)) F = { rideId: rid, efforts: [], achievements: [], race: null, tour: null, workout: null, lastKm: 0 };
  if (F.rideId == null) F.rideId = rid;
  return F;
}

/** The ride's award now: from its facts, the distance ridden and (a route ridden to its finish line) the finish. */
export function currentAward(distanceM = session.distanceM) {
  const f = facts();
  const finish = session.mode === 'route' && session.route && (session.routeDone || session.finishedM) ? { distanceM: session.finishedM ?? session.routeFinishM ?? session.route.total ?? 0 } : f.finish || null;
  if (finish) f.finish = finish;   // (kept: the summary's session.finish() resets the route's state)
  const a = rideAward({ distanceM, movingS: session.movingS || 0, routeFinish: finish, efforts: f.efforts, achievements: f.achievements, workout: f.workout, race: f.race, tour: f.tour });
  return { ...a, demo: isDemo(), map: f.map ?? null };
}

/** Keep the award in the ride's journal (provisional until the ride is saved: js/data/ride-journal.js commit). */
function keep(distanceM) {
  const rid = rideIdNow();
  if (rid == null) return;
  try { journal.setXp(rid, userId(), currentAward(distanceM)); } catch (err) { log('app', `Could not keep the ride's XP: ${err?.message || err}`, 'debug'); }
}

/** A segment finished: { name, kind, first, pb, top, map }. */
export function noteEffort(e) { const f = facts(); f.efforts.push(e); if (e.map) f.map = e.map; keep(); }
/** An achievement unlocked: { name }. */
export function noteAchievement(a) { facts().achievements.push({ name: a.name, xp: achievementXp(a) }); keep(); }   // ([1.2.1] its tier)
/** The race's result for the user: { place, field, difficulty } (the latest replaces the last). */
export function noteRace(r) { facts().race = r ? { place: r.place, field: r.field, difficulty: r.difficulty, ...(r.role ? { role: r.role, leaderPlace: r.leaderPlace ?? null } : {}), ...(r.stage != null ? { stage: r.stage, tourId: r.tourId ?? null } : {}) } : null; keep(); }
/** [1.2.1] a workout ridden to its end: { name, minutes, ftpTest }. */
export function noteWorkout(w) { facts().workout = w || null; keep(); }
session.addEventListener('workoutFinished', () => {
  const w = session.workout;
  if (w && session.recorder?.active) noteWorkout({ name: w.name || 'Workout', minutes: (w.duration || 0) / 60, ftpTest: !!w.ftpTest });
});
/** [home, 14 Dec] a tour finished on this ride's stage: its overall place, jerseys kept, best team (js/app/tours-ui.js). */
export function noteTour(t) { facts().tour = t || null; keep(); }

// the distance's XP kept up to date in the journal once a km (a crash's recovered ride keeps it)
session.addEventListener('tick', () => {
  if (!session.running) return;
  const f = facts(), km = Math.floor(session.distanceM / 1000), min = Math.floor((session.movingS || 0) / 60);
  if (km !== f.lastKm || min !== f.lastMin) { f.lastKm = km; f.lastMin = min; keep(); }   // ([1.2.1] the minutes earn too)
});

/** The ride is over (js/app/segments-ui.js segmentsRideEnded, after its journal was committed or dropped). */
export function xpRideEnded() { F = null; levelHeard = false; refreshXp(); import('./kit-ui.js').then((m) => m.refreshKit()).then(() => import('./general-ui.js')).then((m) => m.checkGeneral({ announce: true })).catch(() => {}); }   // ([home, 14 Dec] and the General achievements)   // ([rider kit] what the saved ride earned)

// ---------- The summary ----------
let levelHeard = false;
/** The summary's XP block for the ride (and keeps the award in the journal): its "+N XP", the lines, the level. */
export function xpSummaryHtml(distanceM) {
  const a = currentAward(distanceM);
  keep(distanceM);
  const lines = a.items.map((i) => `<li><span>${escapeHtml(i.label)}</span><b>+${fmtXp(i.xp)}</b></li>`).join('');
  const note = a.demo ? '<small class="muted">Demo ride · XP isn’t counted</small>' : '<small class="muted">Counted when you save the ride (none for a discarded one)</small>';
  // ([1.6.2] review: a demo ride's big blue "+100 XP" beside "isn't counted" — greyed and struck through on a demo)
  const html = `<div class="xp-head${a.demo ? ' xp-demo' : ''}"><b class="xp-plus">${a.demo ? `<s>+${fmtXp(a.xp)} XP</s>` : `+${fmtXp(a.xp)} XP`}</b>${note}</div>${lines ? `<ul class="xp-lines${a.demo ? ' xp-demo' : ''}">${lines}</ul>` : ''}<div class="xp-level" id="sumXpLevel"></div>`;
  // the level before and after (from the saved total)
  dataStore().getXp(userId()).then((t) => {
    const el = $('sumXpLevel'); if (!el) return;
    const before = levelFor(t.xp), after = levelFor(t.xp + (a.demo ? 0 : a.xp));
    if (after.level > before.level && !levelHeard) { levelHeard = true; sound.cue('level'); }   // [1.32.0] (once a ride: the block is drawn again)
    el.innerHTML = levelHtml(after) + (after.level > before.level ? ` <em class="xp-up">Level ${after.level}!</em>` : '');
  }).catch(() => {});
  return html;
}

// ---------- The menu ----------
function levelHtml(L) {
  const pct = Math.round(L.progress * 100);
  return `<b>Level ${L.level}</b><i class="xp-bar" title="${pct} % to level ${L.level + 1}"><i style="width:${pct}%"></i></i>` +
    `<small>${fmtXp(L.xp)} XP${L.to != null ? ` · ${fmtXp(L.to - L.xp)} to level ${L.level + 1}` : ''}</small>`;
}
let runs = 0;
let lastLevel = null;
/** [home, 14 Dec] the rider's level as last worked out (null before the first refreshXp). */
export const levelNow = () => lastLevel;
/** The menu's level line and the profile button's level, from the rider's saved total. */
export async function refreshXp() {
  const run = ++runs;
  let t = { xp: 0, awards: 0 };
  try { t = await dataStore().getXp(userId()); } catch (err) { log('app', `XP: ${err?.message || err}`, 'debug'); }
  if (run !== runs) return;
  const L = levelFor(t.xp), line = $('xpLine');
  if (line) { line.innerHTML = levelHtml(L); line.hidden = false; }
  const ps = $('pStats');
  if (ps && ps.textContent && !/Level \d+/.test(ps.textContent)) ps.textContent += ` · Level ${L.level}`;
  else if (ps && /Level \d+/.test(ps.textContent)) ps.textContent = ps.textContent.replace(/Level \d+/, `Level ${L.level}`);
  lastLevel = L;
  document.dispatchEvent(new (document.defaultView?.CustomEvent || CustomEvent)('bf:home'));   // ([home, 14 Dec] the home screen's profile card)
  return L;
}

export { levelHtml };
