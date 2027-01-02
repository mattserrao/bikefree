// "Build the world" for an uploaded route: the route compiler (js/compiler/) makes houses, trees, ground and road for it in this browser, from OpenStreetMap and the
// height tiles. Until it is built, and whenever a build fails, the route rides in the plain world as before.
// (Part of the app: js/app.js imports every module in js/app/.)
import * as store from '../store.js';
import { parseGpx } from '../gpx.js';
import { $, log, toast, session } from './core.js';
import { routeCache, selectedRouteId, refreshRouteList } from './routes-menu.js';
import { builtHere, stale } from '../compiler/store.js';
import { shareOn, linkId } from '../compiler/share.js';
import { account } from './account-ui.js';

const CREDIT = 'Map data © OpenStreetMap contributors. Heights: AWS Terrain Tiles.';
let busy = null;   // the id being built
const uploaded = (item) => !!item && item.kind === 'route' && /^route-/.test(item.id) && !!item.text;
const setStatus = (html) => { $('buildStatus').innerHTML = html; };

function render(item) {
  const own = uploaded(item), b = own ? builtHere(item.id) : null;
  $('routeBuild').hidden = !own; $('routePlain').hidden = !own || !b || busy === item.id;
  $('routeShare').hidden = !shareOn() || !own || !item?.recipe || !!item.sharedFrom;   // (sharing: off until the owner turns it on; a friend's route is not yours to pass on)
  if (!own) { if (!busy) setStatus(''); return; }
  $('routeBuild').disabled = !!busy; $('routeBuild').textContent = busy === item.id ? 'Building…' : b ? 'Build the world again' : 'Build the world';
  if (busy !== item.id && b && stale(item.id)) { $('routeBuild').textContent = 'Build the newer world'; setStatus(`<span>This route was built by an older version. “Build the newer world” makes it again on the same road, with what the app has learnt since (about a minute). The world you have stays until the new one passes its checks. ${CREDIT}</span>`); return; }
  if (busy !== item.id) setStatus(b ? `<span>Built for this route: houses, trees and road from the “${b.region}” set${b.level === 'own' ? '' : b.level === 'family' ? ' (a neighbouring region)' : ' (a plain set)'}. ${CREDIT}</span>`
    : item.recipe ? '<span>Built on another device. “Build the world” makes the same road here, in about a minute.</span>' : '<span>Rides in the plain world. “Build the world” adds houses, trees and the real road, in about a minute, on this device.</span>');
}
document.addEventListener('bf:route-picked', (ev) => render(ev.detail.item));

$('routeBuild').addEventListener('click', async () => {
  const id = selectedRouteId, item = (await store.listLibrary('route')).find((x) => x.id === id);
  if (!uploaded(item) || busy) return;
  if (session.hasRide) { toast('Finish or save the ride first'); return; }
  if (!navigator.onLine) { setStatus('<span>You are offline. The map and the heights have to be fetched once; the built route then rides offline.</span>'); return; }
  busy = id; render(item);
  setStatus('<progress max="1" value="0"></progress><span>Starting…</span>');
  const t0 = performance.now();
  try {
    const { buildWorld } = await import('../compiler/build.js'), again = !!builtHere(id);   // (built elsewhere: the recipe's own road, so every device rides the same metres; built here already: from the upload afresh)
    store.persistStorage();
    const built = await buildWorld({ id, name: item.name, ...(item.recipe && (!again || stale(id)) ? { recipe: item.recipe } : { points: parseGpx(item.text).points }) }, (text, f) => { const p = $('buildStatus').querySelector('progress'); if (p) { p.value = f; $('buildStatus').querySelector('span').textContent = text; } });
    log('app', `Built the world for ${item.name}: ${built.report.region} (${built.report.level}), ${(built.report.download.bytes / 1e6).toFixed(0)} MB fetched, ${((performance.now() - t0) / 1000).toFixed(0)} s`, 'ok');
    busy = null; routeCache.delete(id); await refreshRouteList(id);
    const w = built.report.check.warnings; if (w.length) setStatus(`${$('buildStatus').innerHTML}<br><span>${w.join(' ')}</span>`);
  } catch (err) {
    busy = null; render(item);
    setStatus(`<span>Not built: ${String(err.message).replace(/[<>&]/g, '')} ${err.keepPlain ? 'The route still rides in the plain world.' : ''}</span>`);
    log('app', `Could not build the world for ${item.name}: ${err.message}`, 'error');
  }
});
$('routePlain').addEventListener('click', async () => {
  const id = selectedRouteId; if (busy || session.hasRide) return;
  const { dropCompiled } = await import('../compiler/store.js'); await dropCompiled(id);
  routeCache.delete(id); await refreshRouteList(id);
});

// ---- sharing (off unless the switch is on: js/compiler/share.js; then an account is needed on both sides) ----
async function shareService() {
  const a = account(); if (!a.configured || !a.signedIn) { toast('Sign in (Settings → Account) to share a route or open a shared one'); return null; }
  const { supabaseConfig } = await import('../data/config.js'), { createShare } = await import('../compiler/share.js'), c = supabaseConfig(), { getToken } = await import('./account-ui.js');
  return createShare({ url: c.url, anonKey: c.anonKey, getAccessToken: getToken });
}
// The share panel: what goes up, how much is cut from each end, the link, and the routes already shared (each with its own Stop sharing).
function shareDialog() {
  let d = document.getElementById('shareDlg'); if (d) return d;
  d = document.createElement('dialog'); d.id = 'shareDlg'; d.className = 'card-dlg'; d.setAttribute('aria-label', 'Share a route');
  d.innerHTML = `<form method="dialog" style="padding:20px;max-width:440px;display:grid;gap:12px">
    <h3 style="margin:0" id="shareTitle">Share this route</h3>
    <p class="muted small" style="margin:0">Anyone signed in who has the link can build and ride this road. Only the road goes up: no times, no heart rate, nothing about you.</p>
    <label style="display:grid;gap:4px"><span>Cut from the start <b id="shareCutAV">300 m</b></span><input type="range" id="shareCutA" min="0" max="2000" step="50" value="300"></label>
    <label style="display:grid;gap:4px"><span>Cut from the end <b id="shareCutBV">300 m</b></span><input type="range" id="shareCutB" min="0" max="2000" step="50" value="300"></label>
    <p class="muted small" style="margin:0">So the link does not show where you live. Set to 0 for none.</p>
    <div id="shareOut" class="small" role="status" aria-live="polite"></div>
    <div style="display:flex;gap:8px;justify-content:flex-end"><button type="submit" class="link" value="close">Close</button><button type="button" id="shareGo">Create the link</button></div>
    <div id="shareMine" class="small" style="display:grid;gap:6px;border-top:1px solid var(--line, #8884);padding-top:10px"></div>
  </form>`;
  document.body.appendChild(d);
  for (const k of ['A', 'B']) d.querySelector(`#shareCut${k}`).addEventListener('input', (e) => { d.querySelector(`#shareCut${k}V`).textContent = `${e.target.value} m`; });
  return d;
}
const esc = (t) => String(t).replace(/[<>&"]/g, (c) => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;', '"': '&quot;' }[c]));
async function listMine(d, svc) {
  const box = d.querySelector('#shareMine'); box.textContent = 'Your shared routes…';
  try {
    const rows = (await svc.mine()).filter((r) => !r.revoked);
    box.innerHTML = rows.length ? '<b>Your shared routes</b>' + rows.map((r) => `<div style="display:flex;gap:8px;align-items:center;justify-content:space-between"><span>${esc(r.name)} · ${(+r.km).toFixed(1)} km · opened ${r.opened}×</span><button type="button" class="link" data-revoke="${esc(r.id)}">Stop sharing</button></div>`).join('') : '<span class="muted">You have shared no route yet.</span>';
    box.querySelectorAll('[data-revoke]').forEach((b) => b.addEventListener('click', async () => { b.disabled = true; try { await svc.revoke(b.dataset.revoke); await listMine(d, svc); } catch (err) { b.disabled = false; toast(`Not stopped: ${err.message}`); } }));
  } catch (err) { box.textContent = `Your shared routes could not be read: ${err.message}`; }
}
$('routeShare').addEventListener('click', async () => {
  if (!shareOn()) return;
  const id = selectedRouteId, item = (await store.listLibrary('route')).find((x) => x.id === id); if (!item?.recipe) return;
  const svc = await shareService(); if (!svc) return;
  const d = shareDialog(), out = d.querySelector('#shareOut'), go = d.querySelector('#shareGo');
  d.querySelector('#shareTitle').textContent = `Share “${item.name}”`; out.textContent = ''; go.disabled = false; go.textContent = 'Create the link';
  go.onclick = async () => {
    go.disabled = true; out.textContent = 'Sharing…';
    try {
      const r = await svc.share(item.recipe, { trim: { startM: +d.querySelector('#shareCutA').value, endM: +d.querySelector('#shareCutB').value } });
      let copied = false; try { await navigator.clipboard.writeText(r.link); copied = true; } catch { /* no clipboard: the link is shown */ }
      out.innerHTML = `<a href="${esc(r.link)}">${esc(r.link)}</a><br>${r.km.toFixed(1)} km${r.trimmedM[0] || r.trimmedM[1] ? `, ${r.trimmedM[0]} m cut from the start and ${r.trimmedM[1]} m from the end` : ', nothing cut'}.${copied ? ' Copied.' : ''}`;
      go.textContent = 'Create another link'; go.disabled = false; log('app', `Shared ${item.name} as ${r.id}`, 'ok'); listMine(d, svc);
    } catch (err) { out.textContent = `Not shared: ${err.message}`; go.disabled = false; }
  };
  d.showModal(); listMine(d, svc);
});
/** A friend's link (?route=<id>): fetch the recipe, keep it as a library route, show it ready to build. Waits for the sign-in if there is none yet. */
async function openShared() {
  const id = linkId(); if (!id || !shareOn()) return;
  const a = account(); if (!a.signedIn) { toast('Sign in to open the shared route'); document.addEventListener('bf:signed-in', openShared, { once: true }); return; }
  try {
    const svc = await shareService(), row = svc && await svc.open(id); if (!svc) return;
    if (!row) { toast('That shared route is not there any more'); return; }
    const { itemOf } = await import('../compiler/share.js'), { toGpx } = await import('../compiler/road.js'), it = itemOf(row, toGpx);
    if (!(await store.listLibrary('route')).some((x) => x.id === it.id)) await store.saveLibraryItem(it);
    history.replaceState(null, '', location.pathname);
    const { settings } = await import('./core.js'); if (settings.routesView !== 'custom') { settings.routesView = 'custom'; (await import('../settings.js')).saveSettings(settings); }   // ([custom] it lands under "Shared with you")
    await refreshRouteList(it.id); toast(`“${row.name}” is in your routes. Press “Build the world”.`);
  } catch (err) { toast(`Could not open the shared route: ${err.message}`); log('app', `Shared route ${id}: ${err.message}`, 'error'); }
}
if (linkId() && shareOn()) setTimeout(openShared, 1500);

// ---- the map's credit on the ride screen: a built route opens with it for its first seconds (and the pause screen carries the full credits, js/app/hud.js) ----
document.addEventListener('bf:ride-open', () => {
  const r = session.mode === 'route' ? session.route : null; document.getElementById('rideCredit')?.remove();
  if (!String(r?.sceneUrl || '').startsWith('compiled:')) return;
  const el = document.createElement('div'); el.id = 'rideCredit'; el.textContent = CREDIT;
  el.style.cssText = 'position:absolute;left:12px;bottom:10px;z-index:5;font-size:11px;color:#fff;opacity:.85;text-shadow:0 1px 2px #000;pointer-events:none;transition:opacity 1.5s';
  $('rideScreen').appendChild(el);
  // (its twelve seconds start when the world is on screen, not while it loads)
  const t = setInterval(() => { if (!el.isConnected) { clearInterval(t); return; } if (!$('loadScreen').hidden) return; clearInterval(t); setTimeout(() => { el.style.opacity = '0'; }, 12000); setTimeout(() => el.remove(), 14000); }, 500);
});

// ---- the world built as you ride ----
// An uploaded route with no world on this device: the build starts by itself when the ride does, in the worker, and the ride goes on in the plain world meanwhile.
// When the world is ready (and has passed its checks) it is kept, and if the rider is still on that route, with more than a kilometre to go and not in a race or
// a workout, the ride moves onto it where they are (js/app/ride-screen.js swapRoute): the loading screen for a few seconds, then the same ride in the built world.
// Otherwise it is there for the next ride. Off with the box under "Build the world" (kept in this browser), and never on a connection the browser calls metered.
const AHEAD = 'bikefree.buildAhead', aheadOn = () => { try { return localStorage.getItem(AHEAD) !== '0' && !navigator.connection?.saveData; } catch { return true; } };
{ const box = document.createElement('label'); box.id = 'routeAhead'; box.className = 'check small'; box.hidden = true; box.innerHTML = '<input type="checkbox"> Build the world while I ride'; $('buildStatus').parentNode.insertBefore(box, $('buildStatus')); const i = box.querySelector('input'); i.checked = aheadOn(); i.addEventListener('change', () => { try { localStorage.setItem(AHEAD, i.checked ? '1' : '0'); } catch { /* private window */ } }); }
document.addEventListener('bf:route-picked', (e) => { const it = e.detail?.item; $('routeAhead').hidden = !uploaded(it) || !!builtHere(it?.id); });
let aheadFor = null;
document.addEventListener('bf:ride-open', async () => {
  const r = session.mode === 'route' ? session.route : null, id = r?.id; if (!id || !/^route-/.test(id) || builtHere(id) || busy || aheadFor === id || !aheadOn() || !('Worker' in window)) return;
  const item = (await store.listLibrary('route')).find((x) => x.id === id); if (!item) return;
  aheadFor = id; busy = id; const t0 = performance.now(); log('app', `Building the world for ${item.name} while it is ridden`, 'info');
  try {
    const { buildWorld } = await import('../compiler/build.js'); store.persistStorage();
    await buildWorld({ id, name: item.name, ...(item.recipe ? { recipe: item.recipe } : { points: parseGpx(item.text).points }) }, () => {});
    busy = null; routeCache.delete(id);
    const { currentRace } = await import('./race-ui.js'), { loadRouteItem } = await import('./route-loading.js'), { swapRoute, onRideScreen } = await import('./ride-screen.js');
    const fresh = (await store.listLibrary('route')).find((x) => x.id === id), still = onRideScreen && session.mode === 'route' && session.route === r && !currentRace();
    log('app', `World for ${item.name} built in ${((performance.now() - t0) / 1000).toFixed(0)} s${still ? '' : ' (kept for the next ride)'}`, 'ok');
    if (!still) { toast(`The world for “${item.name}” is ready for your next ride`); return; }
    const next = await loadRouteItem(fresh);
    for (let i = 0; i < 180 && !$('loadScreen').hidden; i++) await new Promise((ok) => setTimeout(ok, 500));   // (built before the plain world had even loaded: wait for the ride to be under way)
    await new Promise((ok) => setTimeout(ok, 1500)); if (session.route !== r) return;
    toast('Your world is ready: loading it in');
    if (!(await swapRoute(next))) toast(`The world for “${item.name}” is ready for your next ride`);
  } catch (err) { busy = null; log('app', `The world for ${item.name} was not built while riding: ${err.message}`, 'warn'); }
  finally { aheadFor = null; }
});
