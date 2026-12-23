// City blocks: a modern city's buildings drawn from the map's own outlines, one material for all of them. [tokyo marquee, 19 Dec 2026]
// (owner: "The city feels poor. Building variety, accuracy etc isn't good … Cities and buildings are clearly lagging")
//
//   "cityBlocks": { "dusk": 0–1, "zones": [{ fromM, toM, side?, "kind": "ginza" | "marunouchi" | "government" | "quarter" | "hibiya", minM, maxM }],
//                   "infill": [{ fromM, toM, side }], "special": [{ lat, lon, kind, h, wall }], "names": […], "sky": { top, horizon } }
//
// Where the old way put a handful of models along the road, every footprint here becomes its own building: its real outline and, where the map has it, its
// real height (else the street's: zones' minM–maxM, by the size of its plot). The look comes from the fragment shader: curtain wall, punched stone, ribbon
// windows, stone fins, a luxury shop's patterned skin, balconied flats; behind each lit pane a room with depth (interior mapping), on each dark one the sky.
// So no wall is ever blank, no two are the same, and a chunk of city is one draw call. Relief near the road (fins, ledges, balconies, cornices) is geometry.
//   const plan = planCity(buildings, index, cfg, toLocal)      pure: [{ pts, H, podium, type, … }]
//   const city = new CityBlocks(parent, plan, { heightAt, cfg, low })        city.dispose()
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { releaseAfterUpload } from '../core/release.js';

export const FACADE = { plain: 0, curtain: 1, punched: 2, ribbon: 3, fins: 4, skin: 5, flats: 6 };
const h01 = (a, b = 0) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };
const pick = (list, r) => list[Math.min(list.length - 1, Math.floor(r * list.length))];
const area2 = (p) => { let a = 0; for (let i = 0; i < p.length; i++) { const [x, z] = p[i], [u, w] = p[(i + 1) % p.length]; a += x * w - u * z; } return a; };
const inside = (x, z, pts) => { let c = false; for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) { const [a, b] = pts[i], [d, e] = pts[j]; if ((b > z) !== (e > z) && x < (d - a) * (z - b) / (e - b) + a) c = !c; } return c; };

// what each quarter is built of: facade kinds (weighted), walls, trims, storey and bay, how much is lit
const STONE = ['#cfc7b6', '#bdb5a5', '#d9d3c5', '#a79f92', '#b7a68f', '#c9b79d'], COOL = ['#a9b0b4', '#8f989e', '#c4c8c9', '#7b858c', '#6b747b'], TILE = ['#8a6a58', '#a98d78', '#7c5548', '#d8cdbb', '#e4ded2', '#94887c', '#5f5b58'];
export const KINDS = {
  ginza: { mix: [[1, .24], [5, .26], [3, .16], [2, .18], [4, .16]], walls: [...STONE, ...COOL, '#2f3336', '#ece8e0', '#e9e4da'], minM: 30, maxM: 56, fh: 3.9, shop: 1, lit: .6, warm: .75, blades: .8 },
  pencil: { mix: [[2, .34], [3, .3], [1, .2], [6, .16]], walls: [...TILE, ...COOL, '#e8e4da'], minM: 20, maxM: 36, fh: 3.4, shop: .9, lit: .5, warm: .7, blades: .95 },
  marunouchi: { mix: [[4, .5], [1, .3], [2, .2]], walls: STONE, minM: 60, maxM: 150, fh: 4.1, shop: .75, lit: .62, warm: .4, blades: 0, podium: 31 },
  hibiya: { mix: [[4, .3], [1, .3], [2, .3], [3, .1]], walls: [...STONE, ...COOL], minM: 34, maxM: 90, fh: 3.9, shop: .6, lit: .55, warm: .6, blades: .1 },
  government: { mix: [[2, .55], [4, .3], [3, .15]], walls: ['#c9bfae', '#b8b0a3', '#a3998b', '#d4cdbf'], minM: 24, maxM: 50, fh: 4, shop: 0, lit: .45, warm: .45, blades: 0 },
  quarter: { mix: [[6, .5], [2, .25], [3, .25]], walls: TILE, minM: 15, maxM: 38, fh: 3.1, shop: .3, lit: .42, warm: .85, blades: .15 },
  small: { mix: [[2, 1]], walls: [...TILE, ...STONE], minM: 4, maxM: 9, fh: 3.1, shop: 0, lit: .3, warm: .9, blades: 0 },
};
// where the map's buildings are low and stand in gardens: the palace's halls under copper roofs, a park's pavilions
KINDS.palace = { mix: [[2, 1]], walls: ['#e6e0d2', '#d9d3c5', '#c9c2b2', '#efeadd'], minM: 5, maxM: 11, fh: 3.6, shop: 0, lit: .35, warm: .9, blades: 0, hip: ['#5f7f74', '#6b8a7c', '#4a5258'] };
KINDS.pavilion = { mix: [[2, 1]], walls: ['#a98d78', '#d8cdbb', '#8a6a58', '#e4ded2'], minM: 4, maxM: 9, fh: 3.6, shop: 0, lit: .6, warm: .9, blades: 0, hip: ['#5b4a42', '#5f7f74', '#4a5258'] };
// [central park, 19 Dec 2026] New York round the park: prewar apartment houses (a limestone foot, brick above, a cornice, the top floors stepped back, a water tank),
// Fifth Avenue's limestone fronts, brownstones in the side streets, Midtown's glass; no shop signs on the park's side
const BRICK = ['#a8876a', '#b5977a', '#9a6f55', '#c4ab8c', '#8c5f4a', '#d0bd9f', '#ab8d74', '#bfa286'], LIME = ['#d8cdb6', '#cdc1a8', '#e0d7c3', '#c6b89d', '#d3c6ac'];
KINDS.prewar = { mix: [[8, .94], [6, .06]], walls: [...BRICK, ...BRICK, ...LIME], minM: 40, maxM: 62, fh: 3.35, shop: 0, lit: .3, warm: .9, blades: 0, foot: '#d2c7b0', cornice: 1, step: [10, 3] };
KINDS.fifth = { mix: [[8, .96], [3, .04]], walls: [...LIME, ...LIME, ...LIME, ...BRICK], minM: 38, maxM: 58, fh: 3.4, shop: 0, lit: .3, warm: .9, blades: 0, foot: '#dcd2be', cornice: 1, step: [9, 2.6] };
KINDS.brownstone = { mix: [[8, 1]], walls: ['#6e4a3a', '#7d5845', '#8a6450', '#9a6a52', '#d8cdb6', '#a8876a'], minM: 14, maxM: 22, fh: 3.5, shop: 0, lit: .3, warm: .9, blades: 0, cornice: .8 };
KINDS.harlem = { mix: [[8, .92], [6, .08]], walls: [...BRICK, '#8a5a44', '#7c5548', '#9a6f55'], minM: 18, maxM: 34, fh: 3.2, shop: 0, lit: .3, warm: .85, blades: 0, foot: '#c4b69c', cornice: .8 };
KINDS.midtown = { mix: [[1, .48], [4, .24], [2, .2], [3, .08]], walls: [...COOL, ...COOL, ...LIME, '#4a545c', '#5b6a74'], minM: 60, maxM: 190, fh: 3.9, shop: 0, lit: .45, warm: .55, blades: 0, step: [34, 4] };
// [spain finish, 19 Dec 2026] European cities: tall windows with iron balconies between stone courses, shops with awnings, a steep zinc roof with dormers or a tiled one (type 9; its way of building is in the fraction:
// .0 cut stone, .1 painted plaster with shutters, .2 brick with white lintels, .3 sun-baked: small windows, coloured by the earth)
const ASH = ['#dccdb0', '#d8c8a8', '#e2d6c0', '#d0c0a0', '#e0d4ba'], OCRE = ['#d9b98f', '#cf9f80', '#d8c49c', '#c98f74', '#dcc092', '#d4a98a', '#e6dcc8'], LUTECE = ['#ddd3bd', '#d6cab1', '#e2d9c6', '#d0c2a6', '#d9cdb5'];
const EU = { shop: .8, lit: .22, warm: .9, blades: 0, boards: 0, cornice: 1, awn: 1 };
KINDS.granvia = { ...EU, mix: [[9, 1]], walls: [...ASH, ...ASH, '#d9b98f'], minM: 26, maxM: 36, fh: 3.6, shop: .97, foot: '#cfc2a8', run: [1, -1], flat: 1 };
KINDS.castizo = { ...EU, mix: [[9.1, 1]], walls: [...OCRE, ...ASH], minM: 15, maxM: 24, fh: 3.4, shop: .75, foot: '#c9bda6', run: [], tiles: ['#a8674c', '#9c5f46', '#b0735a'] };
KINDS.salamanca = { ...EU, mix: [[9, .7], [9.1, .3]], walls: [...ASH, '#c98f74', '#d9b98f'], minM: 20, maxM: 28, fh: 3.6, shop: .5, foot: '#cfc2a8', run: [1], flat: 1 };
KINDS.haussmann = { ...EU, mix: [[9, 1]], walls: LUTECE, minM: 19, maxM: 23, fh: 3.35, shop: .85, foot: '#d3c8b0', run: [1, -1], mansard: ['#5d656d', '#6a7278', '#535b63'] };
KINDS.donostia = { ...EU, mix: [[9, .8], [9.1, .2]], walls: ['#d9c8a4', '#d3c09a', '#dccdae', '#cdb88f', '#e6ddca'], minM: 16, maxM: 21, fh: 3.4, shop: .7, foot: '#cdbc98', run: [1], mansard: ['#7a6258', '#6a6f74', '#8a6a58'] };
KINDS.faubourg = { ...EU, mix: [[9.2, .85], [9.1, .15]], walls: ['#9a5a44', '#8f5240', '#a5654c', '#84483a', '#b07a60'], minM: 7, maxM: 12, fh: 3.2, shop: .3, foot: '#8a8078', run: [], tiles: ['#7a4436', '#8a4f3e', '#5f6166'], trim: '#d8d0c2' };
KINDS.gueliz = { ...EU, mix: [[9.3, 1]], walls: ['#c98a6a', '#c07c5c', '#d29a7a', '#b87658', '#d6a384', '#c88f72'], minM: 8, maxM: 17, fh: 3.3, shop: .8, foot: '#b9775a', run: [], flat: 1, cornice: .6 };
KINDS.medina = { ...EU, mix: [[9.4, 1]], walls: ['#c48a6c', '#b87a5c', '#cf9a7c', '#b5765a', '#d2a486', '#c08468'], minM: 5, maxM: 9.5, fh: 3.1, shop: .35, run: [], flat: 1, cornice: 0, awn: 0 };
const SHUT = ['#24443a', '#3a5a48', '#4a3226', '#2a3f55', '#6b4a30', '#5f6a66', '#7a5a3a', '#2f3a38'];
// [kyoto finish] a low city: tiled fronts of three and four floors with shops, and between them houses under hipped tile roofs
KINDS.koto = { mix: [[2, .4], [6, .3], [3, .3]], walls: [...TILE, '#e4ded2', '#c9c0ae', '#a39c8e'], minM: 7, maxM: 14, fh: 3.1, shop: .95, lit: .4, warm: .85, blades: .2 };
KINDS.kominka = { mix: [[2, 1]], walls: ['#c9b48e', '#b99c74', '#d8ccb4', '#8a7460', '#6b5646', '#e4ded2'], minM: 4.6, maxM: 7.5, fh: 2.8, shop: .55, lit: .4, warm: .95, blades: 0, hip: ['#5d6266', '#54595d', '#6a7074'] };
// [pittsburgh, 21 Dec 2026] a river city of brick and frame: towers of steel and stone, Carson Street's Victorian shops, rowhouses, and frame houses with a gable to the street
// (type 8.45: painted boards, white sashes, a door to the street; "back": what stands behind the front row; "gable": the share with a pitched roof)
const REDBRICK = ['#8a4a3a', '#7c4234', '#96543f', '#a3624a', '#6f3d32', '#b07a5c', '#8f5a48'], FRAME = ['#e6e2d8', '#d8dcd6', '#c9d3d8', '#e4d8bc', '#b9c4b4', '#a9b7c2', '#d9c0a8', '#8fa0a8', '#c8b8a0', '#9a5a4a', '#7a8a7a', '#e9e4da'],
  HOMES = ['#e6e2d8', '#d8dcd6', '#e4d8bc', '#7f2f2b', '#8f3f34', '#41617a', '#5a7a92', '#4c6a4a', '#6d8a66', '#c2953c', '#d8b25a', '#6a4560', '#2f5058', '#c97c54', '#a9b7c2', '#e9e4da', '#5b4a40', '#b9c4b4'], US = { blades: 0, warm: .95, trim: '#e8e2d2' };
Object.assign(KINDS, {
  'pgh-tower': { ...US, mix: [[1, .3], [4, .24], [2, .2], [8, .16], [3, .1]], walls: [...COOL, ...LIME, ...BRICK, '#4a545c'], minM: 38, maxM: 112, fh: 3.9, shop: .85, lit: .55, warm: .7, step: [18, 3], back: ['pgh-downtown', 60, 1200] },
  'pgh-downtown': { ...US, mix: [[8, .46], [2, .3], [4, .24]], walls: [...LIME, ...BRICK, ...REDBRICK], minM: 14, maxM: 52, fh: 3.7, shop: .92, lit: .5, foot: '#cfc3ab', cornice: 1.1 },
  'pgh-market': { ...US, mix: [[9.2, .5], [8, .5]], walls: [...REDBRICK, ...BRICK, ...LIME], minM: 10, maxM: 20, fh: 3.5, shop: 1, lit: .6, foot: '#cdbfa6', cornice: 1.2, run: [], flat: 1, awn: 1 },
  'pgh-main': { ...US, mix: [[9.2, .72], [8, .28]], walls: [...REDBRICK, ...REDBRICK, '#c9b89c', '#5f6b5c', '#8b7f94'], minM: 9.5, maxM: 13.6, fh: 3.4, shop: .94, lit: .48, foot: '#c4b69c', cornice: 1.35, run: [], flat: 1, awn: 1, back: ['pgh-row', 26, 260] },
  'pgh-shops': { ...US, mix: [[9.2, .6], [8, .4]], walls: [...REDBRICK, ...BRICK, ...FRAME], minM: 7.6, maxM: 11.4, fh: 3.3, shop: .74, lit: .45, foot: '#c4b69c', cornice: 1.1, run: [], flat: 1, awn: 1, back: ['pgh-home', 24, 240] },
  'pgh-strip': { ...US, mix: [[9.2, .55], [2, .25], [8, .2]], walls: [...REDBRICK, ...BRICK, '#b9b2a4'], minM: 6.5, maxM: 15, fh: 3.7, shop: .86, lit: .45, foot: '#b9ad98', cornice: .9, run: [], flat: 1, awn: 1 },
  'pgh-works': { ...US, mix: [[2, .6], [9.2, .4]], walls: [...REDBRICK, '#a9a49a', '#8f8f8b'], minM: 6, maxM: 12, fh: 4.4, shop: .1, lit: .3, cornice: .6, run: [], flat: 1, awn: 0 },
  'pgh-shore': { ...US, mix: [[1, .34], [2, .3], [9.2, .36]], walls: [...REDBRICK, ...COOL, ...BRICK], minM: 14, maxM: 30, fh: 3.9, shop: .7, lit: .5, cornice: .8, run: [], flat: 1, awn: 1 },
  'pgh-uptown': { ...US, mix: [[9.2, .6], [8, .4]], walls: [...REDBRICK, ...BRICK], minM: 8, maxM: 15, fh: 3.3, shop: .3, lit: .4, foot: '#c4b69c', cornice: 1, run: [], flat: 1, awn: 1, back: ['pgh-home', 40, 200] },
  'pgh-oakland': { ...US, mix: [[2, .4], [8, .35], [1, .25]], walls: [...LIME, ...BRICK, ...REDBRICK], minM: 12, maxM: 38, fh: 3.7, shop: .6, lit: .5, foot: '#cfc3ab', cornice: .9, back: ['pgh-home', 60, 240] },
  'pgh-row': { ...US, mix: [[9.2, .7], [8.45, .3]], walls: [...REDBRICK, ...REDBRICK, ...FRAME], minM: 7.4, maxM: 9.8, fh: 3, shop: .05, lit: .5, cornice: .9, run: [], flat: 1, awn: 0, bay: 2.3, gable: .3 },
  'pgh-overlook': { ...US, mix: [[8.45, .6], [9.2, .4]], walls: [...FRAME, ...REDBRICK], minM: 7, maxM: 11, fh: 3.1, shop: .06, lit: .55, cornice: .6, run: [], flat: 1, awn: 0, gable: .7 },
  // the districts, second pass: Carson Street's Victorians under slate mansards; Bloomfield's painted brick; the Strip's low wholesale halls; Oakland's stone and terracotta; Lawrenceville's tall brick
  'pgh-ballpark': { ...US, mix: [[9.2, 1]], walls: ['#8a4a3a', '#b5654a', '#a3624a', '#6f3d32', '#c9a070', '#4f6470', '#7c4234'], minM: 12, maxM: 21, fh: 3.7, shop: 1, lit: .66, foot: '#e4dcc8', cornice: 1.3, run: [], flat: 1, awn: 1 },      // [pittsburgh showcase] the street of bars by the ballpark
  'pgh-south': { ...US, mix: [[9.2, .85], [8, .15]], walls: ['#8a3f30', '#7c4234', '#a3624a', '#5f6b5c', '#8b7f94', '#c9a070', '#6f3d32', '#4f6470'], minM: 10.6, maxM: 14.6, fh: 3.4, shop: .97, lit: .55, foot: '#d8ccb0', cornice: 1.5, run: [], mansard: ['#4a5058', '#54474c', '#3f4a50'], mansardShare: .5, flat: 1, awn: 1, back: ['pgh-row', 26, 260] },
  'pgh-bloom': { ...US, mix: [[9.2, .55], [8.45, .45]], walls: ['#e4d8bc', '#c9a070', '#a3624a', '#4c6a4a', '#d8b25a', '#e9e4da', '#8a4a3a', '#c97c54'], minM: 7.4, maxM: 10.6, fh: 3.1, shop: .8, lit: .52, foot: '#e4dcc8', cornice: 1.1, run: [], flat: 1, awn: 1, gable: .25, back: ['pgh-home', 24, 240] },
  'pgh-hall': { ...US, mix: [[2, .45], [9.2, .55]], walls: ['#8a4a3a', '#b07a5c', '#b9b2a4', '#5f6b72', '#c2953c', '#7c4234', '#d8ccb0'], minM: 6, maxM: 10.5, fh: 4.3, shop: 1, lit: .5, foot: '#b9ad98', cornice: .7, run: [], flat: 1, awn: 1 },
  'pgh-campus': { ...US, mix: [[8, .5], [2, .25], [1, .25]], walls: ['#d8cdb4', '#cbbd9e', '#e2d9c6', '#b9a98a', '#a8765c', '#c9b48e'], minM: 14, maxM: 40, fh: 3.8, shop: .55, lit: .58, foot: '#d8ccb0', cornice: 1.1, back: ['pgh-home', 60, 240] },
  'pgh-law': { ...US, mix: [[9.2, .8], [8, .2]], walls: ['#7c4234', '#6f3d32', '#96543f', '#41617a', '#3f454a', '#b07a5c', '#2f5058'], minM: 9, maxM: 12.4, fh: 3.3, shop: .85, lit: .5, foot: '#c4b69c', cornice: 1.3, run: [], flat: 1, awn: 1, back: ['pgh-row', 26, 240] },
  'pgh-home': { ...US, mix: [[8.45, .8], [9.2, .2]], walls: [...HOMES, ...HOMES, ...REDBRICK], minM: 5.8, maxM: 7.8, fh: 2.9, shop: .015, lit: .5, cornice: .35, run: [], flat: 1, awn: 0, bay: 2.3, gable: .94 },
});
const SNOW = new THREE.Color('#eef2fa');
let snowy = 0;      // (a build in the snow: what faces up is white; set by the city being built)
const TRIM = ['#2b2f33', '#4a4f53', '#83888a', '#c9c6be', '#5b4a3c', '#1f2a33'];

const typeOf = (mix, r) => { let t = 0; for (const [k, w] of mix) if ((t += w) >= r) return k; return mix[0][0]; };
/** Walls moved in by d m (a tower over its podium): every corner along its bisector; null when the plan is too small or folds. */
export function inset(pts, d) {
  const n = pts.length, out = [], s = area2(pts) > 0 ? 1 : -1;
  for (let i = 0; i < n; i++) {
    const a = pts[(i + n - 1) % n], b = pts[i], c = pts[(i + 1) % n], l1 = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, l2 = Math.hypot(c[0] - b[0], c[1] - b[1]) || 1;
    const n1 = [-(b[1] - a[1]) / l1 * s, (b[0] - a[0]) / l1 * s], n2 = [-(c[1] - b[1]) / l2 * s, (c[0] - b[0]) / l2 * s], k = 1 + n1[0] * n2[0] + n1[1] * n2[1]; if (k < .25) return null;
    out.push([b[0] + (n1[0] + n2[0]) / k * d, b[1] + (n1[1] + n2[1]) / k * d]);
  }
  const A = area2(out) * s; return A > 160 && A > Math.abs(area2(pts)) * .3 && out.every(([x, z]) => inside(x, z, pts)) ? out : null;
}
/** The smallest rectangle round a plan. */
function box(pts) {
  let best = null;
  for (let i = 0; i < pts.length; i++) {
    const [a, b] = pts[i], [c, d] = pts[(i + 1) % pts.length], L = Math.hypot(c - a, d - b); if (L < 1) continue;
    const ux = (c - a) / L, uz = (d - b) / L; let u0 = 1e9, u1 = -1e9, v0 = 1e9, v1 = -1e9; for (const [x, z] of pts) { const u = x * ux + z * uz, v = -x * uz + z * ux; u0 = Math.min(u0, u); u1 = Math.max(u1, u); v0 = Math.min(v0, v); v1 = Math.max(v1, v); }
    const A = (u1 - u0) * (v1 - v0); if (!best || A < best.A) { const cu = (u0 + u1) / 2, cv = (v0 + v1) / 2; best = { A, x: cu * ux - cv * uz, z: cu * uz + cv * ux, ux, uz, w: u1 - u0, d: v1 - v0 }; }
  }
  return best;
}
const rect = (x, z, ux, uz, w, d) => [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => [x + ux * a * w / 2 - uz * b * d / 2, z + uz * a * w / 2 + ux * b * d / 2]);
/** Corners nearly in line and slivers taken out, so a wall is one wall. */
function tidy(pts) {
  let p = pts.map((q) => [q[0], q[1]]); for (let cut = true; cut && p.length > 3;) { cut = false; for (let i = 0; i < p.length && p.length > 3; i++) { const a = p[(i + p.length - 1) % p.length], b = p[i], c = p[(i + 1) % p.length], L = Math.hypot(c[0] - a[0], c[1] - a[1]) || 1, off = Math.abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) / L; if (off < .22 || Math.hypot(b[0] - a[0], b[1] - a[1]) < .3) { p.splice(i, 1); cut = true; } } }
  return area2(p) > 0 ? p : p.reverse();
}

/** The road's side and distance at a point: lat + right of the way. */
function beside(index, x, z, r = 400) {
  const n = index.nearest(x, z, r); if (!n) return null; const N = index.xs.length, a = Math.max(0, n.i - 1), b = Math.min(N - 1, n.i + 1), tx = index.xs[b] - index.xs[a], tz = index.zs[b] - index.zs[a], L = Math.hypot(tx, tz) || 1;
  return { d: n.d, i: n.i, lat: ((x - index.xs[n.i]) * -tz + (z - index.zs[n.i]) * tx) / L, tx: tx / L, tz: tz / L };
}

/** [pittsburgh showcase, 22 Dec 2026] "split": [{ fromM, toM, widthM }]: a wide outline along the road is a row of houses there: cut into fronts about widthM wide, each its own building (its colour, its height, its shop). Near rectangles only.        pure */
export function narrow(b, index, split, at) {
  const r = beside(index, b.x, b.z, 60); if (!r) return [b]; const z = split.find((q) => at(r.i) >= q.fromM && at(r.i) < q.toM); if (!z || b.name) return [b];
  const o = box(tidy(b.pts)); if (!o || area2(tidy(b.pts)) / 2 < o.A * .8) return [b]; const along = Math.abs(o.ux * r.tx + o.uz * r.tz) > .92 ? 1 : Math.abs(-o.uz * r.tx + o.ux * r.tz) > .92 ? 2 : 0, L = along === 1 ? o.w : o.d; if (!along || L < z.widthM * 1.6 || (along === 1 ? o.d : o.w) < 6) return [b];
  const [ux, uz] = along === 1 ? [o.ux, o.uz] : [-o.uz, o.ux], D = along === 1 ? o.d : o.w, n = Math.max(2, Math.round(L / z.widthM / (.88 + .3 * h01(b.x, b.z)))), cut = [0]; for (let i = 1; i < n; i++) cut.push((i + (h01(b.x + i, b.z) - .5) * .4) / n); cut.push(1);
  return cut.slice(1).map((c, i) => { const a = cut[i], m = ((a + c) / 2 - .5) * L, w = (c - a) * L, x = o.x + ux * m, zz = o.z + uz * m, k = .84 + .34 * h01(x * .7, zz * 1.3); return { ...b, x, z: zz, pts: rect(x, zz, ux, uz, w, D), height: b.height > 3 ? Math.min(b.height, 15) * k : 0, levels: b.height > 3 ? 0 : Math.min(b.levels || 0, 4) }; });
}
export function planCity(buildings, index, cfg = {}, toLocal = null, dist = null) {
  const out = [], zones = cfg.zones || [], at = (i) => dist ? dist[i] : i * 10;
  const zoneAt = (s, lat) => zones.find((z) => s >= z.fromM && s < z.toM && (!z.side || (z.side === 'left') === (lat < 0))) || { kind: cfg.otherwise || 'pencil' };
  const areas = (cfg.areas || []).map((a) => ({ ...a, pts: a.pts.map(([la, lo]) => { const p = toLocal ? toLocal(la, lo) : { x: la, z: lo }; return [p.x, p.z]; }) })), sights = (cfg.sights || []).map((q) => { const p = toLocal(q.lat, q.lon); let i = 0; while (i < index.xs.length - 1 && at(i) < q.atM) i++; return { ...q, ax: index.xs[i], az: index.zs[i], bx: p.x, bz: p.z }; });
  const specials = (cfg.special || []).map((q) => ({ ...q, ...(toLocal && q.lat != null ? toLocal(q.lat, q.lon) : {}) }));
  for (const b of cfg.split ? buildings.flatMap((b) => narrow(b, index, cfg.split, at)) : buildings) {
    const pts = tidy(b.pts), A = area2(pts) / 2; if (A < 14) continue;
    let near = 1e9; for (let i = 0; i < pts.length; i++) { const [x, z] = pts[i], [u, w] = pts[(i + 1) % pts.length]; for (const q of [0, .5]) { const n = index.nearest(x + (u - x) * q, z + (w - z) * q, 260); if (n) near = Math.min(near, n.d); } }
    const r = beside(index, b.x, b.z) || { lat: 0, i: 0 }, s = at(r.i), zn = zoneAt(s, r.lat), sd = h01(b.x * .37, b.z * .73), sp = specials.find((q) => inside(q.x, q.z, pts) || Math.hypot(q.x - b.x, q.z - b.z) < (q.r || 4));
    const area = areas.find((a) => inside(b.x, b.z, a.pts)); if (area?.drop || area?.minA && A < area.minA) continue;
    let kind = area?.kind || zn.kind; if (kind === 'ginza' && near > 30) kind = 'pencil'; const bk = KINDS[kind]?.back; if (bk && !sp && near > bk[1] && A < bk[2]) kind = bk[0]; if (A < 45 && !sp) { if (near < 34 && ['ginza', 'pencil', 'hibiya', 'marunouchi'].includes(kind)) continue; kind = 'small'; }   // (the map's sheds on a city pavement are subway stairs and kiosks)
    if (cfg.open?.some((q) => s > q.fromM && s < q.toM && (q.side === 'left') === (r.lat < 0) && near < (q.outM || 90) && !sp)) continue;   // ([pittsburgh] the open side of a street with a view: no houses there)
    // (an old street's own houses stand here: scene "oldTown")
    if (cfg.fronts?.some((q) => s > q.fromM - 2 && s < q.toM + 2 && (q.sides || ['left', 'right']).includes(r.lat < 0 ? 'left' : 'right') && near < (q.roadM ?? 3.5) + (q.walkM ?? 3) + (q.clearM ?? 8))) continue;
    const K = KINDS[sp?.style || kind], said = b.height > 3 ? b.height : b.levels > 0 ? b.levels * K.fh + 1.5 : 0, size = Math.min(1, Math.sqrt(A) / (kind === 'marunouchi' ? 60 : 26));
    const lo = zn.minM && kind !== 'small' && kind === zn.kind ? zn.minM : K.minM, hi = zn.maxM && kind !== 'small' && kind === zn.kind ? zn.maxM : K.maxM;
    let H = sp?.h || (said && !(b.levels >= 20 && !(b.height > 3) && kind === 'marunouchi') ? said : lo + (hi - lo) * Math.min(1, .55 * size + .55 * sd * (.4 + .6 * size))); if (b.kind === 'shed' || b.kind === 'garage') H = Math.min(H, said || 5); if (area) H = Math.min(said || lo + (hi - lo) * sd, area.maxM || 11);
    // (a view kept open from one spot of the road to a thing far off: what stands in the way stays under the line)
    for (const q of sights) { const dx = q.bx - q.ax, dz = q.bz - q.az, L = Math.hypot(dx, dz), px = b.x - q.ax, pz = b.z - q.az, a = (px * dx + pz * dz) / L, off = Math.abs(px * dz - pz * dx) / L, r = Math.sqrt(A) * .6; if (a > 5 && a < L && off < r + a * Math.tan((q.halfDeg || 2) * Math.PI / 180)) H = Math.min(H, Math.max(5, a * Math.tan((q.underDeg || 3) * Math.PI / 180))); }
    out.push({ pts, A, x: b.x, z: b.z, s, lat: r.lat, near, H, kind, K, sd, special: sp || null, type: sp?.type ?? (H < 7 ? 2 : typeOf(K.mix, h01(b.z * .51, b.x * .17))), name: b.name || '' });
  }
  // plots the map leaves empty along a street that has none empty
  for (const f of cfg.infill || []) {
    const sgn = f.side === 'left' ? -1 : 1, front = f.lat || 15; let s = f.fromM, k = 0;
    while (s < f.toM - 7) {
      const w = Math.min(f.toM - s, (f.widths || [9, 14, 11, 18, 8])[k++ % (f.widths?.length || 5)]), d = 15 + 8 * h01(s, 3), i = dist ? Math.max(1, dist.findIndex((q) => q >= s + w / 2)) : Math.round((s + w / 2) / 10), a = Math.max(0, i - 1), b = Math.min(index.xs.length - 1, i), g = dist ? (s + w / 2 - dist[a]) / Math.max(.1, dist[b] - dist[a]) : 0;
      const tx0 = index.xs[b] - index.xs[a], tz0 = index.zs[b] - index.zs[a], L = Math.hypot(tx0, tz0) || 1, tx = tx0 / L, tz = tz0 / L, cx = index.xs[a] + tx0 * g - tz * sgn * (front + d / 2), cz = index.zs[a] + tz0 * g + tx * sgn * (front + d / 2), pts = tidy(rect(cx, cz, tx, tz, w - .15, d));
      const probes = [[cx, cz], ...pts, ...pts.map((p) => [(p[0] + cx) / 2, (p[1] + cz) / 2])], hit = out.some((o) => Math.hypot(o.x - cx, o.z - cz) < 90 && probes.some(([x, z]) => inside(x, z, o.pts))), n = index.nearest(cx, cz, 60);
      if (!hit && n && n.d > front + 2) { const kind = f.kind || 'pencil', K = KINDS[kind], sd = h01(cx, cz); out.push({ pts, A: w * d, x: cx, z: cz, s, lat: sgn * (front + d / 2), near: front, H: K.minM + (K.maxM - K.minM) * (.2 + .8 * sd), kind, K, sd, special: null, type: typeOf(K.mix, h01(cz, cx)), name: '' }); }
      s += w;
    }
  }
  // which walls are party walls (a neighbour stands against them), and which look on the ridden road
  const G = 40, grid = new Map(), key = (x, z) => `${Math.floor(x / G)},${Math.floor(z / G)}`; for (const b of out) { const x0 = Math.min(...b.pts.map((p) => p[0])), x1 = Math.max(...b.pts.map((p) => p[0])), z0 = Math.min(...b.pts.map((p) => p[1])), z1 = Math.max(...b.pts.map((p) => p[1])); for (let i = Math.floor(x0 / G); i <= Math.floor(x1 / G); i++) for (let j = Math.floor(z0 / G); j <= Math.floor(z1 / G); j++) { const k = `${i},${j}`; (grid.get(k) || grid.set(k, []).get(k)).push(b); } }
  for (const b of out) b.walls = b.pts.map(([x, z], i) => {
    const [u, w] = b.pts[(i + 1) % b.pts.length], L = Math.hypot(u - x, w - z), nx = (w - z) / L, nz = -(u - x) / L, mx = (x + u) / 2, mz = (z + w) / 2; let cover = 0, top = 0;
    for (const q of [.15, .5, .85]) { const px = x + (u - x) * q + nx * 1.1, pz = z + (w - z) * q + nz * 1.1, n = (grid.get(key(px, pz)) || []).find((o) => o !== b && inside(px, pz, o.pts)); if (n) { cover++; top = Math.max(top, n.H); } }
    const r = beside(index, mx, mz, 90), front = !!r && r.d < 46 && (nx * (index.xs[r.i] - mx) + nz * (index.zs[r.i] - mz)) / (r.d || 1) > .55;
    return { x, z, u, w, L, nx, nz, party: cover >= 2 && !(cfg.festive && front), top, front };      // ([pittsburgh] a wall that looks at the ridden road is no party wall, whatever the map says stands before it)
  });
  out.sights = sights; return out;
}

// ---------------------------------------------------------------------------------------------------------------- geometry
class Skin {
  constructor() { this.p = []; this.n = []; this.c = []; this.t = []; this.f = []; this.b = []; this.g = []; this.i = []; }
  v(x, y, z, n, c, t, f, b, g, seq = true) { if (seq) this.i.push(this.p.length / 3); this.p.push(x, y, z); this.n.push(n[0], n[1], n[2]); this.c.push(c.r, c.g, c.b); this.t.push(t.r, t.g, t.b); this.f.push(f[0], f[1], f[2], f[3]); this.b.push(b[0], b[1], b[2], b[3]); this.g.push(g[0], g[1], g[2], g[3]); }
  /** a wall from a to b (outside on the right hand of a→b in plan), y0–y1; v counted from base */
  wall(ax, az, bx, bz, y0, y1, base, c, t, B, G, u0 = 0, total = 0, Htot = 0) {
    const L = Math.hypot(bx - ax, bz - az); if (L < .05 || y1 - y0 < .05) return; const n = [(bz - az) / L, 0, -(bx - ax) / L], W = total || L, H = Htot || y1 - base, F = (u, y) => [u0 + u, y - base, W, H];
    const q = [[ax, y0, az, 0], [ax, y1, az, 0], [bx, y1, bz, L], [bx, y0, bz, L]]; const o = this.p.length / 3; for (const [x, y, z, u] of q) this.v(x, y, z, n, c, t, F(u, y), B, G, false); this.i.push(o, o + 1, o + 2, o, o + 2, o + 3);
  }
  flat(pts, y, c, up = true) {
    if (snowy && up) c = SNOW;
    const tri = THREE.ShapeUtils.triangulateShape(pts.map(([x, z]) => new THREE.Vector2(x, z)), []), n = [0, up ? 1 : -1, 0], O = [0, 0, 0, 0];
    for (const [i, j, k] of tri) { const [a, b, d] = [pts[i], pts[j], pts[k]], cw = (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0]) > 0; for (const q of (cw === up ? [a, d, b] : [a, b, d])) this.v(q[0], y, q[1], n, c, c, [q[0], q[1], 1, 1], [-1, 0, 1, 1], O); }
  }
  /** one side of a hipped roof: eaves a–b at y0, the ridge c(–d) at y1 */
  slope(a, b, c, d, y0, y1, col) { const P = [[a[0], y0, a[1]], [b[0], y0, b[1]], [c[0], y1, c[1]], ...(d ? [[d[0], y1, d[1]]] : [])], u = P[1].map((v, i) => v - P[0][i]), v = P[2].map((q, i) => q - P[0][i]); let n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; const up = n[1] > 0, l = Math.hypot(...n) || 1; n = n.map((q) => q / l * (up ? 1 : -1)); if (snowy && n[1] > .35) col = SNOW; const T = P.length > 3 ? [[0, 1, 2], [0, 2, 3]] : [[0, 1, 2]]; for (const t of T) for (const i of up ? t : [t[0], t[2], t[1]]) this.v(...P[i], n, col, col, [P[i][0], P[i][2], 1, 1], [-1, 0, 1, 1], [0, 0, 0, 0]); }
  /** a plain box on plan corners */
  prism(pts, y0, y1, c, top = true, under = false) { for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; this.wall(a[0], a[1], b[0], b[1], y0, y1, y0, c, c, [0, 0, 1, 1], [0, 0, 0, 0]); } top && this.flat(pts, y1, c); under && this.flat(pts, y0, c, false); }
  /** a box standing out from a wall: from u0 to u1 along it, out m deep */
  out(w, u0, u1, y0, y1, d, c, ends = true) {
    const ux = (w.u - w.x) / w.L, uz = (w.w - w.z) / w.L, P = (u, o) => [w.x + ux * u + w.nx * o, w.z + uz * u + w.nz * o], a = P(u0, d), b = P(u1, d), a0 = P(u0, 0), b0 = P(u1, 0), B = [0, 0, 1, 1], G = [0, 0, 0, 0];
    this.wall(a[0], a[1], b[0], b[1], y0, y1, y0, c, c, B, G); if (ends) { this.wall(a0[0], a0[1], a[0], a[1], y0, y1, y0, c, c, B, G); this.wall(b[0], b[1], b0[0], b0[1], y0, y1, y0, c, c, B, G); }
    this.flat([a0, b0, b, a], y1, c); this.flat([a0, b0, b, a], y0, c, false);
  }
  build() { const g = new THREE.BufferGeometry(), A = (k, a, n) => g.setAttribute(k, new THREE.BufferAttribute(new Float32Array(a), n)); A('position', this.p, 3); A('aB', this.b, 4);
    // (packed: 52 bytes a corner, four corners a wall — a phone holds the whole city in about 25 MB)
    const N = this.p.length / 3, B8 = (k, src, n, f) => { const a = new Uint8Array(N * 4); for (let i = 0; i < N; i++) for (let j = 0; j < n; j++) a[i * 4 + j] = Math.max(0, Math.min(255, Math.round(f(src[i * n + j], j) * 255))); g.setAttribute(k, new THREE.BufferAttribute(a, 4, true)); }, sq = (v) => Math.sqrt(Math.max(0, v) / 1.6);
    B8('color', this.c, 3, sq); B8('aTrim', this.t, 3, sq); B8('aG', this.g, 4, (v, j) => j === 0 ? v / 12 : j === 3 ? v / 15 : v); const n8 = new Int8Array(N * 4); for (let i = 0; i < N; i++) for (let j = 0; j < 3; j++) n8[i * 4 + j] = Math.round(this.n[i * 3 + j] * 127); g.setAttribute('normal', new THREE.BufferAttribute(n8, 4, true));
    const uv = new Float32Array(N * 2); for (let i = 0; i < N; i++) { uv[i * 2] = this.f[i * 4]; uv[i * 2 + 1] = this.f[i * 4 + 1]; } g.setAttribute('aF', new THREE.BufferAttribute(uv, 2)); g.setIndex(N > 65535 ? new THREE.BufferAttribute(new Uint32Array(this.i), 1) : new THREE.BufferAttribute(new Uint16Array(this.i), 1)); g.computeBoundingSphere(); return releaseAfterUpload(g); }
}

const GLSL = `
  float cb1(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
  float cbBand(float x, float a, float b, float w) { return clamp((x - a) / w + .5, 0., 1.) - clamp((x - b) / w + .5, 0., 1.); }
  vec3 cbFascia(float i) { return i < .5 ? vec3(.012, .013, .016) : i < 1.5 ? vec3(.85, .82, .74) : i < 2.5 ? vec3(.27, .012, .018) : i < 3.5 ? vec3(.014, .036, .08) : i < 4.5 ? vec3(.017, .05, .042) : i < 5.5 ? vec3(.07, .042, .023) : i < 6.5 ? vec3(.7, .61, .48) : vec3(.024, .024, .03); }
  vec3 cbSky(vec3 r) { vec3 c = mix(uCbHorizon, uCbTop, smoothstep(0., .65, r.y)); float roof = .1 + .16 * cb1(floor(vec2(atan(r.x, r.z) * 14.)) + 3.); return mix(c * .22, c, smoothstep(roof - .02, roof + .02, r.y)); }
  // a room behind the pane, from the rendered sheet (tools/blender/nippon/tokyo_rooms.py): p where the ray comes in (m, from the room's lower left), d its way (z into the house), S the room's size
  vec3 cbRoom(vec3 p, vec3 d, vec3 S, float idx, float flip, float px) {
    vec3 k = (step(0., d) * S - p) / (d + sign(d) * 1e-4 + 1e-5); k.z = (S.z - p.z) / max(d.z, .03); vec3 h = p + d * min(k.x, min(k.y, k.z)); float z = clamp(h.z / S.z, 0., 1.);
    vec2 q = .5 + (clamp(h.xy / S.xy, 0., 1.) - .5) / (1. + z); q.x = mix(q.x, 1. - q.x, flip); q = clamp(q, .006, .994); float lod = log2(max(1., px * ROOMPX / (S.x * (1. + z)))); idx = floor(idx + .5);
    return textureLod(uCbRooms, vec2((mod(idx, 4.) + q.x) / 4., 1. - (floor(idx / 4.) + 1. - q.y) / 8.), lod).rgb; }`;

/** The rendered rooms (tools/blender/nippon/tokyo_rooms.py), dim until they have loaded. */
export function roomSheet(low, renderer = null) {
  const t = new THREE.TextureLoader().load(new URL(`../../../../models/nippon/city-rooms${low ? '-low' : ''}.webp`, import.meta.url).href); t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 1; return t;
}
export function cityMaterial(cfg = {}, low = false, rooms = null) {
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .86, metalness: 0 }), sky = cfg.sky || {};
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { uCbDusk: { value: cfg.dusk ?? 0 }, uCbSnow: { value: cfg.snow || 0 }, uCbXmas: { value: cfg.festive || 0 }, uCbNight: { value: cfg.nightGlow || 0 }, uCbTown: { value: cfg.downtown?.xz ? new THREE.Vector4(cfg.downtown.xz[0], cfg.downtown.xz[1], cfg.downtown.rM || 1200, 1) : new THREE.Vector4(0, 0, 1, 0) }, uCbRooms: { value: rooms }, uCbTop: { value: new THREE.Color(sky.top || '#3f6fb0') }, uCbHorizon: { value: new THREE.Color(sky.horizon || '#c9d6e4') } });
    s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute vec4 aTrim; attribute vec2 aF; attribute vec4 aB; attribute vec4 aG; varying vec3 vCt; varying vec2 vF; flat varying vec4 vB; flat varying vec4 vG; varying vec3 vCw; varying vec3 vCn;')
      .replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvCt = aTrim.rgb * aTrim.rgb * 1.6; vF = aF; vB = aB; vG = aG * vec4(12., 1., 1., 15.); vCw = (modelMatrix * vec4(position, 1.)).xyz; vCn = normal;');
    s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), `#include <common>\n#define ROOMPX ${low ? '256.' : '512.'}\nuniform float uCbDusk; uniform float uCbSnow; uniform float uCbXmas; uniform float uCbNight; uniform vec4 uCbTown; uniform sampler2D uCbRooms; uniform vec3 uCbTop; uniform vec3 uCbHorizon; varying vec3 vCt; varying vec2 vF; flat varying vec4 vB; flat varying vec4 vG; varying vec3 vCw; varying vec3 vCn;\n${GLSL}`)
      .replace(anchor('#include <color_fragment>'), `#include <color_fragment>
      vec3 cbGlow = vec3(0.); float cbGlass = 0.;
      { float ty = vB.x, sd = vB.y, fh = vB.z, bw = vB.w, gh = vG.x, lit = vG.y, warm = vG.z, shop = floor(vG.w + .5), u = vF.x, v = vF.y, pu = max(fwidth(u), .002), pv = max(fwidth(v), .002);
        diffuseColor.rgb *= diffuseColor.rgb * 1.6; vec3 wallC = diffuseColor.rgb, N = normalize(vCn), D = normalize(vCw - cameraPosition), T = vec3(-N.z, 0., N.x); float dist = length(vCw - cameraPosition);
        if (ty < -2.5) { cbGlow = wallC * (.25 + 1.15 * uCbDusk); diffuseColor.rgb *= .4; } else                                       // [pittsburgh] what is lit of itself: a crown's bands, a marquee
        ${low ? '' : `if (ty < -1.5) {                                                                                          // [spain finish] an iron rail: bars with nothing between them
          float b9 = max(cbBand(v, .94, 1.02, pv) + cbBand(v, .0, .05, pv) + cbBand(v, .78, .81, pv), step(.78, fract(u / .13))); if (pu < .05) { if (b9 < .5) discard; } else if (fract(u * 4. + floor(v * 12.) * .5) > .55) discard; diffuseColor.rgb = vec3(.02, .021, .023); }
        else `}if (ty < -.5) { float sno = step(.62, min(diffuseColor.r, min(diffuseColor.g, diffuseColor.b))); diffuseColor.rgb *= mix(.8 + .3 * cb1(floor(vF * .6)), 1., sno); }                                   // a roof: its sheets
        else if (ty > .5) {
          bool ground = v < gh; float y = ground ? v : v - gh, F = ground ? gh : fh, fl = ground ? -1. : floor(y / fh), fv = ground ? v : y - fl * fh, col = floor(u / bw), fu = u - col * bw, id = cb1(vec2(col * 1.7 + sd * 311., fl * 3.1 + sd * 97.)), idf = cb1(vec2(fl, sd * 173.));
          float g = 0., far = smoothstep(.16, .5, max(pu / bw, pv / fh) * 1.15), on; vec3 W = wallC;
          W *= .93 + .12 * cb1(vec2(floor(u / .9), floor(v / .45)) + sd * 20.) * (1. - smoothstep(.1, .5, pu));              // stones or tiles, each its own shade
          W *= 1. - .25 * smoothstep(1.2, 0., v); W *= 1. - .12 * cb1(vec2(floor(u * 1.5), sd * 9.)) * smoothstep(0., 14., v) * smoothstep(.6, .1, pu);   // the foot's grime, rain streaks
          float cx = 0., x0 = 0., x1 = bw, y0 = 0., y1 = F;
          if (uCbTown.w > .5 && !ground && ty < 8.3) {      // [pittsburgh showcase] a downtown after hours: whole floors dark or at work, wings asleep, the stone gone blue in the dusk
            float tn = 1. - smoothstep(.8, 1., length(vCw.xz - uCbTown.xy) / uCbTown.z), of = cb1(vec2(fl * 1.31 + 4., sd * 31.)), wing = cb1(vec2(floor(col / 6.) + sd * 13., floor(fl / 3.) + sd * 9.)), own = cb1(vec2(sd * 77., 3.));
            lit = mix(lit, clamp(lit * (.62 + .7 * own) * (of < .24 ? .1 : of > .82 ? 2.2 : 1.05) * (.5 + 1. * wing), 0., 1.), tn); warm = mix(warm, clamp(warm + (own - .3) * .5, 0., 1.), tn); W = mix(W, W * vec3(.50, .54, .66), tn * (1. - .55 * exp(-v * .05))); }
          if (ground) {
            if (shop > .5) { vec3 fcol = cbFascia(floor(fract(sd * 41.3 + floor(u / 14.4) * .37) * 7.99)); float pier = .22; x0 = pier; x1 = bw - pier; y0 = .28; y1 = gh - 1.15; g = cbBand(fu, x0, x1, pu) * cbBand(fv, y0, y1, pv);
              float m1 = cbBand(fv, gh - 2.1, gh - 2.02, pv) + cbBand(fu, bw * .5 - .03, bw * .5 + .03, pu); g *= 1. - clamp(m1, 0., 1.);
              float fs = cbBand(fv, gh - 1.0, gh - .28, pv); W = mix(W, fcol, fs); W = mix(W, vec3(.09), cbBand(fv, 0., .28, pv)); cbGlow += vec3(1., .86, .62) * cbBand(fv, gh - 1.12, gh - 1.02, pv) * .9 * uCbDusk; on = 1.; }
            else if (ty > 8.25) {     // [france finish] a house's own ground floor: cut blocks, a barred window or a door to each bay
              float dr = step(.8, id); x0 = bw * .3; x1 = bw * .7; y0 = mix(1.25, .1, dr); y1 = gh - 1.15; g = cbBand(fu, x0, x1, pu) * cbBand(fv, y0, y1, pv); float cl = 1. - smoothstep(.06, .24, max(pu, pv)); vec3 cut = mix(wallC, vec3(.6, .53, .42), .4);
              W *= 1. - .2 * smoothstep(.43, .49, abs(fract(v / .5) - .5)) * cl; W = mix(W, cut * 1.05, clamp(cbBand(fu, x0 - .18, x1 + .18, pu) * cbBand(fv, y0 - .14, y1 + .24, pv) - g, 0., 1.) * .85); W = mix(W, cut, cbBand(fv, gh - .34, gh, pv)); W *= 1. - .3 * cbBand(fv, gh - .46, gh - .34, pv);
              float fr = cbBand(fu, bw * .5 - .05, bw * .5 + .05, pu) + cbBand(fu, x0, x0 + .07, pu) + cbBand(fu, x1 - .07, x1, pu) + cbBand(fv, mix(y0, y1, .68) - .04, mix(y0, y1, .68) + .04, pv) + (1. - dr) * cl * step(.82, fract(u / .16)); fr = clamp(fr, 0., 1.); float pan = dr * step(fv, mix(y0, y1, .68)); W = mix(W, mix(vCt * .9, vec3(.03), step(.5, 1. - dr) * .6), clamp(fr + pan, 0., 1.) * g); g *= (1. - fr) * (1. - pan); on = step(id, lit); }
            else { g = cbBand(fu, bw * .2, bw * .8, pu) * cbBand(fv, .9, gh - .8, pv); x0 = bw * .2; x1 = bw * .8; y0 = .9; y1 = gh - .8; on = step(id, lit * .7); }
          } else if (ty < 1.5) {                                                                               // curtain wall
            float mu = .07, sp = .85; g = cbBand(fu, mu, bw - mu, pu); float sb = cbBand(fv, 0., sp, pv); W = mix(vCt, mix(uCbHorizon, uCbTop, .5) * .22 + wallC * .18, sb * g); g *= 1. - sb; y0 = sp; x0 = mu; x1 = bw - mu;
            g *= 1. - cbBand(fu, bw * .5 - .025, bw * .5 + .025, pu) * step(.5, fract(sd * 5.)); on = step(mix(idf, id, .45), lit);
          } else if (ty < 2.5) { float a = mix(.16, .25, fract(sd * 3.7)); x0 = bw * a; x1 = bw * (1. - a); y0 = fh * mix(.22, .32, fract(sd * 9.1)); y1 = fh * .84; g = cbBand(fu, x0, x1, pu) * cbBand(fv, y0, y1, pv);
            float fr = cbBand(fu, x0 - .12, x1 + .12, pu) * cbBand(fv, y0 - .16, y1 + .1, pv) - g; W = mix(W, vCt, clamp(fr, 0., 1.) * .75); W *= 1. - .3 * cbBand(fv, y1 - .35, y1, pv) * g; g *= 1. - cbBand(fu, bw * .5 - .03, bw * .5 + .03, pu); on = step(mix(idf, id, .75), lit * .9);
          } else if (ty < 3.5) { y0 = fh * .3; y1 = fh * .84; g = cbBand(fv, y0, y1, pv); float mu = cbBand(fu, -.05, .05, pu) + cbBand(fu, bw - .05, bw + .05, pu) + cbBand(fu, bw * .5 - .03, bw * .5 + .03, pu); W = mix(W, vCt, clamp(mu, 0., 1.) * g); g *= 1. - clamp(mu, 0., 1.); W *= 1. - .22 * cbBand(fv, y1, y1 + .25, pv); on = step(mix(idf, id, .5), lit);
          } else if (ty < 4.5) { float pw = bw * .17; x0 = pw; x1 = bw - pw; y0 = fh * .22; y1 = fh * .95; float bay = cbBand(fu, x0, x1, pu); g = bay * cbBand(fv, y0, y1, pv); W = mix(W, vCt * .75 + wallC * .1, bay); W *= 1. - .3 * cbBand(fu, x0, x0 + .16, pu); g *= 1. - cbBand(fu, bw * .5 - .03, bw * .5 + .03, pu); on = step(mix(idf, id, .5), lit);
          } else if (ty < 5.5) {                                                                               // a flagship shop's skin: light through a pattern
            float k = floor(fract(sd * 17.3) * 5.), pat, e; vec2 q = vec2(u, v);
            if (k < 1.) { vec2 w2 = fract(vec2(q.x + q.y * .5, q.x - q.y * .5) / 1.5); e = max(pu, pv) / 1.5; pat = max(cbBand(w2.x, -.1, .1, e) + cbBand(w2.x, .9, 1.1, e), cbBand(w2.y, -.1, .1, e) + cbBand(w2.y, .9, 1.1, e)); }                     // diamonds
            else if (k < 2.) { e = pu / .6; float f = fract(q.x / .6 + .1 * sin(q.y * .4 + sd * 20.)); pat = cbBand(f, 0., .55, e); }                                                         // louvres
            else if (k < 3.) { vec2 c2 = floor(q / vec2(1.2, 2.4)); pat = mix(step(.42, cb1(c2 + sd * 50.)), .6, clamp(pu / .8, 0., 1.)); }                                                   // panels on and off
            else if (k < 4.) { vec2 c2 = q / .7; c2.x += .5 * mod(floor(c2.y), 2.); float r = length(fract(c2) - .5); pat = 1. - mix(smoothstep(.1 + .28 * cb1(floor(c2 / 4.)), .06 + .28 * cb1(floor(c2 / 4.)), r), .3, clamp(pu * 2.5, 0., 1.)); }  // pierced metal
            else { pat = clamp(cbBand(fv, 0., 1.1, pv) + cbBand(fu, 0., .14, pu), 0., 1.); }                                                                                              // glass boxes
            pat = clamp(pat, 0., 1.); vec3 lc = mix(vec3(1., .84, .6), mix(vec3(.75, .88, 1.), vec3(1., .72, .74), step(.5, fract(sd * 31.))), step(.62, fract(sd * 23.))); W = mix(vec3(.12, .13, .15), W, pat); cbGlow += lc * (1. - pat) * uCbDusk * (.34 + .2 * sin(v * .12 + sd * 9.) + .16 * cb1(vec2(fl, sd * 7.))) * (1. - .5 * cbBand(fv, 0., .5, pv)); g = 0.; on = 1.; far = 1.;
          } else if (ty > 8.5) {                                                                              // [spain finish] a European front: tall casements in stone frames, iron balconies, shutters
            float st9 = floor((ty - 9.) * 10. + .5), close = 1. - smoothstep(.06, .24, max(pu, pv)), hw = st9 > 3.5 ? .13 : st9 > 2.5 ? .2 : st9 > 1.5 ? .21 : .215; x0 = bw * (.5 - hw); x1 = bw * (.5 + hw); y0 = fh * (st9 > 2.5 ? .3 : st9 > 1.5 ? .26 : .08); y1 = fh * .8; vec3 cut = st9 > 1.5 && st9 < 2.5 ? vec3(.62, .57, .48) : mix(wallC, vec3(.6, .53, .42), .45);
            if (st9 > 3.5) { float skip = step(cb1(vec2(col * 3.3 + sd * 17., fl * 7.1)), .55); x1 = mix(x1, x0, skip); }
            g = cbBand(fu, x0, x1, pu) * cbBand(fv, y0, y1, pv); float my = mix(y0, y1, .68);
            if (st9 > 1.5 && st9 < 2.5) { float br = 1. - smoothstep(.02, .06, pv); vec2 bq = vec2(u / .22, v / .072); bq.x += .5 * mod(floor(bq.y), 2.); vec2 bf = abs(fract(bq) - .5); W = wallC * (.82 + .32 * cb1(floor(bq)) * br + .16 * (1. - br)); W *= 1. - .28 * br * step(.44, max(bf.x, bf.y * .9)); W *= 1. - .25 * smoothstep(1.2, 0., v); }
            else if (st9 < .5) { float crs = abs(fract(v / .42) - .5); W *= 1. - .16 * step(fl, .5) * smoothstep(.44, .49, crs) * close; float qn = cbBand(u, 0., .5 + .22 * step(.5, fract(v / 1.)), pu); W = mix(W, cut, qn * .6); }
            float frm = cbBand(fu, x0 - .17, x1 + .17, pu) * cbBand(fv, y0, y1 + .2, pv), hd = cbBand(fu, x0 - .28, x1 + .28, pu) * cbBand(fv, y1 + .2, y1 + .34, pv), sill = cbBand(fu, x0 - .2, x1 + .2, pu) * cbBand(fv, y0 - .12, y0, pv);
            if (x1 > x0 + .05) { W = mix(W, cut * 1.06, clamp((st9 > 1.5 ? hd * 1.2 + sill : frm + hd * step(st9, .5)), 0., 1.) * (st9 > 2.5 ? .35 : .85)); W *= 1. - .28 * cbBand(fu, x0 - .28, x1 + .28, pu) * cbBand(fv, y1 + .02, y1 + .16, pv) * step(1.5, st9); W *= 1. - .3 * cbBand(fu, x0 - .3, x1 + .34, pu) * cbBand(fv, y0 - .3, y0 - .12, pv) * step(st9, 2.5); }
            float belt = cbBand(fv, 0., .2, pv) * step(st9, 1.5) * step(.5, fl); W = mix(W, cut, belt * .7); W *= 1. - .25 * cbBand(fv, fh - .12, fh, pv) * step(st9, 1.5);
            // shutters: open beside the window, or a blind half down in it
            float sh = st9 > .5 && st9 < 3.5 && st9 != 2. ? step(.3, fract(sd * 11.7)) : 0., sw = (x1 - x0) * .48, so = (cbBand(fu, x0 - .06 - sw, x0 - .06, pu) + cbBand(fu, x1 + .06, x1 + .06 + sw, pu)) * cbBand(fv, y0, y1, pv) * sh; vec3 shc = vCt * (1. - .35 * step(.5, fract(fv / .09)) * close); W = mix(W, shc, clamp(so, 0., 1.) * step(.14, id));
            float bl = cb1(vec2(col * 2.3 + sd * 71., fl * 5.9)), shade = step(.62, bl) * cbBand(fv, y1 - (y1 - y0) * (bl - .5) * 1.7, y1 + .1, pv) * g; W = mix(W, mix(vec3(.55, .5, .4), shc, sh), shade);
            float fr = cbBand(fu, bw * .5 - .05, bw * .5 + .05, pu) + cbBand(fu, x0, x0 + .07, pu) + cbBand(fu, x1 - .07, x1, pu) + cbBand(fv, my - .035, my + .035, pv) + cbBand(fv, y1 - .07, y1, pv) + close * .8 * cbBand(fv, mix(y0, my, .5) - .02, mix(y0, my, .5) + .02, pv); fr = clamp(fr, 0., 1.); vec3 fc = st9 > 2.5 ? vCt * .8 : fract(sd * 23.) < .7 ? vec3(.68, .65, .58) : vec3(.16, .1, .07); W = mix(W, fc, fr * g * (1. - shade)); g *= (1. - fr) * (1. - shade);
            // the rail before it
            float rw9 = st9 < 1.5 ? 1. : st9 > 2.5 && st9 < 3.5 ? step(.55, fract(sd * 7.7)) : 0., rx = cbBand(fu, x0 - .32, x1 + .32, pu) * rw9, rl = rx * (cbBand(fv, y0 + .96, y0 + 1.02, pv) + cbBand(fv, y0 + .02, y0 + .06, pv) + cbBand(fv, y0 + .8, y0 + .83, pv) + cbBand(fv, y0 + .02, y0 + 1., pv) * mix(.3, step(.74, fract(u / .13)), close)); rl = clamp(rl, 0., 1.); W = mix(W, vec3(.02, .021, .023), rl); g *= 1. - rl; W = mix(W, cut * .9, rx * cbBand(fv, y0 - .12, y0 + .02, pv));
            on = step(mix(idf, id, .85), lit);
          } else if (ty > 7.5) {                                                                               // [central park, second pass] a New York apartment house: sash windows by ones and pairs, stone sills and lintels, shades half drawn, the odd air conditioner, string courses
            float b3 = mod(col + floor(sd * 7.), 4.), wide = step(2.5, b3) * step(.3, fract(sd * 5.3)); x0 = bw * mix(.31, .13, wide); x1 = bw - x0; y0 = fh * .24; y1 = fh * .83; g = cbBand(fu, x0, x1, pu) * cbBand(fv, y0, y1, pv); float frm8 = step(8.3, ty); vec3 lime = mix(vec3(.56, .5, .4), vec3(.72, .71, .67), frm8); float close = 1. - smoothstep(.05, .22, max(pu, pv)), base = (1. - step(1.5, fl)) * (1. - frm8), my = mix(y0, y1, .5);
            float crs = abs(fract(v / .42) - .5); W *= 1. - .2 * base * smoothstep(.44, .49, crs) * close; W *= 1. - .1 * (1. - base) * step(.5, fract(v / .16)) * close;
            float lin = cbBand(fu, x0 - .2, x1 + .2, pu) * cbBand(fv, y1, y1 + .3, pv), sill = cbBand(fu, x0 - .18, x1 + .18, pu) * cbBand(fv, y0 - .18, y0, pv), key = cbBand(fu, bw * .5 - .14, bw * .5 + .14, pu) * cbBand(fv, y1, y1 + .42, pv); W = mix(W, lime, clamp(sill + lin * step(.4, fract(sd * 13.)) + key * step(.7, fract(sd * 13.)), 0., 1.)); W *= 1. - .35 * cbBand(fv, y0 - .3, y0 - .18, pv) * cbBand(fu, x0 - .1, x1 + .1, pu);
            float belt = (1. - frm8) * cbBand(fv, 0., .26, pv) * step(abs(mod(fl - 2., mix(4., 6., step(.5, fract(sd * 3.1))))), .5) * step(1.5, fl); W = mix(W, lime * 1.05, belt); W *= 1. - .3 * cbBand(fv, fh - .16, fh, pv) * step(abs(mod(fl - 1., mix(4., 6., step(.5, fract(sd * 3.1))))), .5);
            float bl = cb1(vec2(col * 2.3 + sd * 71., fl * 5.9)), shade = step(.48, bl) * cbBand(fv, y1 - (y1 - y0) * (bl - .4) * 1.15, y1 + .1, pv) * g, fr = cbBand(fv, my - .05, my + .05, pv) + wide * cbBand(fu, bw * .5 - .07, bw * .5 + .07, pu) + cbBand(fu, x0, x0 + .07, pu) + cbBand(fu, x1 - .07, x1, pu) + cbBand(fv, y1 - .07, y1, pv);
            fr += close * step(my, fv) * (cbBand(fu, mix(x0, x1, .25) - .02, mix(x0, x1, .25) + .02, pu) + cbBand(fu, mix(x0, x1, .75) - .02, mix(x0, x1, .75) + .02, pu)) * step(.45, fract(sd * 19.)); fr = clamp(fr, 0., 1.); vec3 fc = fract(sd * 23.) < .55 ? vec3(.62, .6, .54) : fract(sd * 23.) < .8 ? vec3(.045, .06, .05) : vec3(.12, .07, .045);
            float ac = step(.84, id) * (1. - base) * cbBand(fu, bw * .5 - .36, bw * .5 + .36, pu) * cbBand(fv, y0, y0 + .44, pv); W = mix(W, mix(vec3(.6, .54, .42), vec3(.46, .42, .34), step(.75, bl)), shade); W = mix(W, fc, fr * g); W = mix(W, vec3(.3, .3, .28) * (1. - .4 * step(.5, fract(fv / .08)) * close), ac); g *= (1. - fr) * (1. - shade) * (1. - ac); on = step(mix(idf, id, .85), lit * .8);
          } else if (ty > 6.5) {                                                                              // a station of 1914: brick, white stone, round-headed windows
            float br = 1. - smoothstep(.02, .06, pv); vec2 bq = vec2(u / .22, v / .072); bq.x += .5 * mod(floor(bq.y), 2.); vec2 bf = abs(fract(bq) - .5); W = wallC * (.8 + .34 * cb1(floor(bq)) * br + .17 * (1. - br)); W *= 1. - .3 * br * step(.44, max(bf.x, bf.y * .9)); vec3 st = vCt * (.9 + .1 * cb1(floor(vec2(u / .6, v / .3))));
            W = mix(W, st, clamp(cbBand(fv, 0., .42, pv) + cbBand(fv, fh * .5 - .1, fh * .5 + .1, pv) * .9 + cbBand(fu, -.2, .2, pu) + cbBand(fu, bw - .2, bw + .2, pu), 0., 1.)); x0 = bw * .24; x1 = bw * .76; y0 = fh * .2; y1 = fh * .84; float r0 = (x1 - x0) * .5, cy = y1 - r0; vec2 c2 = vec2(fu - bw * .5, fv - cy); float rd = c2.y > 0. ? length(c2) : abs(c2.x), e = max(pu, pv), sur = (1. - smoothstep(r0 + .26 - e, r0 + .26 + e, rd)) * step(y0 - .24, fv); g = (1. - smoothstep(r0 - e, r0 + e, rd)) * cbBand(fv, y0, y1 + .2, pv); W = mix(W, st, sur * (1. - g)); W *= 1. - .25 * cbBand(fv, -.2, 0., pv);
            float bar = cbBand(fu, bw * .5 - .04, bw * .5 + .04, pu) + cbBand(fv, cy - .04, cy + .04, pv) + cbBand(fv, (y0 + cy) * .5 - .03, (y0 + cy) * .5 + .03, pv); W = mix(W, st, g * clamp(bar, 0., 1.)); g *= 1. - clamp(bar, 0., 1.); on = step(id, lit);
          } else { float bal = cbBand(fv, 0., 1.05, pv), rec = cbBand(fu, .12, bw - .12, pu); vec3 rail = mix(W, vCt, step(.5, fract(sd * 7.))); y0 = 1.05; y1 = fh - .3; x0 = .12; x1 = bw - .12; g = rec * cbBand(fv, y0, y1, pv); W = mix(W, rail, bal * rec); W *= 1. - .35 * cbBand(fv, fh - .32, fh, pv); g *= 1. - .8 * cbBand(fu, bw * .62, bw, pu); on = step(id, lit); }
          if (uCbSnow > .01) {      // [pittsburgh] snow lying on the sills, a drift at the wall's foot
            float cls = 1. - smoothstep(.06, .2, max(pu, pv)); if (!ground || shop < .5) { float sl = cbBand(fu, x0 - .1, x1 + .1, pu) * cbBand(fv, y0 - .05, y0 + .05 + .07 * cb1(vec2(floor(u * 3.), sd * 40.)), pv) * cls * step(.05, x1 - x0); W = mix(W, vec3(.82, .86, .95), sl * uCbSnow); g *= 1. - sl * uCbSnow; }
            W = mix(W, vec3(.8, .84, .93), uCbSnow * cls * (1. - smoothstep(.02, .2 + .22 * cb1(vec2(floor(u * .7), sd * 13.)), v)) * step(shop, .5));
          }
          if (uCbXmas > .01 && !ground && ty > 7.5 && x1 > x0 + .05) {      // [pittsburgh] strings of lights round the windows of some houses, a candle in the windows of others
            float how = fract(sd * 57.3), cls = 1. - smoothstep(.1, .3, max(pu, pv));
            if (how < .34) { vec2 mn = vec2(x0, y0) - .1, mx = vec2(x1, y1) + .1; float ex = max(max(mn.x - fu, fu - mx.x), max(mn.y - fv, fv - mx.y)), rim = 1. - smoothstep(.035, .06 + max(pu, pv), abs(ex)); vec2 bq = vec2(u, v) / .19, bf = fract(bq) - .5; float blb = smoothstep(.42, .1, length(bf)), kc = floor(cb1(floor(bq) + 7.) * 4.);
              vec3 bc = how < .16 ? vec3(1., .72, .38) : kc < 1. ? vec3(1., .12, .08) : kc < 2. ? vec3(.12, .9, .25) : kc < 3. ? vec3(.2, .4, 1.) : vec3(1., .66, .12); cbGlow += bc * rim * mix(.3, blb * 2.4, cls) * uCbXmas; }
            else if (how < .6) { float cx = (x0 + x1) * .5, fl9 = smoothstep(.09, .02, length(vec2(fu - cx, (fv - y0 - .42) * .6))); g *= 1. - max(fl9, cbBand(fu, cx - .035, cx + .035, pu) * cbBand(fv, y0, y0 + .36, pv)); W = mix(W, vec3(.8, .76, .62), cbBand(fu, cx - .035, cx + .035, pu) * cbBand(fv, y0, y0 + .36, pv)); cbGlow += vec3(1., .62, .24) * fl9 * 3. * uCbXmas; }
          }
          if (g > .002) {
            vec3 r = reflect(D, N); float fres = .06 + .94 * pow(1. - abs(dot(D, N)), 5.); vec3 refl = cbSky(normalize(r + vec3(0., (id - .5) * .02, 0.))); vec3 dark = vec3(.035, .045, .06) + refl * mix(.35, .95, fres); if (uCbTown.w > .5 && !ground) dark *= mix(vec3(1.), vec3(.24, .30, .46), 1. - smoothstep(.8, 1., length(vCw.xz - uCbTown.xy) / uCbTown.z));
            float wm = ground ? .85 : clamp(warm + (id - .5) * .5, 0., 1.); vec3 lamp = mix(vec3(.86, .95, 1.), vec3(1., .78, .5), wm), room = lamp * .42;
            float bright = 1.;
            if (dist < ${low ? '70.' : '190.'}) { vec3 dl = vec3(dot(D, T), D.y, max(dot(D, -N), .04)); float rw = ground ? 7.2 : bw * (ty > 5.5 && ty < 6.5 ? 1. : 2.), ri = floor(u / rw), rid = cb1(vec2(ri * 2.3 + sd * 131., fl * 5.7 + sd * 41.)), unit = cb1(vec2(floor(u / 14.4), sd * 53.)), idx;
              if (ground) { idx = shop > .5 ? shop - 1. : 12.; if (shop > .5 && idx < 9.5 && unit > .5 && u > 14.4) idx = mod(idx + (unit > .75 ? 5. : 1.), 10.); } else { float w = warm + (idf - .5) * .5; idx = ty > 5.5 && ty < 6.5 ? 20. + floor(rid * 4.99) : w > .62 ? (rid < .45 ? 18. + floor(rid / .45 * 1.99) : rid < .8 ? 20. + floor((rid - .45) / .35 * 6.99) : 27.) : (rid < .72 ? 14. + floor(rid / .72 * 3.99) : (rid < .8 ? 27. : rid < .87 ? 28. : rid < .9 ? 30. : 31.)); }
              vec3 S = vec3(rw, ground ? y1 + .35 : fh, ground ? 5.4 : 4.6), r3 = cbRoom(vec3(clamp(u - ri * rw, .01, rw - .01), clamp(fv, .01, S.y - .01), 0.), dl, S, idx, step(.5, fract(rid * 7.7)), max(pu, pv)) * 1.15;
              float blind = ground ? 0. : step(.7, fract(id * 13.7)) * step(y1 - (y1 - y0) * fract(id * 29.) * .8, fv); r3 = mix(r3, lamp * .34, blind); room = mix(r3, room * .6, smoothstep(${low ? '45., 70.' : '110., 190.'}, dist)); }
            vec3 gc = mix(dark, room * uCbDusk * (ground ? 1.25 : .62 + .5 * cb1(vec2(fl * 3.3, col * .7 + sd * 77.))) + dark * (ground ? .14 : .26), on); if (!ground) gc = mix(gc, mix(dark, lamp * .4 * uCbDusk, lit * .8), far) + lamp * uCbNight * uCbDusk * smoothstep(150., 700., dist) * step(cb1(vec2(floor(u / 3.9), floor(v / 3.8)) + sd * 61.), lit * .62);
            diffuseColor.rgb = mix(W, vec3(.02), g); cbGlow = mix(cbGlow, gc, g) + cbGlow * g * .6 * uCbXmas; cbGlass = g;
          } else diffuseColor.rgb = W;
        } }`)
      .replace(anchor('#include <roughnessmap_fragment>'), '#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor, .35, cbGlass);')
      .replace(anchor('#include <emissivemap_fragment>'), '#include <emissivemap_fragment>\ntotalEmissiveRadiance += cbGlow;');
  };
  m.customProgramCacheKey = () => `bf-city-blocks-7${low ? '-low' : ''}`; return m;
}

// ---------------------------------------------------------------------------------------------------------------- signs
// invented names only: a house's name and its trade, put together — nobody's real shop
const HOUSE = ['銀星', '花村', '月光', '橘', '東雲', '松風', '桜井', '青葉', '千歳', '若竹', '藤野', '白鷺', '朝日奈', '八重', '鶴見', '水月', '柳川', '梅園', '春日', '霧島', '大和田', '菊水', '三日月', '高砂'], TRADE = ['堂', '屋', '茶寮', '鮨', '呉服', '画廊', '珈琲', '眼鏡', '時計', '酒場', '天ぷら', '書店', '薬局', '文具', '和菓子', '洋菓子', '蕎麦', '焼鳥', '居酒屋', '宝飾', '写真', '歯科', '鉄板焼', '楽器', '美容室', 'うどん', 'ラーメン', '囲碁'];
const LATIN = ['KAZE', 'SORA', 'MINATO', 'HIKARI', 'NAMI', 'TSUKI', 'AOI', 'KOMOREBI', 'YUKI', 'RIN', 'HARU', 'KUMO', 'NAGI', 'SUZU', 'TOKI', 'IZUMI', 'MIDORI', 'KOTO', 'ASAGI', 'HOSHI', 'UMI', 'SHIO', 'KAEDE', 'TSUBAME'], LTRADE = ['', ' GINZA', ' COFFEE', ' BOOKS', ' & CO.', ' OPTICAL', ' TOKYO', ' WATCH', ' FLOWERS', ' BAR', ' STUDIO', ' COSME', ' SHOES', ' TEA'];
const NU = 96, NW = 104;   // upright signs, wide ones
const upright = (i) => { const h = HOUSE[(i * 7) % 24], t = TRADE[(i * 5 + Math.floor(i / 24)) % 28]; return i % 4 === 3 ? t : (h + t).slice(0, 6); };
// a wide board says what the room behind it is: board i is for room i % 13 (tokyo_rooms.py ROOMS), eight of each
const SELLS = [['呉服店', '洋装店', ' TAILOR', ' & CO.'], ['時計店', '宝飾', ' WATCH', ' JEWELLERS'], ['商店', 'マート', ' MART', '24'], ['酒場', '居酒屋', ' BAR', '焼鳥'], ['書店', '書房', ' BOOKS', '文庫'], ['珈琲店', '喫茶', ' COFFEE', 'カフェ'], ['化粧品', '香房', ' COSME', ' BEAUTY'], ['和菓子', '茶寮', ' TEA', '甘味処'], ['靴店', '鞄店', ' SHOES', ' LEATHER'], ['薬局', '薬品', ' DRUG', '堂薬局'], ['ビル', '会館', ' TOWER', ' HALL'], ['花店', '生花', ' FLOWERS', '園芸'], ['本館', 'ビルヂング', ' HOUSE', ' PLACE']];
const wide = (i) => { const t = i % 13, k = Math.floor(i / 13), w = SELLS[t][k % 4]; return w.startsWith(' ') || w === '24' ? LATIN[(i * 11 + k) % 24] + w : HOUSE[(i * 5 + 3 * k) % 24] + w; };
// [pittsburgh, 21 Dec 2026] the same boards in English: invented names again, by the same rooms
const EN = ['ALLEGHENY', 'KEYSTONE', 'LAUREL', 'INCLINE', 'TOWBOAT', 'FOUNDRY', 'BESSEMER', 'RIVERSIDE', 'STARLING', 'HEMLOCK', 'GOLD BRIDGE', 'LANTERN', 'SLOPES', 'THREE RIVERS', 'CARDINAL', 'COBBLE', 'LOCK & DAM', 'JUNIPER', 'OLD FORT', 'SMOKY CITY', 'HILLTOP', 'BLUE HERON', 'ANVIL', 'MAPLE'];
const ESELLS = [[' TAILORS', ' DRY GOODS'], [' JEWELERS', ' CLOCKS'], [' MARKET', ' GROCERY'], [' TAVERN', ' TAPROOM'], [' BOOKS', ' RECORDS'], [' COFFEE', ' DINER'], [' SOAP CO.', ' SALON'], [' BAKERY', ' CANDIES'], [' SHOES', ' LEATHER'], [' DRUGS', ' PHARMACY'], [' HALL', ' BUILDING'], [' FLOWERS', ' TOYS'], [' HOUSE', ' LOFTS']];
const wideEn = (i) => { const t = i % 13, k = Math.floor(i / 13); return EN[(i * 11 + k * 5) % 24] + ESELLS[t][k % 2]; };
const fr = (x) => x - Math.floor(x);
/** the shader's own cb1, so a board agrees with the room it hangs over */
const cb1 = (x, y) => { let a = fr(x * .1031), b = fr(y * .1031), c = fr(x * .1031); const d = a * (b + 33.33) + b * (c + 33.33) + c * (a + 33.33); a += d; b += d; c += d; return fr((a + b) * c); };
const roomAt = (shop, unit, sd) => { if (shop > 9 || !unit) return shop; const u = cb1(unit, Math.fround(sd) * 53); return u > .5 ? (shop + (u > .75 ? 5 : 1)) % 10 : shop; };
const LOOK = [['#f5f2ea', '#1c1d20'], ['#1b1d22', '#f7f3e8'], ['#b3202a', '#fff6ea'], ['#f5f2ea', '#a81f28'], ['#17365f', '#f6f3ea'], ['#f0c64a', '#1c1d20'], ['#1f4a3c', '#f4efe0'], ['#f5f2ea', '#17365f'], ['#2a1c16', '#f2c87a'], ['#e9dcc6', '#5b2f1e'], ['#123c46', '#9fe0e6'], ['#f7e3e6', '#b04a6a']];
/** one sheet of 2048: 96 upright signs (three rows of 32), 104 wide ones (13 rows of 8), a clock face, plain colours */
function signSheet(low, lang = 'jp') {
  const k = low ? .5 : 1, c = document.createElement('canvas'); c.width = c.height = 2048 * k; const x = c.getContext('2d'); x.scale(k, k); x.textAlign = 'center'; x.textBaseline = 'middle'; const F = '"Hiragino Kaku Gothic ProN","Hiragino Sans","Noto Sans CJK JP","Noto Sans JP","Yu Gothic",sans-serif', S = '"Hiragino Mincho ProN","Noto Serif CJK JP","Yu Mincho",serif';
  for (let i = 0; i < NU; i++) {
    const X = (i % 32) * 64, Y = Math.floor(i / 32) * 320, [bg, fg] = LOOK[(i * 5 + Math.floor(i / 12)) % 12]; x.fillStyle = bg; x.fillRect(X, Y, 64, 320); const t = [...upright(i)], n = t.length, st = Math.min(58, 252 / n); x.fillStyle = fg;
    if (i % 6 === 4) { x.beginPath(); x.arc(X + 32, Y + 40, 19, 0, 7); x.fill(); x.fillStyle = bg; x.font = `700 24px ${S}`; x.fillText(t[0], X + 32, Y + 42); x.fillStyle = fg; } else { x.font = `600 13px ${F}`; x.fillText(`${2 + i % 8}F`, X + 32, Y + 22); }
    x.font = `700 ${Math.min(46, st * .86)}px ${i % 3 ? F : S}`; t.forEach((ch, j) => x.fillText(ch, X + 32, Y + 180 + (j - (n - 1) / 2) * st)); x.globalAlpha = .75; x.fillRect(X + 6, Y + 6, 52, 2.5); x.fillRect(X + 6, Y + 311, 52, 2.5); x.globalAlpha = 1;
  }
  for (let i = 0; i < NW; i++) { const X = (i % 8) * 256, Y = 960 + Math.floor(i / 8) * 64, [bg, fg] = LOOK[(i * 7 + 2) % 12], t = lang === 'en' ? wideEn(i) : wide(i); x.fillStyle = bg; x.fillRect(X, Y, 256, 64); x.fillStyle = fg; let sz = 38; do x.font = `700 ${sz}px ${i % 4 === 1 ? S : F}`; while (x.measureText(t).width > 222 && (sz -= 2)); x.fillText(t, X + 128, Y + 34); }
  // the clock (256 px at 0,1792) and colour chips: red, white, amber, green
  x.save(); x.translate(0, 1792); x.scale(1, 1); x.translate(0, -1792); x.fillStyle = '#fff4d8'; x.beginPath(); x.arc(128, 1920, 122, 0, 7); x.fill(); x.strokeStyle = x.fillStyle = '#2a2420'; x.lineWidth = 8; x.stroke(); for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; x.lineWidth = i % 3 ? 6 : 13; x.beginPath(); x.moveTo(128 + Math.sin(a) * 84, 1920 - Math.cos(a) * 84); x.lineTo(128 + Math.sin(a) * 106, 1920 - Math.cos(a) * 106); x.stroke(); }
  for (const [a, l, w] of [[5.55, 60, 12], [2.1, 88, 8]]) { x.lineWidth = w; x.beginPath(); x.moveTo(128, 1920); x.lineTo(128 + Math.sin(a) * l, 1920 - Math.cos(a) * l); x.stroke(); }
  ['#ff2a1a', '#fff6e6', '#ffb04a', '#39d98a', '#26282c', '#ff8a5a', '#8ac8ff', '#f3c6d4', '#8a6f4a', '#ffd6a0'].forEach((q, i) => { x.fillStyle = q; x.fillRect(512 + i * 64, 1792, 64, 64); }); x.restore();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
export const CHIP = { red: 0, white: 1, amber: 2, green: 3, dark: 4, coral: 5, blue: 6, pink: 7, crown: 8, warm: 9 };
const UV = { upright: (i) => { i %= NU; return [(i % 32) / 32 + .0004, 1 - (Math.floor(i / 32) + 1) * 320 / 2048 + .0004, 1 / 32 - .0008, 320 / 2048 - .0008]; }, wide: (i) => { i %= NW; return [(i % 8) / 8 + .0004, 1 - (960 + (Math.floor(i / 8) + 1) * 64) / 2048 + .0004, 1 / 8 - .0008, 64 / 2048 - .0008]; }, clock: () => [0, 0, .125, .125], chip: (i) => [(528 + i * 64) / 2048, 1 - 1840 / 2048, 32 / 2048, 32 / 2048] };
class Signs {
  constructor() { this.p = []; this.uv = []; this.n = []; }
  quad(a, b, c, d, [u, v, w, h]) { const P = [a, b, c, d], T = [[u, v], [u + w, v], [u + w, v + h], [u, v + h]], e1 = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], e2 = [d[0] - a[0], d[1] - a[1], d[2] - a[2]], n = new THREE.Vector3(e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]).normalize(); for (const i of [0, 1, 2, 0, 2, 3]) { this.p.push(...P[i]); this.uv.push(...T[i]); this.n.push(n.x, n.y, n.z); } }
  /** a board standing in the air: centre, the way its face looks, width, height, depth; both faces written */
  board(x, y, z, nx, nz, w, h, d, uv, both = true) {
    const rx = nz, rz = -nx, C = (s, o, up) => [x + rx * s * w / 2 + nx * o * d / 2, y + up * h / 2, z + rz * s * w / 2 + nz * o * d / 2];
    this.quad(C(-1, 1, -1), C(1, 1, -1), C(1, 1, 1), C(-1, 1, 1), uv); if (both) this.quad(C(1, -1, -1), C(-1, -1, -1), C(-1, -1, 1), C(1, -1, 1), uv);
    const e = UV.chip(CHIP.dark); this.quad(C(1, 1, -1), C(1, -1, -1), C(1, -1, 1), C(1, 1, 1), e); this.quad(C(-1, -1, -1), C(-1, 1, -1), C(-1, 1, 1), C(-1, -1, 1), e); this.quad(C(-1, 1, 1), C(1, 1, 1), C(1, -1, 1), C(-1, -1, 1), e); this.quad(C(-1, -1, -1), C(1, -1, -1), C(1, 1, -1), C(-1, 1, -1), e);
  }
  build() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2)); g.computeBoundingSphere(); return g; }
}
export { Signs, UV as SIGN_UV, Skin };

// ---------------------------------------------------------------------------------------------------------------- the city
export class CityBlocks {
  constructor(parent, plan, { heightAt = () => 0, cfg = {}, low = false, far = null, extra = null, light = null, rooms = null } = {}) {
    this.group = new THREE.Group(); this.group.name = 'City blocks'; parent.add(this.group); this.material = cityMaterial(cfg, low, rooms); this.rooms = rooms; this.sheet = signSheet(low, cfg.boards || 'jp'); snowy = cfg.snow || 0; this.low = low;
    this.signMaterial = new THREE.MeshBasicMaterial({ map: this.sheet, color: new THREE.Color().setScalar(.35 + .65 * (cfg.dusk ?? 0)) });
    const chunks = new Map(), C = cfg.chunkM || 280, chunk = (x, z) => { const k = `${Math.floor(x / C)},${Math.floor(z / C)}`; return chunks.get(k) || chunks.set(k, { skin: new Skin(), signs: cfg.oneSigns ? (all ||= new Signs()) : new Signs() }).get(k); }; let all = null;   // (oneSigns: a city with no shop signs, only the towers' lights: one draw for all of them)
    for (const b of plan) { if (low && b.near > 150 && b.H < 40) continue; let y = Infinity; for (const [x, z] of b.pts) { const h = heightAt(x, z); if (Number.isFinite(h)) y = Math.min(y, h); } if (!Number.isFinite(y)) y = 2; b.y = y; const TN = cfg.downtown?.xz; b.town = !!TN && Math.hypot(b.x - TN[0], b.z - TN[1]) < (cfg.downtown.rM || 1200) * .9; const q = chunk(b.x, b.z); b.close = b.near < (cfg.reliefM || 60); building(q.skin, q.signs, b, y, low, light); }
    extra?.(chunk, { Skin, Signs, UV });
    if (all?.p.length) { const m = new THREE.Mesh(all.build(), this.signMaterial); m.name = 'City signs'; this.group.add(m); all.p.length = 0; }
    for (const [k, q] of chunks) {
      if (q.skin.p.length) { const m = new THREE.Mesh(q.skin.build(), this.material); m.name = `City blocks ${k}`; m.castShadow = cfg.shadows !== false; m.receiveShadow = true; this.group.add(m); }
      if (q.signs.p.length) { const m = new THREE.Mesh(q.signs.build(), this.signMaterial); m.name = `City signs ${k}`; this.group.add(m); }
    }
    if (far?.length) { const S = new Map(), B = low ? 1800 : 900; for (const f of far) { const k = `${Math.floor(f.x / B)},${Math.floor(f.z / B)}`, s = S.get(k) || S.set(k, new Skin()).get(k); farBlock(s, f); } for (const [k, s] of S) { const m = new THREE.Mesh(s.build(), this.material); m.name = `City beyond ${k}`; m.receiveShadow = false; m.userData.bake = false; this.group.add(m); } }
    this.count = plan.length; snowy = 0;
  }
  dispose() { this.group.traverse((o) => o.isMesh && o.geometry.dispose()); this.group.parent?.remove(this.group); this.material.dispose(); this.signMaterial.dispose(); this.sheet.dispose(); this.rooms?.dispose(); }
}

/** A block beyond the mapped streets: four walls and a roof, sometimes a second, narrower stage. */
function farBlock(S, { x, z, w, d, H, rot = 0, y, sd, kind }) {
  if (kind) { const K = KINDS[kind], c = new THREE.Color(pick(K.walls, sd)).multiplyScalar(.95), t = new THREE.Color(pick(SHUT, h01(sd, 2))), P = tidy(rect(x, z, Math.cos(rot), Math.sin(rot), w, d)), inn = (K.mansard || K.tiles) && inset(P, K.mansard ? 1.6 : 3); P.forEach((a, i) => { const b = P[(i + 1) % P.length], L = Math.hypot(b[0] - a[0], b[1] - a[1]); S.wall(a[0], a[1], b[0], b[1], y - 3, y + H, y, c, t, [K.mix[0][0], sd, K.fh, L / Math.max(1, Math.round(L / 2.7))], [0, K.lit, .8, 0]); if (inn) S.slope(a, b, inn[(i + 1) % P.length], inn[i], y + H, y + H + (K.mansard ? 3.2 : 1.4), new THREE.Color(pick(K.mansard || K.tiles, sd))); }); S.flat(inn || P, y + H + (inn ? K.mansard ? 3.2 : 1.4 : 0), new THREE.Color(K.mansard ? '#8f969a' : K.tiles ? pick(K.tiles, sd) : '#b5aa96')); return; }
  const c = new THREE.Color(pick([...STONE, ...COOL, ...TILE], sd)).multiplyScalar(.9), t = new THREE.Color(pick(TRIM, h01(sd, 2))), ty = pick([1, 2, 2, 3, 4, 6], h01(sd, 5)), ux = Math.cos(rot), uz = Math.sin(rot), P = tidy(rect(x, z, ux, uz, w, d)), fh = 3.8, two = H > 48 && h01(sd, 7) < .5, h1 = two ? H * .62 : H;
  const put = (p, y0, y1) => { p.forEach((a, i) => { const b = p[(i + 1) % p.length], L = Math.hypot(b[0] - a[0], b[1] - a[1]); S.wall(a[0], a[1], b[0], b[1], y0, y1, y, c, t, [ty, sd, fh, L / Math.max(1, Math.round(L / 3.4))], [0, .42, .6, 0]); }); S.flat(p, y1, c); };
  put(P, y - 3, y + h1); if (two) put(tidy(rect(x, z, ux, uz, w * .66, d * .66)), y + h1, y + H);
}

const ty9 = (b) => b.type >= 9 ? 8.45 : b.type;
function building(S, N, b, y, low, light = null) {
  const { K, sd, H } = b, sp = b.special, c = new THREE.Color(sp?.wall || pick(K.walls, h01(b.x * .7, b.z))).multiplyScalar(.95), t = new THREE.Color(sp?.trim || K.trim || pick(K.mix[0][0] >= 9 ? SHUT : TRIM, h01(b.z, b.x * .3))), roof = new THREE.Color(pick(['#7d7f80', '#8f8f8b', '#6f7375', '#a09c94'], sd)), near = b.close && !low;
  const bayM = { 1: 3, 2: 3.2, 3: 3.4, 4: 3, 5: 4.2, 6: 5.4, 8: 3.1 }[b.type] || (b.type >= 9 ? K.bay || 2.7 : 3), fh0 = K.fh, shopAt = sp?.shop ?? (h01(b.x, 4.4) < K.shop ? 1 : 0), gh = b.kind === 'small' ? 0 : Math.min(H * .5, sp?.gh || (shopAt ? 4.4 + 1.4 * h01(sd, 6) * (b.A > 500 ? 1.6 : 1) : 4.2)), podium = sp?.podium ?? (K.podium && H > 52 ? K.podium : K.step && H > 34 && b.A > 260 ? H - K.step[0] * (.7 + .6 * h01(sd, 12)) : 0), E9 = b.type >= 9, roofH = E9 && K.mansard && H > 10 && h01(b.x * .7, b.z * .3) < (K.mansardShare ?? 1) ? 3.6 : 0, crown = roofH ? K.mansard : null, tower = podium ? inset(b.pts, sp?.setback || (K.step ? K.step[1] * (.8 + .5 * h01(sd, 8)) : 3 + 5 * h01(sd, 8))) : null, top0 = tower ? podium : H - roofH;
  const floors = Math.max(1, Math.round((top0 - gh - .6) / fh0)), fh = (top0 - gh - .6) / floors, lit = K.lit * (.75 + .5 * h01(sd, 9)), warm = K.warm, base = y;
  const shopId = sp?.shopId ?? pick(SHOPS[b.kind] || SHOPS.pencil, h01(b.x, b.z * .9));
  const dn = b.kind.startsWith('pgh-') ? 9 : 3;      // (on a hillside the downhill wall goes on to the ground)
  for (const w of b.walls) {
    const n = Math.max(1, Math.round(w.L / bayM)), bw = w.L / n, blank = w.party, ty = blank ? (w.top >= top0 - 2 ? 0 : b.type >= 8 ? b.type : 2) : b.type, shop = shopAt && !blank && (w.front || b.near < 90 && w.L > 4) ? 1 : 0;
    const foot = K.foot && !blank && H > 20 ? gh + fh * (H > 34 ? 2 : 1) : 0, BB = [ty, sd, fh, blank ? Math.max(bw, 4) : bw], GG = [blank ? 0 : gh, blank ? lit * .5 : lit, warm, shop ? 1 + shopId : 0];
    if (foot) S.wall(w.x, w.z, w.u, w.w, y - dn, y + foot, y, new THREE.Color(K.foot).multiplyScalar(.95), t, BB, GG, 0, w.L, top0);   // (the limestone foot: the same windows, another stone)
    S.wall(w.x, w.z, w.u, w.w, foot ? y + foot : y - dn, y + top0, y, c, t, BB, GG, 0, w.L, top0);
    if (K.cornice && b.close && !blank && w.L > 3) { const e = (low ? .5 : .75) * K.cornice, st = new THREE.Color(K.foot || '#cdbfa6').multiplyScalar(.9); S.out(w, 0, w.L, y + top0 - .5, y + top0 + .35, e, st); if (!low) { S.out(w, 0, w.L, y + top0 - .95, y + top0 - .5, e * .45, st); if (foot) S.out(w, 0, w.L, y + foot - .18, y + foot + .16, .22, st, false); } }
    if (light && !blank && b.near < 60) { if (shop) light.wall(w.x, w.z, w.u, w.w, w.nx, w.nz, 11, SHOP_GLOW[shopId], shopId === 2 || shopId === 9 ? 1.25 : shopId >= 10 ? .5 : .85); else if (gh) light.wall(w.x, w.z, w.u, w.w, w.nx, w.nz, 7, '#ffd9a8', .22); }
    if (E9 && !blank && b.close && b.kind !== 'small' && (w.front || b.near < 60)) european(S, b, w, { y, gh, fh, floors, n, bw, top0, shop, low, t, roofH, crown });
    if (!near || blank || b.kind === 'small') continue;
    const vis = w.front || b.near < 34, P = c.clone().multiplyScalar(1.04);
    if (vis && b.type === 4) for (let i = 0; i <= n; i++) { const u = Math.min(w.L - .12, Math.max(.12, i * bw)); S.out(w, u - .17, u + .17, y + gh, y + top0 + .2, .42, P); }
    else if (vis && (b.type === 3 || b.type === 2 && sd > .5)) for (let f = 0; f <= floors; f += b.type === 3 ? 1 : Math.max(1, Math.round(floors / 4))) S.out(w, 0, w.L, y + gh + f * fh - .12, y + gh + f * fh + .1, .28, P, false);
    else if (vis && b.type === 6) for (let f = 0; f < floors; f++) { S.out(w, .15, w.L - .15, y + gh + f * fh - .12, y + gh + f * fh + 1.02, 1.15, f % 1 ? c : P); }
    if (vis && shop && w.L > 4 && K.boards !== 0) { S.out(w, .1, w.L - .1, y + gh - .34, y + gh - .16, w.front ? 1.1 : .6, t); if (w.front || b.near < 40 && h01(w.u, w.z) < .5) for (let u0 = 0, k = 0; u0 < w.L - 3; u0 += 14.4, k++) { const Lw = Math.min(14.4, w.L - u0); if (h01(w.x + k * 3.7, w.z) > .86) continue; const L = Math.min(4.8, Lw * .72), hh = Math.min(.82, L / 4), o = .07, u = (u0 + Lw / 2) / w.L, X = w.x + (w.u - w.x) * u + w.nx * o, Z = w.z + (w.w - w.z) * u + w.nz * o; N.board(X, y + gh - .64, Z, w.nx, w.nz, hh * 4, hh, .06, UV.wide((shopId === 13 ? 0 : roomAt(shopId, k, sd)) + 13 * Math.floor(h01(w.z + k * 9.1, w.x) * 8)), false); } }
  }
  const cap = (pts, yy) => { S.flat(pts, yy, roof); if (!low && b.near < 120 && !b.gabled) { const inn = inset(pts, .35); if (inn) for (let i = 0; i < pts.length; i++) { const a = pts[i], e = pts[(i + 1) % pts.length], p = inn[i], q = inn[(i + 1) % pts.length]; S.wall(a[0], a[1], e[0], e[1], yy, yy + 1, yy, c, c, [0, sd, 1, 1], [0, 0, 0, 0]); S.wall(q[0], q[1], p[0], p[1], yy, yy + 1, yy, c, c, [0, sd, 1, 1], [0, 0, 0, 0]); S.flat([a, e, q, p], yy + 1, c); } } };
  if (crown || E9 && K.tiles && !tower) {      // a steep roof to a flat one, or a low tiled one
    const inn = inset(b.pts, crown ? 1.5 : 3.2) || inset(b.pts, crown ? .9 : 1.8), rc = new THREE.Color(pick(crown || K.tiles, sd)), rh = crown ? 3.3 : 1.5, yy = y + top0 + (crown ? .3 : .25);
    if (inn) { b.pts.forEach((a, i) => { const e = b.pts[(i + 1) % b.pts.length], p = inn[i], q = inn[(i + 1) % b.pts.length]; if (Math.hypot(e[0] - a[0], e[1] - a[1]) > .3) S.slope(a, e, q, p, yy, yy + rh, rc); }); S.flat(inn, yy + rh, crown ? new THREE.Color('#8f969a') : rc); }
    const o = box(inn || b.pts); if (!low && b.near < 140 && o) for (let k = 0; k < 3; k++) { const u = (k - 1) * .42 * o.w, x = o.x + o.ux * u, z = o.z + o.uz * u; if (!inside(x, z, b.pts)) continue; const p = tidy(rect(x, z, o.ux, o.uz, .7, Math.min(3, o.d * .3))); if (p.length > 3) S.prism(p, yy, yy + rh + 1.5, new THREE.Color(pick(['#c9b89c', '#a8765c', '#d0c2a6'], h01(sd, k)))); }
  }
  b.top = y + top0; b.lines = [];      // (where strings of lights can hang: [x, y, z] to [x, y, z])
  if (K.gable && !tower && b.kind !== 'small') {      // [pittsburgh, 21 Dec 2026] a pitched roof, its gable to the street, boards to the peak
    const o = box(b.pts); if (o && o.w * o.d < b.A * 1.7 && Math.min(o.w, o.d) < 17 && h01(b.x * .31, b.z * .77) < K.gable) {
      const long = o.w >= o.d, L = Math.max(o.w, o.d) + .7, W = Math.min(o.w, o.d) + .8, ax = long ? [o.ux, o.uz] : [-o.uz, o.ux], cr = [-ax[1], ax[0]], h = W * (.36 + .12 * h01(sd, 31)), yy = y + top0 + .05, P = (a, c2) => [o.x + ax[0] * a + cr[0] * c2, o.z + ax[1] * a + cr[1] * c2], rc = new THREE.Color(pick(['#4a4a4e', '#5a4a44', '#3f454a', '#6a5a50'], sd));
      const r0 = P(-L / 2, 0), r1 = P(L / 2, 0); for (const q of [-1, 1]) { const a = P(-L / 2, q * W / 2), e = P(L / 2, q * W / 2); S.slope(a, e, r1, r0, yy, yy + h, rc); S.wall(...(q > 0 ? [...e, ...a] : [...a, ...e]), yy - .22, yy, yy, new THREE.Color('#e8e4da'), t, [0, sd, 1, 1], [0, 0, 0, 0]); b.lines.push([[a[0], yy, a[1]], [e[0], yy, e[1]]]); }
      for (const q of [-1, 1]) { const a = P(q * (L / 2 - .35), -W / 2 + .4), e = P(q * (L / 2 - .35), W / 2 - .4), r = P(q * (L / 2 - .35), 0), n = [ax[0] * q, 0, ax[1] * q], T3 = [[a, yy], [e, yy], [r, yy + h - .3]], flip = q > 0 ? [0, 1, 2] : [0, 2, 1]; for (const i of flip) S.v(T3[i][0][0], T3[i][1], T3[i][0][1], n, c, t, [0, 0, 1, 1], [0, sd, 1, 1], [0, 0, 0, 0]); for (const i of [flip[0], flip[2], flip[1]]) S.v(T3[i][0][0], T3[i][1], T3[i][0][1], n, c, t, [0, 0, 1, 1], [0, sd, 1, 1], [0, 0, 0, 0]);
        const g0 = P(q * L / 2, -W / 2), g1 = P(q * L / 2, W / 2), gr = P(q * L / 2, 0); b.lines.push([[g0[0], yy, g0[1]], [gr[0], yy + h, gr[1]]], [[gr[0], yy + h, gr[1]], [g1[0], yy, g1[1]]]); }
      if (!low && b.near < 160) { const q = P(L * .22, W * .12); S.prism(tidy(rect(q[0], q[1], ax[0], ax[1], .8, .6)), yy, yy + h + .9, new THREE.Color('#7c4a3c')); }
      if (near && b.near < 34) for (const w of b.walls) if (w.front && !w.party && w.L > 4 && w.L < 17 && h01(b.x, 77) < .8) {      // a porch: posts, a deck, a roof with its own snow
        const d = Math.min(1.9, Math.max(0, b.near - 6.5)); if (d < 1.1) continue; const wh = new THREE.Color('#e6e2d8'); S.out(w, .1, w.L - .1, y - .4, y + .42, d, new THREE.Color('#8a8580')); S.out(w, 0, w.L, y + 2.75, y + 3.05, d + .15, wh); const ux = (w.u - w.x) / w.L, uz = (w.w - w.z) / w.L; for (const u of [.22, w.L / 2, w.L - .22]) { const px = w.x + ux * u + w.nx * (d - .15), pz = w.z + uz * u + w.nz * (d - .15); S.prism(tidy(rect(px, pz, ux, uz, .16, .16)), y + .4, y + 2.76, wh, false); }
        const A2 = [w.x + w.nx * (d + .18), w.z + w.nz * (d + .18)], B2 = [w.u + w.nx * (d + .18), w.w + w.nz * (d + .18)]; b.lines.push([[A2[0], y + 2.98, A2[1]], [B2[0], y + 2.98, B2[1]]]); b.porch = true; break; }
      // [second pass] a dormer on the slope that looks at the road, a bay window two floors high beside the door: no two houses alike
      if (near && b.near < 60 && W > 6 && h01(b.z * .3, 5) < .6) for (const q of [-1, 1]) { const mid = P(0, q * W * .3), F1 = b.walls.find((w) => w.front && !w.party); if (!F1 || (cr[0] * q * F1.nx + cr[1] * q * F1.nz) < .6) continue; const w2 = 1.9, y0 = yy + h * .28, D2 = rect(mid[0], mid[1], ax[0], ax[1], w2, W * .3), y1 = y0 + 1.75; S.prism(tidy(D2), y0 - .6, y1, c);
        const f0 = P(-.55, q * W * .452), f1 = P(.55, q * W * .452); S.wall(...(q > 0 ? [...f1, ...f0] : [...f0, ...f1]), y0 + .35, y0 + 1.5, y0 + .35, new THREE.Color('#ffcf8a'), t, [-3, sd, 1, 1], [0, 0, 0, 0]); break; }
      if (near && b.near < 40 && h01(b.x, 91) < .55) for (const w of b.walls) if (w.front && !w.party && w.L > 6) { const ux = (w.u - w.x) / w.L, uz = (w.w - w.z) / w.L, side = h01(b.z, 8) < .5 ? .27 : .73, m0 = w.L * side, Q = (u, o2) => [w.x + ux * u + w.nx * o2, w.z + uz * u + w.nz * o2], B3 = [Q(m0 - 1.4, 0), Q(m0 - .85, .95), Q(m0 + .85, .95), Q(m0 + 1.4, 0)]; if (b.porch && b.near < 34) continue; for (let i = 0; i < 3; i++) { const a = B3[i], e = B3[i + 1], L2 = Math.hypot(e[0] - a[0], e[1] - a[1]); S.wall(a[0], a[1], e[0], e[1], y - .5, y + top0 - .3, y, c, t, [ty9(b), sd, fh, L2], [gh, Math.min(1, lit * 1.5), warm, 0], 0, L2, top0); } S.flat(B3, y + top0 - .3, rc); break; }
      b.gabled = true;
    }
  }
  if (!b.lines.length && !b.party) for (const w of b.walls) if (w.front && !w.party && w.L > 2.5) { const e = K.cornice ? .82 * K.cornice : .12; b.lines.push([[w.x + w.nx * e, y + top0 + .3, w.z + w.nz * e], [w.u + w.nx * e, y + top0 + .3, w.w + w.nz * e]]); if (shopAt) b.lines.push([[w.x + w.nx * .2, y + gh - .1, w.z + w.nz * .2], [w.u + w.nx * .2, y + gh - .1, w.w + w.nz * .2]]); }
  if (K.hip && !tower) { const o = box(b.pts), w = o.w + 1.4, d = o.d + 1.4, rc = new THREE.Color(pick(K.hip, sd)), h = Math.min(5, Math.min(w, d) * .3), yy = y + H - .1, A = rect(o.x, o.z, o.ux, o.uz, w, d), long = w >= d, e = Math.abs(w - d) / 2, R = [-1, 1].map((q) => long ? [o.x + o.ux * e * q, o.z + o.uz * e * q] : [o.x - o.uz * e * q, o.z + o.ux * e * q]);
    if (o.w * o.d < b.A * 1.5) { const E = long ? [[A[0], A[1], R[1], R[0]], [A[1], A[2], R[1]], [A[2], A[3], R[0], R[1]], [A[3], A[0], R[0]]] : [[A[1], A[2], R[1], R[0]], [A[2], A[3], R[1]], [A[3], A[0], R[0], R[1]], [A[0], A[1], R[0]]]; for (const q of E) S.slope(q[0], q[1], q[2], q[3], yy, yy + h, rc); S.flat(A, yy, c, false); } }
  cap(b.pts, y + top0); let topPts = b.pts, yTop = y + top0;
  if (tower) {
    if (near) for (const w of b.walls) if (!w.party) S.out(w, 0, w.L, y + podium - .7, y + podium + .25, .7, c);   // the old 31 m line, kept as a cornice
    const ty = sp?.towerType ?? (b.type === 4 && h01(sd, 11) < .55 ? 1 : b.type), fl = Math.max(1, Math.round((H - podium) / fh0)), f2 = (H - podium) / fl, c2 = c.clone().lerp(new THREE.Color('#8fa0aa'), .35);
    tower.forEach((a, i) => { const e = tower[(i + 1) % tower.length], L = Math.hypot(e[0] - a[0], e[1] - a[1]), n = Math.max(1, Math.round(L / 3)); S.wall(a[0], a[1], e[0], e[1], y + podium, y + H, y + podium, c2, t, [ty, fract1(sd + .37), f2, L / n], [0, lit, warm * .8, 0]); }); cap(tower, y + H); topPts = tower; yTop = y + H;
    // the crown: a band of light under the top, as these towers have after dark
    if (h01(sd, 21) < .6) tower.forEach((a, i) => { const e = tower[(i + 1) % tower.length], L = Math.hypot(e[0] - a[0], e[1] - a[1]), nx = (e[1] - a[1]) / L * .12, nz = -(e[0] - a[0]) / L * .12, y0 = y + H - 1.5, y1 = y + H - .3; N.quad([e[0] + nx, y0, e[1] + nz], [a[0] + nx, y0, a[1] + nz], [a[0] + nx, y1, a[1] + nz], [e[0] + nx, y1, e[1] + nz], UV.chip(CHIP.crown)); });
  }
  if (b.town) townlights(S, b, y, { gh, top0, topPts, yTop, shopAt, low });
  // on the roof: plant behind louvres, a lift tower, a tank; lights over the tall ones
  const o = !E9 && box(topPts); if (o && b.kind !== 'small' && H > 11 && (b.near < 170 || H > 60)) {
    const grey = new THREE.Color('#8b8f91'), pl = (ox, oz, w, d, h, col = grey) => { const x = o.x + o.ux * ox - o.uz * oz, z = o.z + o.uz * ox + o.ux * oz, p = tidy(rect(x, z, o.ux, o.uz, w, d)); if (p.every(([a, e]) => inside(a, e, topPts))) S.prism(p, yTop, yTop + h, col); };
    pl(o.w * (sd - .5) * .25, 0, o.w * .42, o.d * .5, 2.6 + 2.4 * h01(sd, 12)); pl(o.w * .3, o.d * .22, Math.min(5, o.w * .22), Math.min(4, o.d * .25), 4.2, c); if (!low && b.near < 90) pl(-o.w * .32, -o.d * .25, 2.2, 2.2, 3, new THREE.Color('#d8d8d2'));
    if (H > 58) for (const [x, z] of topPts.filter((_, i) => i % 2 === 0)) N.board(x, yTop + 1.4, z, 1, 0, .7, .7, .7, UV.chip(CHIP.red));
  }
  // signs: a stack of upright ones at the wall's end, a name over the roof
  if (b.near < (low ? 26 : 46) && K.blades && !(sp && !sp.signs)) for (const w of b.walls) {
    if (!w.front || w.party || w.L < 4.5 || h01(w.x * .9, w.z) > K.blades) continue;
    const lux = b.type === 5 || b.A > 420, end = h01(w.z, 3) < .5 ? .5 : w.L - .5, ux = (w.u - w.x) / w.L, uz = (w.w - w.z) / w.L; let yy = y + gh + .6; const n = lux ? 1 : 2 + Math.floor(h01(w.x, 8) * 3);
    for (let k = 0; k < n; k++) { const h = lux ? Math.min(9, H * .24) : 2.6 + 2.2 * h01(w.x, k), ww = lux ? 1.15 : .95; if (yy + h > y + top0 - 2) break; N.board(w.x + ux * end + w.nx * (ww / 2 + .35), yy + h / 2, w.z + uz * end + w.nz * (ww / 2 + .35), ux, uz, ww, h, .28, UV.upright(Math.floor(h01(w.x * .33 + k * 5.1, w.z) * NU))); if (light && k === 0) light.spot(w.x + ux * end + w.nx, w.z + uz * end + w.nz, 7, '#ffd8c0', .4); yy += h + .35; }
    if (w.L > 9 && h01(w.x, w.z * .7) < .3) { const L = Math.min(14, w.L * .8), i = Math.floor(h01(w.z, 12) * NW); N.board((w.x + w.u) / 2, y + top0 + 1.2 + L / 8, (w.z + w.w) / 2, w.nx, w.nz, L, L / 4, .4, UV.wide(i), false); }
  }
}
/** [pittsburgh showcase, 22 Dec 2026] a downtown dressed for the holidays: the tall towers' crowns lit in one colour each, awnings and a line of light over the shops */
const CROWN = ['#ff3a2c', '#38d86a', '#ffc24a', '#fff0d0', '#5aa0ff', '#ffc24a', '#ff3a2c', '#38d86a'], TOWNAWN = ['#7a1c24', '#1d4a34', '#1f2f4e', '#7a1c24', '#8a6a2a'];
function townlights(S, b, y, { gh, top0, topPts, yTop, shopAt, low }) {
  const { H, sd } = b, O = [0, 0, 0, 0], r = h01(sd, 51), glow = (P, c) => { const a = P[0], e1 = P[1].map((v, i) => v - a[i]), e2 = P[2].map((v, i) => v - a[i]), n = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]], l = Math.hypot(...n) || 1; for (const i of [0, 1, 2, 0, 2, 3]) S.v(...P[i], n.map((q) => q / l), c[i] || c[0], c[0], [0, 0, 1, 1], [-3, sd, 1, 1], O); };
  if (H > 52 && r < .8) {
    const c = new THREE.Color(CROWN[Math.floor(h01(b.x, 9.7) * CROWN.length)]), dim = c.clone().multiplyScalar(.04), n = topPts.length, bands = H > 90 ? [[1.5, .2], [5.2, 4.7]] : [[1.3, .2]];
    for (let i = 0; i < n; i++) { const a = topPts[i], e = topPts[(i + 1) % n], L = Math.hypot(e[0] - a[0], e[1] - a[1]); if (L < 1.5) continue; const nx = (e[1] - a[1]) / L * .16, nz = -(e[0] - a[0]) / L * .16, ux = (e[0] - a[0]) / L, uz = (e[1] - a[1]) / L, P = (u, h) => [a[0] + ux * u + nx, yTop - h, a[1] + uz * u + nz];
      for (const [h0, h1] of bands) glow([P(0, h0), P(0, h1), P(L, h1), P(L, h0)], [c]);
      if (H > 74 && !low) { const k = Math.max(1, Math.round(L / 6.4)), D = Math.min(17, H * .13); for (let j = 0; j <= k; j++) { const u = Math.min(L - .3, Math.max(.3, j * L / k)); glow([P(u - .24, D), P(u - .24, 1.5), P(u + .24, 1.5), P(u + .24, D)], [dim, c, c, dim]); } } }
  }
  if (shopAt && b.close && b.type < 9 && b.kind !== 'small') for (const w of b.walls) {
    if (w.party || w.L < 5 || !(w.front || b.near < 30)) continue; const ux = (w.u - w.x) / w.L, uz = (w.w - w.z) / w.L, c = new THREE.Color(TOWNAWN[Math.floor(h01(w.x, w.z) * TOWNAWN.length)]), Q = (u, o, h) => [w.x + ux * u + w.nx * o, h, w.z + uz * u + w.nz * o], n = Math.max(1, Math.round(w.L / 6.2)), st = w.L / n, yA = y + gh - 1.16, f = (P, col, ty = 0) => { const e1 = P[1].map((v, i) => v - P[0][i]), e2 = P[2].map((v, i) => v - P[0][i]), N = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]], l = Math.hypot(...N) || 1; for (const i of [0, 1, 2, 0, 2, 3]) S.v(...P[i], N.map((q) => q / l), col, col, [0, 0, 1, 1], [ty, sd, 1, 1], O); };
    if (h01(w.z, 6.1) < .72) for (let i = 0; i < n; i++) { if (h01(w.x + i, w.z) > .74) continue; const a = i * st + .45, e = (i + 1) * st - .45, y1 = yA - .85; f([Q(a, 1.25, y1), Q(a, .06, yA), Q(e, .06, yA), Q(e, 1.25, y1)], c); f([Q(e, 1.2, y1), Q(e, .06, yA - .05), Q(a, .06, yA - .05), Q(a, 1.2, y1)], c.clone().multiplyScalar(1.8)); f([Q(a, 1.25, y1 - .22), Q(a, 1.25, y1), Q(e, 1.25, y1), Q(e, 1.25, y1 - .22)], c); f([Q(a, .9, yA - .6), Q(a, .06, yA), Q(e, .06, yA), Q(e, .9, yA - .6)].map((p, j) => [p[0], p[1] + .09, p[2]]), SNOW); }
  }
}
/** [spain finish] what stands out from a European front: the long balconies, awnings over the shops, dormers in the roof */
function european(S, b, w, { y, gh, fh, floors, n, bw, top0, shop, low, t, roofH, crown }) {
  const K = b.K, st = new THREE.Color(K.foot || '#cdbfa6').multiplyScalar(.95), iron = new THREE.Color('#16181a'), ux = (w.u - w.x) / w.L, uz = (w.w - w.z) / w.L, P = (u, o) => [w.x + ux * u + w.nx * o, w.z + uz * u + w.nz * o];
  const rail = (u0, u1, yy, d) => { const a0 = P(u0, 0), a = P(u0, d), e = P(u1, d), e0 = P(u1, 0), L = u1 - u0; S.out(w, u0, u1, yy - .16, yy, d, st); if (low) return; for (const [p, q, l] of [[a, e, L], [a0, a, d], [e, e0, d]]) { S.wall(p[0], p[1], q[0], q[1], yy, yy + 1.04, yy, iron, iron, [-2, 0, 1, 1], [0, 0, 0, 0], 0, l); S.wall(q[0], q[1], p[0], p[1], yy, yy + 1.04, yy, iron, iron, [-2, 0, 1, 1], [0, 0, 0, 0], 0, l); } };
  if (w.L > 4) for (const r of K.run || []) { const f = (r + floors) % floors; if (f < floors && floors > 2) rail(.25, w.L - .25, y + gh + f * fh + fh * .06, .62); }
  if (!low && b.near < 34 && !(K.run || []).length && b.type < 9.15) for (let f = 1; f < floors; f++) for (let i = 0; i < n; i++) if (h01(i + w.x, f) < .8) rail((i + .5) * bw - bw * .33, (i + .5) * bw + bw * .33, y + gh + f * fh + fh * .07, .45);
  if (shop && K.awn && b.near < 60) for (let i = 0; i < n; i += 2) { if (h01(w.x + i, w.z) > .62) continue; const u0 = i * bw + .15, u1 = Math.min(w.L - .1, (i + 2) * bw - .15); if (u1 - u0 < 2) continue; const c = new THREE.Color(AWN[Math.floor(h01(w.z, Math.floor(i / 4)) * AWN.length)]), A = P(u0, 1.35), B = P(u1, 1.35), C = P(u1, .05), D = P(u0, .05); S.slope(A, B, C, D, y + gh - 1.55, y + gh - 1.0, c); S.wall(A[0], A[1], B[0], B[1], y + gh - 1.8, y + gh - 1.55, y, c, c, [0, 0, 1, 1], [0, 0, 0, 0]); }
  if (roofH && !low && b.near < 55) { const wall = new THREE.Color('#d6d0c2').multiplyScalar(.9), glass = new THREE.Color('#1b2126'), slate = new THREE.Color(pick(crown, b.sd)).multiplyScalar(1.15), back = { ...w, x: w.x - w.nx * 1.5, z: w.z - w.nz * 1.5, u: w.u - w.nx * 1.5, w: w.w - w.nz * 1.5 }, y0 = y + top0 + .55;
    for (let i = 0; i < n; i++) { const c = (i + .5) * bw; if (c < 1.5 || c > w.L - 1.5) continue; S.out(back, c - .6, c + .6, y0, y0 + 2, 1.25, wall); S.out(back, c - .42, c - .04, y0 + .25, y0 + 1.75, 1.27, glass, false); S.out(back, c + .04, c + .42, y0 + .25, y0 + 1.75, 1.27, glass, false); S.out(back, c - .74, c + .74, y0 + 2, y0 + 2.12, 1.4, slate); } }
}
const AWN = ['#8a2a2a', '#24453a', '#22344a', '#b5862e', '#d8cdb6', '#6b2f3a', '#9a4a2a'];
/** what the ground floors sell: the rooms' numbers in the sheet (tokyo_rooms.py ROOMS) */
const SHOPS = { ginza: [0, 1, 6, 7, 8, 13, 0, 6, 1, 5], pencil: [2, 3, 4, 5, 9, 11, 7, 3, 2], marunouchi: [10, 12, 5, 0, 11, 4, 8, 1], hibiya: [10, 5, 12, 3, 11, 4, 0], quarter: [2, 5, 11, 9], government: [12], granvia: [0, 6, 8, 1, 10, 0], haussmann: [5, 4, 0, 6, 5, 10], castizo: [5, 4, 8, 0, 9], salamanca: [0, 8, 1, 5], donostia: [5, 4, 0, 8], faubourg: [5, 4, 10], gueliz: [5, 0, 8, 10], medina: [0, 8, 4], koto: [2, 3, 4, 5, 9, 7], kominka: [5, 7] }, SHOP_GLOW = ['#ffdcae', '#ffd09a', '#dcecff', '#ffa860', '#ffe0b8', '#ffc98a', '#ffe6cc', '#ffdca8', '#ffe2bc', '#e4f0ff', '#ffd9a4', '#ffe4c4', '#ffe0b4', '#fff0dc'];
for (const k of ['downtown', 'tower', 'market', 'main', 'shops', 'strip', 'shore', 'uptown', 'oakland', 'row', 'home', 'overlook', 'works', 'south', 'bloom', 'hall', 'campus', 'law', 'ballpark']) SHOPS[`pgh-${k}`] = { market: [5, 7, 3, 11, 4, 5], tower: [10, 5, 12, 0], works: [2, 10], oakland: [4, 5, 9, 10, 3], strip: [2, 7, 5, 3, 11, 2], hall: [2, 7, 2, 3, 11, 5, 2], campus: [4, 5, 9, 10, 3], bloom: [7, 5, 2, 3, 7, 11, 8] }[k] || [3, 5, 4, 7, 11, 0, 9, 8, 2, 1];
const fract1 = (x) => x - Math.floor(x);

/** The far field from a far-city file: its cells as blocks of the same make. */
export function farBlocks(data, cfg, toLocal, heightAt, { step = 1, sights = [] } = {}) {
  const open = (b) => { for (const q of sights) { const dx = q.bx - q.ax, dz = q.bz - q.az, L = Math.hypot(dx, dz), px = b.x - q.ax, pz = b.z - q.az, a = (px * dx + pz * dz) / L, off = Math.abs(px * dz - pz * dx) / L; if (a > 30 && a < L - 60 && off < b.w * .6 + a * Math.tan((q.halfDeg || 2) * Math.PI / 180)) b.H = Math.min(b.H, Math.max(8, a * Math.tan((q.farDeg || 1) * Math.PI / 180))); } return b; };
  const [lo, hi] = cfg.storeys || [5, 17]; return (data?.blocks || []).filter((_, i) => i % step === 0).slice(0, cfg.maxBlocks ?? 6000).map(([la, ln, size, st], i) => { const p = toLocal(la, ln), sd = h01(p.x * .13, p.z * .19), y = heightAt(p.x, p.z), tall = h01(p.z, p.x) ** 6; return open({ x: p.x + (sd - .5) * 26, z: p.z + (h01(sd, 3) - .5) * 26, w: size * (.5 + .32 * h01(sd, 1)), d: size * (.4 + .4 * h01(sd, 4)), kind: cfg.kind, H: Math.max(cfg.kind ? 7 : 12, (st || lo) * 3.4 * (.6 + .7 * sd) + tall * (cfg.tallM ?? 130)), rot: Math.round(h01(p.x, 9) * 3) * .52, y: Number.isFinite(y) && y > (cfg.floorM ?? 0) ? y : cfg.floorM ?? 0, sd }); });
}
