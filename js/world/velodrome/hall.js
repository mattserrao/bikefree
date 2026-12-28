// The velodrome's hall: steep stands close to the track all the way round, the wall behind them, a roof of timber arches with its lamps, the floor, the two great screens at the
// ends of the straights and the clock over the crossing. [velodrome treatment, 26 Dec 2026]
import * as THREE from '../../../vendor/three.js';
import { indoor } from '../../engine/indoor.js';
import { TRACK, FINISH_S } from '../../velodrome/track.js';
import { ringAt, RING, RING_M, standBase, wallZ, roofY, HALL_X, LOWER, UPPER, LOOP_X } from '../../velodrome/ring.js';
import { Build, buildMaterial, SPONSORS, canvas, words, picture } from './build.js';
import { LAMPS, LAMP_GLSL, MIRROR, MIRROR_GLSL } from './boards.js';
import { BAND } from './band.js';

/** Each side's own light, the seats and the cloth on the fascia. (finish: warm gold, east: sea green, back: deep blue, west: violet) */
export const SIDE = {
  finish: { tint: '#ffb066', seat: ['#b3332b', '#a02c26'], front: '#7a1f1c' }, far: { tint: '#ffb066', seat: ['#b3332b', '#a02c26'], front: '#7a1f1c' },
  east: { tint: '#35d0b4', seat: ['#11756b', '#0f665e'], front: '#0c4f49' }, bridge: { tint: '#3f74ff', seat: ['#27407e', '#22386f'], front: '#182a57' }, back: { tint: '#3f74ff', seat: ['#27407e', '#22386f'], front: '#182a57' },
  west: { tint: '#c25cff', seat: ['#5a2c82', '#4d2570'], front: '#3d1c5c' },
};
export const SECTORS = 40;
const AISLE_M = 15.4, AISLE = .62;
/** Whether the ring at m metres round is a stair. */
export const aisle = (m) => { const k = m % AISLE_M; return k < AISLE * 2; };
/** The two great screens: over the track towards the end of each straight, square to it; low enough to read, clear of the rows beside them and of the roof (test/velodrome-hall.test.mjs).
 *  [28 Dec 2026, the owner: "scoreboards clip into bleacher stands"; they had hung 157 m out, 27 m wide, their sides in the upper rows] */
export const SCREENS = [LOWER, UPPER].map((A) => ({ x: A.x * 130, y: 15.2, z: A.z * 130, nx: -A.x, nz: -A.z, w: 20, h: 10 }));

export function stands(group, mat) {
  const r = {}, q = {}, seg = 3.85, n = Math.round(RING_M / seg), meshes = [];
  for (let k = 0; k < SECTORS; k++) {
    const B = new Build(), i0 = Math.round((k / SECTORS) * n), i1 = Math.round(((k + 1) / SECTORS) * n);
    for (let i = i0; i < i1; i++) {
      const u = i / n, v = (i + 1) / n, pt = (w, d, y) => { ringAt(w, d, r); return [r.x, y, r.z]; }; ringAt(u + .5 / n, 6, q); const Z = SIDE[q.zone], ya = standBase(ringAt(u, 6, r).s), yb = standBase(ringAt(v, 6, r).s), F = RING.front;
      const sheet = (d0, h0, d1, h1, c, g = 0) => B.quad(pt(u, d0, ya + h0), pt(v, d0, yb + h0), pt(v, d1, yb + h1), pt(u, d1, ya + h1), c, g);
      // the front: a wall with the side's cloth, a thread of light and a rail
      B.quad(pt(u, F - .3, -.05), pt(v, F - .3, -.05), pt(v, F - .3, yb + .72), pt(u, F - .3, ya + .72), Z.front, .55); sheet(F - .3, .72, F - .16, .72, '#15181e'); B.quad(pt(v, F - .16, yb), pt(u, F - .16, ya), pt(u, F - .16, ya + .72), pt(v, F - .16, yb + .72), '#15181e');
      sheet(F - .31, .60, F - .31, .66, Z.tint, 1.5); B.beam(pt(u, F - .2, ya + 1.02), pt(v, F - .2, yb + 1.02), .05, .05, '#c9ccd2');
      for (let k2 = 0; k2 < RING.rows; k2++) {
        const d = F + k2 * RING.depth, h = k2 * RING.rise, e = d + RING.depth; sheet(d - .16, h, e - .16, h, '#50535a'); sheet(e - .16, h, e - .16, h + RING.rise, '#3c3f46');
        // the backs of the seats, a row in one piece (hidden where people sit)
        if (q.zone !== 'west') { sheet(d + .46, h + .34, d + .56, h + .72, Z.seat[k2 & 1]); sheet(d + .06, h + .36, d + .46, h + .34, Z.seat[k2 & 1]); }
      }
      const top = RING.rows * RING.rise, dT = F + RING.rows * RING.depth - .16, wall = RING.wall; sheet(dT, top, wall, top, '#34373e');
    }
    // the stairs, paler, with a lit edge
    for (let m = Math.ceil((k / SECTORS) * RING_M / AISLE_M) * AISLE_M; m < ((k + 1) / SECTORS) * RING_M; m += AISLE_M) { const u = (m + AISLE) / RING_M; ringAt(u, 6, q); const y = standBase(q.s); for (let j = 0; j < RING.rows; j++) for (const half of [0, .5]) { const d = RING.front + (j + half) * RING.depth, h = y + (j + half) * RING.rise; ringAt(u, d + .15, r); const yaw = Math.atan2(r.nx, r.nz); B.box(r.x, h + .06, r.z, 1.1, .12 + (half ? RING.rise * .5 : 0), RING.depth * .5, yaw, '#7b7e86'); if (!half) B.box(r.x - r.nx * .2, h + .125, r.z - r.nz * .2, 1.0, .02, .05, yaw, '#ffd9a0', 1.1); } }
    const mesh = B.mesh(mat, `velodrome-stand ${k}`); group.add(mesh); meshes.push(mesh);
  }
  return meshes;
}

/** What the fans brought: painted bedsheets over the rail all round the hall, on the plain wall under the first row. One drawing. */
const SHEETS = [['ONE MORE LAP!', '#f3efe4', '#c8282f'], ['HUP HUP HUP', '#ff8a1f', '#1a1a1a'], ['ALLEZ ALLEZ', '#22408c', '#f3efe4'], ['GO GO GO!', '#f2cf3a', '#1f2a44'], ['LOUDER!', '#f3efe4', '#22408c'], ['¡VAMOS!', '#c8282f', '#f2cf3a'], ['TURN LEFT. TURN RIGHT.', '#e9e4d8', '#2a2a2c'], ['LEGS OF STEEL', '#1f4d36', '#f3efe4'], ['WE LOVE THE BELL', '#8a45c9', '#ffffff'], ['FORZA!', '#f3efe4', '#1d7a4a'], ['ROW 4 IS LOUDEST', '#2a2a2c', '#f2cf3a'], ['MY LEGS HURT TOO', '#7cc4d8', '#1f2a44']];
export function banners(group, { low = false } = {}) {
  const [c, x] = canvas(1024, 768), P = [], N = [], U = [], I = [], q = {}, r = {}, rnd = (() => { let k = 91; return () => ((k = (k * 16807) % 2147483647) - 1) / 2147483646; })();
  SHEETS.forEach(([t, bg, ink], i) => { const X = (i % 2) * 512, Y = Math.floor(i / 2) * 128; x.save(); x.beginPath(); x.rect(X, Y, 512, 128); x.clip(); x.fillStyle = bg; x.fillRect(X, Y, 512, 128); x.globalAlpha = .10; for (let k = 0; k < 14; k++) { x.fillStyle = k % 2 ? '#000' : '#fff'; x.fillRect(X + rnd() * 512, Y, 3 + rnd() * 16, 128); } x.globalAlpha = 1; x.translate(X + 256, Y + 66); x.rotate((rnd() - .5) * .05); x.lineJoin = 'round'; words(x, t, 0, 0, 455, 88, ink, 900); x.restore(); });
  const tex = picture(c); for (let m = 9, k = 0; m < RING_M; m += (low ? 21 : 12) + rnd() * 15, k++) { if (m < BAND.to + 5) continue; const w = 3.6 + rnd() * 2.6, h = .92 + rnd() * .16, n = 7, d = Math.floor(rnd() * SHEETS.length), o = P.length / 3, seed = rnd() * 6;
    for (let j = 0; j < 2; j++) for (let i = 0; i <= n; i++) { const u = (m + (i / n - .5) * w) / RING_M; ringAt(u, RING.front - .36 - j * .04 - .05 * Math.sin(i * 1.7 + seed) * (1 - j * .2), q); const sag = .06 * Math.sin(Math.PI * ((i / n * 3) % 1)) * (1 - j * .3); P.push(q.x, standBase(q.s) + .70 - sag - j * h, q.z); N.push(-q.nx, .05, -q.nz); U.push(((d % 2) + .01 + .98 * i / n) / 2, 1 - (Math.floor(d / 2) + .02 + .96 * j) / 6); }
    for (let i = 0; i < n; i++) { const a = o + i, b = a + n + 1; I.push(a, a + 1, b + 1, a, b + 1, b); } }
  void r; const g = new THREE.BufferGeometry(); for (const [k, v, w] of [['position', P, 3], ['normal', N, 3], ['uv', U, 2]]) g.setAttribute(k, new THREE.Float32BufferAttribute(v, w)); g.setIndex(I); g.computeBoundingSphere();
  const mat = indoor(new THREE.MeshStandardMaterial({ roughness: .9, side: THREE.DoubleSide }), { key: 'bedsheets', uniforms: { uSheet: { value: tex } }, vpars: 'varying vec2 vU;', vertex: 'vU = uv;', pars: 'varying vec2 vU; uniform sampler2D uSheet;', twoSided: true, surface: 'alb = texture2D(uSheet, vU).rgb * .82; rough = .92; wash = .5; { float f = vn2(vec2(vU.x * 60., vU.y * 3.)); nW = normalize(nW + vec3(f - .5, 0., .5 - f) * .35); alb *= .86 + .22 * f; }' });
  const mesh = new THREE.Mesh(g, mat); mesh.name = 'velodrome-bedsheets'; mesh.matrixAutoUpdate = false; group.add(mesh); return { mesh, dispose() { tex.dispose(); g.dispose(); mat.dispose(); } };
}

export function shell(group, { low }) {
  const wallMat = buildMaterial({ rough: .85, wash: 1.5, key: 'wall', house: .8, more: 'wash = 1.4 + 5.2 * smoothstep(20.5, 9., vW.y); glow += alb * vec3(1., .74, .46) * .16 * smoothstep(22., 11., vW.y) * mix(.18, 1., uHouse);' }), wood = buildMaterial({ rough: .6, wash: .5, key: 'wood', house: .9, more: 'wash = 1.5; glow += alb * vec3(1., .80, .56) * (.26 + .18 * smoothstep(29., 20., vW.y)) * mix(.10, 1., uHouse); glow += alb * mix(vec3(.5), sideTint(vW), .55) * (.08 + .20 * uGala);' }), r = {}, q = {}, top = RING.rows * RING.rise, out = [];
  // the wall: tall timber fins over a dark ground, a band of light where it meets the stands, a gallery of lit windows over the finish
  const parts = 8, n = 264; for (let k = 0; k < parts; k++) { const B = new Build(); for (let i = Math.round(k * n / parts); i < Math.round((k + 1) * n / parts); i++) {
    const u = i / n, v = (i + 1) / n, pt = (w, d, y) => { ringAt(w, d, r); return [r.x, y, r.z]; }; ringAt(u + .5 / n, RING.wall, q); const Z = SIDE[q.zone], ya = standBase(ringAt(u, 6, r).s) + top, yb = standBase(ringAt(v, 6, r).s) + top, W = RING.wall, E = RING.eaves + .3;
    B.quad(pt(u, W, ya), pt(v, W, yb), pt(v, W, E), pt(u, W, E), '#5d6678'); B.quad(pt(u, W - .1, ya + 2.7), pt(v, W - .1, yb + 2.7), pt(v, W - .1, yb + 2.92), pt(u, W - .1, ya + 2.92), Z.tint, 1.25);
    ringAt(u + .5 / n, W - .22, q); const yaw = Math.atan2(q.nx, q.nz), y0 = Math.max(ya, yb) + 3.2; for (let f = -1; f < 2; f++) { ringAt(u + (.5 + f * .33) / n, W - .24, q); B.box(q.x, (y0 + E) / 2, q.z, .34, E - y0, .42, yaw, i % 2 ? '#a8773f' : '#97693a'); }
    if (i % 6 === 2) { ringAt(u + .5 / n, W - .12, q); B.box(q.x, Math.max(ya, yb) + 1.15, q.z, 2.3, 2.3, .1, yaw, '#ffe0b0', .55); }      // (the lit doors to the foyer)
    if ((q.zone === 'finish' || q.zone === 'far') && (i < 24 || i > n - 25)) { const g0 = y0 + .4; ringAt(u + .5 / n, W - 1.1, q); B.box(q.x, g0 + 1.15, q.z, 3.9, .18, 2.2, yaw, '#23262d'); B.box(q.x, g0 + 3.6, q.z, 3.9, .3, 2.4, yaw, '#23262d'); ringAt(u + .5 / n, W - 1.95, q); B.box(q.x, g0 + 2.35, q.z, 3.6, 2.1, .06, yaw, i % 3 ? '#d9a868' : '#c08a4c', .34); for (const f of [-.3, 0, .3]) { ringAt(u + (.5 + f) / n, W - 2.0, q); B.box(q.x, g0 + 2.35, q.z, .08, 2.1, .1, yaw, '#23262d'); }; }
  } out.push(B.mesh(wallMat, `velodrome-wall ${k}`)); }
  // the roof: boards between the arches, the arches themselves, purlins along
  const dx = 12.4, xs = []; for (let x = -Math.floor(HALL_X / dx) * dx; x <= HALL_X; x += dx) if (wallZ(x) > 4) xs.push(x); const F = [-1, -.9, -.75, -.6, -.45, -.3, -.15, 0, .15, .3, .45, .6, .75, .9, 1], pt = (x, f, lift = 0) => { const w = wallZ(x), z = f * w; return [x, roofY(x, z) + lift, z]; };
  const edge = [-HALL_X + .4, ...xs, HALL_X - .4];
  for (const [k, half] of [[0, -1], [1, 1]]) { const B = new Build(), A = new Build(); for (let i = 0; i < edge.length - 1; i++) { if (Math.sign(edge[i] + edge[i + 1] || 1) !== half) continue; for (let j = 0; j < F.length - 1; j++) { const a = edge[i], b = edge[i + 1]; B.quad(pt(a, F[j], .9), pt(b, F[j], .9), pt(b, F[j + 1], .9), pt(a, F[j + 1], .9), (i + j) % 2 ? '#77593a' : '#6e5134'); if (Math.abs(F[j]) < .95 && !low) A.beam(pt(a, F[j], .55), pt(b, F[j], .55), .22, .36, '#8d6238'); } }
    for (const x of xs) { if (Math.sign(x || 1) !== half) continue; for (let j = 0; j < F.length - 1; j++) A.beam(pt(x, F[j]), pt(x, F[j + 1]), .55, 1.25, '#b98c58', .03); const w = wallZ(x); for (const e of [-1, 1]) { A.beam([x, 9.2, e * (w - .5)], [x, RING.eaves + .2, e * (w - .4)], .7, .9, '#a97c4a', .02); A.box(x, RING.eaves - .6, e * (w - 1.1), .8, .22, .5, 0, '#ffca86', 2.2); } }
    out.push(B.mesh(wood, `velodrome-roof ${k}`), A.mesh(wood, `velodrome-arches ${k}`)); }
  for (const m of out) group.add(m);
  // the lamps: long bars on wires, in the grid the boards mirror
  const spots = []; for (let i = -16; i < 16; i++) for (let j = -5; j < 5; j++) { const x = (i + .5) * LAMPS.dx, z = (j + .5) * LAMPS.dz; if (Math.abs(z) > wallZ(x) - 9 || SCREENS.some((s) => Math.hypot(s.x - x, s.z - z) < 19) || roofY(x, z) < LAMPS.y + 1.2) continue; spots.push([x, z]); }
  const lamp = new THREE.MeshBasicMaterial({ color: '#fff0d8' }), body = new Build(), M = new THREE.Matrix4(), bars = new THREE.InstancedMesh(new THREE.BoxGeometry(LAMPS.len, .10, LAMPS.wide), lamp, spots.length); spots.forEach(([x, z], i) => { bars.setMatrixAt(i, M.makeTranslation(x, LAMPS.y, z)); body.box(x, LAMPS.y + .14, z, LAMPS.len + .2, .2, LAMPS.wide + .16, 0, '#2a2d34'); if (!low) for (const e of [-1, 1]) body.box(x + e * 2.4, (LAMPS.y + roofY(x, z)) / 2 + .3, z, .03, roofY(x, z) - LAMPS.y, .03, 0, '#777'); });
  bars.name = 'velodrome-lamps'; bars.frustumCulled = false; group.add(bars, body.mesh(buildMaterial({ rough: .5, key: 'lampbody', wash: .3 }), 'velodrome-lamp-bodies'));
  return { lamp, spots };
}

/** The floor: smooth sports floor in the two loops, each its own colour with painted lanes; bare concrete elsewhere. */
export function floor(ads, { tv = false } = {}) {
  const m = indoor(new THREE.MeshStandardMaterial({ roughness: .5 }), { key: tv ? 'floor-tv' : 'floor', uniforms: { uAds: ads.uniform, ...(tv ? MIRROR : {}) }, pars: /* glsl */`uniform sampler2D uAds; ${LAMP_GLSL} ${tv ? MIRROR_GLSL : ''} float fbar(float d, float w, float f){ return clamp((w * .5 - abs(d)) / f + .5, 0., 1.) * min(1., w / f + .2); }`,
    surface: /* glsl */`{ float polish = 1.; vec2 p = vec2(abs(vW.x), vW.z), c = p - vec2(${LOOP_X.toFixed(3)}, 0.); float leg = p.x * ${Math.abs(LOWER.z).toFixed(5)} - abs(p.y) * ${LOWER.x.toFixed(5)}, e = c.x * ${LOWER.x.toFixed(5)} + abs(p.y) * ${Math.abs(LOWER.z).toFixed(5)}, r = length(c);
      float in0 = ${TRACK.R.toFixed(1)} - r, d = (dot(p, vec2(${LOWER.x.toFixed(5)}, ${Math.abs(LOWER.z).toFixed(5)}) * vec2(1., sign(p.y))) < ${(TRACK.R / Math.tan((TRACK.thetaDeg * Math.PI) / 180)).toFixed(3)}) ? leg : in0; e = 0.;      // (d: metres inside the track's middle line)
      float f = fwidth(d) + 1e-3, west = step(vW.x, 0.); vec3 A = mix(vec3(.022, .060, .072), vec3(.046, .030, .072), west), B = mix(vec3(.030, .092, .102), vec3(.070, .040, .104), west), line = vec3(.62);
      if (d > 3.4) { alb = mix(A, B, smoothstep(-f, f, 11.6 - d) * smoothstep(-f, f, d - 6.2)); alb = mix(alb, line, fbar(d - 6.2, .09, f)); alb = mix(alb, line, fbar(d - 11.6, .09, f)); float a = atan(c.y, c.x) * 24., dash = step(.5, fract(a / 3.)); alb = mix(alb, line, fbar(d - 8.9, .07, f) * dash * .7);
        alb = mix(alb, B * 1.25, fbar(r - 20., .5, f)); alb = mix(alb, line, fbar(r - 8., .12, f)); 
        { vec2 L = vec2(${LOWER.x.toFixed(5)}, ${LOWER.z.toFixed(5)}), q = vec2(dot(vW.xz, L), dot(vW.xz, vec2(-L.y, L.x))) * (vW.x < 0. ? vec2(1., -1.) : vec2(1., 1.)); float a = abs(q.x), k = floor((a - 34.) / 30.); vec2 o = vec2(fract((a - 34.) / 30.) * 30. / 24., (q.y - 5.9) / 5.0); if (k >= 0. && k < 3. && o.x < 1. && o.y > 0. && o.y < 1.) { float row = k == 1. ? 0. : k == 0. ? 11. : 8. ; vec2 gx = dFdx(q) / 24., gy = dFdy(q) / 24.; vec3 t = textureGrad(uAds, vec2(1. - o.x, 1. - (row + .98 - .96 * o.y) / 12.), vec2(gx.x, gx.y * .4), vec2(gy.x, gy.y * .4)).rgb; alb = mix(alb, t * .55, .85); } }
        // and in each bend the arena's name along the warm-up lane, for who rides outside it
        { float a = atan(c.y, c.x), side = vW.x < 0. ? 1. : -1., k = floor((a + 1.95) / .98), w = (a + 1.95 - k * .98) * 51.1, x = (side > 0. ? w : 24. - w) / 24.; vec2 o = vec2(x, (d - 6.55) / 4.7); if (k >= 0. && k < 4. && o.x > 0. && o.x < 1. && o.y > 0. && o.y < 1.) { float fw = max(fwidth(d) / 4.7, 1e-4), row = mod(k, 2.) < 1. ? 0. : 11.; vec3 t = textureGrad(uAds, vec2(o.x, 1. - (row + .98 - .96 * o.y) / 12.), vec2(fw * .2, 0.), vec2(0., fw * .08)).rgb; alb = mix(alb, t * .50, .8); } }
        // years of use: rolls of sheet welded every two metres, tyres' marks along the lane and across it, scuffs, tape, the swirls of the mop in its shine
        { float px = fwidth(vW.x) + fwidth(vW.z) + 1e-4, near = smoothstep(.10, .015, px), mid = smoothstep(.45, .08, px); vec2 P2 = vW.xz; float roll = abs(fract(P2.x / 2. + .25) - .5) * 2., seam = clamp((.012 - (1. - roll)) / px + .5, 0., 1.) * mid; vec2 id = floor(vec2(P2.x / 2. + .75, P2.y / 11.)); alb *= 1. + mid * .10 * (hw21(id) - .5); alb = mix(alb, alb * .55, seam * .8);
          float ang = atan(c.y, c.x) * 51.1, wob = d + .55 * (vn2(vec2(ang * .045, 3.)) - .5), lane = exp(-pow((d - 8.7) / 1.5, 2.)), tyre = 0.; for (int i = 0; i < 4; i++) { float o = float(i), cut = wob - 7.4 - o * .72 - .35 * sin(ang * (.021 + .013 * o) + o * 2.1); tyre += clamp((.022 - abs(cut)) / px + .5, 0., 1.) * smoothstep(.42, .66, vn2(vec2(ang * .11 + o * 7., o))) * min(1., .044 / px + .15); }
          vec2 cell = floor(P2 / 5.5), o2 = (vec2(hw21(cell), hw21(cell + 17.)) - .5) * 3., lp = P2 - (cell + .5) * 5.5 - o2; float th = hw21(cell + 3.) * 3.1416, bend = .16 * (hw21(cell + 9.) - .5); vec2 rp = vec2(lp.x * cos(th) + lp.y * sin(th), -lp.x * sin(th) + lp.y * cos(th)); rp.y += bend * rp.x * rp.x; float skid = step(.55, hw21(cell + 21.)) * smoothstep(1.7, .5, abs(rp.x)) * clamp((.026 - abs(rp.y)) / px + .5, 0., 1.) * min(1., .05 / px + .12);
          alb *= 1. - .62 * clamp(tyre * .75 + skid * .8, 0., 1.) * (.5 + .5 * mid); float scuff = smoothstep(.60, .80, vn2(P2 * vec2(3.1, 9.7) + 11.)) * vn2(P2 * 31.); alb *= 1. - .22 * scuff * near; alb = mix(alb, alb + .012, smoothstep(.52, .78, vn2(P2 * .37 + 5.)) * .7);
          { vec2 tq = abs(lp - vec2(1.2, -.8)); float tape = step(.86, hw21(cell + 33.)) * (clamp((.025 - min(tq.x, tq.y)) / px + .5, 0., 1.) * step(max(tq.x, tq.y), .22)); alb = mix(alb, vec3(.55, .50, .16), tape * mid); }
          float mop = vn2(P2 * .9 + 1.6 * vec2(vn2(P2 * .31), vn2(P2.yx * .31 + 9.))); alb *= .95 + .10 * vn2(vW.xz * .7); rough = .25 + .16 * mop + .22 * clamp(tyre + skid, 0., 1.); polish = 1.35 - .75 * mop - .5 * clamp(tyre + skid, 0., 1.); }
        wash = .5; }
      if (d > 3.4) { vec3 V = normalize(vW - cameraPosition), R = reflect(V, vec3(0., 1., 0.)); float F = .04 + .45 * pow(1. - clamp(-V.y, 0., 1.), 4.); vec3 M = vec3(1., .92, .80) * lampRow(vW, R, vec2(.12, .075)) * 3.4 * uHouse; ${tv ? 'vec4 mir = mirror(vW, vec3(0., 1., 0.), R); M = mix(M, mir.rgb, mir.a);' : ''} glow = M * F * polish * 1.25; }
      else { alb = vec3(.10, .10, .11) * (.85 + .3 * vn2(vW.xz * .5)); rough = .85; wash = .4; } }` });
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(2 * HALL_X, 176).rotateX(-Math.PI / 2).translate(0, -.012, 0), m); mesh.name = 'velodrome-floor'; mesh.receiveShadow = true; mesh.matrixAutoUpdate = false; return mesh;
}
export { FINISH_S, SPONSORS };
