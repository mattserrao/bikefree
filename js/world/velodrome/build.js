// Merged geometry for the velodrome's hall: boxes, tubes and sheets with a colour and a glow of their own at every corner, so a whole quarter of the hall is one draw.
// [velodrome treatment, 26 Dec 2026]
import * as THREE from '../../../vendor/three.js';
import { indoor } from '../../engine/indoor.js';

/** What a colour of the hall is made of: 1 timber, 2 metal, 3 concrete, 0 paint and cloth. */
const MADE = Object.fromEntries([['#6d4a2c #46311f #ab8152 #8a6238 #7d5832 #b39c7e #c2ab8c #8d6439 #c49a66 #a8773f #97693a #77593a #6e5134 #8d6238 #b98c58 #a97c4a #b98850 #8a5c33 #5a3f26 #a0713f #8f6337', 1], ['#c9ccd2 #8f95a3 #9aa1a8 #777 #d9dce2 #3a3f49', 2], ['#50535a #3c3f46 #62656d #5d6068 #474a52 #34373e #7b7e86', 3]].flatMap(([L, k]) => L.split(' ').map((c) => [c, k])));
const _c = new THREE.Color(), _v = new THREE.Vector3(), _n = new THREE.Vector3(), _m3 = new THREE.Matrix3(), _x = new THREE.Vector3(), _y = new THREE.Vector3(), _z = new THREE.Vector3(), _M = new THREE.Matrix4();
export class Build {
  constructor() { this.p = []; this.n = []; this.c = []; this.g = []; this.k = []; this.i = []; }
  /** Any geometry, at a matrix. glow: how much of its colour it gives off; rough by the material. */
  add(geo, m, color, glow = 0) {
    const P = geo.attributes.position, N = geo.attributes.normal, o = this.p.length / 3; _c.set(color); _m3.getNormalMatrix(m);
    for (let i = 0; i < P.count; i++) { _v.fromBufferAttribute(P, i).applyMatrix4(m); _n.fromBufferAttribute(N, i).applyMatrix3(_m3).normalize(); this.p.push(_v.x, _v.y, _v.z); this.n.push(_n.x, _n.y, _n.z); this.c.push(_c.r, _c.g, _c.b); this.g.push(glow); this.k.push(MADE[color] || 0); }
    if (geo.index) for (let i = 0; i < geo.index.count; i++) this.i.push(o + geo.index.getX(i)); else for (let i = 0; i < P.count; i++) this.i.push(o + i);
    geo.dispose(); return this;
  }
  /** One of the game's own cars (vehicle-models.js, attributes aCar) in a paint: its lacquer, its glass, its lamps. */
  car(geo, m, paint) {
    const P = geo.attributes.position, N = geo.attributes.normal, C = geo.attributes.color, A = geo.attributes.aCar, o = this.p.length / 3; _c.set(paint); _m3.getNormalMatrix(m);
    for (let i = 0; i < P.count; i++) { const t = A.getX(i), f = t < .5 ? [_c.r, _c.g, _c.b] : [1, 1, 1]; _v.fromBufferAttribute(P, i).applyMatrix4(m); _n.fromBufferAttribute(N, i).applyMatrix3(_m3).normalize(); this.p.push(_v.x, _v.y, _v.z); this.n.push(_n.x, _n.y, _n.z); this.c.push(C.getX(i) * f[0], C.getY(i) * f[1], C.getZ(i) * f[2]); this.g.push(t === 10 ? .5 : t === 11 ? .25 : 0); this.k.push(t < .5 ? 4 : t === 2 ? 5 : 0); }
    for (let i = 0; i < geo.index.count; i++) this.i.push(o + geo.index.getX(i)); return this;
  }
  /** A box: middle x, y, z; size w (along its own x), h, d; yaw turns it (x towards −z). */
  box(x, y, z, w, h, d, yaw, color, glow = 0) { return this.add(new THREE.BoxGeometry(w, h, d), _M.makeRotationY(yaw).setPosition(x, y, z), color, glow); }
  /** A beam from a to b ([x, y, z]), wide across and high upright. */
  beam(a, b, wide, high, color, glow = 0) {
    _z.set(b[0] - a[0], b[1] - a[1], b[2] - a[2]); const L = _z.length(); if (L < 1e-4) return this; _z.divideScalar(L); _x.set(0, 1, 0).cross(_z); if (_x.lengthSq() < 1e-6) _x.set(1, 0, 0); _x.normalize(); _y.copy(_z).cross(_x);
    const m = new THREE.Matrix4().makeBasis(_x, _y, _z).setPosition((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2); return this.add(new THREE.BoxGeometry(wide, high, L), m, color, glow);
  }
  tube(x, y0, z, r, h, color, glow = 0, seg = 8, r1 = r) { return this.add(new THREE.CylinderGeometry(r1, r, h, seg), _M.makeTranslation(x, y0 + h / 2, z), color, glow); }
  /** A four-cornered sheet, corners [x, y, z] in turn; its light side where they run anticlockwise. */
  quad(a, b, c, d, color, glow = 0) {
    const o = this.p.length / 3; _x.set(b[0] - a[0], b[1] - a[1], b[2] - a[2]); _y.set(d[0] - a[0], d[1] - a[1], d[2] - a[2]); if (_x.lengthSq() < 1e-8) _x.set(c[0] - a[0], c[1] - a[1], c[2] - a[2]); _n.copy(_x).cross(_y).normalize(); _c.set(color);
    for (const q of [a, b, c, d]) { this.p.push(...q); this.n.push(_n.x, _n.y, _n.z); this.c.push(_c.r, _c.g, _c.b); this.g.push(glow); this.k.push(MADE[color] || 0); } this.i.push(o, o + 1, o + 2, o, o + 2, o + 3); return this;
  }
  get empty() { return !this.i.length; }
  mesh(mat, name) {
    const g = new THREE.BufferGeometry(); for (const [k, a, w] of [['position', this.p, 3], ['normal', this.n, 3], ['color', this.c, 3], ['aGlow', this.g, 1], ['aMade', this.k, 1]]) g.setAttribute(k, new THREE.Float32BufferAttribute(a, w));
    g.setIndex(this.i); g.computeBoundingSphere(); const m = new THREE.Mesh(g, mat); m.name = name; m.receiveShadow = true; m.matrixAutoUpdate = false; this.p = this.n = this.c = this.g = this.k = this.i = []; return m;
  }
}
const MADE_GLSL = /* glsl */`/** Grain, brushing, stains: worked out on the spot, gone before they could shimmer far off. */
  void made(float k, vec3 w, inout vec3 n, inout vec3 c, inout float r, inout float m){ vec3 a = abs(n); vec2 q = a.y > a.x && a.y > a.z ? w.xz : a.x > a.z ? w.zy : w.xy; float px = length(fwidth(w)), near = smoothstep(.05, .008, px), mid = smoothstep(.30, .05, px); if (mid <= 0.) return;
    if (k > .5 && k < 1.5) { vec2 g = a.y > .7 ? q.yx : q; float pl = floor(g.x / .19), t = hw21(vec2(pl, floor(g.y / 2.6 + hw21(vec2(pl, 3.)) * 7.))), wave = g.x * 34. + 2.4 * vn2(vec2(g.x * 5., g.y * .7) + t * 9.), ring = vn2(vec2(wave, g.y * 1.3)), fine = vn2(vec2(g.x * 240., g.y * 5.)); float gap = smoothstep(.006 + px, .002, abs(fract(g.x / .19) - .5 > .0 ? (1. - fract(g.x / .19)) * .19 : fract(g.x / .19) * .19));
      c *= 1. + mid * (.30 * (t - .5) + .26 * (ring - .5)) + near * .16 * (fine - .5); c *= 1. - .45 * gap * near; c = mix(c, c * vec3(1.06, .96, .86), mid * (1. - t)); r = mix(r, .46 + .22 * ring, mid); n = normalize(n + near * .05 * vec3(fine - .5, 0., .5 - fine)); }
    else if (k > 1.5 && k < 2.5) { float b = vn2(vec2(q.x * 7., q.y * 330.)); m = .82; r = .30 + .16 * b * near; c *= .92 + .14 * b * near; }
    else if (k > 4.5) { r = .06; m = .1; c *= .55; }
    else if (k > 3.5) { r = .16; c *= .96 + .06 * vn2(q * 2.); }
    else if (k > 2.5) { float b = vn2(q * 1.1), d = vn2(q * 5.3 + 7.), f = vn2(q * 90.); c *= 1. + mid * (.30 * (b - .5) + .18 * (d - .5)) + near * .20 * (f - .5); c *= 1. - .30 * mid * smoothstep(.62, .78, vn2(q * 2.1 + 3.)); r = .82 - .2 * b; }
    else { float d = vn2(q * 3.1), f = vn2(q * 60.); c *= 1. + mid * .10 * (d - .5) + near * .06 * (f - .5); float scuff = smoothstep(.55, .05, w.y) * smoothstep(.58, .75, vn2(q * vec2(9., 26.))) * step(a.y, .5); c = mix(c, c * .55, scuff * near * .7); } }`;
/** The material for them: painted, a little grain so that nothing lies there like plastic. */
export function buildMaterial({ rough = .72, metal = 0, double = false, wash = 1, key = 'build', house = 1, more = '' } = {}) {
  return indoor(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: rough, metalness: metal, side: double ? THREE.DoubleSide : THREE.FrontSide }), { key: `${key}${wash}${house}${double ? 'd' : ''}`, twoSided: double, vpars: 'attribute float aGlow, aMade; varying float vGl; flat varying float vMade;', vertex: 'vGl = aGlow; vMade = aMade;', pars: `varying float vGl; flat varying float vMade;\n${MADE_GLSL}`,
    surface: `alb = vColor.rgb * (.94 + .12 * vn2(vW.xz * 1.7 + vW.y * 2.3)); if (vGl < .5) made(vMade, vW, nW, alb, rough, metal); glow = vColor.rgb * vGl; if (vGl > 2. && uTunRun.y != 0.) glow *= 1. + (1.7 * tunRun(vW) - .22 * abs(uTunRun.y)) * inTunnel(vW); wash = ${wash.toFixed(2)}; house = ${house.toFixed(2)}; ${more}` });
}
/** Invented sponsors for the barriers and boards: a name, its ground, its ink, a second colour. */
export const SPONSORS = [['BIKEFREE', '#10233f', '#ffffff', '#ff7a1a'], ['MOOSEBERRY JAM', '#8e1230', '#ffe9d6', '#f2b24a'], ['KETTLEWICK COFFEE', '#f1e7d3', '#3a2115', '#b5532a'], ['OTTERLY DRY RAINWEAR', '#0d5c63', '#f4fbf8', '#ffc857'], ['SUNDAY LEGS SOCKS', '#ffd23f', '#1a1a1a', '#e4572e'], ['WOBBLESTOP WHEELS', '#23262d', '#f5f5f0', '#45c4b0'], ['BRAMBLE & BOLT', '#2f5d34', '#f6f1dc', '#e9b44c'], ['HOLLERBEE HONEY', '#f29e1f', '#2b1a08', '#fff3cf'], ['HUMMINGTOP BELLS', '#4b2e83', '#fdf6ff', '#ff9ecb'], ['LANTERNFISH LIGHTS', '#05263b', '#dff6ff', '#3fd0ff'], ['PICKLEDALE BAKERY', '#fbf4e6', '#1f5a46', '#e2574c']];
/** Which advert stands on the barrier's board id (right: 1 the right side) at time T (s), and which comes next: rows of the sheet; k 0–1: how far the change has run along it. Each board stays some twenty seconds; a change takes one and a half. */
export const AD_GLSL = /* glsl */`float adRowOf(float id, float right, float n){ float r = mod(id * 5. + right * 3. + n * 4., 12.); return hw21(vec2(id + n * 13., 9. + right)) < .17 ? 11. : r; }
  vec3 adNow(float id, float right, float T){ float t = T / 20. + hw21(vec2(floor(id / 4.), 5. + right)), n = mod(floor(t), 12.); return vec3(adRowOf(id, right, n), adRowOf(id, right, mod(n + 1., 12.)), smoothstep(.925, 1., fract(t))); }`;
export const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
export const FONT = '-apple-system, "Segoe UI", Inter, Roboto, system-ui, sans-serif';
/** Words set as large as fits (w × h) round a middle. */
export function words(x, s, cx, cy, w, h, ink, weight = 800) { let q = h; x.textAlign = 'center'; x.textBaseline = 'middle'; do { x.font = `${weight} ${q}px ${FONT}`; q -= 2; } while (q > 8 && x.measureText(s).width > w); x.fillStyle = ink; x.fillText(s, cx, cy); }
export function picture(c, o = {}) { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return Object.assign(t, o); }
