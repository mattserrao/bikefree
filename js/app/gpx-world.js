// "Build the world" for an uploaded route: the route compiler (js/compiler/) makes houses, trees, ground and road for it in this browser, from OpenStreetMap and the
// height tiles. Until it is built, and whenever a build fails, the route rides in the plain world as before.
// (Part of the app: js/app.js imports every module in js/app/.)
import * as store from '../store.js';
import { parseGpx } from '../gpx.js';
import { $, log, toast, session } from './core.js';
import { routeCache, selectedRouteId, refreshRouteList } from './routes-menu.js';

const CREDIT = 'Map data © OpenStreetMap contributors. Heights: AWS Terrain Tiles.';
let busy = null;   // the id being built
const uploaded = (item) => !!item && item.kind === 'route' && /^route-/.test(item.id) && !!item.text;
const setStatus = (html) => { $('buildStatus').innerHTML = html; };

function render(item) {
  const own = uploaded(item);
  $('routeBuild').hidden = !own; $('routePlain').hidden = !own || !item.built || busy === item.id;
  if (!own) { if (!busy) setStatus(''); return; }
  $('routeBuild').disabled = !!busy; $('routeBuild').textContent = busy === item.id ? 'Building…' : item.built ? 'Build the world again' : 'Build the world';
  if (busy !== item.id) setStatus(item.built ? `<span>Built for this route: houses, trees and road from the “${item.built.region}” set${item.built.level === 'own' ? '' : item.built.level === 'family' ? ' (a neighbouring region)' : ' (a plain set)'}. ${CREDIT}</span>` : '<span>Rides in the plain world. “Build the world” adds houses, trees and the real road, in about a minute, on this device.</span>');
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
    const points = parseGpx(item.source ?? item.text).points, { buildWorld } = await import('../compiler/build.js');
    store.persistStorage();
    const built = await buildWorld({ id, name: item.name, points }, (text, f) => { const p = $('buildStatus').querySelector('progress'); if (p) { p.value = f; $('buildStatus').querySelector('span').textContent = text; } });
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
