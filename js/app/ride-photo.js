// Takes the ride's own photo as the rider comes past the route's best views (js/ride-photo.js) and shows it in the summary, ready to
// save or share. Always 4:5 and upright, with a small bikefree mark and, from the summary on, the whole ride's distance, speed, power
// and laps in one small column, the route's name and its country's passport stamp ([small updates, 29 Dec 2026]; js/app/photo-shot.js). Kept in memory until the ride is saved or discarded.
import { baseM, wrapDist, routeAt } from '../gpx.js';
import { inView } from '../world/toolbox/core/in-view.js';
import { shoot, dress, PORTRAIT } from './photo-shot.js';
import { spotsOf, spotNow, photoName, lapsRidden, photoStats } from '../ride-photo.js';
import { $, log, session, imperial, fmtDist, distUnit } from './core.js';
import { stampFor } from './passport-ui.js';
import { world, onRideScreen } from './ride-screen.js';

let photo = null, prevM = null, of = null, busy = false, dressing = null;   // (dressing: the text going onto it, waited for by a save)

function drop() { if (photo) URL.revokeObjectURL(photo.url); photo = null; prevM = null; }

function watch() {
  const w = world, route = session.mode === 'route' ? session.route : null, spots = spotsOf(route);
  if (!onRideScreen || !w?.running || !spots || document.hidden || $('summary').open) { prevM = null; return; }
  if (of !== route) { drop(); of = route; }
  const m = route.pieces ? wrapDist(route.base, baseM(route, session.routePos || 0)) : session.routePos || 0, fv = route.scene?.finishView, finished = !!fv && (w._fin?.t || 0) > (fv.swingS ?? 3.5) + (fv.holdS ?? 3) * .45;
  if (prevM == null) prevM = Math.min(m, session.distanceM < 60 ? 0 : m);
  const rank = busy ? null : spotNow(spots, { prevM, m, riddenM: session.distanceM || 0, finished, have: photo?.rank ?? null, at: spots.some((q) => q.lat != null) ? place(route, m) : null, biomeM: route.endless ? biomeIn(route, m) : null });
  prevM = m; if (rank == null || !w.renderer?.domElement?.width) return;
  busy = true; const spot = spots[rank].name ?? (route.endless ? route.endlessRide.stateAt(m).biomeLabel : '');
  inView.minAspect = PORTRAIT;   // (an upright phone is narrower than the photo: the people at its sides are there from the next frame on)
  setTimeout(() => {
    const done = () => { busy = false; inView.minAspect = 0; };
    if (w !== world || !w.running || of !== route || $('summary').open) return done();
    shoot(w, { portrait: true }).then(async (bare) => {
      done(); if (!bare || of !== route) return; const blob = await dress(bare); if (of !== route) return;
      if (photo) URL.revokeObjectURL(photo.url);
      photo = { bare, blob, url: URL.createObjectURL(blob), rank, spot, name: photoName(route) };
      log('app', `Ride photo: ${photo.spot || route.name} (${Math.round(blob.size / 1024)} kB)`); if ($('summary').open) dressing = finish();
    }).catch((err) => { done(); log('app', `Ride photo failed: ${err?.message || err}`, 'error'); });
  }, 70);
}
/** The rider's point of the road and the way ridden there, degrees from north. */
function place(route, m) {
  const a = routeAt(route, m), b = routeAt(route, m + 10);
  return { lat: a.lat, lon: a.lon, deg: Math.atan2((b.lon - a.lon) * Math.cos(a.lat * Math.PI / 180), b.lat - a.lat) * 180 / Math.PI };
}
/** Endless: metres since the land last changed (the first land: none, every ride starts in it). */
function biomeIn(route, m) { const P = route.course.plan, k = P.findIndex((q) => m >= q.from && m < q.to); return k > 0 ? m - P[k].from : null; }
setInterval(watch, 100);

const file = () => { try { return new File([photo.blob], photo.name, { type: 'image/jpeg' }); } catch { return null; } };
const canShare = () => { const f = file(); try { return !!f && !!navigator.canShare?.({ files: [f] }) && matchMedia('(pointer: coarse)').matches; } catch { return false; } };

function save(name = photo.name, p = photo) {
  const a = document.createElement('a'), url = URL.createObjectURL(p.blob); a.href = url; a.download = name;
  document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(url), 10000); p.saved = true;
}

/** The summary is open: the whole ride's numbers onto the photo. */
async function finish() {
  const p = photo, snap = p && session.recorder.snapshot(session.rideMeta()), sum = snap?.summary, route = session.route; if (!sum) return show();
  try {
    const stats = photoStats(sum, { imperial: imperial(), dist: fmtDist(sum.distanceM), unit: distUnit(), laps: lapsRidden(session.route, session.routeRidden, session._lapLine) });
    const stamp = await stampFor(route?.itemId || snap.itemId, snap.startedAt).catch(() => null), blob = await dress(p.bare, { stats, name: route?.name || '', stamp });
    if (blob) { URL.revokeObjectURL(p.url); p.blob = blob; p.url = URL.createObjectURL(blob); }
  } catch (err) { log('app', `Ride photo's numbers failed: ${err?.message || err}`, 'error'); }
  if ($('summary').open) show();
}
function show() {
  const box = $('sumPhoto'); box.hidden = !photo; if (!photo) { box.innerHTML = ''; return; }
  box.innerHTML = `<img alt=""><div class="row"><span><b>Your ride photo</b> <span class="muted small"></span></span><span class="spacer"></span>${canShare() ? '<button type="button" data-p="share">Share</button>' : ''}<button type="button" class="primary" data-p="save">Save photo</button></div>`;
  const img = box.querySelector('img'); img.src = photo.url; img.alt = photo.spot ? `Your ride: ${photo.spot}` : 'Your ride'; box.querySelector('.muted').textContent = photo.spot;
}
$('sumPhoto').addEventListener('click', async (e) => {
  const what = e.target.closest('button[data-p]')?.dataset.p; if (!photo || !what) return;
  if (what === 'save') { save(); e.target.textContent = 'Saved'; }
  else try { await navigator.share({ files: [file()], title: 'bikefree' }); photo.saved = true; } catch { /* closed again */ }
});
new MutationObserver(() => { if ($('summary').open) dressing = finish(); }).observe($('summary'), { attributes: true, attributeFilter: ['open'] });

/** The ride is over: with "Save & download .fit" its photo comes too, unless it was saved already. */
export function ridePhotoFinished(how, base) {
  const p = photo, was = dressing; photo = null; prevM = null; of = null; dressing = null; if (!p) return;
  Promise.resolve(was).then(() => { if (how === 'download' && !p.saved) save(base ? `${base}-photo.jpg` : p.name, p); URL.revokeObjectURL(p.url); });
}
/** For the app checks: what was taken, or null. */
export const ridePhoto = () => photo;
