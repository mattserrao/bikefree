// Takes the ride's own photo as the rider comes past the route's best views (js/ride-photo.js) and shows it in the summary, ready to
// save or share. The 3D view only, no numbers over it. Kept in memory until the ride is saved or discarded.
import { baseM, wrapDist } from '../gpx.js';
import { spotsOf, spotNow, photoName } from '../ride-photo.js';
import { $, log, session } from './core.js';
import { world, onRideScreen } from './ride-screen.js';

let photo = null, prevM = null, of = null, busy = false;

function drop() { if (photo) URL.revokeObjectURL(photo.url); photo = null; prevM = null; }

function watch() {
  const w = world, route = session.mode === 'route' ? session.route : null, spots = spotsOf(route);
  if (!onRideScreen || !w?.running || !spots || document.hidden || $('summary').open) { prevM = null; return; }
  if (of !== route) { drop(); of = route; }
  const m = wrapDist(route.base || route, baseM(route, session.routePos || 0)), fv = route.scene?.finishView, finished = !!fv && (w._fin?.t || 0) > (fv.swingS ?? 3.5) + (fv.holdS ?? 3) * .45;
  if (prevM == null) prevM = Math.min(m, session.distanceM < 60 ? 0 : m);
  const rank = busy ? null : spotNow(spots, { prevM, m, riddenM: session.distanceM || 0, finished, have: photo?.rank ?? null });
  prevM = m; if (rank == null) return;
  const canvas = w.renderer?.domElement; if (!canvas?.width) return;
  busy = true;
  try {
    w._draw();   // (a fresh frame: the canvas can only be read in the task that drew it)
    canvas.toBlob((blob) => {
      busy = false; if (!blob || of !== route) return;
      if (photo) URL.revokeObjectURL(photo.url);
      photo = { blob, url: URL.createObjectURL(blob), rank, spot: spots[rank].name, name: photoName(route) };
      log('app', `Ride photo: ${photo.spot} (${Math.round(blob.size / 1024)} kB)`); if ($('summary').open) show();
    }, 'image/jpeg', .93);
  } catch (err) { busy = false; log('app', `Ride photo failed: ${err?.message || err}`, 'error'); }
}
setInterval(watch, 100);

const file = () => { try { return new File([photo.blob], photo.name, { type: 'image/jpeg' }); } catch { return null; } };
const canShare = () => { const f = file(); try { return !!f && !!navigator.canShare?.({ files: [f] }) && matchMedia('(pointer: coarse)').matches; } catch { return false; } };

function save(name = photo.name) {
  const a = document.createElement('a'), url = URL.createObjectURL(photo.blob); a.href = url; a.download = name;
  document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(url), 10000); photo.saved = true;
}

function show() {
  const box = $('sumPhoto'); box.hidden = !photo; if (!photo) { box.innerHTML = ''; return; }
  box.innerHTML = `<img alt=""><div class="row"><span><b>Your ride photo</b> <span class="muted small"></span></span><span class="spacer"></span>${canShare() ? '<button type="button" data-p="share">Share</button>' : ''}<button type="button" class="primary" data-p="save">Save photo</button></div>`;
  const img = box.querySelector('img'); img.src = photo.url; img.alt = `Your ride at ${photo.spot}`; box.querySelector('.muted').textContent = photo.spot;
}
$('sumPhoto').addEventListener('click', async (e) => {
  const what = e.target.closest('button[data-p]')?.dataset.p; if (!photo || !what) return;
  if (what === 'save') { save(); e.target.textContent = 'Saved'; }
  else try { await navigator.share({ files: [file()], title: 'bikefree' }); photo.saved = true; } catch { /* closed again */ }
});
new MutationObserver(() => { if ($('summary').open) show(); }).observe($('summary'), { attributes: true, attributeFilter: ['open'] });

/** The ride is over: with "Save & download .fit" its photo comes too, unless it was saved already. */
export function ridePhotoFinished(how, base) {
  if (photo && how === 'download' && !photo.saved) save(base ? `${base}-photo.jpg` : photo.name);
  drop(); of = null;
}
/** For the app checks: what was taken, or null. */
export const ridePhoto = () => photo;
