// The snow between two highlights (js/route-cuts.js): as the rider nears a cut a flurry whites out the view, the world moves
// them to the next highlight behind it, and it blows away once the new streets stand. The ride never stops: distance, time,
// the trainer and the numbers on screen run on. The land over there is worked out on the way (world.prefetch).
// (Part of the app: js/app.js imports every module in js/app/.)
import { cutAhead } from '../route-cuts.js';
import { baseM, pieceAt } from '../gpx.js';
import { $, session, log } from './core.js';

export const SNOW = { inS: .9, holdS: .45, outS: 1.1, mostS: 6, fetchM: 700 };

let el = null, on = false, piece = 0, landedAt = 0, route = null;
function layer() {
  if (el) return el;
  el = document.createElement('div'); el.className = 'snow-jump'; el.setAttribute('aria-hidden', 'true');
  el.innerHTML = '<i></i><i></i><i></i>';
  $('worldView').after(el);
  el.style.setProperty('--in', `${SNOW.inS}s`); el.style.setProperty('--out', `${SNOW.outS}s`);
  return el;
}
function show(want) { if (on === want) return; on = want; layer().classList.toggle('on', want); }

/** What the snow does at a moment (pure): 'in' (whiten), 'wait' (landed, the place not up yet), 'out' (clear), or null (nothing to do). */
export function snowStep({ on: white, inM, speed, landedS, ready }) {
  if (landedS != null) return (ready && landedS >= SNOW.holdS) || landedS >= SNOW.mostS ? 'out' : 'wait';
  if (inM != null && speed > .5 && inM <= speed * (SNOW.inS + .15)) return 'in';
  if (white && (inM == null || inM > speed * SNOW.inS + 25)) return 'out';   // (turned back to the start, or a new ride)
  return null;
}

/** Each frame the world asks where the rider is (js/app/ride-screen.js wireWorld): → the long route's metre. */
export function snowTick(r, world, pos, now = performance.now()) {
  if (!r?.pieces) { if (on) show(false); route = null; return pos; }
  const k = pieceAt(r, pos);
  if (route !== r) { route = r; piece = k; landedAt = 0; show(false); }
  const next = cutAhead(r, pos);
  if (next && next.inM < SNOW.fetchM) world.prefetch?.(next.toM);
  if (k !== piece) {
    const over = k === piece + 1; piece = k;   // (a lap's end joins its start on the road: nothing to hide)
    if (over || on) { show(true); landedAt = now; world.setArriving?.(true); }
  }
  const step = snowStep({ on, inM: next?.inM ?? null, speed: session.speedMps, landedS: landedAt ? (now - landedAt) / 1000 : null, ready: world.arrived !== false });
  if (step === 'in') show(true);
  else if (step === 'out') {
    if (landedAt) { world.setArriving?.(false); log('3d', `Highlights: over the cut in ${((now - landedAt) / 1000).toFixed(1)} s`, 'debug'); }
    landedAt = 0; show(false);
  }
  return baseM(r, pos);
}
/** The ride screen closed, or another world: no snow left hanging. */
export function snowOff(world) { if (landedAt) world?.setArriving?.(false); landedAt = 0; route = null; show(false); }
