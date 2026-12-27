// Merged geometry for the velodrome's hall: boxes, tubes and sheets with a colour and a glow of their own at every corner, so a whole quarter of the hall is one draw.
// [velodrome treatment, 26 Dec 2026]
import * as THREE from '../../../vendor/three.js';
import { indoor } from '../../engine/indoor.js';

const _c = new THREE.Color(), _v = new THREE.Vector3(), _n = new THREE.Vector3(), _m3 = new THREE.Matrix3(), _x = new THREE.Vector3(), _y = new THREE.Vector3(), _z = new THREE.Vector3(), _M = new THREE.Matrix4();
export class Build {
  constructor() { this.p = []; this.n = []; this.c = []; this.g = []; this.i = []; }
  /** Any geometry, at a matrix. glow: how much of its colour it gives off; rough by the material. */
  add(geo, m, color, glow = 0) {
    const P = geo.attributes.position, N = geo.attributes.normal, o = this.p.length / 3; _c.set(color); _m3.getNormalMatrix(m);
    for (let i = 0; i < P.count; i++) { _v.fromBufferAttribute(P, i).applyMatrix4(m); _n.fromBufferAttribute(N, i).applyMatrix3(_m3).normalize(); this.p.push(_v.x, _v.y, _v.z); this.n.push(_n.x, _n.y, _n.z); this.c.push(_c.r, _c.g, _c.b); this.g.push(glow); }
    if (geo.index) for (let i = 0; i < geo.index.count; i++) this.i.push(o + geo.index.getX(i)); else for (let i = 0; i < P.count; i++) this.i.push(o + i);
    geo.dispose(); return this;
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
    for (const q of [a, b, c, d]) { this.p.push(...q); this.n.push(_n.x, _n.y, _n.z); this.c.push(_c.r, _c.g, _c.b); this.g.push(glow); } this.i.push(o, o + 1, o + 2, o, o + 2, o + 3); return this;
  }
  get empty() { return !this.i.length; }
  mesh(mat, name) {
    const g = new THREE.BufferGeometry(); for (const [k, a, w] of [['position', this.p, 3], ['normal', this.n, 3], ['color', this.c, 3], ['aGlow', this.g, 1]]) g.setAttribute(k, new THREE.Float32BufferAttribute(a, w));
    g.setIndex(this.i); g.computeBoundingSphere(); const m = new THREE.Mesh(g, mat); m.name = name; m.receiveShadow = true; m.matrixAutoUpdate = false; this.p = this.n = this.c = this.g = this.i = []; return m;
  }
}
/** The material for them: painted, a little grain so that nothing lies there like plastic. */
export function buildMaterial({ rough = .72, metal = 0, double = false, wash = 1, key = 'build', house = 1, more = '' } = {}) {
  return indoor(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: rough, metalness: metal, side: double ? THREE.DoubleSide : THREE.FrontSide }), { key: `${key}${wash}${house}${double ? 'd' : ''}`, twoSided: double, vpars: 'attribute float aGlow; varying float vGl;', vertex: 'vGl = aGlow;', pars: 'varying float vGl;',
    surface: `alb = vColor.rgb * (.94 + .12 * vn2(vW.xz * 1.7 + vW.y * 2.3)); glow = vColor.rgb * vGl; wash = ${wash.toFixed(2)}; house = ${house.toFixed(2)}; ${more}` });
}
/** Invented sponsors for the barriers and boards: a name, its ground, its ink, a second colour. */
export const SPONSORS = [['BIKEFREE', '#10233f', '#ffffff', '#ff7a1a'], ['MOOSEBERRY JAM', '#8e1230', '#ffe9d6', '#f2b24a'], ['KETTLEWICK COFFEE', '#f1e7d3', '#3a2115', '#b5532a'], ['OTTERLY DRY RAINWEAR', '#0d5c63', '#f4fbf8', '#ffc857'], ['SUNDAY LEGS SOCKS', '#ffd23f', '#1a1a1a', '#e4572e'], ['WOBBLESTOP WHEELS', '#23262d', '#f5f5f0', '#45c4b0'], ['BRAMBLE & BOLT', '#2f5d34', '#f6f1dc', '#e9b44c'], ['HOLLERBEE HONEY', '#f29e1f', '#2b1a08', '#fff3cf'], ['HUMMINGTOP BELLS', '#4b2e83', '#fdf6ff', '#ff9ecb'], ['LANTERNFISH LIGHTS', '#05263b', '#dff6ff', '#3fd0ff'], ['PICKLEDALE BAKERY', '#fbf4e6', '#1f5a46', '#e2574c']];
export const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
export const FONT = '-apple-system, "Segoe UI", Inter, Roboto, system-ui, sans-serif';
/** Words set as large as fits (w × h) round a middle. */
export function words(x, s, cx, cy, w, h, ink, weight = 800) { let q = h; x.textAlign = 'center'; x.textBaseline = 'middle'; do { x.font = `${weight} ${q}px ${FONT}`; q -= 2; } while (q > 8 && x.measureText(s).width > w); x.fillStyle = ink; x.fillText(s, cx, cy); }
export function picture(c, o = {}) { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return Object.assign(t, o); }
