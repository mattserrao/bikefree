// Toolbox: the sun along a day (Long Valley plan, P2; user, 1 Dec 2026: "Live sun tied to distance … every ride runs
// dawn → night over its own length; free ride uses a ~90 min cycle"). Keyframes of the sun's height and bearing and the
// light's colours; Endless's day cycle (moved here unchanged) and the ride's day, dawn to night.
//
//   dayAt(f, keys = DAY)       the light at fraction f (0–1) of a key list: { elev, az, sky, fog, hemiSky, hemiGround,
//                              sun, sunI, hemiI, exposure, golden, night (0–1) }
//   DAY                        Endless's cycle: dawn (0) round to the next dawn (1)
//   RIDE_DAY                   a ride's day: dawn at the start (0), golden hour about 0.7, sunset, night at the finish (1)
//   rideFraction(ridden, planned, freeS)   where a ride is in its day: by distance (planned metres), else by time
//                              (freeS seconds into a free ride's 90-minute cycle)
import * as THREE from '../../../../vendor/three.js';

export const DAY = [
  { at: 0.00, elev: 3, az: 92, sky: '#9fb3cf', fog: '#e6c9b0', hemiSky: '#f1dcc6', hemiGround: '#7f7768', sun: '#ffc48a', sunI: 1.1, hemiI: 1.0, exposure: 0.95 },
  { at: 0.10, elev: 16, az: 105, sky: '#9cc0e6', fog: '#e8dccb', hemiSky: '#f6eedf', hemiGround: '#8e8a78', sun: '#ffe2b8', sunI: 1.6, hemiI: 1.2, exposure: 1.0 },
  { at: 0.40, elev: 55, az: 185, sky: '#7fb0e0', fog: '#cfdde8', hemiSky: '#ffffff', hemiGround: '#a39b88', sun: '#ffffff', sunI: 1.8, hemiI: 1.25, exposure: 1.0 },
  { at: 0.65, elev: 34, az: 232, sky: '#86afdb', fog: '#d6dbe0', hemiSky: '#fff6ea', hemiGround: '#9c9280', sun: '#fff0d8', sunI: 1.75, hemiI: 1.2, exposure: 1.0 },
  { at: 0.86, elev: 14, az: 252, sky: '#a3b6d6', fog: '#e7cfb2', hemiSky: '#ffe8cf', hemiGround: '#7d725e', sun: '#ffcf92', sunI: 2.2, hemiI: 1.1, exposure: 1.1 },   // golden hour (CNY's)
  { at: 0.94, elev: 2, az: 262, sky: '#7d86ad', fog: '#d9a988', hemiSky: '#e7c3b0', hemiGround: '#5e5650', sun: '#ff9e6a', sunI: 1.0, hemiI: 0.85, exposure: 1.05 },  // sunset
  { at: 0.97, elev: -6, az: 270, sky: '#2d3a5c', fog: '#55607a', hemiSky: '#7c88a8', hemiGround: '#34343d', sun: '#9aa8d0', sunI: 0.2, hemiI: 0.6, exposure: 1.15 },   // dusk (the new day begins)
  { at: 1.00, elev: 3, az: 92, sky: '#9fb3cf', fog: '#e6c9b0', hemiSky: '#f1dcc6', hemiGround: '#7f7768', sun: '#ffc48a', sunI: 1.1, hemiI: 1.0, exposure: 0.95 },
];

// the ride's day: Endless's keys from dawn to dusk, stretched so the afternoon and the golden hour get their share,
// then on into the night (the generic night's light: a high moon-ish key, the sky dark)
export const RIDE_DAY = [
  { ...DAY[0], at: 0.00 },
  { ...DAY[1], at: 0.10 },
  { ...DAY[2], at: 0.36 },
  { ...DAY[3], at: 0.56 },
  { ...DAY[4], at: 0.72 },
  { ...DAY[5], at: 0.84 },
  { ...DAY[6], at: 0.92 },
  { at: 1.00, elev: -14, az: 285, sky: '#0d1730', fog: '#1c2440', hemiSky: '#7d8fbf', hemiGround: '#2b2b35', sun: '#b4c6ea', sunI: 0.25, hemiI: 0.55, exposure: 1.2 },
];

const _ca = new THREE.Color(), _cb = new THREE.Color();
const sm = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

export function dayAt(f, keys = DAY) {
  let i = 0; while (i < keys.length - 2 && keys[i + 1].at <= f) i++;
  const A = keys[i], B = keys[i + 1], t = Math.max(0, Math.min(1, (f - A.at) / (B.at - A.at || 1))), k = t * t * (3 - 2 * t);
  const L = (a, b) => a + (b - a) * k, C = (a, b) => '#' + _ca.set(a).lerp(_cb.set(b), k).getHexString();
  // the bearing goes the short way round (dusk → dawn: through the north, out of sight)
  let az = B.az - A.az; if (az > 180) az -= 360; if (az < -180) az += 360;
  const elev = L(A.elev, B.elev);
  return { elev, az: A.az + az * k, sky: C(A.sky, B.sky), fog: C(A.fog, B.fog), hemiSky: C(A.hemiSky, B.hemiSky), hemiGround: C(A.hemiGround, B.hemiGround),
    sun: C(A.sun, B.sun), sunI: L(A.sunI, B.sunI), hemiI: L(A.hemiI, B.hemiI), exposure: L(A.exposure, B.exposure),
    golden: keys === DAY ? f > .78 && f < .95 : f > .64 && f < .88, night: sm(1, -8, elev) };
}

export const FREE_CYCLE_S = 90 * 60;
export function rideFraction(ridden, planned, freeS) {
  if (planned > 0) return Math.max(0, Math.min(1, ridden / planned));
  return ((freeS || 0) / FREE_CYCLE_S) % 1;
}
