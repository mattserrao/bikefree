// [globe, 16 Dec 2026] The globe's sums, no drawing (tests: test/globe.test.mjs): degrees ↔ the unit sphere, the home island's
// spot, which outline a point is in, a region's middle and reach.
export const RAD = Math.PI / 180;
export const cl = (x, a, b) => Math.min(b, Math.max(a, x));
export const mix = (a, b, t) => a + (b - a) * t;
/** Degrees → a point on the globe: [x, y (north), z]. */
export const xyz = (la, lo, r = 1) => [Math.cos(la * RAD) * Math.cos(lo * RAD) * r, Math.sin(la * RAD) * r, -Math.cos(la * RAD) * Math.sin(lo * RAD) * r];
export function toLatLon({ x, y, z }) { return [Math.asin(cl(y / Math.hypot(x, y, z), -1, 1)) / RAD, Math.atan2(-z, x) / RAD]; }
/** The longitude `to`, written so it's the short way round from `from`. */
export const lonTo = (from, to) => from + ((((to - from + 180) % 360) + 360) % 360) - 180;

/** The home island's region key, and where the invented island lies: the mid-Atlantic, on no real coast. */
export const HOME = 'brumes';
export const ISLE = { lat: 37, lon: -41, h: 7.5 };
ISLE.w = (ISLE.h * (1777 / 1495)) / Math.cos(ISLE.lat * RAD);   // (the picture's shape: routes/globe/island.webp)
/** A spot on the island from a spot on its painted map (0–1 from its top left; the picture has a margin of 90 px). */
export function onIsle(u, v) {
  const a = 90 / 1777, b = 90 / 1495;
  return [ISLE.lat + (0.5 - (b + v * (1 - 2 * b))) * ISLE.h, ISLE.lon + (a + u * (1 - 2 * a) - 0.5) * ISLE.w];
}
/** The island's areas (graph-cities.json "groups") on its painted map: where a tour's stage there is pinned. */
export const AREAS = { 'Grands tours': [0.12, 0.7], 'Côte et canal': [0.21, 0.55], Kerbrume: [0.28, 0.44], 'Pic des Brumes': [0.74, 0.12], 'Lande et gorges': [0.53, 0.62], 'Île de Braise': [0.075, 0.86], 'Les dunes': [0.32, 0.15] };

/**
 * [globe declutter, 22 Dec 2026] The Routes globe's first step: the continents, each with where its label sits on the globe and its
 * regions (js/app/route-browser.js REGION_NAMES), in the order their buttons and cards come. A new region goes in here too.
 */
export const CONTINENTS = {
  europe: { name: 'Europe', at: [49, 12], regions: ['italy', 'france', 'spain', 'alps', 'greece', 'norway', 'belgium', 'romania', 'britain', 'mannin', 'iceland', 'montenegro'] },
  namerica: { name: 'North America', at: [45, -101], regions: ['us', 'canada', 'mexico'] },
  samerica: { name: 'South America', at: [-13, -62], regions: ['colombia', 'brazil', 'andes', 'patagonia'] },
  africa: { name: 'Africa', at: [5, 19], regions: ['canaries', 'morocco', 'egypt', 'eafrica', 'safrica'] },
  asia: { name: 'Asia', at: [36, 112], regions: ['japan', 'taiwan', 'vietnam', 'pakistan', 'kyrgyzstan', 'srilanka', 'emirates'] },
  oceania: { name: 'Oceania', at: [-27, 142], regions: ['australia', 'nz', 'hawaii'] },
};
export const continentOf = (region) => Object.keys(CONTINENTS).find((c) => CONTINENTS[c].regions.includes(region)) || null;

/** Whether [la, lo] is inside a part's outlines (even–odd: the holes too). part.rings: start, count, …; deg: lon, lat, … */
export function inRings(part, deg, la, lo) {
  let inside = false;
  for (let r = 0; r < part.rings.length; r += 2) {
    const s = part.v0 + part.rings[r], c = part.rings[r + 1];
    for (let i = 0, j = c - 1; i < c; j = i++) {
      const xi = deg[(s + i) * 2], yi = deg[(s + i) * 2 + 1], xj = deg[(s + j) * 2], yj = deg[(s + j) * 2 + 1];
      if (yi > la !== yj > la && lo < ((xj - xi) * (la - yi)) / (yj - yi) + xi) inside = !inside;
    }
  }
  return inside;
}
/** The middle of some spots and the angle (degrees) out to the farthest: { at: [lat, lon], deg }. */
export function spread(spots) {
  const ps = spots.map((s) => xyz(...s)), m = ps.reduce((a, p) => [a[0] + p[0], a[1] + p[1], a[2] + p[2]], [0, 0, 0]), n = Math.hypot(...m) || 1;
  const deg = Math.max(0, ...ps.map((p) => Math.acos(cl((p[0] * m[0] + p[1] * m[1] + p[2] * m[2]) / n, -1, 1)) / RAD));
  return { at: toLatLon({ x: m[0], y: m[1], z: m[2] }), deg };
}
/** A loaded route (a sample every 10 m: js/gpx.js) as ~160 points [lat, lon, metres]: one lap, or the way out (the ribbon). */
export function trace(r, n = 160) {
  const end = r?.lapM || r?.turnS, len = r?.lat?.length && Math.min(r.lat.length, end ? Math.round(end / 10) + 1 : Infinity);
  if (!(len > 2) || !r.ele) return null;
  return Array.from({ length: n + 1 }, (_, k) => { const i = Math.round((k / n) * (len - 1)); return [r.lat[i], r.lon[i], r.ele[i]]; });
}
/** The colour of the gradient at point i of a trace (uphill only: green, yellow, orange, red, dark red). */
export function gradeColour(t, i) {
  const a = t[Math.max(0, i - 3)], b = t[Math.min(t.length - 1, i + 3)];
  const g = ((b[2] - a[2]) / Math.max(8, Math.hypot((b[1] - a[1]) * Math.cos(a[0] * RAD), b[0] - a[0]) * 111200)) * 100;
  return g < 2 ? '#4fae62' : g < 5 ? '#e3c33c' : g < 8 ? '#ee8a34' : g < 12 ? '#dc4437' : '#8f2440';
}
