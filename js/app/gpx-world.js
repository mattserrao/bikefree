// "Build the world" for an uploaded route: the route compiler (js/compiler/) makes houses, trees, ground and road for it in this browser, from OpenStreetMap and the
// height tiles. Until it is built, and whenever a build fails, the route rides in the plain world as before.
// (Part of the app: js/app.js imports every module in js/app/.)
import * as store from '../store.js';
import { parseGpx } from '../gpx.js';
import { $, log, toast, session } from './core.js';
import { routeCache, selectedRouteId, refreshRouteList } from './routes-menu.js';
import { builtHere } from '../compiler/store.js';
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
    const built = await buildWorld({ id, name: item.name, ...(item.recipe && !again ? { recipe: item.recipe } : { points: parseGpx(item.text).points }) }, (text, f) => { const p = $('buildStatus').querySelector('progress'); if (p) { p.value = f; $('buildStatus').querySelector('span').textContent = text; } });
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
$('routeShare').addEventListener('click', async () => {
  if (!shareOn()) return;
  const id = selectedRouteId, item = (await store.listLibrary('route')).find((x) => x.id === id); if (!item?.recipe) return;
  // the cut at each end is the rider's to choose (their front door); 300 m unless they say otherwise
  const ans = prompt('Share this route by link. Metres to cut off the start and the end, so the link does not show where you live (for example 300, or 0 for none):', '300'); if (ans == null) return;
  const cut = Math.max(0, Math.min(5000, Math.round(+ans) || 0));
  try {
    const svc = await shareService(); if (!svc) return;
    const r = await svc.share(item.recipe, { trim: { startM: cut, endM: cut } });
    try { await navigator.clipboard.writeText(r.link); } catch { /* no clipboard: the link is on the card */ }
    setStatus(`<span>Shared: <a href="${r.link}">${r.link}</a> (copied). ${r.km.toFixed(1)} km${cut ? `, ${cut} m cut from each end` : ''}. Anyone signed in who has the link can build and ride it.</span>`);
    log('app', `Shared ${item.name} as ${r.id}`, 'ok');
  } catch (err) { setStatus(`<span>Not shared: ${String(err.message).replace(/[<>&]/g, '')}</span>`); }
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
