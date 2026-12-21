// Building kit: geometry. Turns a recipe (recipe.js) into faces for the facade shader: walls in zones
// (plinth, body, timber upper storey, gable), roofs as thick slabs (gable, half-hip, hip, shed, flat, crow-
// stepped gables), and the parts that change a building's outline: wings, balconies and galleries, dormers,
// chimneys, lean-tos, garages, outside stairs, génoise, bell towers, solar panels, sundials. Small things
// (canopies, steps, gutters, awnings) go to a second writer for the near detail mesh.
//
// Every face carries the attributes facade-material.js reads; nothing here draws a pattern itself.
import { bretonShop } from './shop-dressing.js';   // [Long Valley visual pass, 9 Dec]
import * as THREE from '../../../../../vendor/three.js';
import { S, W } from './presets.js';
import { F, FRAMES } from './facade-material.js';
import { bays } from './recipe.js';

// colours stay in sRGB here (the shader linearises them): no colour-space conversion
const SRGB = new Map();
const srgb = (hex) => { let c = SRGB.get(hex); if (!c) SRGB.set(hex, c = new THREE.Color().setStyle(hex, THREE.LinearSRGBColorSpace)); return c.clone(); };
const toU8 = (c) => [Math.round(Math.max(0, Math.min(1, c.r)) * 255), Math.round(Math.max(0, Math.min(1, c.g)) * 255), Math.round(Math.max(0, Math.min(1, c.b)) * 255)];
const FRAME_C = FRAMES.map((h) => new THREE.Color(h));
function frameIndex(hex) {
  const c = new THREE.Color(hex); let best = 0, bd = Infinity;
  FRAME_C.forEach((f, i) => { const d = (f.r - c.r) ** 2 + (f.g - c.g) ** 2 + (f.b - c.b) ** 2; if (d < bd) { bd = d; best = i; } });
  return best;
}

/** Indexed geometry with the kit's attributes, in growable typed arrays. */
export class Writer {
  constructor(cap = 4096) {
    this.n = 0; this.ni = 0; this._alloc(cap, cap * 2);
    this.signs = [];   // [osn pass 2] hanging shop signs recorded here (signs.js)
    this.shops = []; this.spots = [];   // [Long Valley visual pass] Breton shop fronts (shop-dressing.js) and their people
    this.chimneys = [];   // [Long Valley visual pass] chimney tops (x, y, z) for the smoke (effects/coast-life.js)
    this.st = { col: [200, 200, 200], code: 0, win: [0, 0, 0, 0], b: [0, 0], trim: [100, 100, 100, 0], acc: [230, 230, 230, 0], L: 1 };
  }
  _alloc(nv, ni) {
    const grow = (old, T, size) => { const a = new T(size); if (old) a.set(old.subarray(0, Math.min(old.length, size))); return a; };
    this.cap = nv; this.capI = ni;
    this.pos = grow(this.pos, Float32Array, nv * 3); this.nor = grow(this.nor, Int8Array, nv * 3); this.col = grow(this.col, Uint8Array, nv * 3);
    this.surf = grow(this.surf, Float32Array, nv * 4); this.win = grow(this.win, Float32Array, nv * 4); this.bb = grow(this.bb, Float32Array, nv * 2);
    this.trim = grow(this.trim, Uint8Array, nv * 4); this.acc = grow(this.acc, Uint8Array, nv * 4);
    this.idx = grow(this.idx, Uint32Array, ni);
  }
  _room(v, i) { if (this.n + v > this.cap || this.ni + i > this.capI) this._alloc(Math.max(this.cap * 2, this.n + v + 1024), Math.max(this.capI * 2, this.ni + i + 2048)); }
  /** Set the state the next faces take: { col, code, win, b, trim, acc }. */
  set(o) { const st = this.st; for (const k in o) st[k] = o[k]; return this; }
  vert(x, y, z, nx, ny, nz, u, v) {
    const i = this.n++, s = this.st;
    this.pos[i * 3] = x; this.pos[i * 3 + 1] = y; this.pos[i * 3 + 2] = z;
    this.nor[i * 3] = Math.round(nx * 127); this.nor[i * 3 + 1] = Math.round(ny * 127); this.nor[i * 3 + 2] = Math.round(nz * 127);
    this.col[i * 3] = s.col[0]; this.col[i * 3 + 1] = s.col[1]; this.col[i * 3 + 2] = s.col[2];
    const i4 = i * 4, wn = s.win, tr = s.trim, ac = s.acc;
    this.surf[i4] = u; this.surf[i4 + 1] = v; this.surf[i4 + 2] = s.L; this.surf[i4 + 3] = s.code;
    this.win[i4] = wn[0]; this.win[i4 + 1] = wn[1]; this.win[i4 + 2] = wn[2]; this.win[i4 + 3] = wn[3];
    this.bb[i * 2] = s.b[0]; this.bb[i * 2 + 1] = s.b[1];
    this.trim[i4] = tr[0]; this.trim[i4 + 1] = tr[1]; this.trim[i4 + 2] = tr[2]; this.trim[i4 + 3] = tr[3];
    this.acc[i4] = ac[0]; this.acc[i4 + 1] = ac[1]; this.acc[i4 + 2] = ac[2]; this.acc[i4 + 3] = ac[3];
    return i;
  }
  /** A planar polygon (convex, counter-clockwise from the outside), with (u, v) per point. */
  poly(P, UV) {
    if (P.length < 3) return;
    this._room(P.length, (P.length - 2) * 3);
    const [a, b, c] = [P[0], P[1], P[2]];
    let nx = (b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]), ny = (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]), nz = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
    // a degenerate first corner: use Newell's normal
    if (Math.hypot(nx, ny, nz) < 1e-6) { nx = ny = nz = 0; for (let i = 0; i < P.length; i++) { const p = P[i], q = P[(i + 1) % P.length]; nx += (p[1] - q[1]) * (p[2] + q[2]); ny += (p[2] - q[2]) * (p[0] + q[0]); nz += (p[0] - q[0]) * (p[1] + q[1]); } }
    const L = Math.hypot(nx, ny, nz) || 1; nx /= L; ny /= L; nz /= L;
    const first = this.n;
    for (let i = 0; i < P.length; i++) this.vert(P[i][0], P[i][1], P[i][2], nx, ny, nz, UV[i][0], UV[i][1]);
    for (let i = 1; i < P.length - 1; i++) { this.idx[this.ni++] = first; this.idx[this.ni++] = first + i; this.idx[this.ni++] = first + i + 1; }
  }
  /** A vertical wall from p to q (left → right seen from outside), y0 → y1; u from u0, v measured from vRef. */
  wall(p, q, y0, y1, u0 = 0, vRef = y0) {
    const len = Math.hypot(q[0] - p[0], q[1] - p[1]);
    if (len < .01 || y1 - y0 < .01) return;
    this.poly([[p[0], y0, p[1]], [q[0], y0, q[1]], [q[0], y1, q[1]], [p[0], y1, p[1]]],
      [[u0, y0 - vRef], [u0 + len, y0 - vRef], [u0 + len, y1 - vRef], [u0, y1 - vRef]]);
  }
  /** A box in a frame f (centre, axes): a along u, b along v, from y0 to y1; bottom face left off unless asked. */
  box(f, a0, a1, b0, b1, y0, y1, opts = {}) {
    const P = (a, b) => [f.cx + f.ux * a + f.vx * b, f.cz + f.uz * a + f.vz * b];
    const k = [P(a0, b0), P(a1, b0), P(a1, b1), P(a0, b1)];
    // walls, each left → right seen from outside (the corners run counter-clockwise seen from above when
    // the frame is right-handed; check against the centre to be sure)
    const cx = (k[0][0] + k[2][0]) / 2, cz = (k[0][1] + k[2][1]) / 2;
    for (let i = 0; i < 4; i++) {
      let p = k[i], q = k[(i + 1) % 4];
      if (!outward(p, q, cx, cz)) [p, q] = [q, p];
      if (opts.sides && !opts.sides[i]) continue;
      if (opts.sideState) this.set(opts.sideState(i));
      this.set({ L: Math.hypot(q[0] - p[0], q[1] - p[1]) });
      this.wall(p, q, y0, y1, 0, opts.vRef ?? y0);
    }
    if (opts.topState) this.set(opts.topState);
    if (opts.top !== false) {
      const T = [k[0], k[1], k[2], k[3]].map((p) => [p[0], y1, p[1]]);
      if (!ccwUp(T)) T.reverse();
      this.set({ L: Math.abs(a1 - a0) });
      this.poly(T, T.map((p) => [(p[0] - f.cx) * f.ux + (p[2] - f.cz) * f.uz, (p[0] - f.cx) * f.vx + (p[2] - f.cz) * f.vz]));
    }
    if (opts.bottom) {
      const B = [k[0], k[1], k[2], k[3]].map((p) => [p[0], y0, p[1]]);
      if (ccwUp(B)) B.reverse();
      this.poly(B, B.map(() => [0, 0]));
    }
  }
  geometry() {
    const g = new THREE.BufferGeometry(), n = this.n;
    g.setAttribute('position', new THREE.BufferAttribute(this.pos.slice(0, n * 3), 3));
    g.setAttribute('normal', new THREE.BufferAttribute(this.nor.slice(0, n * 3), 3, true));
    g.setAttribute('color', new THREE.BufferAttribute(this.col.slice(0, n * 3), 3, true));
    g.setAttribute('aSurf', new THREE.BufferAttribute(this.surf.slice(0, n * 4), 4));
    g.setAttribute('aWin', new THREE.BufferAttribute(this.win.slice(0, n * 4), 4));
    g.setAttribute('aB', new THREE.BufferAttribute(this.bb.slice(0, n * 2), 2));
    g.setAttribute('aTrim', new THREE.BufferAttribute(this.trim.slice(0, n * 4), 4, true));
    g.setAttribute('aAcc', new THREE.BufferAttribute(this.acc.slice(0, n * 4), 4, true));
    g.setIndex(new THREE.BufferAttribute(this.idx.slice(0, this.ni), 1));
    g.computeBoundingSphere(); g.computeBoundingBox();
    return g;
  }
  get triangles() { return this.ni / 3; }
}

/** A writer that keeps nothing (to build only the main or only the detail half of a building). */
export class NullWriter {
  constructor() { this.n = 0; this.ni = 0; this.st = {}; }
  set() { return this; } vert() { return 0; } poly() {} wall() {} box() {}
  get triangles() { return 0; }
}

/** Is p → q (seen from outside) running left to right, i.e. its outward normal points away from (cx, cz)? */
function outward(p, q, cx, cz) {
  const tx = q[0] - p[0], tz = q[1] - p[1];
  const nx = -tz, nz = tx;   // outward normal of a wall running along t (see facade-material.js)
  return nx * ((p[0] + q[0]) / 2 - cx) + nz * ((p[1] + q[1]) / 2 - cz) > 0;
}
/** Does a horizontal polygon (x, y, z points) face up when wound this way? */
function ccwUp(P) { let s = 0; for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length]; s += a[0] * b[2] - b[0] * a[2]; } return s < 0; }

/**
 * [route polish 4] aWin.z for a wall that knows its ground (R.fit): the ground floor's level and the ground at the wall's two ends, all over its foot
 * `lo`, packed in one number (negative: packed; facade-material.js bkDecode): 5 cm, 25 cm and 25 cm steps. The shader then
 * leaves out each window, door and shop the ground would cut. The middle counts too: a bump there lifts both ends.
 */
function groundOf(R, L, p, q, gv, lo) {
  if (!R.fit) return gv - lo;
  const n = outN(p, q), at = (t) => { const x = p[0] + (q[0] - p[0]) * t, z = p[1] + (q[1] - p[1]) * t; return Math.max(L.heightAt(x + n[0] * .4, z + n[1] * .4), L.heightAt(x + n[0] * 1.6, z + n[1] * 1.6)) - lo; };
  let a = at(0), b = at(1); const a0 = a, b0 = b; for (const t of [.25, .5, .75]) { const over = at(t) - (a + (b - a) * t); if (over > 0) { a += over; b += over; } }
  if (a - a0 > 1.2) { a = a0 + 1.2; b = b0 + 1.2; }   // ([route QC, 21 Dec] a bump along a long wall lifted its whole ground line over every window — Sydney km 8.3's 100 m blank wall: a bump hides the windows behind it by itself)
  const qz = (v) => Math.max(0, Math.min(127, Math.round(v * 4)));
  return -(1 + Math.max(0, Math.min(511, Math.round((gv - lo) * 20))) + 512 * qz(a) + 65536 * qz(b));
}
const outN = (p, q) => { const l = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1; return [-(q[1] - p[1]) / l, (q[0] - p[0]) / l]; };
const DOOR_ONLY = 16384;   // (F: no window on this wall, a door at most)

// -------------------------------------------------------------------------------------------------
/**
 * Build one building into `w` (main) and `d` (near detail). `L` is the landscape (heightAt). Returns the
 * building's world box and where its door is (for the dressing).
 */
export function assemble(R, w, d, L) {
  const style = R.style, sc = R.scheme;
  // colours: the scheme, jittered a little per building, and greyed by weather
  const wall = srgb(sc.wall); wall.offsetHSL(((R.seed * 31.7) % 1 - .5) * .03, ((R.seed * 17.3) % 1 - .5) * .1, ((R.seed * 11.9) % 1 - .5) * .1);
  const stone = srgb(style.stone || '#b3ab9c').offsetHSL(0, 0, ((R.seed * 5.3) % 1 - .5) * .08);
  const wood = srgb(R.woods ? R.woods[R.age > .5 ? 1 : 0] : R.age > .5 ? '#7d6a58' : '#8a5a36').offsetHSL(0, 0, ((R.seed * 7.1) % 1 - .5) * .1);
  const roofC = srgb(R.roofColor).offsetHSL(0, ((R.seed * 3.7) % 1 - .5) * .06, ((R.seed * 23.1) % 1 - .5) * .08);
  const trim = toU8(srgb(sc.trim)), acc = toU8(srgb(sc.accent || '#ece6da'));
  const st = {
    trim: [...trim, frameIndex(sc.frame || '#efebe2')], acc: [...acc, 0], b: [R.seed, R.wear],
  };
  const C = (c) => toU8(c);
  // painted siding (lap, shingles) takes the scheme's wall colour; bare boards and logs are wood
  const codeColor = (code) => code === S.RUBBLE || code === S.ASHLAR ? stone : code === S.BOARDS || code === S.LOGS ? wood
    : code === S.METAL ? srgb('#8f9294') : code === S.CONCRETE ? srgb('#bdb8ae') : wall;
  w.set({ ...st }); d.set({ ...st });

  if (!R.rects.length) return outlineBuilding(R, w, L, wall, roofC, st);

  const main = R.rects[0];
  // the ground: the wall foot below the lowest corner, the ground floor at the door side
  const corner = (r, a, b) => [r.cx + r.ux * a + r.vx * b, r.cz + r.uz * a + r.vz * b];
  let lo = Infinity, hi = -Infinity;
  for (const r of R.rects) for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1], [0, 0]]) { const p = corner(r, a * r.hu, b * r.hv); const h = L.heightAt(p[0], p[1]); lo = Math.min(lo, h); hi = Math.max(hi, h); }
  const fm = frontMid(main, R.front);
  const gFront = L.heightAt(fm[0], fm[1]);
  lo -= .4;
  let gv = Math.min(hi + .15, Math.max(lo + .55, gFront + .15));
  if (R.sill != null && R.sill > gv) gv = R.sill;   // [kerbrume review, 7 Dec] the ground floor at the sidewalk's top (graph/kit-adapter.js walkSill)
  const knee = ['block', 'works', 'church', 'chapel', 'shed'].includes(R.archetype) ? .2 : .5;
  const top = gv + R.floors * R.floorH + knee;
  const ctx = { R, w, d, L, lo, gv, top, wall, stone, wood, roofC, st, C, codeColor, main, corner };

  for (const r of R.rects) { r.wk = r.hv * .38; r.halfHipOk = r.wk - R.rake > .45 && r.hu > r.hv * .8; }
  if (R.archetype === 'tent') { tent(ctx); return { lo, gv, top }; }
  R.rects.forEach((r, k) => body(ctx, r, k));
  R.rects.forEach((r, k) => roof(ctx, r, k));
  if (R.cornice) R.rects.forEach((r) => cornice(ctx, r));   // [osn-f]
  parts(ctx);
  return { lo, gv, top };
}

/**
 * [osn-f] A moulded cornice under the eaves and a belt course over the ground floor (town houses, Gründerzeit blocks):
 * two thin boxes round the block in the scheme's accent (stone or white). The belt only near the ride.
 */
function cornice(ctx, r) {
  const { R, w, top, gv, C } = ctx;
  const f = { cx: r.cx, cz: r.cz, ux: r.ux, uz: r.uz, vx: r.vx, vz: r.vz }, acc = srgb(R.scheme.accent || '#ece6da');
  const ends = R.party || [false, false, false, false], o = .2;
  // (not out over a neighbour's wall: a party end stops flush)
  const a0 = -r.hu - (ends[3] ? 0 : o), a1 = r.hu + (ends[1] ? 0 : o), b0 = -r.hv - (ends[0] ? 0 : o), b1 = r.hv + (ends[2] ? 0 : o);
  w.set({ code: S.RENDER, col: C(acc), win: [0, 0, 0, 0], L: 2 * r.hu });
  w.box(f, a0, a1, b0, b1, top - .42, top - .02, { bottom: true });
  if (R.full && R.floors >= 3) w.box(f, a0 + o * .5, a1 - o * .5, b0 + o * .5, b1 - o * .5, gv + R.floorH - .08, gv + R.floorH + .12, { bottom: true });
}

/** The middle of wall i of a rect, a little outside. */
function frontMid(r, i, out = .3) {
  const [a, b] = [[0, -r.hv - out], [r.hu + out, 0], [0, r.hv + out], [-r.hu - out, 0]][i];
  return [r.cx + r.ux * a + r.vx * b, r.cz + r.uz * a + r.vz * b];
}

/** [colombia 2] Which windows a wall p → q may have: none on one under 2.7 m or with the ground over its first storey; none on the ground floor where the ground outside is over the sills. */
function tidyWall(L, p, q, len, gv, fh, floors = 1) {
  if (len < 2.7) return { none: true };
  const nx = (q[1] - p[1]) / len * .5, nz = -(q[0] - p[0]) / len * .5; let g = -Infinity;
  for (const t of [.06, .35, .65, .94]) for (const s of [-1, 1]) g = Math.max(g, L.heightAt(p[0] + (q[0] - p[0]) * t + nx * s, p[1] + (q[1] - p[1]) * t + nz * s));
  return { none: g > gv + fh * Math.max(1, floors - 1) + .5, noGround: g > gv + .55 };   // ([route QC, 21 Dec] a bank over the ground floor only: the storeys above keep their windows — Sydney km 8.3's long blank wall)
}

/** The walls of rect r (k = 0: the main block). */
function body(ctx, r, k) {
  const { R, w, L, lo, gv, top, C, codeColor, corner } = ctx;
  const K = [corner(r, -r.hu, -r.hv), corner(r, r.hu, -r.hv), corner(r, r.hu, r.hv), corner(r, -r.hu, r.hv)];
  const set = R.windows, fh = R.floorH;
  const gableEnds = !['flat', 'hip', 'mansard'].includes(R.form);
  for (let i = 0; i < 4; i++) {
    let p = K[i], q = K[(i + 1) % 4];
    if (!outward(p, q, r.cx, r.cz)) [p, q] = [q, p];
    const len = Math.hypot(q[0] - p[0], q[1] - p[1]);
    const isFront = k === 0 && i === R.front;
    const isBack = k === 0 && i === (R.front + 2) % 4;
    // a farmhouse's long walls are cut into the house end and the barn end
    const segs = wallSegments(R, r, k, i, p, q, corner);
    const endIsBarn = k === 0 && R.barnEnd && i % 2 === 1 && ((i === 1) === (R.barnEnd > 0));
    for (const sg of segs) {
      const barn = sg.barn || endIsBarn;
      const sl = Math.hypot(sg.q[0] - sg.p[0], sg.q[1] - sg.p[1]);
      const ws = barn ? W.BARN : set;
      const bb = bays(sl, ws, ws === set ? R.bayM : 0, R.fit), gz = groundOf(R, ctx.L, sg.p, sg.q, gv, lo);
      // the door: the middle bay of the front (village houses: any bay), barns: the middle
      const doorBay = doorBayOf(R, bb.n, barn, isFront, i);
      let flags = 0;
      if (R.shutters && !barn) flags |= F.SHUTTERS;
      if (R.surrounds && !barn) flags |= F.SURROUNDS;
      if (R.quoins && !barn) flags |= F.QUOINS;
      if (R.flowerBoxes && !barn && (isFront || i % 2 === R.front % 2)) flags |= F.FLOWERS;
      if (R.shop && isFront && !barn) flags |= F.SHOP;
      if (barn) flags |= F.BARN;
      const toward = R.toRoad && (((sg.p[0] + sg.q[0]) / 2 - r.cx) * R.toRoad.x + ((sg.p[1] + sg.q[1]) / 2 - r.cz) * R.toRoad.z) > .25 * sl;   // ([route QC, 21 Dec] owner's list: "plain white blocks" — a side or back wall the rider faces keeps all its windows)
      if (R.archetype === 'works' && !isFront) flags |= F.SPARSE;   // ([route QC] works keep a few windows round the sides: no white boxes in the view, Lavaux km 9.3)
      if (!toward && (isBack && R.archetype !== 'block' || (!isFront && i % 2 === 1 && R.archetype !== 'chalet' && R.archetype !== 'block'))) flags |= F.SPARSE;   // ([visual review, 21 Dec] blocks keep every wall's windows: their sides and backs stand in the view as white boxes — Dalsnibba's start, Jaizkibel, Cartagena, Siena)
      if (R.ivy && (R.seed * 13.7 % 1) < .5 + (i === 2 ? .3 : 0) && i === Math.floor(R.seed * 4)) flags |= F.IVY;
      if ((R.plinth > 1 && R.archetype !== 'chalet') || R.archetype === 'mazot') flags |= F.NOGROUND;
      if (R.parts.stair && isFront && !barn) flags |= F.UPPERDOOR;
      if (R.lintels && !barn) flags |= F.LINTELS;
      if (isFront && R.style.geoTrim && R.full && !barn) flags |= F.SOLID;   // [osn pass 2] every window exists: the geometry trims (frontTrim) meet them
      const party = k === 0 && R.party?.[i];   // against a neighbour: a blank wall
      if (party) flags &= ~(F.QUOINS | F.IVY);
      if (R.fit && !bb.n) flags = (flags & ~(F.SOLID | F.SHOP)) | DOOR_ONLY;
      // [colombia 2, 17 Dec] style.tidyWindows (owner: windows cut by the ground or chopped at a building's edge): a wall too narrow for a whole window has none, and
      //  where the ground outside stands over the sills, that storey's are left out
      const tidy = R.style.tidyWindows && !R.fit && !barn ? tidyWall(ctx.L, sg.p, sg.q, sl, gv, fh, R.floors) : null;
      if (tidy?.noGround) flags |= F.NOGROUND;
      const winOn = !party && !(R.fit && !bb.n && (!isFront || sl < 1.6)) && R.archetype !== 'ruin' && !tidy?.none;
      const packed = ws + 16 * (R.parts.stair && isFront && !barn ? bb.n - 1 : doorBay) + 256 * flags;
      const win = winOn ? [fh, bb.w, gz, packed] : [0, 0, gv - lo, 0];
      w.set({ win, L: sl });
      // ([cdb polish 2, 12 Dec] review item 28) a party wall over a lower neighbour (recipe.js R.partyNb): windows from its eaves
      //  up — its roof hides those behind it — and the wall below blank as before
      const nb = party && R.partyNb?.[i] != null && R.partyNb[i] < R.floors && R.archetype !== 'ruin' ? gv + R.partyNb[i] * fh - .05 : null;
      const winUp = nb !== null ? [fh, bb.w, gz, ws + 16 * 15 + 256 * (flags | F.SPARSE)] : null;
      // zones up the wall: plinth, body, timber upper storeys
      const bodyCode = barn ? (R.barnWall === S.BOARDS ? S.RUBBLE : R.barnWall) : R.wall;
      const upperCode = barn ? (R.barnWall || S.BOARDS) : R.upper;
      const upperY = barn ? gv + fh : gv + (R.upperFrom || 1) * fh - .05;
      const gLow = R.fit ? Math.min(L.heightAt(...sg.p), L.heightAt(...sg.q)) : gv;
      const plinthY = R.plinth && !barn ? gv + R.plinth - .55 : R.fit && gv - gLow > .7 ? gv - .12 : lo;   // ([route polish 4] a stone base where the ground falls away)
      const zones = [];
      if (plinthY > lo + .05) zones.push([lo, Math.min(plinthY, top), R.archetype === 'mazot' || R.archetype === 'chalet' ? S.RUBBLE : S.RUBBLE]);
      const b0 = Math.max(lo, plinthY);
      if (upperCode && upperY < top - .3 && upperY > b0) { zones.push([b0, upperY, bodyCode]); zones.push([upperY, top, upperCode]); }
      else zones.push([b0, top, bodyCode]);
      for (const [y0, y1, code] of zones) {
        if (y1 - y0 < .02) continue;
        w.set({ code, col: C(codeColor(code)) });
        if (nb !== null && nb > y0 + .02 && nb < y1 - .02) {   // (split at the neighbour's eaves: blank below, windows above)
          w.wall(sg.p, sg.q, y0, nb, 0, lo); w.set({ win: winUp }); w.wall(sg.p, sg.q, nb, y1, 0, lo); w.set({ win });
          continue;
        }
        if (nb !== null && y0 >= nb - .02) { w.set({ win: winUp }); w.wall(sg.p, sg.q, y0, y1, 0, lo); w.set({ win }); continue; }
        w.wall(sg.p, sg.q, y0, y1, Math.hypot(sg.p[0] - p[0], sg.p[1] - p[1]) * 0, lo);
      }
      // génoise under the eaves of the long walls
      if (R.genoise && i % 2 === 0 && !barn) {
        const n = [-(sg.q[1] - sg.p[1]) / sl, (sg.q[0] - sg.p[0]) / sl];
        const o = .2, P2 = [sg.p[0] + n[0] * o, sg.p[1] + n[1] * o], Q2 = [sg.q[0] + n[0] * o, sg.q[1] + n[1] * o];
        w.set({ code: S.GENOISE, col: C(ctx.roofC), win: [0, 0, 0, 0], L: sl });
        w.wall(P2, Q2, top - .32, top + .02, 0, top - .32);
        w.poly([[sg.p[0], top - .32, sg.p[1]], [P2[0], top - .32, P2[1]], [Q2[0], top - .32, Q2[1]], [sg.q[0], top - .32, sg.q[1]]].reverse(), [[0, 0], [0, 0], [0, 0], [0, 0]]);
      }
    }
    // the gable triangle (or trapezoid under a half-hip) on the end walls
    if (i % 2 === 1 && gableEnds && R.form !== 'shed') gable(ctx, r, p, q, len, k, i);
    if (R.form === 'shed' && i % 2 === 1) {
      // a mono-pitch roof: the end walls rise from the low side (−v) to the high side (+v)
      const rise = 2 * r.hv * Math.tan(R.pitch);
      const hiSide = (pt) => ((pt[0] - r.cx) * r.vx + (pt[1] - r.cz) * r.vz) > 0;
      const code = R.gable ?? R.wall;
      w.set({ code, col: C(codeColor(code)), win: [0, 0, 0, 0], L: len });
      w.poly([[p[0], top, p[1]], [q[0], top, q[1]], [q[0], top + (hiSide(q) ? rise : 0), q[1]], [p[0], top + (hiSide(p) ? rise : 0), p[1]]].filter((pt, j) => j < 2 || pt[1] > top + .01),
        [[0, top - lo], [len, top - lo], [len, top - lo + (hiSide(q) ? rise : 0)], [0, top - lo + (hiSide(p) ? rise : 0)]].filter((uv, j) => j < 2 || uv[1] > top - lo + .01));
    }
  }
}


/** A wall of rect r cut into the house and barn ends (farmhouses' long walls), each left → right from outside. */
function wallSegments(R, r, k, i, p, q, corner) {
  if (!(k === 0 && R.barnEnd && i % 2 === 0)) return [{ p, q, barn: false }];
  const t = R.barnSplit;   // the house's share of the length
  const along = (s) => [p[0] + (q[0] - p[0]) * s, p[1] + (q[1] - p[1]) * s];
  const barnPt = corner(r, R.barnEnd * r.hu, 0);
  const pNearBarn = Math.hypot(p[0] - barnPt[0], p[1] - barnPt[1]) < Math.hypot(q[0] - barnPt[0], q[1] - barnPt[1]);
  const M = along(pNearBarn ? 1 - t : t);
  return pNearBarn ? [{ p, q: M, barn: true }, { p: M, q, barn: false }] : [{ p, q: M, barn: false }, { p: M, q, barn: true }];
}

/** Which bay of a wall segment has the door (15: none). */
function doorBayOf(R, n, barn, isFront, i) {
  if (barn) return Math.floor(n / 2);
  if (R.archetype === 'shed' && i === R.front) return Math.floor(n / 2);
  if (!isFront) return 15;
  if (R.shop) return Math.floor(n / 2);
  return R.archetype === 'village' ? Math.floor(R.seed * 97 % 1 * n) : Math.floor(n / 2);
}

/** The front wall of the main block, oriented, and its house segment. */
export function frontSegment(R) {
  const r = R.rects[0]; if (!r) return null;
  const corner = (rr, a, b) => [rr.cx + rr.ux * a + rr.vx * b, rr.cz + rr.uz * a + rr.vz * b];
  const K = [corner(r, -r.hu, -r.hv), corner(r, r.hu, -r.hv), corner(r, r.hu, r.hv), corner(r, -r.hu, r.hv)];
  const i = R.front;
  let p = K[i], q = K[(i + 1) % 4];
  if (!outward(p, q, r.cx, r.cz)) [p, q] = [q, p];
  const segs = wallSegments(R, r, 0, i, p, q, corner);
  const sg = segs.find((x) => !x.barn) || segs[0];
  const len = Math.hypot(sg.q[0] - sg.p[0], sg.q[1] - sg.p[1]);
  const t = [(sg.q[0] - sg.p[0]) / len, (sg.q[1] - sg.p[1]) / len];
  return { p: sg.p, q: sg.q, len, t, n: [-t[1], t[0]], bays: bays(len, R.windows, R.bayM, R.fit) };
}

function gable(ctx, r, p, q, len, k, i) {
  const { R, w, lo, top, C, codeColor } = ctx;
  const tan = Math.tan(R.pitch);
  const rise = r.hv * tan;
  const code = (k === 0 && R.barnEnd && ((i === 1) === (R.barnEnd > 0))) ? (R.barnWall || S.BOARDS) : R.gable ?? R.upper ?? R.wall;
  const barnEnd = code === R.barnWall && R.barnEnd && k === 0;
  const flags = F.GABLE | (barnEnd || R.archetype === 'barn' ? F.BARN : 0) | (R.shutters ? F.SHUTTERS : 0);
  const ws = barnEnd || R.archetype === 'barn' || R.archetype === 'shed' ? W.BARN : R.archetype === 'church' ? W.CHURCH : W.FARM;
  // ([cdb polish 2] a party gable over a neighbour a storey or more lower stands clear of its roof: its attic window, as any end's)
  const blank = k === 0 && R.party?.[i] && !(R.partyNb?.[i] != null && R.partyNb[i] + 1 <= R.floors);
  w.set({ code, col: C(codeColor(code)), win: [0, 0, top - lo, ws + 16 * 15 + 256 * (rise > 2.2 && R.form !== 'stepped' && !blank ? flags : 0)], L: len });
  const mid = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2];
  if (R.form === 'halfHip' && r.halfHipOk) {
    const yk = top + (r.hv - r.wk) * tan;
    const ext = R.rake * tan;   // up to the hip's underside
    const f2 = Math.max(0, (r.wk - R.rake) / r.hv);
    const A2 = [p[0] + (mid[0] - p[0]) * (1 - f2), p[1] + (mid[1] - p[1]) * (1 - f2)], B2 = [q[0] + (mid[0] - q[0]) * (1 - f2), q[1] + (mid[1] - q[1]) * (1 - f2)];
    const u = (pt) => Math.hypot(pt[0] - p[0], pt[1] - p[1]);
    w.poly([[p[0], top, p[1]], [q[0], top, q[1]], [B2[0], yk + ext, B2[1]], [A2[0], yk + ext, A2[1]]], [[0, 0 + top - lo], [len, top - lo], [u(B2), yk + ext - lo], [u(A2), yk + ext - lo]]);
  } else if (R.form !== 'stepped' || k > 0) {
    w.poly([[p[0], top, p[1]], [q[0], top, q[1]], [mid[0], top + rise, mid[1]]], [[0, top - lo], [len, top - lo], [len / 2, top + rise - lo]]);
  }
}

// -------------------------------------------------------------------------------------------------
/** A roof slab from top polygons: each { P: points, eave: [dx, dz] (along the eaves), y0 (eave height) }. */
function slab(ctx, polys, edges, th = .17, centre = null) {
  const { w, roofC, R, C } = ctx;
  const cen = centre || [ctx.main.cx, ctx.main.cz];
  w.set({ code: R.roof, col: C(roofC), win: [0, 0, 0, 0] });
  for (const pl of polys) {
    const s = Math.sin(R.pitch) || 1;
    const uv = pl.P.map((pt) => [pt[0] * pl.eave[0] + pt[2] * pl.eave[1], pl.flat ? pt[0] * pl.eave[1] - pt[2] * pl.eave[0] : (pt[1] - pl.y0) / s + .5]);
    let mn = Infinity; for (const t of uv) mn = Math.min(mn, t[0]); for (const t of uv) t[0] -= mn;
    w.set({ L: 10 });
    w.poly(pl.P, uv);
  }
  // the underside (soffit) and the edges (fascia boards): near the ride only (far off the slab reads the same)
  if (!R.full) return;
  const soff = ctx.wood.clone().multiplyScalar(.75);
  w.set({ code: S.SOFFIT, col: C(soff) });
  for (const pl of polys) {
    const B = pl.P.map((pt) => [pt[0], pt[1] - th, pt[2]]).reverse();
    w.poly(B, B.map((pt) => [pt[0] * pl.eave[0] + pt[2] * pl.eave[1], pt[0] * pl.eave[1] - pt[2] * pl.eave[0]]));
  }
  const fascia = R.archetype === 'chalet' || R.style.eaveM > .7 ? ctx.wood : ctx.roofC.clone().lerp(ctx.wall, .5).multiplyScalar(.85);
  w.set({ code: S.WOOD, col: C(fascia) });
  for (const [a, b] of edges) {
    const len = Math.hypot(b[0] - a[0], b[2] - a[2]);
    w.set({ L: len });
    const Q = [[a[0], a[1] - th, a[2]], [b[0], b[1] - th, b[2]], [b[0], b[1], b[2]], [a[0], a[1], a[2]]];
    const n = crossN([Q[0], Q[1], Q[2]]);
    if (n[0] * ((a[0] + b[0]) / 2 - cen[0]) + n[2] * ((a[2] + b[2]) / 2 - cen[1]) < 0) Q.reverse();
    w.poly(Q, [[0, 0], [len, 0], [len, th], [0, th]]);
  }
}

function roof(ctx, r, k) {
  const { R, top, corner } = ctx;
  const tan = Math.tan(R.pitch);
  const e = k === 0 ? R.eave : R.eave * .8, rk = R.rake;
  const P3 = (a, b, y) => { const p = corner(r, a, b); return [p[0], y, p[1]]; };
  const yE = top - e * tan, yR = top + r.hv * tan;
  const eaveU = [r.ux, r.uz], eaveV = [r.vx, r.vz], back = [-r.ux, -r.uz];
  const cen = [r.cx, r.cz];
  let form = R.form;
  if (form === 'stepped' && k > 0) form = 'gable';
  if (form === 'halfHip' && !r.halfHipOk) form = 'gable';
  const go = (polys, edges) => { for (const s of polys) fixWinding(s); slab(ctx, polys, edges, .17, cen); };
  if (form === 'gable' || form === 'stepped') {
    const A = r.hu + (form === 'stepped' ? 0 : rk);
    const e0 = P3(-A, -r.hv - e, yE), e1 = P3(A, -r.hv - e, yE), e2 = P3(A, r.hv + e, yE), e3 = P3(-A, r.hv + e, yE), r0 = P3(-A, 0, yR), r1 = P3(A, 0, yR);
    go([{ P: [e0, e1, r1, r0], eave: eaveU, y0: yE }, { P: [e2, e3, r0, r1], eave: back, y0: yE }],
      [[e0, e1], [e2, e3], [e1, r1], [r0, e0], [e2, r1], [r0, e3]]);
    ridge(ctx, r0, r1);
    if (form === 'stepped') stepped(ctx, r, tan);
  } else if (form === 'halfHip') {
    const A = r.hu + rk, wk = r.wk, yk = top + (r.hv - wk) * tan, RU = A - wk;
    const e0 = P3(-A, -r.hv - e, yE), e1 = P3(A, -r.hv - e, yE), e2 = P3(A, r.hv + e, yE), e3 = P3(-A, r.hv + e, yE);
    const q0 = P3(-A, -wk, yk), q1 = P3(A, -wk, yk), q2 = P3(A, wk, yk), q3 = P3(-A, wk, yk), r0 = P3(-RU, 0, yR), r1 = P3(RU, 0, yR);
    go([{ P: [e0, e1, q1, r1, r0, q0], eave: eaveU, y0: yE }, { P: [e2, e3, q3, r0, r1, q2], eave: back, y0: yE },
      { P: [q3, q0, r0], eave: [-eaveV[0], -eaveV[1]], y0: yk }, { P: [q1, q2, r1], eave: eaveV, y0: yk }],
    [[e0, e1], [e2, e3], [e1, q1], [q0, e0], [e2, q2], [q3, e3], [q0, q3], [q1, q2]]);
    ridge(ctx, r0, r1);
  } else if (form === 'hip') {
    const RU = Math.max(0, r.hu - r.hv), A = r.hu + e, B = r.hv + e;
    const e0 = P3(-A, -B, yE), e1 = P3(A, -B, yE), e2 = P3(A, B, yE), e3 = P3(-A, B, yE), r0 = P3(-RU, 0, yR), r1 = P3(RU, 0, yR);
    const pyramid = RU < .05;
    go([{ P: pyramid ? [e0, e1, r0] : [e0, e1, r1, r0], eave: eaveU, y0: yE }, { P: pyramid ? [e2, e3, r0] : [e2, e3, r0, r1], eave: back, y0: yE },
      { P: [e3, e0, r0], eave: [-eaveV[0], -eaveV[1]], y0: yE }, { P: [e1, e2, pyramid ? r0 : r1], eave: eaveV, y0: yE }],
    [[e0, e1], [e1, e2], [e2, e3], [e3, e0]]);
    if (!pyramid) ridge(ctx, r0, r1);
  } else if (form === 'mansard') {
    // [osn-f] a mansard (Gründerzeit blocks): steep lower slopes (~69°) up to a break, a low hip (20°) above it
    const m = mansardInset(r), hb = m * 2.6, e2 = Math.min(e, .35), tanU = Math.tan(20 * Math.PI / 180);
    const yB = top + hb, iu = r.hu - m, iv = r.hv - m, RU = Math.max(0, iu - iv), yR2 = yB + iv * tanU, y0 = top - .05;
    const o0 = P3(-r.hu - e2, -r.hv - e2, y0), o1 = P3(r.hu + e2, -r.hv - e2, y0), o2 = P3(r.hu + e2, r.hv + e2, y0), o3 = P3(-r.hu - e2, r.hv + e2, y0);
    const i0 = P3(-iu, -iv, yB), i1 = P3(iu, -iv, yB), i2 = P3(iu, iv, yB), i3 = P3(-iu, iv, yB), r0 = P3(-RU, 0, yR2), r1 = P3(RU, 0, yR2);
    const pyramid = RU < .05, eaveW = [-eaveV[0], -eaveV[1]];
    go([{ P: [o0, o1, i1, i0], eave: eaveU, y0 }, { P: [o2, o3, i3, i2], eave: back, y0 }, { P: [o3, o0, i0, i3], eave: eaveW, y0 }, { P: [o1, o2, i2, i1], eave: eaveV, y0 },
      { P: pyramid ? [i0, i1, r0] : [i0, i1, r1, r0], eave: eaveU, y0: yB }, { P: pyramid ? [i2, i3, r0] : [i2, i3, r0, r1], eave: back, y0: yB },
      { P: [i3, i0, r0], eave: eaveW, y0: yB }, { P: [i1, i2, pyramid ? r0 : r1], eave: eaveV, y0: yB }],
    [[o0, o1], [o1, o2], [o2, o3], [o3, o0]]);
    if (!pyramid) ridge(ctx, r0, r1);
  } else if (form === 'shed') {
    const rise = 2 * r.hv * tan, A = r.hu + rk, y0 = top - e * tan, y1 = top + rise + .2 * tan;
    const a = P3(-A, -r.hv - e, y0), b = P3(A, -r.hv - e, y0), c = P3(A, r.hv + .2, y1), dd = P3(-A, r.hv + .2, y1);
    go([{ P: [a, b, c, dd], eave: eaveU, y0 }], [[a, b], [b, c], [c, dd], [dd, a]]);
  } else {
    flat(ctx, r, k);
  }
}

/** [osn-f] How far a mansard's steep lower slope runs in from the wall (its break). */
const mansardInset = (r) => Math.min(1.1, r.hv * .3);

/** Make a roof polygon face up (and outward). */
function fixWinding(s) {
  const P = s.P;
  let ny = 0; for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length]; ny += (a[2] - b[2]) * (a[0] + b[0]); }
  if (ny < 0) P.reverse();
}

function ridge(ctx, a, b) {
  const { d, R, roofC, C } = ctx;
  if ([S.R_SEAM, S.R_CORR, S.R_FLAT].includes(R.roof)) return;
  const f = { cx: (a[0] + b[0]) / 2, cz: (a[2] + b[2]) / 2 };
  const len = Math.hypot(b[0] - a[0], b[2] - a[2]); if (len < .3) return;
  f.ux = (b[0] - a[0]) / len; f.uz = (b[2] - a[2]) / len; f.vx = -f.uz; f.vz = f.ux;
  d.set({ code: R.roof === S.R_LAUZE ? S.R_LAUZE : S.PLAIN, col: C(roofC.clone().multiplyScalar(.8)), win: [0, 0, 0, 0] });
  d.box(f, -len / 2, len / 2, -.14, .14, a[1] - .05, a[1] + .11);
}

function flat(ctx, r, k = 0) {
  const { w, d, R, top, corner, C, wall } = ctx;
  const K = [corner(r, -r.hu, -r.hv), corner(r, r.hu, -r.hv), corner(r, r.hu, r.hv), corner(r, -r.hu, r.hv)].map((p) => [p[0], top, p[1]]);
  if (!ccwUp(K)) K.reverse();
  const pueblo = !!R.style.pueblo;
  w.set({ code: R.style.deck ? S.PLAIN : S.R_FLAT, col: C(srgb(pueblo ? '#9a7c62' : R.style.deck || '#8f8b84')), win: [0, 0, 0, 0], L: 2 * r.hu });
  w.poly(K, K.map((p) => [p[0], p[2]]));
  if (pueblo) { puebloRoof(ctx, r, k); return; }
  // parapet
  const f = { ...r };
  w.set({ code: R.wall, col: C(wall.clone().multiplyScalar(.95)), win: [0, 0, 0, 0] });
  for (const [a0, a1, b0, b1] of [[-r.hu, r.hu, -r.hv, -r.hv + .25], [-r.hu, r.hu, r.hv - .25, r.hv], [-r.hu, -r.hu + .25, -r.hv, r.hv], [r.hu - .25, r.hu, -r.hv, r.hv]])
    w.box(f, a0, a1, b0, b1, top - .05, top + .7);
  // a bracketed cornice along the front of a flat-roofed row house (Pittsburgh Italianate)
  if (k === 0 && (R.attached || R.lintels) && R.front % 2 === 0) {
    const s2 = R.front === 0 ? -1 : 1, trimC = srgb(R.scheme.trim);
    w.set({ code: S.WOOD, col: C(trimC.clone().lerp(srgb('#e8e2d4'), R.seed > .5 ? .6 : 0)) });
    w.box(f, -r.hu - .05, r.hu + .05, Math.min(s2 * r.hv, s2 * (r.hv + .5)), Math.max(s2 * r.hv, s2 * (r.hv + .5)), top - .15, top + .55, { bottom: true });
    w.set({ code: S.PLAIN, col: C(trimC.clone().multiplyScalar(.8)) });
    for (let a = -r.hu + .4; a < r.hu - .2; a += 1.1) w.box(f, a - .08, a + .08, Math.min(s2 * r.hv, s2 * (r.hv + .4)), Math.max(s2 * r.hv, s2 * (r.hv + .4)), top - .55, top - .15, { bottom: true });
  }
  // rooftop: a plant box or two on the big ones
  if (r.hu * r.hv > 60 && !R.style.roofTanks) { d.set({ code: S.METAL, col: C(srgb('#9a9c9e')) }); d.box(f, -r.hu * .3, -r.hu * .3 + 1.6, -.8, .8, top, top + 1.2); }
  if (k === 0) selfBuiltRoof(ctx, r, f);
}

/**
 * [km18, 12 Dec] The flat roof of a self-built house (Cali's ladera barrios, and much of Latin America): the black
 * 1,000-litre water tank on its stand (style.roofTanks), the corner columns left standing for the next storey with the
 * rebar sticking out of them (style.rebar), and now and then the next storey begun — a course or two of bare brick
 * (style.unfinished). Shares of flat-roofed buildings; each picked from the building's seed.
 */
function selfBuiltRoof(ctx, r, f) {
  const { w, d, R, top, corner, C } = ctx, st = R.style;
  if (!st.roofTanks && !st.rebar && !st.unfinished) return;
  const h = (n) => h01(R.seed * 57.3 + n, R.seed * 13.1 + n * 3.7);
  const W0 = R.full ? w : d;
  if (h(1) < (st.roofTanks || 0) && r.hu > 1.6 && r.hv > 1.6) {
    // the tank (an octagon: two boxes, one turned 45°) on a little block stand, toward a back corner
    const a = (h(2) - .5) * (r.hu - 1.2), b = (h(3) < .5 ? -1 : 1) * (r.hv - 1.1), c = corner(r, a, b);
    const g = { ...r, cx: c[0], cz: c[1] }, t = { ...g, ux: (r.ux - r.vx) * Math.SQRT1_2, uz: (r.uz - r.vz) * Math.SQRT1_2, vx: (r.vx + r.ux) * Math.SQRT1_2, vz: (r.vz + r.uz) * Math.SQRT1_2 };
    const stand = R.floors >= 3 ? .2 : .55;
    W0.set({ code: S.CONCRETE, col: C(srgb('#a9a49a')), win: [0, 0, 0, 0] });
    W0.box(g, -.5, .5, -.5, .5, top, top + stand);
    W0.set({ code: S.PLAIN, col: C(srgb('#1f2226')) });
    W0.box(g, -.48, .48, -.2, .2, top + stand, top + stand + 1.05); W0.box(g, -.2, .2, -.48, .48, top + stand, top + stand + 1.05);
    W0.box(t, -.48, .48, -.2, .2, top + stand, top + stand + 1.05); W0.box(t, -.2, .2, -.48, .48, top + stand, top + stand + 1.05);
    W0.box(g, -.34, .34, -.34, .34, top + stand + 1.05, top + stand + 1.18, { bottom: true });
  }
  // ([km18 perf, 13 Dec] the columns and the begun courses go where the tank goes: the main mesh on a near (full) house,
  //  the near-detail mesh — drawn within detailReachM — on the rest; they had been in every house's main mesh to 9 km)
  const begun = h(4) < (st.unfinished || 0);
  if (h(5) < (st.rebar || 0) || begun) {
    // the corner columns (and one mid-wall on a long side), grey concrete, with the rebar standing out of each
    const cols = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
    if (r.hu > 4) cols.push([0, -1], [0, 1]);
    const colH = begun ? 1 + h(6) * 1.2 : .35 + h(6) * .5;
    for (const [sa, sb] of cols) {
      const c = corner(r, sa * (r.hu - .14), sb * (r.hv - .14)), g = { ...r, cx: c[0], cz: c[1] };
      W0.set({ code: S.CONCRETE, col: C(srgb('#b7b2a7')), win: [0, 0, 0, 0] });
      W0.box(g, -.14, .14, -.14, .14, top, top + .7 + colH);
      if (R.full) {
        w.set({ code: S.STEEL, col: C(srgb('#6a4a3a')) });
        for (const [ra, rb] of [[-.07, -.07], [.07, -.07], [.07, .07], [-.07, .07]]) w.box(g, ra - .012, ra + .012, rb - .012, rb + .012, top + .7 + colH, top + 1.45 + colH);
      }
    }
    if (begun) {
      // the next storey's first courses of bare hollow brick along the front and one side
      W0.set({ code: S.BRICK, col: C(srgb('#b4643f')), win: [0, 0, 0, 0] });
      const hh = .5 + h(7) * .9, sF = R.front === 0 ? -1 : R.front === 2 ? 1 : 0;
      if (sF) W0.box(f, -r.hu + .14, r.hu - .14, sF > 0 ? r.hv - .26 : -r.hv + .12, sF > 0 ? r.hv - .12 : -r.hv + .26, top + .7, top + .7 + hh);
      W0.box(f, r.hu - .26, r.hu - .12, -r.hv + .14, r.hv - .14, top + .7, top + .7 + hh * .7);
    }
  }
}

/**
 * A Pueblo Revival roof (Out West's adobe, user 26 Nov 2026): the walls carried up as a soft parapet, higher in a step
 * over the middle of the front; a row of vigas (round roof beams) out of the wall below it; two canales (wooden roof
 * spouts) through the parapet. The parapet in the wall's own adobe; vigas and canales in weathered wood.
 */
function puebloRoof(ctx, r, k) {
  const { w, d, R, top, C, wall } = ctx;
  const f = { ...r }, ph = .55 + ((R.seed * 13.1) % 1) * .3;
  w.set({ code: R.wall, col: C(wall.clone().multiplyScalar(.97)), win: [0, 0, 0, 0] });
  for (const [a0, a1, b0, b1] of [[-r.hu, r.hu, -r.hv, -r.hv + .3], [-r.hu, r.hu, r.hv - .3, r.hv], [-r.hu, -r.hu + .3, -r.hv, r.hv], [r.hu - .3, r.hu, -r.hv, r.hv]])
    w.box(f, a0, a1, b0, b1, top - .05, top + ph);
  // the stepped middle of the front parapet (the long side facing the street)
  if (k === 0) {
    const fb = R.front === 2 ? 1 : -1, sw = r.hu * (.28 + ((R.seed * 7.7) % 1) * .2);
    w.box(f, -sw, sw, Math.min(fb * r.hv, fb * (r.hv - .3)), Math.max(fb * r.hv, fb * (r.hv - .3)), top + ph - .05, top + ph + .38);
  }
  // vigas: round beam ends every 0.9 m along the two long walls, 0.45 m out, a little below the roof line
  const viga = srgb(R.age > .5 ? '#6f5a44' : '#8a6a4a');
  d.set({ code: S.WOOD, col: C(viga), win: [0, 0, 0, 0] });
  const y = top - .55;
  for (const sb of [-1, 1]) {
    for (let a = -r.hu + .6; a <= r.hu - .6; a += .9) {
      const b0 = sb < 0 ? -r.hv - .45 : r.hv, b1 = sb < 0 ? -r.hv : r.hv + .45;
      d.box(f, a - .1, a + .1, b0, b1, y, y + .2);
    }
  }
  // canales through the parapet at the two ends
  d.set({ code: S.WOOD, col: C(viga.clone().multiplyScalar(.85)) });
  for (const sa of [-1, 1]) {
    const a0 = sa < 0 ? -r.hu - .8 : r.hu - .1, a1 = sa < 0 ? -r.hu + .1 : r.hu + .8, bm = ((R.seed * 3.3) % 1 - .5) * r.hv;
    d.box(f, a0, a1, bm - .14, bm + .14, top + .02, top + .2);
  }
}

function stepped(ctx, r, tan) {
  const { w, R, top, C, codeColor, wall } = ctx;
  const n = Math.max(3, Math.round(r.hv / .75));
  const code = R.wall === S.RUBBLE ? S.RUBBLE : R.wall;
  for (const end of [-1, 1]) {
    const a = end * r.hu;
    for (let j = 0; j < n; j++) {
      // band from the wall edge inward: b from bo to bi on each side, plus the top one across the middle
      const bo = r.hv - j * r.hv / n, bi = r.hv - (j + 1) * r.hv / n;
      const y = top + (r.hv - bi) * tan + .35;
      for (const side of j === n - 1 ? [0] : [-1, 1]) {
        const b0 = side === 0 ? -bo : side * bi, b1 = side === 0 ? bo : side * bo;
        w.set({ code, col: C(codeColor(code)), win: [0, 0, 0, 0], topState: null });
        w.box(r, a - .22, a + .22, Math.min(b0, b1), Math.max(b0, b1), top - .2, y, { topState: { code: S.ASHLAR, col: C(ctx.stone.clone().lerp(wall, .2)) } });
        // [osn pass 2] the sandstone coping: a cap wider than the wall on every step, a little proud of it
        if (R.style.geoTrim) { w.set({ code: S.ASHLAR, col: C(ctx.stone.clone().multiplyScalar(1.04)), win: [0, 0, 0, 0], L: 1 }); w.box(r, a - .3, a + .3, Math.min(b0, b1) - (side > 0 ? .02 : .1), Math.max(b0, b1) + (side < 0 ? .02 : .1), y, y + .1); }
      }
    }
  }
}

/** A tent-shaped church (Notre-Dame des Neiges, Alpe d'Huez): a steep roof almost to the ground, rising along it. */
function tent(ctx) {
  const { w, gv, lo, main: r, C, corner } = ctx;
  const base = gv + .6, apex0 = base + r.hv * 2.2, apex1 = apex0 + 4;
  const P = (a, b, y) => { const c = corner(r, a, b); return [c[0], y, c[1]]; };
  const e0 = P(-r.hu, -r.hv - .8, base), e1 = P(r.hu, -r.hv - .8, base), e2 = P(r.hu, r.hv + .8, base), e3 = P(-r.hu, r.hv + .8, base);
  const r0 = P(-r.hu, 0, apex0), r1 = P(r.hu * .7, 0, apex1);
  const s0 = { P: [e0, e1, r1, r0], eave: [r.ux, r.uz], y0: base }, s1 = { P: [e2, e3, r0, r1], eave: [-r.ux, -r.uz], y0: base };
  fixWinding(s0); fixWinding(s1);
  ctx.R.roof = S.R_SEAM;
  slab(ctx, [s0, s1], [[e0, e1], [e2, e3]], .25, [r.cx, r.cz]);
  // the ends: tall glazed gables
  w.set({ code: S.GLASS, col: C(srgb('#c9c4b8')), win: [0, 0, 0, 0] });
  for (const [a, b, c2] of [[e3, e0, r0], [e1, e2, r1]]) { const t = [a, b, c2]; const n = crossN(t); const mid = [(a[0] + b[0] + c2[0]) / 3, (a[2] + b[2] + c2[2]) / 3]; if (n[0] * (mid[0] - r.cx) + n[2] * (mid[1] - r.cz) < 0) t.reverse(); w.set({ L: 2 * r.hv }); w.poly(t, [[0, 0], [2 * r.hv, 0], [r.hv, apex0 - base]]); }
  w.set({ code: S.CONCRETE, col: C(srgb('#bdb8ae')) });
  w.box(r, -r.hu, r.hu, -r.hv - .8, r.hv + .8, lo, base + .05, { top: false });
}

// -------------------------------------------------------------------------------------------------
function parts(ctx) {
  const { R, w, d, gv, top, lo, main: r, C, corner, L } = ctx;
  const P = R.parts, tan = Math.tan(R.pitch), fh = R.floorH;
  const frame = r;
  // the long side's outward sign for wall i (0: −v, 2: +v) and end sign (1: +u, 3: −u)
  const sideSign = (i) => (i === 0 || i === 3 ? -1 : 1);

  // balconies: a slab and a balustrade along a wall, on the upper floors
  if (P.balcony) {
    const i = P.balcony.side, s = sideSign(i);
    const along = i % 2 === 0 ? r.hu : r.hv, out = i % 2 === 0 ? r.hv : r.hu;
    const span = P.balcony.full ? along - .15 : Math.min(along - .2, Math.max(1.6, along * .55));
    const depth = R.archetype === 'block' ? 1.35 : 1.15;
    const floors = R.archetype === 'block' ? range(1, R.floors) : range(Math.max(1, R.upperFrom || 1), Math.min(R.floors, 3));
    const metal = R.archetype === 'block' && R.seed > .5;
    const rail = metal ? srgb('#d9d6cf') : ctx.wood;
    // a box from a0..a1 along the wall and b0..b1 out from the wall's line (both in the wall's own terms)
    const band = (a0, a1, b0, b1, y0, y1) => {
      const B0 = Math.min(s * b0, s * b1), B1 = Math.max(s * b0, s * b1);
      if (i % 2 === 0) w.box(frame, a0, a1, B0, B1, y0, y1, { bottom: true }); else w.box(frame, B0, B1, a0, a1, y0, y1, { bottom: true });
    };
    // ([km18, 12 Dec] balconyStyle "concrete": a cast slab, and a parapet in the wall's own colour or a black iron rail —
    //  the self-built houses of Cali's barrios, not the Alps' wooden balconies)
    const conc = R.style.balconyStyle === 'concrete' || R.style.balconyStyle === 'iron', iron = conc && (R.style.balconyStyle === 'iron' || R.seed * 7.3 % 1 < .5);   // ([france] 'iron': always the black rail)
    for (const fl of floors) {
      const y = gv + fl * fh - .12;
      w.set({ code: conc ? S.CONCRETE : S.WOOD, col: C(conc ? srgb('#bdb8ae') : metal ? srgb('#c8c3b8') : ctx.wood.clone().multiplyScalar(.9)), win: [0, 0, 0, 0] });
      band(-span, span, out, out + depth, y, y + .14);
      if (conc) w.set({ code: iron ? S.RAILING : R.wall, col: C(iron ? srgb('#2a2c2e') : ctx.wall.clone().multiplyScalar(.97)) });
      else w.set({ code: metal ? S.PLAIN : S.BALUSTER, col: C(rail) });
      band(-span, span, out + depth - .06, out + depth, y + .14, y + 1.08);
      band(-span, -span + .06, out, out + depth - .06, y + .14, y + 1.08);
      band(span - .06, span, out, out + depth - .06, y + .14, y + 1.08);
    }
  }
  // a gallery under the eaves at a gable end
  if (P.gallery && R.form !== 'flat' && R.form !== 'hip') {
    const i = P.gallery.end, s = sideSign(i), y = top - .15, out = r.hu, depth = .95, span = r.hv * .8;
    w.set({ code: S.WOOD, col: C(ctx.wood) });
    w.box(frame, Math.min(s * out, s * (out + depth)), Math.max(s * out, s * (out + depth)), -span, span, y, y + .12, { bottom: true });
    w.set({ code: S.BALUSTER, col: C(ctx.wood) });
    w.box(frame, Math.min(s * (out + depth - .06), s * (out + depth)), Math.max(s * (out + depth - .06), s * (out + depth)), -span, span, y + .12, y + 1.05, { bottom: true });
  }
  // dormers on the front (or first long) slope
  if (P.dormers && ['gable', 'halfHip', 'stepped'].includes(R.form)) {
    const side = R.front % 2 === 0 ? sideSign(R.front) : -1;
    const n = P.dormers, wD = R.archetype === 'village' ? 1.1 : 1.35, hD = 1.45;
    for (let k = 0; k < n; k++) {
      const a = -r.hu + (k + .5) * (2 * r.hu / n) * .8 + r.hu * .1;
      const bIn = r.hv - .7;                 // its front, set back from the wall
      const yb = top + .7 * tan - .05;       // the roof there
      const yt = yb + hD;
      const back = (hD + .3) / tan;
      const code = R.gable ?? R.wall;
      w.set({ code, col: C(ctx.codeColor(code)), win: [0, 0, 0, W.FARM + 16 * 15 + 256 * (F.GABLE | (R.shutters ? F.SHUTTERS : 0))], L: wD });
      // front wall (single window) and the two cheeks
      const pa = corner(r, a - wD / 2, side * bIn), pb = corner(r, a + wD / 2, side * bIn);
      let p = pa, q = pb; if (!outward(p, q, r.cx, r.cz)) [p, q] = [q, p];
      w.set({ win: [0, 0, yb + .05 - (yb - .5), W.FARM + 16 * 15 + 256 * (F.GABLE)] });
      w.wall(p, q, yb, yt, 0, yb - .5);
      w.set({ win: [0, 0, 0, 0] });
      for (const ae of [a - wD / 2, a + wD / 2]) {
        const f0 = corner(r, ae, side * bIn), f1 = corner(r, ae, side * (bIn - back));
        const tri = [[f0[0], yb, f0[1]], [f0[0], yt, f0[1]], [f1[0], yt, f1[1]]];
        // face it outward along u
        const nx = (ae - a) * r.ux, nz = (ae - a) * r.uz;
        const cr = crossN(tri);
        if (cr[0] * nx + cr[2] * nz < 0) tri.reverse();
        w.set({ L: back });
        w.poly(tri, [[0, 0], [0, hD], [back, hD]]);
      }
      // its little gable roof
      const pd = .7, rise = (wD / 2 + .15) * Math.tan(pd), yr = yt + rise;
      const fr = side * (bIn + .2), bk = side * (bIn - back - rise / tan);
      const D = (aa, bb, y) => { const c = corner(r, aa, bb); return [c[0], y, c[1]]; };
      const xl = a - (wD / 2 + .15), xr = a + (wD / 2 + .15);
      const fl = D(xl, fr, yt - .05), bl = D(xl, bk, yt - .05), fm = D(a, fr, yr), bm = D(a, bk, yr), frr = D(xr, fr, yt - .05), brr = D(xr, bk, yt - .05);
      const s0 = { P: [fl, bl, bm, fm], eave: [r.vx * side, r.vz * side], y0: yt }, s1 = { P: [frr, brr, bm, fm], eave: [r.vx * side, r.vz * side], y0: yt };
      fixWinding(s0); fixWinding(s1);
      slab(ctx, [s0, s1], [[fl, fm], [frr, fm], [fl, bl], [frr, brr]], .1, corner(r, a, side * (bIn - back / 2)));
      // its gable
      const g0 = corner(r, a - wD / 2, side * bIn), g1 = corner(r, a + wD / 2, side * bIn), gm = corner(r, a, side * bIn);
      const tri = [[g0[0], yt, g0[1]], [g1[0], yt, g1[1]], [gm[0], yr - .05, gm[1]]];
      const cr = crossN(tri); if (cr[0] * r.vx * side + cr[2] * r.vz * side < 0) tri.reverse();
      w.set({ code: R.gable ?? S.BOARDS, col: C(ctx.codeColor(R.gable ?? S.BOARDS)), win: [0, 0, 0, 0], L: wD });
      w.poly(tri, [[0, 0], [wD, 0], [wD / 2, rise]]);
    }
  }
  // chimneys (near the ride; far off they are a few pixels)
  if (P.chimneys && (R.full || R.style.chimneysAlways)) {   // ([Long Valley visual pass] chimneysAlways: the photo look's town styles, whose chimneys smoke)
    for (let k = 0; k < P.chimneys.n; k++) {
      const a = (k === 0 ? .45 : -.5) * r.hu * (R.seed > .5 ? 1 : -1), b = (R.seed * 7 % 1 - .5) * r.hv * .6;
      const yr = R.form === 'hip' || R.form === 'flat' ? top + 2.2 : R.form === 'mansard' ? top + mansardInset(r) * 2.6 + .6 : top + (r.hv - Math.abs(b)) * tan;
      if (P.chimneys.kind === 'pipe') {
        w.set({ code: S.STEEL, col: C(srgb('#5a5c5e')), win: [0, 0, 0, 0] });
        w.box({ ...r, cx: corner(r, a, b)[0], cz: corner(r, a, b)[1] }, -.09, .09, -.09, .09, yr - 1, yr + 1.1);
        w.box({ ...r, cx: corner(r, a, b)[0], cz: corner(r, a, b)[1] }, -.2, .2, -.2, .2, yr + 1.1, yr + 1.18, { bottom: true });
      } else {
        const code = P.chimneys.kind === 'stone' ? S.RUBBLE : S.RENDER;
        const c = corner(r, a, b), f = { ...r, cx: c[0], cz: c[1] };
        w.set({ code, col: C(code === S.RUBBLE ? ctx.stone : ctx.wall.clone().multiplyScalar(.95)), win: [0, 0, 0, 0] });
        w.box(f, -.3, .3, -.3, .3, yr - 1.5, yr + 1.0);
        w.set({ code: S.PLAIN, col: C(srgb('#77736d')) });
        w.box(f, -.38, .38, -.38, .38, yr + 1.0, yr + 1.1, { bottom: true });
        w.box(f, -.08, .08, -.3, .3, yr + 1.1, yr + 1.32);
        ctx.d?.chimneys?.push(c[0], yr + 1.3, c[1]);   // [Long Valley visual pass] (the smoke)
      }
    }
  }
  // solar panels on the slope that faces south (+z)
  if (P.solar && ['gable', 'halfHip', 'hip', 'stepped'].includes(R.form)) {
    const side = r.vz >= 0 ? 1 : -1;   // +v points south when vz > 0
    const len = Math.min(r.hu * 1.2, 6.5), b0 = r.hv * .2, b1 = r.hv * .85;
    const yA = top + (r.hv - b1) * tan, yB = top + (r.hv - b0) * tan;
    const off = .1 / Math.cos(R.pitch);
    const Q = [corner(r, -len / 2, side * b1), corner(r, len / 2, side * b1), corner(r, len / 2, side * b0), corner(r, -len / 2, side * b0)];
    const Pp = [[Q[0][0], yA + off, Q[0][1]], [Q[1][0], yA + off, Q[1][1]], [Q[2][0], yB + off, Q[2][1]], [Q[3][0], yB + off, Q[3][1]]];
    const s = { P: Pp }; fixWinding(s);
    w.set({ code: S.SOLAR, col: C(srgb('#202a40')), win: [0, 0, 0, 0], L: len });
    w.poly(s.P, s.P.map((p) => [p[0] * r.ux + p[2] * r.uz, p[1] / Math.sin(R.pitch)]));
  }
  // a front porch: a deck on posts across the front, a shed roof, a railing (Pittsburgh frame houses, US farmhouses)
  if (P.frontPorch) {
    const dp = doorPoint(R, gv);
    const fs = frontSegment(R);
    if (dp && fs) {
      const depth = P.frontPorch.depth, len = Math.min(fs.len - .3, Math.max(3.2, fs.len * .92));
      const mid = (fs.len - len) / 2;
      const f = { cx: fs.p[0] + fs.t[0] * (mid + len / 2), cz: fs.p[1] + fs.t[1] * (mid + len / 2), ux: fs.t[0], uz: fs.t[1], vx: fs.n[0], vz: fs.n[1] };
      const gnd = Math.min(L.heightAt(f.cx + f.vx * depth, f.cz + f.vz * depth), gv - .2);
      const deck = gv - .08, hl = len / 2;
      const woodC = srgb(R.scheme.accent || '#efebe2'), trimC = srgb(R.scheme.trim);
      // deck and its skirt (lattice look: boards), posts, railing, roof
      w.set({ code: S.WOOD, col: C(srgb('#8a7f72')), win: [0, 0, 0, 0] });
      w.box(f, -hl, hl, 0, depth, deck - .12, deck, { bottom: true });
      w.set({ code: S.BOARDS, col: C(trimC.clone().lerp(srgb('#5a5048'), .5)) });
      w.box(f, -hl, hl, depth - .06, depth, gnd - .2, deck - .12, { top: false });
      const roofY = gv + Math.min(2.85, R.floorH - .15);
      w.set({ code: S.PLAIN, col: C(woodC) });
      const posts = Math.max(2, Math.round(len / 2.6) + 1);
      for (let k = 0; k < posts; k++) { const a = -hl + .15 + k * (len - .3) / (posts - 1); w.box(f, a - .09, a + .09, depth - .25, depth - .07, deck, roofY); }
      w.set({ code: S.RAILING, col: C(woodC) });
      const doorU = (dp.x - f.cx) * f.ux + (dp.z - f.cz) * f.uz;
      for (const [a0, a1] of [[-hl + .1, doorU - .8], [doorU + .8, hl - .1]]) if (a1 - a0 > .5) w.box(f, a0, a1, depth - .2, depth - .14, deck, deck + .9, { bottom: false });
      if (P.frontPorch.roof) {
        const ov = .25, y0 = roofY + .05, y1 = roofY + .05 - (depth + ov) * .28;
        const pts = [[-hl - .1, .02, y0 + .2], [hl + .1, .02, y0 + .2], [hl + .1, depth + ov, y1], [-hl - .1, depth + ov, y1]].map(([a, b, y]) => [f.cx + f.ux * a + f.vx * b, y, f.cz + f.uz * a + f.vz * b]);
        const sl = { P: pts, eave: [f.ux, f.uz], y0: y1 };
        fixWinding(sl);
        slab(ctx, [sl], [[pts[2], pts[3]], [pts[1], pts[2]], [pts[3], pts[0]]], .14, [ctx.main.cx, ctx.main.cz]);
      }
      ctx.porch = { f, depth, gnd, deck };
    }
  }
  // lean-to or garage against an end wall
  for (const kind of ['leanTo', 'garage']) {
    const o = P[kind]; if (!o) continue;
    const s = sideSign(o.end), depth = kind === 'garage' ? 3.2 : 2.2 + (R.seed * 3.3 % 1) * 1.3;
    const half = kind === 'garage' ? Math.min(r.hv, 1.9) : Math.min(r.hv * .8, 3.2);
    const a0 = s * r.hu, a1 = s * (r.hu + depth);
    const g = Math.min(...[[a0, -half], [a1, -half], [a1, half], [a0, half]].map(([a, b]) => L.heightAt(...corner(r, a, b)))) - .3;
    const yIn = Math.max(gv + 2.9, g + 3), yOut = yIn - depth * .32;
    const code = kind === 'garage' ? R.wall : S.BOARDS;
    const f = r;
    w.set({ code, col: C(ctx.codeColor(code)), win: [0, 0, 0, 0] });
    // walls: two sides and the outer end (an open woodshed has no outer wall)
    const amin = Math.min(a0, a1), amax = Math.max(a0, a1);
    w.box(f, amin, amax, -half, half, g, yOut, { top: false, sides: [true, s > 0 ? !(o.open && kind === 'leanTo') : true, true, s < 0 ? !(o.open && kind === 'leanTo') : true] });
    // triangles up to the sloping roof on the two sides
    for (const b of [-half, half]) {
      const pIn = corner(r, a0, b), pOut = corner(r, a1, b);
      const tri = [[pIn[0], yOut, pIn[1]], [pOut[0], yOut, pOut[1]], [pIn[0], yIn, pIn[1]]];
      const cr = crossN(tri); if ((cr[0] * r.vx + cr[2] * r.vz) * b < 0) tri.reverse();
      w.set({ L: depth }); w.poly(tri, [[0, yOut - g], [depth, yOut - g], [0, yIn - g]]);
    }
    if (kind === 'garage') {
      const fs = R.front % 2 === 0 ? sideSign(R.front) : -1;
      const pa = corner(r, a0 + s * .4, fs * (half + .03)), pb = corner(r, a1 - s * .4, fs * (half + .03));
      let p = pa, q = pb; if (!outward(p, q, ...corner(r, (a0 + a1) / 2, 0))) [p, q] = [q, p];
      w.set({ code: S.GARAGE, col: C(srgb(R.scheme.trim).lerp(srgb('#d8d4cc'), .4)), L: depth - .8 });
      w.wall(p, q, g + .3, g + .3 + 2.2, 0, g + .3);
    }
    // the roof slab
    const ov = .3;
    const pts = [[a0, -half - ov, yIn], [a1 + s * ov, -half - ov, yOut - ov * .32], [a1 + s * ov, half + ov, yOut - ov * .32], [a0, half + ov, yIn]]
      .map(([a, b, y]) => { const c = corner(r, a, b); return [c[0], y, c[1]]; });
    const sl = { P: pts, eave: [r.vx, r.vz], y0: yOut }; fixWinding(sl);
    slab(ctx, [sl], [[pts[1], pts[2]], [pts[0], pts[1]], [pts[2], pts[3]]], .12);
    ctx.annex = { end: o.end, depth, half, open: o.open && kind === 'leanTo', kind };
  }
  // an outside stair up to the first floor along the front, to the upper door
  if (P.stair) {
    const dp = doorPoint(R, gv);
    const f = { cx: dp.x, cz: dp.z, ux: dp.t[0], uz: dp.t[1], vx: dp.n[0], vz: dp.n[1] };
    const steps = Math.round(fh / .2), run = .28, dir = -1;
    w.set({ code: S.RUBBLE, col: C(ctx.stone), win: [0, 0, 0, 0] });
    w.box(f, -.7, .7, 0, 1.2, lo + .3, gv + fh - .02);
    for (let k = 0; k < steps; k++) {
      const a = dir * (.7 + k * run), y = gv + fh - (k + 1) * (fh / steps);
      if (y < lo + .3) break;
      w.box(f, Math.min(a, a + dir * run), Math.max(a, a + dir * run), 0, 1.05, lo + .3, y);
    }
  }
  // a bell tower at one end of a church
  if (P.tower) {
    const s = sideSign(P.tower.end), sz = Math.min(2.8, r.hv * .62), a = s * (r.hu + sz * .55);
    const tt = top + 8 + (R.seed * 4);
    const f = { ...r, cx: corner(r, a, 0)[0], cz: corner(r, a, 0)[1] };
    w.set({ code: R.wall, col: C(ctx.wall.clone().multiplyScalar(.97)), win: [4.2, 2 * sz, tt - 3.6 - lo, W.CHURCH + 16 * 15], L: 2 * sz });
    w.box(f, -sz, sz, -sz, sz, lo, tt, { top: false, vRef: lo });
    const apex = [f.cx, tt + 7, f.cz];
    const q = [[-sz - .2, -sz - .2], [sz + .2, -sz - .2], [sz + .2, sz + .2], [-sz - .2, sz + .2]].map(([x, y]) => [f.cx + f.ux * x + f.vx * y, tt - .1, f.cz + f.uz * x + f.vz * y]);
    w.set({ code: R.roof === S.R_CANAL ? S.R_TILE : R.roof, col: C(ctx.roofC.clone().lerp(srgb('#55585c'), .5)), win: [0, 0, 0, 0] });
    for (let k = 0; k < 4; k++) { const tri = [q[k], q[(k + 1) % 4], apex]; const cr = crossN(tri); if (cr[1] < 0) tri.reverse(); w.poly(tri, [[0, 0], [2 * sz, 0], [sz, 7]]); }
  }
  // a painted sundial high on the front (or south) wall
  if (P.sundial) {
    const i = R.front, s = sideSign(i);
    const along = i % 2 === 0 ? r.hu : r.hv, out = (i % 2 === 0 ? r.hv : r.hu) + .04;
    const wS = 1.5, hS = 1.8, y0 = top - hS - .35;
    const c = R.seed * 9.1 % 1 > .5 ? .5 : -.5;   // between two windows
    const bw = bays(2 * along, R.windows, R.bayM, R.fit).w;
    const a = Math.round(c) * bw * .5 + (Math.floor(bays(2 * along, R.windows, R.bayM, R.fit).n / 2) % 2 ? bw * .5 : 0);
    const A = Math.max(-along + wS / 2 + .2, Math.min(along - wS / 2 - .2, a));
    const pa = i % 2 === 0 ? corner(r, A - wS / 2, s * out) : corner(r, s * out, A - wS / 2), pb = i % 2 === 0 ? corner(r, A + wS / 2, s * out) : corner(r, s * out, A + wS / 2);
    let p = pa, q = pb; if (!outward(p, q, r.cx, r.cz)) [p, q] = [q, p];
    w.set({ code: S.SUNDIAL, col: C(srgb('#efe6cf')), win: [hS, 0, 0, 0], L: wS });
    w.wall(p, q, y0, y0 + hS, 0, y0);
  }
  // near detail: a canopy over the door, gutters and downpipes
  door(ctx);
  if (R.full && !['flat', 'shed'].includes(R.form)) gutters(ctx);
  if (R.style.geoTrim && R.full) frontTrim(ctx);
}

/** The shader's window sets (facade-material.js bkWindows): half width and height, the sill's height above the floor. */
const WIN_GEO = { [W.SASH]: [.45, .72, .8], [W.FRENCH]: [.5, .7, .95], [W.FARM]: [.33, .42, 1], [W.CHALET]: [.6, .65, .85] };
const h01 = (a, b) => { const x = Math.sin(a * 12.9898 + b * 78.233 + 4.1414) * 43758.5453; return x - Math.floor(x); };

/**
 * [osn pass 2] Geometry trims on a town house's front, in the near detail: an architrave round each window (jambs and a head),
 * a projecting stone sill, a string course at the floor lines, a downpipe up the front's far end. The windows' glass keeps the
 * shader's 12 cm recess and sky reflection, so the stone and the shadows these cast read as the window's reveal.
 */
function frontTrim(ctx) {
  const { R, d, gv, top, C, stone, wall, lo } = ctx;
  if (['church', 'works', 'shed', 'ruin', 'chalet'].includes(R.archetype) || R.party?.[R.front]) return;
  const f = frontSegment(R); if (!f || f.len < 2 || !f.bays.n) return;
  const g = WIN_GEO[R.windows]; if (!g) return;
  const [hx, hy, y0] = g, fh = R.floorH, n = f.bays.n, bw = f.bays.w;
  const fr = { cx: f.p[0], cz: f.p[1], ux: f.t[0], uz: f.t[1], vx: f.n[0], vz: f.n[1] };
  const doorBay = R.parts.stair ? n - 1 : doorBayOf(R, n, false, true, R.front);
  const sill = stone.clone().multiplyScalar(1.06), frameC = srgb(R.scheme.accent || '#ece6da').lerp(wall, .25);
  const timberFrom = R.upper === S.TIMBER ? (R.upperFrom || 1) : 99;
  for (let fi = 0; fi < R.floors; fi++) {
    if (fi === 0 && (R.shop || R.plinth > 1)) continue;          // a shop's window and a raised ground floor are the shader's
    const yb = gv + fi * fh + y0, yt = yb + 2 * hy;
    if (yt + .3 > top) continue;
    for (let bi = 0; bi < n; bi++) {
      if (fi === 0 && bi === doorBay) continue;
      if (R.parts.stair && fi === 1 && bi === doorBay) continue;
      const uc = (bi + .5) * bw, k = h01(R.seed * 91.7 + bi, fi);
      const a0 = uc - hx, a1 = uc + hx;
      // the sill: a stone ledge with a drip below
      d.set({ code: S.ASHLAR, col: C(sill), win: [0, 0, 0, 0], L: 1 });
      d.box(fr, a0 - .11, a1 + .11, 0, .14, yb - .1, yb + .02);
      // the head: a lintel; jambs on most windows
      d.set({ code: S.ASHLAR, col: C(R.lintels || fi === 0 ? sill : frameC), win: [0, 0, 0, 0], L: 1 });
      d.box(fr, a0 - .13, a1 + .13, 0, .09, yt + .03, yt + .19);
      if (k < .8 || R.surrounds) {
        d.set({ code: S.ASHLAR, col: C(frameC), win: [0, 0, 0, 0], L: 1 });
        for (const [ja, jb] of [[a0 - .12, a0 - .04], [a1 + .04, a1 + .12]]) d.box(fr, ja, jb, 0, .05, yb - .02, yt + .03);
      }
    }
  }
  // string courses at the floor lines (not over timber, not under the cornice's own belt)
  if (R.seed * 7.7 % 1 < .7) for (let fi = 1; fi < R.floors; fi++) {
    if (fi >= timberFrom || fi === 1 && R.cornice) continue;
    const y = gv + fi * fh;
    d.set({ code: R.wall === S.BRICK ? S.ASHLAR : S.RENDER, col: C(R.wall === S.BRICK ? stone : srgb(R.scheme.accent || '#ece6da')), win: [0, 0, 0, 0], L: f.len });
    d.box(fr, 0, f.len, 0, .07, y - .17, y - .03);
    d.box(fr, 0, f.len, 0, .045, y - .03, y + .02);
  }
  // a downpipe up the far end of the front (zinc), from the pavement to the gutter
  if (!['flat', 'shed'].includes(R.form) && R.full) {
    const yE = top - R.eave * Math.tan(R.pitch) - .2;
    const u = (doorBay < n / 2 ? f.len - .16 : .16);
    d.set({ code: S.STEEL, col: C(srgb('#8e9396')), win: [0, 0, 0, 0], L: 1 });
    d.box(fr, u - .045, u + .045, .0, .1, gv - .1, yE);
    for (let y = gv + 1.2; y < yE - .3; y += 1.9) d.box(fr, u - .07, u + .07, 0, .125, y, y + .06);   // the brackets
  }
}

/** Where the door is: the foot of the front wall at the door bay, with the wall's outward normal and tangent. */
function doorPoint(R, gv) {
  const f = frontSegment(R); if (!f) return null;
  const k = R.parts?.stair ? f.bays.n - 1 : doorBayOf(R, f.bays.n, false, true, R.front);
  const uD = (k + .5) * f.bays.w;
  return { x: f.p[0] + f.t[0] * uD, z: f.p[1] + f.t[1] * uD, n: f.n, t: f.t, gv, w: f.bays.w };
}

function door(ctx) {
  const { R, d, gv, C, L } = ctx;
  const dp = doorPoint(R, gv); if (!dp || R.archetype === 'church' || R.archetype === 'works') return;
  ctx.door = dp;
  if (R.parts.stair) return;
  const pd = R.parts.frontPorch ? R.parts.frontPorch.depth : 0;
  const f = { cx: dp.x + dp.n[0] * pd, cz: dp.z + dp.n[1] * pd, ux: dp.t[0], uz: dp.t[1], vx: dp.n[0], vz: dp.n[1] };
  const g = L.heightAt(f.cx + dp.n[0] * .8, f.cz + dp.n[1] * .8);
  // steps from the ground up to the door
  const rise = gv - g;
  if (rise > .12) {
    const n = Math.min(6, Math.ceil(rise / .18));
    d.set({ code: S.ASHLAR, col: C(ctx.stone.clone().multiplyScalar(1.05)), win: [0, 0, 0, 0] });
    for (let k = 0; k < n; k++) d.box(f, -.75, .75, 0, .32 * (n - k), g - .3, g + (k + 1) * rise / n);
  }
  // a canopy (marquise) over the door
  if (R.parts.porch && !R.shop && !pd) {
    const y = gv + 2.55;
    d.set({ code: R.roof, col: C(ctx.roofC), win: [0, 0, 0, 0] });
    const pts = [[-1, .02, y + .3], [1, .02, y + .3], [1, 1.05, y], [-1, 1.05, y]].map(([a, b, yy]) => [f.cx + f.ux * a + f.vx * b, yy, f.cz + f.uz * a + f.vz * b]);
    const s = { P: pts }; fixWinding(s);
    d.set({ L: 2 }); d.poly(s.P, s.P.map((p, j) => [j % 3 ? 2 : 0, j < 2 ? 1 : 0]));
    const B = pts.map((p) => [p[0], p[1] - .1, p[2]]); const sb = { P: B }; fixWinding(sb); sb.P.reverse();
    d.set({ code: S.WOOD, col: C(ctx.wood) }); d.poly(sb.P, sb.P.map(() => [0, 0]));
    for (const a of [-.9, .9]) d.box(f, a - .05, a + .05, .05, 1, y - .55, y - .45);
  }
  // shop awnings
  if (R.shop && R.style.shopKit === 'breton') { bretonShop(ctx, frontSegment(R)); return; }   // [Long Valley visual pass, 9 Dec] Breton shop fronts and their street life
  if (R.shop && R.style.geoTrim && R.style.signLocale !== 'fr') { shopFront(ctx); return; }   // [osn pass 2] the Altstadt's: an awning with a valance on some, a blade sign on most
  // [ascenso polish, 12 Dec] style.signLocale "es": a painted board over the tienda's shutter (signs.js SHOP_NAMES_ES), flat on
  // the wall, as wide as the front allows (≤ 3.2 m)
  if (R.shop && (R.style.signLocale === 'es' || R.style.signLocale === 'esp' || R.style.signLocale === 'jp' || R.style.signLocale === 'gr' || R.style.signLocale === 'nz' || R.style.signLocale === 'za' || R.style.signLocale === 'au' || R.style.signLocale === 'ma' || R.style.signLocale === 'no' || R.style.signLocale === 'it' || R.style.signLocale === 'fr') && d.signs) {
    const fs = frontSegment(R);
    if (fs && fs.len > 2.4) {
      const w = Math.min(3.2, fs.len - .8), u = fs.len / 2, y = gv + 2.95;
      d.signs.push({ flat: true, it: R.style.signLocale === 'it', fr: R.style.signLocale === 'fr', esp: R.style.signLocale === 'esp', jp: R.style.signLocale === 'jp', gr: R.style.signLocale === 'gr', nz: R.style.signLocale === 'nz', za: R.style.signLocale === 'za', au: R.style.signLocale === 'au', ma: R.style.signLocale === 'ma', no: R.style.signLocale === 'no', w, h: .62, x: fs.p[0] + fs.t[0] * u + fs.n[0] * .06, y, z: fs.p[1] + fs.t[1] * u + fs.n[1] * .06, tx: fs.t[0], tz: fs.t[1], nx: fs.n[0], nz: fs.n[1], k: Math.floor(h01(R.seed, 6) * 24) });
    }
  }
  if (R.shop) {
    const along = R.front % 2 === 0 ? R.rects[0].hu : R.rects[0].hv;
    const y = gv + 2.7;
    const AW = R.style.awningColors || ['#a7372f', '#2f5d7a', '#3f6b3a', '#b8862f'];   // ([km18 feel, 13 Dec] style.awningColors: El Saladito's reds)
    const col = srgb(AW[Math.floor(R.seed * AW.length) % AW.length]);
    d.set({ code: S.AWNING, col: C(col), win: [0, 0, 0, 0] });
    const pts = [[-along * .8, .05, y], [along * .8, .05, y], [along * .8, 1.1, y - .55], [-along * .8, 1.1, y - .55]].map(([a, b, yy]) => [f.cx + f.ux * (a - (dp.x - R.rects[0].cx) * f.ux - (dp.z - R.rects[0].cz) * f.uz) + f.vx * b, yy, f.cz + f.uz * (a - (dp.x - R.rects[0].cx) * f.ux - (dp.z - R.rects[0].cz) * f.uz) + f.vz * b]);
    const s = { P: pts }; fixWinding(s);
    d.set({ L: along * 1.6 }); d.poly(s.P, s.P.map((p) => [(p[0] - pts[0][0]) * f.ux + (p[2] - pts[0][2]) * f.uz, 0]));
    const sb = { P: s.P.map((p) => [p[0], p[1] - .02, p[2]]).reverse() }; d.poly(sb.P, sb.P.map(() => [0, 0]));
  }
}

/**
 * [osn pass 2] A shop front's street dressing: an awning in a muted German colour (burgundy, bottle green, navy, sand) on
 * about half the shops — the canvas sloping out from over the display, a valance hanging at its edge, two iron arms — and a
 * blade sign (iron bracket, board with an invented name: signs.js) on most, at the end of the front away from the door.
 */
function shopFront(ctx) {
  const { R, d, gv, C } = ctx;
  const fs = frontSegment(R); if (!fs || fs.len < 3.2 || R.party?.[R.front]) return;
  const fr = { cx: fs.p[0], cz: fs.p[1], ux: fs.t[0], uz: fs.t[1], vx: fs.n[0], vz: fs.n[1] };
  const P3 = (u, b, y) => [fs.p[0] + fs.t[0] * u + fs.n[0] * b, y, fs.p[1] + fs.t[1] * u + fs.n[1] * b];
  if (h01(R.seed * 13.3, 2) < .55) {
    const u0 = .5, u1 = fs.len - .5, yT = gv + 2.62, yF = gv + 2.2, bo = 1.3;
    const col = srgb(['#7a2a2a', '#1f4a36', '#24344f', '#c9b48a', '#8a3a2c', '#2f4f5f'][Math.floor(h01(R.seed, 4) * 6)]);
    d.set({ code: S.AWNING, col: C(col), win: [0, 0, 0, 0], L: u1 - u0 });
    const slope = { P: [P3(u0, .06, yT), P3(u1, .06, yT), P3(u1, bo, yF), P3(u0, bo, yF)] }; fixWinding(slope);
    d.poly(slope.P, slope.P.map((p) => [(p[0] - slope.P[0][0]) * fs.t[0] + (p[2] - slope.P[0][2]) * fs.t[1], 0]));
    d.poly(slope.P.map((p) => [p[0], p[1] - .02, p[2]]).reverse(), slope.P.map(() => [0, 0]));
    // the valance (a wall from u0 to u1 hanging 0.2 m at the front edge) and the sides' triangles
    d.poly([P3(u0, bo, yF - .2), P3(u1, bo, yF - .2), P3(u1, bo, yF), P3(u0, bo, yF)], [[0, 0], [u1 - u0, 0], [u1 - u0, .2], [0, .2]]);
    d.set({ code: S.STEEL, col: C(srgb('#2a2c2e')), win: [0, 0, 0, 0], L: 1 });
    for (const u of [u0 + .12, u1 - .12]) d.box(fr, u - .02, u + .02, .04, bo, yF - .1, yF - .06);
  }
  if (d.signs && h01(R.seed * 7.1, 5) < .8) {
    const doorU = (R.shop ? Math.floor(fs.bays.n / 2) + .5 : .5) * fs.bays.w;
    const u = doorU < fs.len / 2 ? fs.len - .55 : .55, y = gv + 3.3;
    d.set({ code: S.STEEL, col: C(srgb('#25282b')), win: [0, 0, 0, 0], L: 1 });
    d.box(fr, u - .015, u + .015, .04, 1.0, y + .27, y + .3);                 // the bracket's arm
    d.box(fr, u - .015, u + .015, .04, .1, y - .05, y + .3);                  // its upright
    for (const b of [.3, .8]) d.box(fr, u - .008, u + .008, b - .008, b + .008, y + .04, y + .27);   // two chains
    d.signs.push({ x: fs.p[0] + fs.t[0] * u + fs.n[0] * .55, y: y - .02, z: fs.p[1] + fs.t[1] * u + fs.n[1] * .55, tx: fs.t[0], tz: fs.t[1], nx: fs.n[0], nz: fs.n[1], k: Math.floor(h01(R.seed, 6) * 24) });
  }
}

function gutters(ctx) {
  const { R, d, top, main: r, C, lo } = ctx;
  const tan = Math.tan(R.pitch), e = R.eave, yE = top - e * tan - .2;
  const col = R.wear > .5 ? srgb('#8b8f90') : srgb(R.archetype === 'chalet' ? '#7a5a3a' : '#9aa0a3');
  d.set({ code: S.STEEL, col: C(col), win: [0, 0, 0, 0] });
  const A = r.hu + (R.form === 'hip' || R.form === 'mansard' ? e : R.rake);
  for (const s of [-1, 1]) {
    d.box(r, -A, A, s > 0 ? r.hv + e - .12 : -r.hv - e, s > 0 ? r.hv + e : -r.hv - e + .12, yE - .1, yE + .02);
    // a downpipe at one corner
    const a = (R.seed > .5 ? 1 : -1) * (r.hu - .2) * s;
    d.box(r, a - .05, a + .05, s > 0 ? r.hv + .02 : -r.hv - .12, s > 0 ? r.hv + .12 : -r.hv - .02, lo + .3, yE);
  }
}

// -------------------------------------------------------------------------------------------------
/** A footprint too ragged to cut into rectangles: its outline extruded, with windows, and a low cap. */
function outlineBuilding(R, w, L, wall, roofC, st) {
  const pts = R.pts;
  let lo = Infinity, hi = -Infinity;
  for (const [x, z] of pts) { const h = L.heightAt(x, z); lo = Math.min(lo, h); hi = Math.max(hi, h); }
  lo -= .4;
  const gv = Math.min(hi + .15, lo + 1.2);
  const top = gv + R.floors * R.floorH + .3;
  let cx = 0, cz = 0; for (const [x, z] of pts) { cx += x; cz += z; } cx /= pts.length; cz /= pts.length;
  for (let i = 0; i < pts.length; i++) {
    let p = pts[i], q = pts[(i + 1) % pts.length];
    if (!outward(p, q, cx, cz)) [p, q] = [q, p];
    const len = Math.hypot(q[0] - p[0], q[1] - p[1]);
    const bb = bays(len, R.windows, R.bayM, R.fit);
    const tidy = R.style.tidyWindows && !R.fit ? tidyWall(L, p, q, len, gv, R.floorH) : null;   // (R.fit, the country routes, sees to its own windows)
    w.set({ code: R.wall, col: toU8(wall), win: len > 2 && bb.n && !tidy?.none ? [R.floorH, bb.w, groundOf(R, L, p, q, gv, lo), R.windows + 16 * 15 + 256 * ((R.shutters ? F.SHUTTERS : 0) | (R.fit && ((p[0] + q[0]) / 2 - cx) * R.toRoad.x + ((p[1] + q[1]) / 2 - cz) * R.toRoad.z > 0 ? 0 : F.SPARSE) | (tidy?.noGround ? F.NOGROUND : 0))] : [0, 0, 0, 0], L: len });   // ([route polish 4] the walls toward the road keep all their windows)
    w.wall(p, q, lo, top, 0, lo);
  }
  // [osn-f] a style's pitched roof round the outline (north-german: perimeter blocks and ragged town houses)
  if (R.style.outlineRoof && R.form !== 'flat' && outlineRoof(R, w, pts, top, roofC)) return { lo, gv, top };
  // cap: low (15°) to the centre, with an overhang
  const area = R.area, flatRoof = area > 260;
  const apex = [cx, top + (flatRoof ? .25 : Math.min(3.5, Math.sqrt(area) * .22)), cz];
  w.set({ code: flatRoof ? S.R_FLAT : R.roof, col: toU8(roofC), win: [0, 0, 0, 0], L: 10 });
  for (let i = 0; i < pts.length; i++) {
    const a = pts[i], b = pts[(i + 1) % pts.length];
    const ex = (p) => { const dx = p[0] - cx, dz = p[1] - cz, Lr = Math.hypot(dx, dz) || 1; return [p[0] + dx / Lr * .4, p[1] + dz / Lr * .4]; };
    const A = ex(a), B = ex(b);
    const tri = [[A[0], top - .1, A[1]], [B[0], top - .1, B[1]], apex];
    const cr = crossN(tri); if (cr[1] < 0) tri.reverse();
    w.poly(tri, [[0, 0], [Math.hypot(B[0] - A[0], B[1] - A[1]), 0], [0, 3]]);
  }
  return { lo, gv, top };
}

/**
 * [osn-f] A pitched roof round a ragged outline: every wall's eave rises inward to a line `d` in from the walls (the
 * outline inset by d, mitred at the corners), and the inset outline is capped there — a ridge where the wings are
 * about 2d deep, a flat top over wider ones (as on the Gründerzeit perimeter blocks). The deepest d (≤ 7 m, the rise
 * ≤ the style's maxRiseM) whose inset stays a simple polygon inside the outline; false if none (the old cap then).
 */
function outlineRoof(R, w, pts0, top, roofC) {
  const n = pts0.length;
  if (n < 3 || n > 80) return false;
  let A = 0; for (let i = 0; i < n; i++) { const [x0, z0] = pts0[i], [x1, z1] = pts0[(i + 1) % n]; A += x0 * z1 - x1 * z0; }
  A /= 2; if (Math.abs(A) < 20) return false;
  const sg = A > 0 ? 1 : -1;
  const N = [];
  for (let i = 0; i < n; i++) {
    const a = pts0[i], b = pts0[(i + 1) % n], L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    N.push([-(b[1] - a[1]) / L * sg, (b[0] - a[0]) / L * sg]);   // inward
  }
  const inside = (x, z) => { let c = false; for (let i = 0, j = n - 1; i < n; j = i++) { const [xi, zi] = pts0[i], [xj, zj] = pts0[j]; if ((zi > z) !== (zj > z) && x < (xj - xi) * (z - zi) / (zj - zi) + xi) c = !c; } return c; };
  const cross = (p, q, r, s) => { const d1 = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]), d2 = (q[0] - p[0]) * (s[1] - p[1]) - (q[1] - p[1]) * (s[0] - p[0]);
    const d3 = (s[0] - r[0]) * (p[1] - r[1]) - (s[1] - r[1]) * (p[0] - r[0]), d4 = (s[0] - r[0]) * (q[1] - r[1]) - (s[1] - r[1]) * (q[0] - r[0]); return d1 * d2 < 0 && d3 * d4 < 0; };
  const inset = (d) => {
    const Q = [];
    for (let i = 0; i < n; i++) {
      const n1 = N[(i + n - 1) % n], n2 = N[i], k = 1 + n1[0] * n2[0] + n1[1] * n2[1];
      if (k < .35) return null;   // a needle corner
      const q = [pts0[i][0] + d * (n1[0] + n2[0]) / k, pts0[i][1] + d * (n1[1] + n2[1]) / k];
      if (!inside(q[0], q[1])) return null;
      Q.push(q);
    }
    let a = 0; for (let i = 0; i < n; i++) { const [x0, z0] = Q[i], [x1, z1] = Q[(i + 1) % n]; a += x0 * z1 - x1 * z0; }
    if (a * sg <= 0 || Math.abs(a / 2) < Math.abs(A) * .04) return null;
    for (let i = 0; i < n; i++) for (let j = i + 2; j < n; j++) { if (i === 0 && j === n - 1) continue; if (cross(Q[i], Q[(i + 1) % n], Q[j], Q[(j + 1) % n])) return null; }
    // and no inset edge crosses an outline edge
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) if (cross(Q[i], Q[(i + 1) % n], pts0[j], pts0[(j + 1) % n])) return null;
    return Q;
  };
  const tan = Math.tan(R.pitch), maxD = Math.min(7, (R.style.maxRiseM || 9) / Math.max(.2, tan));
  let Q = null, d = 0;
  for (const f of [1, .8, .64, .5, .4, .3]) { d = maxD * f; if (d < 1.6) break; Q = inset(d); if (Q) break; }
  if (!Q) return false;
  const yR = top + d * tan, s = Math.sin(R.pitch) || 1;
  w.set({ code: R.roof, col: toU8(roofC), win: [0, 0, 0, 0], L: 10 });
  const tri = (P, ex, ez) => { const c = crossN(P); if (c[1] < 0) P.reverse(); w.poly(P, P.map((p) => [p[0] * ex + p[2] * ez, (p[1] - top) / s + .5])); };
  for (let i = 0; i < n; i++) {
    const a = pts0[i], b = pts0[(i + 1) % n], qa = Q[i], qb = Q[(i + 1) % n];
    const L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, ex = (b[0] - a[0]) / L, ez = (b[1] - a[1]) / L;
    const A3 = [a[0] - N[i][0] * .25, top - .25 * tan, a[1] - N[i][1] * .25], B3 = [b[0] - N[i][0] * .25, top - .25 * tan, b[1] - N[i][1] * .25];   // (a little eave)
    tri([A3, B3, [qb[0], yR, qb[1]]], ex, ez);
    tri([A3, [qb[0], yR, qb[1]], [qa[0], yR, qa[1]]], ex, ez);
  }
  // the top: the inset outline (roof tiles when it is a narrow ridge strip, the flat roof's grey when it is wide)
  let ai = 0; for (let i = 0; i < n; i++) { const [x0, z0] = Q[i], [x1, z1] = Q[(i + 1) % n]; ai += x0 * z1 - x1 * z0; }
  const wide = Math.abs(ai / 2) > Math.abs(A) * .3;
  let tris; try { tris = THREE.ShapeUtils.triangulateShape(Q.map(([x, z]) => new THREE.Vector2(x, z)), []); } catch { tris = []; }
  w.set({ code: wide ? S.R_FLAT : R.roof, col: wide ? toU8(srgb('#8f8b84')) : toU8(roofC), L: 10 });
  for (const [i, j, k] of tris) { const P = [[Q[i][0], yR, Q[i][1]], [Q[j][0], yR, Q[j][1]], [Q[k][0], yR, Q[k][1]]]; const c = crossN(P); if (c[1] < 0) P.reverse(); w.poly(P, P.map((p) => [p[0], p[2]])); }
  return true;
}

const crossN = (t) => { const [a, b, c] = t; return [(b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]), (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]), (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])]; };
const range = (a, b) => { const o = []; for (let i = a; i < b; i++) o.push(i); return o; };

export { roof as kitRoof, srgb, toU8, frameIndex, outward };
