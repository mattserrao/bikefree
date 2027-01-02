// What a road looks like by country [route polish 3, 17 Dec 2026] (owner: "Regional color"; "overrule country specific edges when
// in the countryside and only have the middle line. In cities, use regional appropriate markings"): the asphalt's colour, the
// ground at its edge and the painted lines. A scene's own words win: "road": { "tint": [r, g, b], "soil": "#hex", "lines": "italy" }.
//
//   tint     × the asphalt's colour (linear): bitumen and stone differ by country, and the sun bleaches it
//   soil     what lies at the road's edge, where the scene's palette has no better (sRGB)
//   lines    open, town, warn: [dash, gap] in metres (open country; towns; before a bend); solid: one line or two where
//            overtaking is barred; col, barred: the dashes' and the solid line's colours; edge: a town's edge lines
//            (dash null: continuous; null: none painted); w: widths, m
// Lengths from each country's marking rules where they could be read (17 Dec): Norway N302 (3 + 9, 1 + 3 in towns, 9 + 3 warning),
// Japan (5 + 5: the ministry's 1974 table), Australia AS 1742.2 (3 + 9), New Zealand's TCD manual (3 + 7), France IISR (T1, T2, T3).
// Italy, Spain, Switzerland, Austria, Greece, South Africa, Morocco, the US, Taiwan and the Isle of Man: from general knowledge, not read in the rules.
import { ROAD_BALANCE } from './road-balance.js';
const W = [.80, .79, .74], Y = [.78, .52, .10], O = [.80, .44, .09];
export const REGIONS = {
  france:      { tint: [1.17, 1.04, .89], lines: { open: [3, 10], town: [1.5, 5], warn: [3, 1.33], solid: 1, col: W, barred: W, edge: null, w: [.12, .18] } },
  italy:       { tint: [1.17, 1.03, .87], lines: { open: [4.5, 7.5], town: [3, 4.5], warn: [4.5, 1.5], solid: 1, col: W, barred: W, edge: { dash: null, col: W }, w: [.12, .12] } },
  spain:       { tint: [1.21, 1.04, .85], lines: { open: [3.5, 9], town: [2, 5.5], warn: [3.5, 1.5], solid: 1, col: W, barred: W, edge: { dash: null, col: W }, w: [.1, .1] } },
  greece:      { tint: [1.30, 1.13, .95], lines: { open: [3, 9], town: [3, 6], warn: [3, 1.5], solid: 2, col: W, barred: W, edge: { dash: null, col: W }, w: [.12, .12] } },
  switzerland: { tint: [1.12, 1.04, .93], lines: { open: [6, 12], town: [3, 6], warn: [6, 3], solid: 1, col: W, barred: W, edge: null, w: [.15, .15] } },
  austria:     { tint: [1.12, 1.03, .92], lines: { open: [6, 12], town: [3, 6], warn: [6, 3], solid: 1, col: W, barred: W, edge: { dash: null, col: W }, w: [.12, .12] } },
  norway:      { tint: [1.02, .96, .87], lines: { open: [3, 9], town: [1, 3], warn: [9, 3], solid: 2, col: Y, barred: Y, edge: { dash: [1, 1], col: W }, w: [.1, .1] } },
  japan:       { tint: [1.14, 1.0, .83], lines: { open: [5, 5], town: [5, 5], warn: [5, 5], solid: 1, col: W, barred: O, edge: { dash: null, col: W }, w: [.15, .15] } },
  newzealand:  { tint: [1.19, 1.06, .89], lines: { open: [3, 7], town: [3, 7], warn: [3, 7], solid: 2, col: W, barred: Y, edge: { dash: null, col: W }, w: [.1, .1] } },
  australia:   { tint: [1.24, 1.03, .80], lines: { open: [3, 9], town: [3, 9], warn: [3, 9], solid: 2, col: W, barred: W, edge: { dash: null, col: W }, w: [.1, .15] } },
  southafrica: { tint: [1.24, 1.04, .83], lines: { open: [4.5, 7.5], town: [3, 6], warn: [4.5, 1.5], solid: 1, col: W, barred: W, edge: { dash: null, col: Y }, w: [.1, .1] } },
  morocco:     { tint: [1.38, 1.10, .80], lines: { open: [3, 10], town: [1.5, 5], warn: [3, 1.33], solid: 1, col: W, barred: W, edge: null, w: [.12, .15] } },
  egypt:       { tint: [1.24, 1.08, .86], lines: { open: [3, 9], town: [3, 9], warn: [3, 3], solid: 1, col: W, barred: W, edge: null, w: [.12, .12] } },   // [cairo]
  mexico:      { tint: [1.16, 1.03, .86], lines: { open: [5, 10], town: [2, 4], warn: [3, 3], solid: 2, col: Y, barred: Y, edge: { dash: null, col: W }, w: [.12, .12] } },   // [guanajuato]
  usa:         { tint: [1.10, 1.00, .88], lines: { open: [3, 9], town: [3, 9], warn: [3, 9], solid: 1, col: Y, barred: Y, edge: { dash: null, col: W }, w: [.1, .1] } },   // (the owner's rule: in the country only the middle line; it was a park road's double yellow all along)
  taiwan:      { tint: [1.12, 1.02, .88], lines: { open: [4, 6], town: [4, 6], warn: [4, 6], solid: 2, col: Y, barred: Y, edge: { dash: null, col: W }, w: [.1, .12] } },
  isleofman:   { tint: [1.08, 1.0, .90], lines: { open: [3, 6], town: [2, 4], warn: [4, 2], solid: 2, col: W, barred: W, edge: null, w: [.1, .1] } },
  colombia:    { tint: [1.14, 1.02, .88], lines: { open: [4.5, 7.5], town: [3, 5], warn: [4.5, 7.5], solid: 2, col: Y, barred: Y, edge: { dash: null, col: W }, w: [.12, .12] } },
  chile:       { tint: [1.20, 1.05, .88], lines: { open: [3, 9], town: [3, 5], warn: [5, 3], solid: 1, col: W, barred: W, edge: { dash: null, col: W }, w: [.12, .12] } },   // (general knowledge, not read in the rules)
  argentina:   { tint: [1.18, 1.05, .90], lines: { open: [4.5, 7.5], town: [3, 5], warn: [4.5, 1.5], solid: 2, col: W, barred: Y, edge: { dash: null, col: W }, w: [.1, .12] } },   // (the same)
  peru:        { tint: [1.24, 1.05, .84], lines: { open: [3, 5], town: [3, 5], warn: [3, 5], solid: 2, col: Y, barred: Y, edge: { dash: null, col: W }, w: [.1, .1] } },
  belgium:     { tint: [1.08, 1.02, .92], lines: { open: [3, 9], town: [2, 4], warn: [3, 1.5], solid: 1, col: W, barred: W, edge: null, w: [.12, .12] } },   // ([new routes, 20 Dec] general knowledge: Belgian lines are close to France's)
  romania:     { tint: [1.14, 1.03, .89], lines: { open: [3, 6], town: [3, 3], warn: [3, 1.5], solid: 1, col: W, barred: W, edge: { dash: null, col: W }, w: [.12, .12] } },   // (the same)
  canada:      { tint: [1.08, 1.00, .90], lines: { open: [3, 9], town: [3, 9], warn: [3, 9], solid: 1, col: Y, barred: Y, edge: { dash: null, col: W }, w: [.1, .1] } },   // (the same: yellow centre like the US)
  // the new regions (22 Dec 2026): from general knowledge, not read in the rules
  canaries:    { tint: [1.16, 1.03, .88], lines: { open: [3.5, 9], town: [2, 5.5], warn: [3.5, 1.5], solid: 1, col: W, barred: W, edge: { dash: null, col: W }, w: [.1, .1] } },
  vietnam:     { tint: [1.12, 1.02, .90], lines: { open: [2, 4], town: [1, 3], warn: [3, 1], solid: 1, col: Y, barred: Y, edge: { dash: null, col: W }, w: [.12, .12] } },
  kenya:       { tint: [1.24, 1.03, .80], lines: { open: [3, 9], town: [3, 6], warn: [6, 3], solid: 1, col: W, barred: Y, edge: { dash: null, col: W }, w: [.1, .1] } },
  rwanda:      { tint: [1.14, 1.01, .86], lines: { open: [3, 9], town: [3, 6], warn: [3, 1.5], solid: 1, col: W, barred: W, edge: { dash: null, col: W }, w: [.1, .1] } },
  iceland:     { tint: [.98, .97, .96], lines: { open: [3, 9], town: [1, 3], warn: [9, 3], solid: 1, col: W, barred: W, edge: { dash: null, col: W }, w: [.1, .1] } },
  brazil:      { tint: [1.16, 1.03, .86], lines: { open: [4, 8], town: [2, 4], warn: [4, 4], solid: 2, col: Y, barred: Y, edge: { dash: null, col: W }, w: [.1, .1] } },
  britain:     { tint: [1.04, 1.00, .94], lines: { open: [2, 7], town: [2, 4], warn: [4, 2], solid: 2, col: W, barred: W, edge: null, w: [.1, .1] } },
  // [new regions 2, 22 Dec 2026] the same: general knowledge, not read in the rules (Song-Kul and Denali are gravel: no lines there)
  pakistan:    { tint: [1.18, 1.05, .88], lines: { open: [3, 9], town: [3, 6], warn: [6, 3], solid: 1, col: W, barred: W, edge: { dash: null, col: Y }, w: [.12, .12] } },
  kyrgyzstan:  { tint: [1.22, 1.08, .88], lines: { open: [3, 9], town: [2, 6], warn: [6, 3], solid: 1, col: W, barred: W, edge: { dash: null, col: W }, w: [.1, .1] } },
  srilanka:    { tint: [1.10, 1.00, .88], lines: { open: [3, 9], town: [3, 3], warn: [6, 3], solid: 2, col: W, barred: W, edge: { dash: null, col: W }, w: [.1, .1] } },
  emirates:    { tint: [1.16, 1.03, .86], lines: { open: [3, 9], town: [3, 6], warn: [3, 3], solid: 1, col: W, barred: Y, edge: { dash: null, col: Y }, w: [.12, .15] } },
  montenegro:  { tint: [1.18, 1.06, .92], lines: { open: [3, 6], town: [3, 3], warn: [3, 1.5], solid: 1, col: W, barred: W, edge: { dash: null, col: W }, w: [.1, .1] } },
  bolivia:     { tint: [1.28, 1.05, .82], lines: { open: [4.5, 7.5], town: [3, 5], warn: [4.5, 7.5], solid: 2, col: Y, barred: Y, edge: { dash: null, col: W }, w: [.1, .1] } },
};
const BY_NAME = [[/france$|french alps$|^monaco$/i, 'france'], [/italy$/i, 'italy'], [/spain$/i, 'spain'], [/greece$/i, 'greece'], [/switzerland$/i, 'switzerland'], [/austria$/i, 'austria'], [/norway$/i, 'norway'],
  [/japan$/i, 'japan'], [/new zealand$/i, 'newzealand'], [/australia$/i, 'australia'], [/south africa$/i, 'southafrica'], [/morocco$/i, 'morocco'], [/egypt$/i, 'egypt'], [/mexico$/i, 'mexico'], [/^(california-coast|glacier-alpine|sierra-nevada)$/, 'usa'],
  [/united states$/i, 'usa'], [/taiwan$/i, 'taiwan'], [/isle of man$/i, 'isleofman'], [/colombia$/i, 'colombia'], [/chile$/i, 'chile'], [/argentina$/i, 'argentina'], [/peru$/i, 'peru'], [/bolivia$/i, 'bolivia'], [/belgium$/i, 'belgium'], [/romania$/i, 'romania'], [/canada$/i, 'canada'],
  [/canary islands$/i, 'canaries'], [/vietnam$/i, 'vietnam'], [/kenya$/i, 'kenya'], [/rwanda$/i, 'rwanda'], [/iceland$/i, 'iceland'], [/brazil$/i, 'brazil'], [/britain$/i, 'britain'],
  [/pakistan$/i, 'pakistan'], [/kyrgyzstan$/i, 'kyrgyzstan'], [/sri lanka$/i, 'srilanka'], [/emirates$/i, 'emirates'], [/montenegro$/i, 'montenegro']];
/** A route scene's country (a key of REGIONS), or null: the free-ride maps and Osnabrück keep their own roads. */
export function countryKey(scene) {
  if (!scene || scene.road?.markings === 'de') return null;
  if (scene.road?.country && REGIONS[scene.road.country]) return scene.road.country;   // [gpx upload] ("road": { "country": "austria" }: a compiled route names its lines; its region is the map's own name)
  return BY_NAME.find(([re]) => re.test(scene.region || ''))?.[1] || null;
}
const hexRGB = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
/** The soil at the road's edge: the scene's sand, toned down and toward its grass, so that it belongs to the ground beside it. */
export function soilOf(palette = {}) {
  const a = hexRGB(palette.sand || '#b3aa95'), g = hexRGB(palette.grass || '#8a9058'), green = g[1] > g[0] ? .22 : .5, m = a.map((v, i) => v + (g[i] - v) * green), l = m[0] * .3 + m[1] * .59 + m[2] * .11;
  return '#' + m.map((v) => Math.round((v + (l - v) * .3) * .94).toString(16).padStart(2, '0')).join('');
}
/** Is the whole course inside a big city? */
export const cityCourse = (scene) => /sydney|tokyo|kyoto|madrid|paris|marrakech/i.test(`${scene?.title} ${scene?.region}`);
/** The road's look for a scene: { key, tint, soil, lines }, or null. */
export function roadRegion(scene) {
  const key = countryKey(scene); if (!key) return null;
  const r = REGIONS[key], own = scene.road || {};
  // (a scene graded cool turns grey asphalt blue: warmed back by as much as its grade lacks)
  const cool = Math.max(0, Math.min(1, (.16 - (scene.effects?.grade?.warm ?? .16)) / .16));
  const b = ROAD_BALANCE[scene.title || scene.region] || [1, 1, 1];   // ([route polish, 18 Dec] measured in the route's own light)
  return { key, tint: own.tint || [r.tint[0] * (1 + .08 * cool) * b[0], r.tint[1] * b[1], r.tint[2] * (1 - .13 * cool) * b[2]], soil: own.soil || soilOf(scene.palette), lines: (REGIONS[own.lines] || r).lines };
}

/**
 * Where a route runs through a town: [[fromM, toM], …], from the mapped houses beside it (building centres { x, z, r }) and its own
 * town boards. Six houses or more within 45 m of 200 m of road; a break under 250 m is town still, a hamlet under 250 m is not.
 */
export function townStretches(route, index, { buildings = [], boards = [], zones = [], city = false, reachM = 45 } = {}) {   // (zones: stretches known to be town already — the pavements': andenes.zones)
  const total = route.turnIdx ? route.dist[route.turnIdx] : route.dist[route.dist.length - 1], BIN = 50, n = Math.ceil(total / BIN) + 1, houses = new Uint16Array(n);
  for (const b of buildings) { const h = index.nearest?.(b.x, b.z, reachM + Math.min(b.r || 0, 25)); if (h) { const k = Math.floor(Math.min(total, route.dist[h.i] ?? 0) / BIN); houses[k]++; } }
  const on = new Uint8Array(n);
  for (let k = 0; k < n; k++) { let s = 0; for (let q = Math.max(0, k - 2); q <= Math.min(n - 1, k + 2); q++) s += houses[q]; on[k] = s >= 7 ? 1 : 0; }
  boards.forEach((b, i) => { if (b.kind !== 'town') return; const e = boards.slice(i + 1).find((x) => x.kind === 'townEnd' && x.title === b.title); if (e) for (let k = Math.floor(b.atM / BIN); k <= Math.min(n - 1, e.atM / BIN); k++) on[k] = 1; });
  for (const [a, b] of zones) for (let k = Math.floor(a / BIN); k <= Math.min(n - 1, b / BIN); k++) on[k] = 1;
  if (city) return [[0, total]];   // (a city's own course: its parks and quays too)
  const runs = []; for (let k = 0; k < n; k++) if (on[k]) { const l = runs.at(-1); if (l && k * BIN - l[1] < 250) l[1] = (k + 1) * BIN; else runs.push([k * BIN, (k + 1) * BIN]); }
  return runs.filter(([a, b]) => b - a >= 250).map(([a, b]) => [a, Math.min(b, total)]);
}
