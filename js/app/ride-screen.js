// The ride screen: start and finish arches, entering and leaving it, the loading screen, the 3D world and the minimap.
// (Part of the app: js/app.js imports every module in js/app/.)
import { saveSettings, isPhone } from '../settings.js';
import { engineFor } from '../engine/routes.js';
import { phoneTestDied, phoneTestBegin, phoneTestEnd } from '../engine/phone-test.js';
import { wrapDist } from '../gpx.js';
import { PACER_WATTS } from '../pacer.js';
import { drawMinimap, drawNetworkMinimap } from '../views.js';
import { loadRouteScene } from '../routes.js';
import { stopNear, startArchM, toLapLine } from '../route-plan.js';
import { previewShots } from '../route-previews.js';
import { $, toast, log, settings, trainer, ride, session, fmtDist, distUnit, fmtElev, elevUnit, fmtTime, escapeHtml } from './core.js';
import { DEMO_MPH, setDemoSpeed } from './devices.js';
import { chosen, showPane, pausedByUser, sameAsCurrent, fmtPlanTime, planWatts, chosenPlan } from './route-options.js';
import { pacer, pacerKey, rideKey, pacerPathPos, resetPacer, pacerPath, setPacer } from './pacer-ui.js';
import { previewManifest, sceneryRoute } from './preview.js';
import { renderHudStatic, renderHud, renderTurnPrompt } from './hud.js';
import { previewRoute } from './route-loading.js';
import { previewWorkout, workoutForStart } from './workouts-ui.js';
import { openSummary } from './summary.js';
import { prepareRace, raceRidersFor, raceDots, currentRace, raceCall } from './race-ui.js';
import { preparePractice, practiceRidersFor, practiceDots, currentPractice, practiceCall } from './practice-ui.js';   // [1.6.0] Team Practice   // [features, 12 Dec] races against bots
import { ghostNow } from './ghost-ui.js';   // [1.3.2] the ghost
import { worldClassFor, taken } from './route-ahead.js';
import { baseNear } from '../route-cuts.js';
import { baseM } from '../gpx.js';
import { snowTick, snowOff } from './snow-jump.js';   // (highlights: carried over a cut in the snow)
import { showTips } from './load-tips.js';   // [1.4.0] tips while it loads

// ---------- Start and finish arches in the 3D world ----------
// START about ten seconds of easy pedalling in, named for where you are; FINISH (or GOAL, when you keep
// riding) over the planned finish line, named for the place it's at, else how far it is.
function courseMarks() {
  if (session.mode !== 'route' || !session.route) return {};
  const r = session.route, startM = session.routeStart, endRidden = session.routeFinishM ?? session.routeGoalM;
  const placeAt = (m, reach) => stopNear(r, r.stops, m, reach)?.name || null;
  const shortName = (r.name || '').split(' · ')[0];
  const start = { atM: startArchM(r, startM, { params: session.physicsParams(), finishM: endRidden }), title: 'START' };
  start.sub = placeAt(start.atM, 400) || shortName;
  const finish = endRidden == null ? null : { atM: startM + endRidden, title: session.routeFinishM != null ? 'FINISH' : 'GOAL' };
  // a race of laps ends on the lap's own gantry (it hangs there already): the finish view plays past it, at that crossing only
  const race = endRidden == null ? currentRace() : null, line = race ? toLapLine(r, startM) : 0;
  if (line) return { start, finish: { atM: startM + line, title: 'FINISH', ridden: race.finishM } };
  if (finish && r.lapLoop && endRidden > r.total + 1) finish.ridden = endRidden;   // ([29 Dec 2026] a planned ride of laps: its view at the last crossing)
  if (finish) finish.sub = placeAt(finish.atM, 600) || `${fmtDist(endRidden, 1)} ${distUnit()} from the start`;
  return { start, finish };
}

/** The marks where they stand in the world (a highlights route rides in the longer one it was cut from). */
function inWorld(marks) {
  const r = session.route; if (!r?.pieces || session.mode !== 'route') return marks;
  const at = (m) => m && { ...m, atM: baseM(r, m.atM) };
  return { start: at(marks.start), finish: at(marks.finish) };
}

// ---------- Start / leave the ride screen ----------
let onRideScreen = false;
async function startRide() {
  let plan = null;
  pacer.suspended = false;   // ([workouts on routes] a workout on a route turns it off below)
  if (chosen === 'route') {
    if (!previewRoute) return;
    const cp = chosenPlan(previewRoute), { startM, finishM, goalM } = cp;
    plan = cp.plan;
    const wk = workoutForStart();   // [workouts on routes, 14 Dec] the workout chosen on this route (never in a race)
    pacer.suspended = !!wk;
    if (wk) {
      plan = null;   // (no finish line: the ride ends with the workout)
      session.trackEvent = null;
      if (!sameAsCurrent()) {
        session.setRouteWorkout(previewRoute, startM, wk);
        log('app', `Workout on a route: ${wk.name} (${fmtTime(wk.duration)}, FTP ${settings.ftp} W) on ${previewRoute.name}`, 'ok');
      }
    } else if (!sameAsCurrent() || session.mode !== 'route') {
      session.setRoute(previewRoute, startM, finishM, goalM);
      session.trackEvent = cp.event?.id || null;   // ([1.5.0] a velodrome track event: js/app/velodrome-ui.js times it)
      log('app', `Riding route: ${previewRoute.name} (${finishM != null ? `${fmtDist(finishM, 1)} ${distUnit()} to the finish`
        : goalM != null ? `goal in ${fmtDist(goalM, 1)} ${distUnit()}, then keep riding` : `${fmtDist(previewRoute.total, 1)} ${distUnit()}${previewRoute.closed ? ' loop' : ''}`})`, 'ok');
    }
  } else if (chosen === 'workout') {
    session.trackEvent = null;
    if (!previewWorkout) return;
    if (!(session.mode === 'workout' && session.workout === previewWorkout && !session.workoutDone)) {
      session.setWorkout(previewWorkout);
      log('app', `Workout: ${previewWorkout.name} (${fmtTime(previewWorkout.duration)}, FTP ${settings.ftp} W)`, 'ok');
    }
  } else if (session.mode !== 'free') {
    session.trackEvent = null;
    session.setFree();
    log('app', 'Free ride');
  }
  // [phase 8] the ride screen opens behind the loading screen; the clock is held (no auto start, no resume) until the
  // route's start is built, then the first pedal stroke starts it (L1–L4)
  const resume = pausedByUser();
  session.autoStart = false;
  onRideScreen = true;
  const run = beginLoad(plan);
  document.dispatchEvent(new (document.defaultView?.Event || Event)('bf:ride-open'));   // [globe, 16 Dec] js/app/globe-menu.js (the menu globe's graphics memory back before the world loads)
  $('setup').hidden = true;
  $('rideScreen').hidden = false;
  document.documentElement.requestFullscreen?.().catch(() => {});
  // the 3D world: the route, else the scenery — a city with a ride network rides its free ride (F37)
  const route = session.mode === 'route' ? session.route : await sceneryRoute();
  if (run !== loadRun) return;   // (cancelled meanwhile)
  session.setScenery(session.mode === 'route' ? null : route);
  if (session.mode === 'route' && route?.lapLoop && route.sceneUrl) { await loadRouteScene(route).catch(() => {}); if (run !== loadRun) return; }   // (a lap's line stands in its scene: a race is laid out from it)
  if (!session.hasRide || pacerKey !== rideKey()) resetPacer();
  prepareRace();   // [features, 12 Dec] (a race, when on, for this route ride: its grid round you)
  preparePractice({ workout: session.inWorkout });   // [1.6.0] (a team practice, when on: never with a race or a workout)
  setLoadInfo(run, route);
  await openWorld(route);
  if (run !== loadRun) return;
  run.worldOpen = true;
  world?.setCourseMarks(inWorld(courseMarks()));
  renderHudStatic();
  renderHud();
  const how = await run.done;
  if (how === 'cancel' || run !== loadRun) return;
  endLoad();
  if (how === 'anyway') log('app', 'Riding before the scenery was ready (Ride anyway)', 'info');
  if (resume) session.start();
  session.autoStart = true;
  renderHud();
}

// ---------- Loading screen (phase 8: load before you ride) ----------
// Menu → route → this screen while the route's start is built (js/world/world.js readiness(): scenery, ground,
// roads & buildings, light, riders) → "Pedal to start". The trainer stays connected (its resistance: the start's
// grade). Cancel goes back to the menu; past LOAD_VALVE_S or on an error, "Ride anyway" rides at once (today's way).
const LOAD_VALVE_S = 30;
let loadRun = null;   // { t0, done (promise: 'ready' | 'anyway' | 'cancel'), finish, raf, valve }
function beginLoad(plan) {
  cancelLoad();
  let finish;
  const run = { t0: performance.now(), done: new Promise((ok) => { finish = ok; }), plan };
  run.finish = (how) => { if (run.ended) return; run.ended = true; cancelAnimationFrame(run.raf); world?.setPreload?.(false); finish(how); };
  loadRun = run;
  session.setHeld(true);   // (the A button / Space meanwhile: go once it's ready)
  $('loadScreen').hidden = false;
  loadBg(true);
  $('loadAnyway').hidden = true;
  $('loadNote').classList.remove('warn');
  $('loadNote').textContent = session.standing ? 'Pedal when you\'re ready: 3, 2, 1, then the hour runs without a stop.' : 'The clock starts on your first pedal stroke once the route is ready.';
  $('loadPic').hidden = true;
  $('loadSteps').innerHTML = '';
  setLoadInfo(run, session.mode === 'route' ? session.route : null);
  showTips($('loadTip'), session.mode === 'route' ? session.route : null);   // ([1.4.0] a tip at a time while it loads)
  showLoadProgress(0, 'Getting ready…');
  const tick = () => {
    if (loadRun !== run || run.ended) return;
    run.raf = requestAnimationFrame(tick);
    pollLoad(run);
  };
  run.raf = requestAnimationFrame(tick);
  return run;
}
/** The route's name, length, climb and first preview picture (a free ride / workout: its scenery's). */
function setLoadInfo(run, route) {
  const r = session.mode === 'route' ? session.route : route;
  const fact = (b, small) => `<span><b>${b}</b> ${small}</span>`;
  let kicker = 'Loading the route', title = r?.name || '', facts = '';
  if (session.mode === 'route' && r) {
    const p = run.plan;
    const distM = p?.distM ?? r.lapM ?? r.oneWay?.total ?? r.total, climbM = p?.climbM ?? r.lapClimbM ?? r.oneWay?.ascent ?? r.ascent;
    facts = fact(fmtDist(distM, 1), distUnit()) + (climbM != null ? fact(fmtElev(climbM).toLocaleString(), `${elevUnit()} climb`) : '') +
      (p?.timeS ? fact(`~${fmtPlanTime(p.timeS)}`, `at ${planWatts()} W`) : '');
  } else if (session.mode === 'workout' && session.workout) {
    kicker = 'Loading the scenery'; title = session.workout.name;
    facts = fact(fmtTime(session.workout.duration), 'workout') + (r ? fact(escapeHtml(r.name), '') : '');
  } else {
    kicker = 'Loading the scenery'; title = 'Free ride';
    facts = r ? fact(escapeHtml(r.name), '') : '';
  }
  $('loadKicker').textContent = kicker;
  $('loadTitle').textContent = title;
  $('loadFacts').innerHTML = facts;
  const id = r ? (session.mode === 'route' ? r.id : r.id?.replace(/^scenery-/, '')) : null;
  const shot = id ? previewShots(previewManifest, id)[0] : null;
  if (shot) { $('loadPic').src = shot.url; $('loadPic').alt = shot.caption || ''; }
  $('loadPic').hidden = !shot;
}
function showLoadProgress(p, what) {
  const pct = Math.round(Math.max(0, Math.min(1, p)) * 100);
  $('loadFill').style.width = `${pct}%`;
  $('loadBar').setAttribute('aria-valuenow', String(pct));
  if ($('loadWhat').textContent !== what) $('loadWhat').textContent = what;
}
function pollLoad(run) {
  const s = (performance.now() - run.t0) / 1000;
  if (!run.worldOpen) {   // (the route's scene file and the 3D view are still on their way)
    if (!run.valve && s > LOAD_VALVE_S) offerRideAnyway(run, false, 'opening the 3D view');
    return;
  }
  // no 3D view (no WebGL, or nothing to show): nothing to wait for
  if (!world || document.body.classList.contains('no-world')) { run.finish('ready'); return; }
  world.setPreload?.(true);
  const r = world.readiness();
  renderDegraded(r);   // [review 27 Nov]
  const next = r.steps.find((x) => !x.done);
  showLoadProgress(r.ready ? 1 : r.progress, r.ready ? 'Ready' : `Loading ${next.label.toLowerCase()}…`);
  // [1.6.2] (review: "Ready", every step ticked, yet the bar short of full and "This is taking a while" still up) once it's
  // ready the slow-load warning goes: the first frame is being drawn
  if (r.ready && !run.readyShown) {
    run.readyShown = true;
    $('loadAnyway').hidden = true;
    $('loadNote').classList.remove('warn');
    $('loadNote').textContent = 'Starting…';
  }
  const key = r.steps.map((x) => +x.done).join('');
  if (key !== run.stepsKey) {
    run.stepsKey = key;
    $('loadSteps').innerHTML = r.steps.map((x) => `<li class="${x.done ? 'done' : ''}">${escapeHtml(x.label)}</li>`).join('');
  }
  if (r.ready) {
    // [route-perf] one full frame behind the loading screen first (world.warmUp: the first riding frame's shaders and
    // shadow map), then close it on the next poll — that frame had been a 0.3–0.5 s stall as the ride began
    if (!run.warmed && world.warmUp) { run.warmed = true; try { world.warmUp(); } catch (e) { log('3d', `warm-up: ${e.message}`, 'warn'); } return; }
    log('3d', `Start ready in ${s.toFixed(1)} s`, 'info');
    run.finish('ready');
    return;
  }
  if (!run.valve && !r.ready && (r.failed || s > LOAD_VALVE_S)) offerRideAnyway(run, r.failed, r.steps.filter((x) => !x.done).map((x) => x.key).join(', '));
}
// [review 27 Nov] A graph world's readiness() lists the parts that failed to load (`degraded`: landmarks, bridges, the
// city) while the rest of the map rides on: a small note on the ride screen says so (tap to dismiss). Checked while
// loading and every couple of seconds on the ride (a part can fail after the start).
const DEGRADED_NAMES = { landmarks: 'landmarks', bridges: 'bridges', city: 'buildings and trees' };
let degradedKey = '', degradedAt = 0;
function degradedText(list) {
  if (!list?.length) return '';
  return `Some scenery couldn’t load (${list.map((k) => DEGRADED_NAMES[k] || k).join(', ')}) — riding on without it`;
}
function renderDegraded(r) {
  const list = r?.degraded || [], key = list.join(',');
  if (key === degradedKey) return;
  degradedKey = key;
  const note = $('worldNote');
  note.textContent = degradedText(list);
  note.hidden = !key;
  if (key) log('3d', `Scenery partly loaded: ${key} failed`, 'warn');
}
function checkDegraded(now = performance.now()) {
  if (!onRideScreen || !world?.readiness || now - degradedAt < 2000) return;
  degradedAt = now;
  renderDegraded(world.readiness());
}
function resetDegraded() { degradedKey = ''; $('worldNote').hidden = true; }
$('worldNote').addEventListener('click', () => { $('worldNote').hidden = true; });
function offerRideAnyway(run, failed, what) {
  run.valve = true;
  $('loadAnyway').hidden = false;
  $('loadNote').classList.add('warn');
  $('loadNote').textContent = failed ? 'Some of the scenery couldn’t load. You can ride anyway — it carries on loading as you ride.'
    : 'This is taking a while. You can ride anyway — the scenery carries on loading as you ride.';
  log('3d', failed ? 'Loading screen: a scenery file failed — offering Ride anyway' : `Loading screen: still loading after ${LOAD_VALVE_S} s — offering Ride anyway (${what})`, 'info');
}
// [1.3.0] the loading screen's moving background (the home screen's clip): plays while it shows, not under reduced motion
function loadBg(on) {
  const v = $('loadBgVideo');
  if (!v || typeof v.play !== 'function') return;
  const still = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (on && !still) { v.preload = 'auto'; v.play()?.catch?.(() => {}); } else v.pause?.();
}
function endLoad() {
  loadBg(false); showTips(null);
  $('loadScreen').hidden = true;
  loadRun = null;
  session.setHeld(false);
}
function cancelLoad() {
  if (!loadRun) return;
  const run = loadRun;
  loadRun = null;
  run.finish('cancel');
  loadBg(false); showTips(null);
  $('loadScreen').hidden = true;
  session._resumeAfterHold = false;   // (a press meanwhile doesn't start it on the menu)
  session.setHeld(false);
}
$('loadAnyway').addEventListener('click', () => loadRun?.finish('anyway'));
$('loadCancel').addEventListener('click', () => { if (loadRun) showSetup(); });

// [phase 8] L5: while the world waits for the streets ahead (the fade), time and distance are held; past
// LOAD_VALVE_S the ride goes on regardless (the world keeps the drawn area on screen), until that wait ends.
let holdSince = 0, holdGaveUp = false;
function holdForWorld() {
  if (loadRun) return;   // (the loading screen holds it)
  checkDegraded();   // [review 27 Nov] (called each tick)
  const wait = onRideScreen && !!world?.waitingForArea;
  if (!wait) { holdGaveUp = false; session.setHeld(false); return; }
  const now = performance.now();
  if (!session.held && !holdGaveUp) holdSince = now;
  if (session.held && now - holdSince > LOAD_VALVE_S * 1000) {
    holdGaveUp = true;
    log('3d', `The streets ahead took over ${LOAD_VALVE_S} s to load — the clock runs on`, 'info');
    toast('The streets ahead are slow to load — the clock runs on');
  }
  session.setHeld(!holdGaveUp);
}
$('startBtn').addEventListener('click', startRide);

function showSetup() {
  cancelLoad();   // [phase 8]
  onRideScreen = false;
  session.autoStart = false;
  session.setHeld(false);
  $('rideScreen').hidden = true;
  $('setup').hidden = false;
  if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
  snowOff(world);
  world?.stop();
  showPane(chosen);
  document.dispatchEvent(new (document.defaultView?.Event || Event)('bf:ride-closed'));   // [globe]
}
$('pauseBtn').addEventListener('click', () => session.pause());
$('resumeBtn').addEventListener('click', () => session.start());
$('finishBtn').addEventListener('click', () => openSummary());
// [1.1.0] the pause card: back to the route's start, or the menu with the ride kept (Resume there)
$('restartBtn').addEventListener('click', () => { if (session.mode === 'route' && session.route) { session.restartRoute(); session.start(); } });
$('menuBtn').addEventListener('click', () => showSetup());

// [handlebars, 29 Dec 2026] the handlebars still connected but shifting harder from the keyboard: their right side has likely
// dropped out (we hear it only through the left one, so nothing else tells). Said once a ride.
let saidRight = null;
function rightSilent() {
  if (!onRideScreen || !ride.connected || settings.leftShiftsBoth || saidRight === session.recorder?.startedAt || Date.now() - ride.rightAt < 30000) return;
  saidRight = session.recorder?.startedAt;
  log('ride', 'Shifted harder from the keyboard; nothing heard from the right side lately', 'warn');
  toast('No signal from the right handlebar. Turn it off and on, or let the left hand shift both ways in Settings › Ride.');
}
$('hAlert').addEventListener('click', () => ride.retry());
document.addEventListener('keydown', (e) => {
  if (!onRideScreen || e.target.closest('input, select, textarea') || document.querySelector('dialog[open]')) return;   // (the menu's keys: js/app/menu-keys.js)
  const k = e.key;
  if (k === 'ArrowRight' || k === '=' || k === ']') { session.shift(+1); rightSilent(); }
  else if (k === 'ArrowLeft' || k === '-' || k === '[') session.shift(-1);
  else if (k === 'ArrowUp') session.upDown(1);
  else if (k === 'ArrowDown') session.upDown(-1);
  else if (k === ' ' && onRideScreen) session.toggle();
  else if (k === 'l' || k === 'L') session.lap();
  else if ((k === 'n' || k === 'N') && session.inWorkout) session.skipSegment();
  else if ((k === 'm' || k === 'M') && onRideScreen) cycleMinimap();
  else if (['1', '2', '3', '4'].includes(k) && onRideScreen && currentRace()) raceCall(['attack', 'chase', 'pull', 'sitin'][+k - 1]);   // ([home, 14 Dec] your team's calls)
  else if (['1', '2', '3'].includes(k) && onRideScreen && currentPractice()) practiceCall(['swap', 'harder', 'easier'][+k - 1]);   // ([1.6.0] the practice's calls)
  else if ((k === 'a' || k === 'A' || k === 'd' || k === 'D') && onRideScreen && session.turnRide) { if (session.turn(k === 'a' || k === 'A' ? -1 : 1)) renderTurnPrompt(true); }
  else if ((k === ',' || k === '.') && trainer.demo) setDemoSpeed(DEMO_MPH + (k === '.' ? 5 : -5));
  else if ((k === 'f' || k === 'F') && onRideScreen) toggleFullscreen();
  else if ((k === 'w' || k === 'W') && onRideScreen) cycleWeather();
  else if ((k === 'i' || k === 'I') && onRideScreen && world) { const summary = world.togglePerf(); if (summary) log('perf', summary, 'info'); }
  else if (k === 'p' || k === 'P') { const opts = [0, ...PACER_WATTS]; setPacer(opts[(opts.indexOf(pacer.watts) + 1) % opts.length]); }
  else return;
  e.preventDefault();
});
// Touch: while the turn prompt is up, swipe left / right anywhere on the ride screen to change the way (user, 23 Nov),
// or tap a way in the prompt.
let swipe = null;
const turnUp = () => onRideScreen && session.turnRide && !$('hTurn').hidden;
const pickTurn = (dir) => { if (session.turn(dir)) renderTurnPrompt(true); };
document.addEventListener('pointerdown', (e) => {
  swipe = null;
  if (e.pointerType === 'mouse' || !turnUp() || document.querySelector('dialog[open]')) return;
  if (e.target.closest('button, a, input, select, textarea, .hud-buttons')) return;
  swipe = { id: e.pointerId, x: e.clientX, y: e.clientY, t: performance.now() };
}, { passive: true });
document.addEventListener('pointerup', (e) => {
  const s = swipe; swipe = null;
  if (!s || s.id !== e.pointerId || !turnUp()) return;
  const dx = e.clientX - s.x, dy = e.clientY - s.y;
  if (Math.abs(dx) >= 40 && Math.abs(dx) > Math.abs(dy) * 1.5 && performance.now() - s.t < 800) { pickTurn(dx < 0 ? -1 : 1); return; }
  if (Math.abs(dx) < 10 && Math.abs(dy) < 10) {   // a tap on one of the ways
    const opt = e.target.closest('#hTurn .turn-opt'), up = opt && session.turnRide.prompt(session.turnPos, session.speedMps);
    if (!up || up.locked) return;
    const j = [...opt.parentNode.children].indexOf(opt), step = j - up.selected;
    for (let i = 0; i < Math.abs(step); i++) if (!session.turn(Math.sign(step))) break;
    renderTurnPrompt(true);
  }
}, { passive: true });
document.addEventListener('pointercancel', () => { swipe = null; });
function toggleFullscreen() {
  if (document.fullscreenElement) document.exitFullscreen();
  else document.documentElement.requestFullscreen().catch((err) => log('3d', err.message, 'debug'));
}

// ---------- 3D world ----------
// On a route the rider is where the ride is; otherwise the scenery loop simply rolls by.
// A free ride's or workout's network scenery (F37) is a path the rider rides along, turns and all.
function riderPosOn(route) {
  if (session.mode === 'route' && session.route === route) return session.routePos;
  if (session.mode !== 'route' && route.netRide && session.sceneryRoute === route) return session.sceneryPos;
  return session.distanceM % route.total;
}
function pacerPosOn(route) {
  const t = route.total;
  if (session.mode === 'route' && session.route === route) return wrapDist(route, session.routeStart + pacer.dist);
  if (session.mode !== 'route' && route.netRide && session.sceneryRoute === route) return pacerPathPos();
  return ((pacer.dist % t) + t) % t;
}

// ---------- Minimap (ride screen, bottom-left) ----------
// Zoomed in by default (18 Nov): about 3 km across, north up, following the rider a little behind centre
// (js/minimap-view.js); Settings or M: whole course · off. Redrawn 5× a second; only what's in view is drawn.
let lastMapDraw = 0;
const redrawMinimap = () => { lastMapDraw = 0; };
function minimapRoute() {
  if (session.mode === 'route' && session.route) return session.route;
  return worldRoute && !document.body.classList.contains('no-world') ? worldRoute : null;
}
function renderMinimap(now = performance.now(), force = false) {
  const box = $('hMap'), route = settings.minimap !== 'off' ? minimapRoute() : null;
  box.hidden = !route;
  if (!route || (!force && now - lastMapDraw < 200)) return;
  lastMapDraw = now;
  if (route.netRide) {
    // a network route: the network, the path ahead and the next junction's ways on
    const pos = riderPosOn(route), net = route.netRide;
    const up = net.prompt(pos, session.speedMps);
    const span = net.profileSpan(pos);
    drawNetworkMinimap($('hMapCanvas'), net, pos, { mode: settings.minimap === 'course' ? 'course' : 'follow', now,
      pacerPos: !pacer.on ? null : pacerPath(route) ? pacerPath(route).latLon(pacerPosOn(route)) : pacerPosOn(route), up, others: raceDots(route) || practiceDots(route),
      aheadTo: Math.max(span[1], net.endOf(Math.min(net.entries.length - 1, net.entryAt(pos) + 1))) });
    return;
  }
  drawMinimap($('hMapCanvas'), route, riderPosOn(route), {
    mode: settings.minimap === 'course' ? 'course' : 'follow', now,
    pacerPos: pacer.on ? pacerPosOn(route) : null, others: raceDots(route) || practiceDots(route),   // ([features] the race's field)
  });
}
function applyHudPrefs() {
  document.body.dataset.hudSize = settings.hudSize;
  if (onRideScreen) renderMinimap(performance.now(), true);
}
function cycleMinimap() {
  const order = ['follow', 'course', 'off'];
  settings.minimap = order[(order.indexOf(settings.minimap) + 1) % order.length];
  if (settings.minimap !== 'off') settings.minimapView = settings.minimap;
  saveSettings(settings);
  renderMinimap(performance.now(), true);
  toast(settings.minimap === 'off' ? 'Minimap off' : settings.minimap === 'follow' ? 'Minimap: zoomed in' : 'Minimap: whole course');
}

let world = null;
let worldRoute = null;
let worldBase = null;   // the route the world is built around (a network route rides its city loop's world)

let askedEngine = null;
async function openWorld(route) {
  document.body.classList.toggle('no-world', !route);
  if (!route) { world?.stop(); return; }
  const base = route.base || route;
  if (isPhone() && phoneTestDied()) phoneTestOff('closed the page last time');
  // (the other engine was chosen in the settings since this route's world was built: built anew)
  const other = !!world && /^(World|EngineWorld)$/.test(world.constructor.name) && !world.areaSet && worldBase === base && askedEngine != null && askedEngine !== engineFor(base, settings);   // (what was asked for then, not what was built: where the engine cannot start the classic world stands in, and stays)
  if (world && worldRoute === route && !other) { world.start(); return; }
  // the scenery loads here, not with the route (PLAN 7.11: the menu never waits on it)
  taken(base); const code = worldClassFor(base); code.catch(() => {});   // (side by side)
  await loadRouteScene(base).catch((err) => log('3d', err.message, 'error'));
  if (route !== base && !route.scene) route.scene = base.scene;
  if (world && worldBase === base && !world.areaSet && !other) {
    worldBase = base;
    // the same city: just follow this ride's path (or none)
    worldRoute = route;
    world.setPath(route.netRide || null);
    wireWorld(route);
    world.start();
    return;
  }
  let WorldClass;
  try {
    // ([open items, 6 Dec] every world's static geometry released after upload, not the route scenes' only — the bench
    //  measures the heap this way; ?keepGeometry=1 keeps it)
    (await import('../world/toolbox/core/release.js')).setGeometryRelease(!new URLSearchParams(location.search).has('keepGeometry'));
    WorldClass = await code;   // (js/app/route-ahead.js: which world, and its code)
  } catch (err) {
    log('3d', `Could not start the 3D view: ${err.message}`, 'error');
    document.body.classList.add('no-world');
    return;
  }
  if (world) { world.dispose(); world = null; }
  phoneTestEnd(); const test = isPhone() && WorldClass.name === 'EngineWorld' && !!settings.phoneEngine; if (test) phoneTestBegin();
  askedEngine = engineFor(base, settings);
  resetDegraded();   // [review 27 Nov] (a new world: its own note)
  try {
    try { world = new WorldClass($('worldView'), base, { log, quality: settings.worldQuality, path: route.netRide || null, broadcast: !!settings.gfx?.arena }); }
    catch (err) {   // [engine] the new engine did not start here: the route's classic world
      if (WorldClass.name !== 'EngineWorld') throw err; log('3d', `New scenery could not start (${err.message}): classic scenery`, 'warn'); $('worldView').querySelectorAll('canvas').forEach((c) => c.remove());
      if (test) phoneTestOff(err.message);
      world = new (await import('../world/world.js')).World($('worldView'), base, { log, quality: settings.worldQuality, path: route.netRide || null });
    }
  } catch (err) {
    log('3d', `3D view needs WebGL: ${err.message}`, 'error');
    document.body.classList.add('no-world');
    return;
  }
  worldRoute = route;
  worldBase = base;
  world.setTimeOfDay(settings.worldTime);
  world.setWeather(settings.worldWeather || 'clear', true);
  world.setCamera(settings.camera);
  world.setCobbleShake?.(!!settings.cobbleShake);   // [5 Dec, Kerbrume] off by default
  world.setGfx?.(settings.gfx);
  wireWorld(route);
  watchGpu(world);
  if (test && world.engine) watchPhoneTest(world);
  world.start();
  log('3d', `3D view: ${route.name}`);
}
/** The phone's test of the new engine is over: the setting goes back, and the rider is told. */
function phoneTestOff(why) {
  phoneTestEnd(); if (!settings.phoneEngine) return; settings.phoneEngine = false; saveSettings(settings);
  log('3d', `New graphics (test) switched off: ${why}`, 'warn'); toast('New graphics (test) didn\'t run well here: back to the usual graphics');
}
/** While it loads: when it fails, or takes more than three minutes, the usual look is built in its place. */
function watchPhoneTest(w) {
  const t0 = performance.now(), timer = setInterval(() => {
    if (world !== w || w._drewOnce && w.land?.settled) { clearInterval(timer); return; }
    const why = w.failed2 || (performance.now() - t0 > 180000 && !document.hidden ? 'it took too long to load' : ''); if (!why) return;
    clearInterval(timer); phoneTestOff(why); const route = worldRoute; try { w.dispose(); } catch { /* half built */ } world = null; worldRoute = null; worldBase = null; if (route && onRideScreen) openWorld(route);
  }, 1000);
}
/**
 * The GPU can drop the page's WebGL context (a phone short of memory, a driver reset, a Mac switching graphics cards):
 * the 3D view would stay black for the rest of the ride. On loss the world stops drawing; when the browser hands the
 * context back (or after a few seconds if it doesn't), the world is rebuilt where the rider is. The ride itself
 * (time, distance, recording, the trainer) never stops.
 */
const GPU_RESTORE_WAIT_MS = 3000;
function watchGpu(w) {
  const canvas = w.renderer?.domElement;
  if (!canvas) return;
  let timer = 0;
  const rebuild = () => {
    clearTimeout(timer);
    if (world !== w) return;   // (already replaced or closed)
    const route = worldRoute;
    try { w.dispose(); } catch { /* its context is gone */ }
    world = null; worldRoute = null; worldBase = null;
    if (route && onRideScreen) openWorld(route).then(() => { if (world) log('3d', '3D view rebuilt after the graphics reset', 'ok'); });
  };
  canvas.addEventListener('webglcontextlost', (e) => {
    e.preventDefault();   // (lets the browser restore it)
    if (world !== w) return;
    w.stop(); if (w.engine && isPhone()) phoneTestOff('the graphics card reset');
    log('3d', 'The graphics card reset: rebuilding the 3D view…', 'warn');
    toast('3D view lost — rebuilding…');
    timer = setTimeout(rebuild, GPU_RESTORE_WAIT_MS);
  });
  canvas.addEventListener('webglcontextrestored', rebuild);
}
function wireWorld(route) {
  // [km18 finish, 13 Dec] a scene's finish view done (the roll-out, the camera's move and the hold): the ride ends there even if
  // the trainer's distance hasn't quite reached the end (the rider stopped pedalling as the bike coasted); offline-ui.js
  // opens the summary
  world.onFinishView = () => {
    if (session.mode === 'route' && session.routeFinishM != null && !session.routeDone) { session.routeDone = true; session._lastSent = null; session.dispatchEvent(new Event('routeFinished')); }
    else session.dispatchEvent(new Event('finishViewDone'));
  };
  const near = route.pieces ? (list) => list && list.map((q) => ({ ...q, pos: baseNear(route, q.pos, riderPosOn(route)) })) : (list) => list;   // (highlights)
  world.setSource(() => ({ pos: snowTick(route, world, riderPosOn(route)), speed: session.speedMps, cadence: session.cadence, riding: true, paused: !session.running,   // (paused: the world's sounds go quiet)
    grade: session.gradePct, power: session.power3s, ftp: settings.ftp,
    // (a map whose sun follows the ride — Long Valley: how far into the planned ride the rider is)
    ridden: session.mode === 'route' ? session.routeRidden : session.distanceM,
    plannedM: session.mode === 'route' ? (session.routeFinishM ?? session.routeGoalM ?? session.route?.total ?? 0) : 0 }));
  world.setPacerSource(() => {
    if (!pacer.on) return null;
    return { pos: baseNear(route, pacerPosOn(route), riderPosOn(route)), speed: session.running ? pacer.speed : 0, cadence: session.running ? pacer.cadence : 0,
      grade: pacer.grade, power: session.running ? pacer.watts : 0, ftp: settings.ftp, path: pacerPath(route) };
  });
  // [features, 12 Dec] the race's field (js/app/race-ui.js): each bot's route metre, lane, speed and kit
  world.setRaceSource?.(() => near(raceRidersFor(route) || practiceRidersFor(route)));
  world.setGhostSource?.(() => { const g = ghostNow(route); return g && route.pieces ? near([g])[0] : g; });   // [1.3.2] your best beside you (js/app/ghost-ui.js)
}
session.addEventListener('rideOn', () => { if (session.keepRiding()) world?.setCourseMarks?.(inWorld(courseMarks())); world?.endFinishView?.(); });
function cycleWeather() {
  // The route decides which presets it offers and what they're called (Pittsburgh: Clear, River fog, Clouds).
  const options = world?.weatherOptions?.().length ? world.weatherOptions()
    : ['clear', 'marine', 'clouds', 'rain'].map((key) => ({ key, label: key }));
  const now = options.findIndex((o) => o.key === (world?.weatherKey ?? settings.worldWeather));
  const next = options[(now + 1) % options.length];
  settings.worldWeather = next.key;
  saveSettings(settings);
  world?.setWeather(next.key);
  toast(`Weather: ${next.label}`);
}
document.addEventListener('visibilitychange', () => {
  if (!world || !onRideScreen) return;
  if (document.hidden) world.stop(); else world.start();
});

/** The route the 3D view is built round. */
const builtRoute = () => worldBase;
/**
 * [gpx upload: the world built as you ride] The same ride on another build of its route: an uploaded route that was being ridden in the plain world, now that
 * its world has been built. The ride goes on (time, distance, power untouched): the rider is put at the same share of the new road, the old world is taken down and
 * the new one loaded behind the loading screen, which holds the clock as at a ride's start. Not in a race, a workout or the last kilometre. → true if it swapped
 */
async function swapRoute(next) {
  const old = session.route; if (!onRideScreen || loadRun || session.mode !== 'route' || !old || old === next || session.workoutOnRoute || session.routeDone) return false;
  const done = session.distanceM - session.routeOffset, share = Math.max(0, Math.min(1, session.routePos / (old.total || 1))), at = share * next.total;
  if (next.total - at < 1000) return false;
  const left = (m) => (m != null ? Math.max(100, (m - done) * next.total / (old.total || next.total)) : null);
  session.setRoute(next, at, left(session.routeFinishM), left(session.routeGoalM));
  const run = beginLoad(null); setLoadInfo(run, next);
  await openWorld(next); if (run !== loadRun) return true;
  run.worldOpen = true; world?.setCourseMarks(inWorld(courseMarks())); renderHudStatic(); renderHud();
  const how = await run.done; if (how === 'cancel' || run !== loadRun) return true;
  endLoad(); redrawMinimap?.();
  return true;
}
export { swapRoute };
export { builtRoute, courseMarks, onRideScreen, startRide, loadRun, holdForWorld, showSetup, redrawMinimap, renderMinimap, applyHudPrefs, world };
