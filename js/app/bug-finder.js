// [test ride 28 Nov 2026] Tools for test rides: an FPS counter, screenshots that download with the ride's .fit, and
// bug-finder mode — the handlebars' Up button (or B) flags a visual issue at the rider's spot, and the flags download
// as a .txt file to hand to Claude (each with where, what was on, and a snapshot command that reproduces the view).
// (Part of the app: js/app.js imports it.)
import { saveSettings } from '../settings.js';
import { $, toast, log, settings, session, fmtDist, distUnit } from './core.js';
import { world, onRideScreen } from './ride-screen.js';
import { VERSION as APP_VERSION } from '../version.js';

const FLAGS_KEY = 'bikefree.flags.v1';
const MAX_SHOTS = 40;

// ---------- FPS counter ----------
let fps = null, lastFrames = 0, lastT = 0;
function sampleFps() {
  const el = $('hFps');
  const on = !!settings.fpsCounter && !!world?.running;
  el.hidden = !on;
  const now = performance.now(), frames = world?._frames || 0;
  if (lastT && frames >= lastFrames && now > lastT) fps = (frames - lastFrames) * 1000 / (now - lastT);
  lastFrames = frames; lastT = now;
  if (!on || fps == null) return;
  // ([ride test 29 Nov] "draws and triangles don't work": the renderer's own count resets with every render pass, so
  //  read between frames it held only the last pass — post-processing's full-screen triangle. The world's frame
  //  counter (perf.js, made hidden here) sums every pass of a frame; the draw count is dropped from the line.)
  if (!world.perf && world.togglePerf) world.togglePerf(false);
  const tris = world.perf?.triangles;
  // ([8 Dec] the GPU's own time for a frame, where the browser has the timer — fps alone stops at the display's rate, so
  //  it can't show headroom: the number to compare between two looks or builds)
  //  ([8 Dec] not where the timer counts more than the GPU's work — Apple's Metal: render-core.js GpuTimer.frameMs)
  const gpu = world.gpuTimer?.inflated ? null : world.gpuTimer?.ms?.frame;
  el.textContent = `${Math.round(fps)} fps${gpu != null ? ` · GPU ${gpu.toFixed(1)} ms` : ''}${tris ? ` · ${(tris / 1e6).toFixed(2)}M triangles` : ''}${world.photo ? ' · photo look' : ''}`;
  el.classList.toggle('slow', fps < 45);
}
setInterval(sampleFps, 500);

// ---------- Where the rider is (for a flag) ----------
function where() {
  const w = world;
  if (!w) return null;
  const r = w.rider?.group?.position, c = w.camera;
  const d = c ? c.getWorldDirection(c.position.clone().set(0, 0, 0)) : null;
  const heading = d ? (Math.atan2(d.x, -d.z) * 180 / Math.PI + 360) % 360 : null;
  const ll = r && w.proj?.toLatLon ? w.proj.toLatLon(r.x, r.z) : null;
  const mapId = w.json?.id || null;
  const route = session.mode === 'route' ? session.route : null;
  const routePos = route ? session.routePos : null;
  const info = w.renderer?.info?.render;
  const g = settings.gfx || {};
  return {
    map: w.json?.name || w.route?.scene?.title || w.route?.name || '?', mapId,
    route: route?.name || (session.mode === 'workout' ? `Workout · ${session.workout?.name}` : 'Free ride'),
    routeId: w.route?.id || route?.id || null,
    routePos, rideM: session.distanceM, rideS: session.movingS,
    rider: r ? [r.x, r.y, r.z] : null, ll,
    camera: c ? [c.position.x, c.position.y, c.position.z] : null, heading,
    grade: session.gradePct, speedKph: session.speedMps * 3.6,
    quality: w.qualityKey, time: w.timeKey, weather: w.weatherKey || settings.worldWeather, cameraMode: settings.camera,
    fps, calls: w.perf?.calls ?? info?.calls, tris: w.perf?.triangles ?? info?.triangles,
    gfx: `distance ×${g.distance} · trees ×${g.trees} · shadows ${g.shadows ? 'on' : 'off'} · post ${g.post !== false ? 'on' : 'off'} · fps cap ${g.fps || 'none'} · resolution ${g.autoRes === false ? `${Math.round((g.res ?? 1) * 100)}% (fixed)` : 'auto'}`,
  };
}

/** A command that redraws this view headlessly (tools/snap_pgh.mjs for the free-ride maps, tools/snap_scene.mjs else). */
function snapCommand(p, n) {
  if (p.mapId && p.ll) return `npm run snap:pgh -- flag${n}@${p.ll.lat.toFixed(6)},${p.ll.lon.toFixed(6)},+@0 --graph routes/cities/${p.mapId}.json --quality ${p.quality} --time ${p.time === 'auto' || !p.time ? 'midday' : p.time}`;
  if (p.routeId && p.routePos != null) return `npm run snap -- ${p.routeId}@${Math.round(p.routePos)} --quality ${p.quality}`;
  return null;
}

// ---------- Flags ----------
function loadFlags() { try { const a = JSON.parse(localStorage.getItem(FLAGS_KEY) || '[]'); return Array.isArray(a) ? a : []; } catch { return []; } }
function saveFlags(a) { try { localStorage.setItem(FLAGS_KEY, JSON.stringify(a)); } catch { /* storage full: they stay in memory */ } }
let flags = loadFlags();

function flagIssue(source = 'button') {
  if (!onRideScreen || !world) return;
  const p = where();
  if (!p) return;
  const n = flags.length + 1;
  flags.push({ n, at: new Date().toISOString(), source, ...p, snap: snapCommand(p, n) });
  saveFlags(flags);
  toast(`Flag ${n} saved — download the .txt from the pause menu or the ride summary`);
  log('bug', `Flag ${n}: ${p.map} · ${p.route}${p.routePos != null ? ` @ ${Math.round(p.routePos)} m` : ''}`, 'info');
  renderBugLine();
}

const f1 = (v, d = 1) => (v == null || !Number.isFinite(v) ? '—' : v.toFixed(d));
function flagsText(list = flags) {
  const head = [
    `bikefree visual-issue flags (bug finder mode) — ${list.length} flag${list.length === 1 ? '' : 's'}`,
    `app ${APP_VERSION} · ${navigator.userAgent}`,
    `Exported ${new Date().toLocaleString()}`,
    '',
    'Each flag is the rider\'s spot when the handlebars\' Up button (or B) was pressed: something on screen looked wrong',
    'there (pop-in, clipping, floating or sunk objects, a bad road or river, …). The snap command redraws the view.',
    '',
  ];
  const body = list.map((f) => [
    `#${f.n}  ${new Date(f.at).toLocaleString()}  (${f.source})`,
    `  map: ${f.map}${f.mapId ? ` (${f.mapId})` : ''} · route: ${f.route}${f.routeId ? ` (${f.routeId})` : ''}`,
    `  position: ${f.routePos != null ? `${Math.round(f.routePos)} m along the route · ` : ''}ride ${f1(f.rideM / 1000, 2)} km in ${Math.round(f.rideS || 0)} s`,
    f.ll ? `  lat/lon: ${f.ll.lat.toFixed(6)}, ${f.ll.lon.toFixed(6)}` : null,
    `  rider xyz: ${f.rider ? f.rider.map((v) => v.toFixed(1)).join(', ') : '—'} · camera xyz: ${f.camera ? f.camera.map((v) => v.toFixed(1)).join(', ') : '—'} · heading ${f1(f.heading, 0)}°`,
    `  grade ${f1(f.grade)} % · speed ${f1(f.speedKph)} km/h`,
    `  view: quality ${f.quality} · time ${f.time} · weather ${f.weather} · camera ${f.cameraMode}`,
    `  perf: ${f1(f.fps, 0)} fps · ${f.calls ?? '—'} draw calls · ${f.tris != null ? (f.tris / 1e6).toFixed(2) + 'M' : '—'} triangles · ${f.gfx}`,
    f.snap ? `  snap: ${f.snap}` : null,
    '  note: ',
    '',
  ].filter((l) => l != null).join('\n'));
  return head.join('\n') + '\n' + body.join('\n');
}

function download(blob, name) {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = name;
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 10000);
}
const stamp = () => new Date().toISOString().slice(0, 16).replace(/[:T]/g, '-');
function downloadFlags(base = `bikefree-flags-${stamp()}`) {
  if (!flags.length) return false;
  download(new Blob([flagsText()], { type: 'text/plain' }), `${base}.txt`);
  log('bug', `Downloaded ${flags.length} flags`, 'ok');
  return true;
}
function clearFlags() { flags = []; saveFlags(flags); renderBugLine(); }

// ---------- Screenshots ----------
// Kept in memory for this ride (JPEG, the 3D view only — no HUD), offered in the summary and downloaded next to the .fit.
let shots = [];
function screenshot() {
  const w = world, canvas = w?.renderer?.domElement;
  if (!onRideScreen || !w?.running || !canvas) return;
  if (shots.length >= MAX_SHOTS) { toast(`${MAX_SHOTS} screenshots is the most for one ride`); return; }
  try {
    w._draw();   // (a fresh frame: the canvas's buffer is only readable in the task that drew it)
    canvas.toBlob((blob) => {
      if (!blob) return;
      shots.push({ blob, url: URL.createObjectURL(blob), at: Date.now(), rideM: session.distanceM });
      toast(`Screenshot ${shots.length} saved — it downloads with the ride's .fit`);
      log('app', `Screenshot ${shots.length} (${Math.round(blob.size / 1024)} kB)`);
    }, 'image/jpeg', 0.92);
  } catch (err) { log('app', `Screenshot failed: ${err?.message || err}`, 'error'); }
}
function downloadShots(base) {
  shots.forEach((s, i) => setTimeout(() => download(s.blob, `${base}-${String(i + 1).padStart(2, '0')}.jpg`), i * 250));
  return shots.length;
}
function clearShots() { for (const s of shots) URL.revokeObjectURL(s.url); shots = []; }

// ---------- The summary's extras: screenshots and flags ----------
function renderSummaryExtras() {
  const box = $('sumExtras');
  box.hidden = !shots.length && !flags.length;
  if (box.hidden) return;
  box.innerHTML = (shots.length ? `<div class="row"><b>${shots.length} screenshot${shots.length === 1 ? '' : 's'}</b>
      <span class="muted small">download with "Save &amp; download .fit", or tap one</span>
      <button type="button" data-x="shots">Download all</button></div>
      <div class="shots">${shots.map((s, i) => `<img src="${s.url}" alt="Screenshot ${i + 1}" data-i="${i}">`).join('')}</div>` : '') +
    (flags.length ? `<div class="row"><b>${flags.length} bug flag${flags.length === 1 ? '' : 's'}</b>
      <button type="button" data-x="flags">Download .txt</button><button type="button" class="ghost" data-x="clearFlags">Clear</button></div>` : '');
}
$('sumExtras').addEventListener('click', (e) => {
  const img = e.target.closest('img[data-i]');
  if (img) { const i = Number(img.dataset.i); download(shots[i].blob, `bikefree-${stamp()}-${String(i + 1).padStart(2, '0')}.jpg`); return; }
  const x = e.target.closest('button[data-x]')?.dataset.x;
  if (x === 'shots') downloadShots(`bikefree-${stamp()}`);
  else if (x === 'flags') downloadFlags();
  else if (x === 'clearFlags' && confirm('Clear the bug flags?')) { clearFlags(); renderSummaryExtras(); }
});
new MutationObserver(() => { if ($('summary').open) renderSummaryExtras(); }).observe($('summary'), { attributes: true, attributeFilter: ['open'] });

/** The ride is finished (saved or discarded): its screenshots go with its .fit when it downloads. */
function rideFinished(how, fitBase) {
  if (how === 'save' && fitBase && shots.length && confirm(`Download this ride's ${shots.length} screenshot${shots.length === 1 ? '' : 's'}? (They aren't kept after this.)`)) how = 'download';
  if (how === 'download' && fitBase) {
    const n = downloadShots(fitBase);
    if (flags.length) downloadFlags(`${fitBase}-flags`);
    if (n) log('app', `Downloaded ${n} screenshots with the .fit`, 'ok');
  }
  clearShots();
}

// ---------- Pause menu ----------
function renderBugLine() {
  const el = $('pBugLine');
  el.hidden = !flags.length;
  if (el.hidden) return;
  el.innerHTML = `${flags.length} bug flag${flags.length === 1 ? '' : 's'} saved<button type="button" id="pBugDl">Download .txt</button><button type="button" class="ghost" id="pBugClear">Clear</button>`;
}
$('pBugLine').addEventListener('click', (e) => {
  if (e.target.id === 'pBugDl') downloadFlags();
  else if (e.target.id === 'pBugClear' && confirm('Clear the bug flags?')) clearFlags();
});
const overlay = $('pauseOverlay');
new MutationObserver(() => {
  if (overlay.hidden) return;
  $('pFpsCounter').checked = !!settings.fpsCounter;
  $('pBugFinder').checked = !!settings.bugFinder;
  renderBugLine();
}).observe(overlay, { attributes: true, attributeFilter: ['hidden'] });
$('pFpsCounter').addEventListener('change', (e) => { settings.fpsCounter = e.target.checked; saveSettings(settings); sampleFps(); });
$('pBugFinder').addEventListener('change', (e) => {
  settings.bugFinder = e.target.checked; saveSettings(settings);
  if (settings.bugFinder) toast('Bug finder on: ▲ flags a visual issue, ▼ saves a screenshot');
});

// ---------- Inputs ----------
session.addEventListener('flag', () => flagIssue('handlebar ▲'));
session.addEventListener('screenshot', () => screenshot());
$('shotBtn').addEventListener('click', () => screenshot());
document.addEventListener('keydown', (e) => {
  if (e.target.closest('input, select, textarea') || document.querySelector('dialog[open]') || !onRideScreen) return;
  if (e.key === 'c' || e.key === 'C') { screenshot(); e.preventDefault(); }
  else if (e.key === 'b' || e.key === 'B') { flagIssue('key B'); e.preventDefault(); }
});

export { rideFinished, flagsText, renderSummaryExtras };
export const shotCount = () => shots.length;
