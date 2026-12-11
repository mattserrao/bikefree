// Timed segments' gantries (11 Dec 2026, owner: "KOMs and sprints" — js/segments.js, routes/cities/<map>-segments.json):
// a light gantry over the road at each segment's start and finish, its banner facing the riders coming up to it —
//   climb   start "KOM" (white with red polka dots, the name, length and grade), finish "SOMMET"
//   sprint  start "SPRINT" (green), finish "ARRIVÉE" (chequered)
// Placed by tools/longvalley/placements/segment_arches.py (one landmark, model lv_segarches, from the segments file):
//   { model: 'lv_segarches', arches: [{ seg, kind: 'climb' | 'sprint', end: 'start' | 'finish', title, sub,
//     at: [lat, lon], from: [lat, lon], to: [lat, lon] }] }      (from → to: the riding direction at the gantry)
// Two posts and a beam per gantry into the landmarks' solid builder (ctx.S: one draw for all of them), the banners' faces
// into one textured mesh (one canvas atlas). 60 triangles a gantry, 4 for its banner. Not a CourseArches (js/world/toolbox/roadside/
// course-arches.js): that one stands on a route's frame and is ~5k triangles; a graph world has no route frame and a map
// has ~26 of these.
//
// (Generic: any graph map's landmarks can carry an lv_segarches; it needs only ctx.local, ctx.L.heightAt, ctx.S, ctx.host.)
import * as THREE from '../../../../../vendor/three.js';
import { MeshBuilder } from '../../core/mesh-builder.js';
import { litMaterial } from '../../materials/lit.js';

export const GANTRY = { halfSpan: 5.6, clear: 5.4, post: .32, beamH: .55, beamD: .4, bannerW: 7.4, bannerH: 1.5 };
const CELL_W = 512, CELL_H = 128, COLS = 2;
const canvasOf = (w, h) => (typeof document !== 'undefined' ? Object.assign(document.createElement('canvas'), { width: w, height: h }) : typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(w, h) : null);
const fit = (g, text, size, w, weight = '900') => { g.font = `${weight} ${size}px "Helvetica Neue", Helvetica, Arial, sans-serif`; while (g.measureText(text).width > w && size > 10) { size -= 1; g.font = `${weight} ${size}px "Helvetica Neue", Helvetica, Arial, sans-serif`; } };

/** The banners' look: [background, ink, post colour] by segment kind and end. */
export function bannerStyle(kind, end) {
  if (kind === 'climb') return { bg: '#fbfaf6', dots: '#d3202a', ink: '#c2151f', sub: '#1d1d1f', post: '#d3202a' };
  if (end === 'finish') return { bg: '#fbfbf8', chequer: true, ink: '#16181c', sub: '#1f8a3b', post: '#16181c' };
  return { bg: '#1f8a3b', ink: '#ffffff', sub: '#e9f7ec', post: '#1f8a3b' };
}

function drawCell(g, k, a) {
  const x = (k % COLS) * CELL_W, y = Math.floor(k / COLS) * CELL_H, st = bannerStyle(a.kind, a.end);
  g.save(); g.translate(x, y);
  g.fillStyle = st.bg; g.fillRect(0, 0, CELL_W, CELL_H);
  if (st.dots) {   // the mountains' jersey: red polka dots, clear of the text's middle band
    g.fillStyle = st.dots;
    for (let r = 0; r < 2; r++) for (let c = 0; c < 17; c++) { const cx = 14 + c * 30 + (r % 2) * 15, cy = r ? CELL_H - 11 : 11; g.beginPath(); g.arc(cx, cy, 6.5, 0, Math.PI * 2); g.fill(); }
  }
  if (st.chequer) {
    const sq = 16;
    for (const yy of [0, CELL_H - sq]) for (let c = 0; c < CELL_W / sq; c++) { g.fillStyle = c % 2 ? '#16181c' : '#fbfbf8'; g.fillRect(c * sq, yy, sq, sq); }
  }
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillStyle = st.ink; fit(g, a.title || '', a.sub ? 50 : 64, CELL_W - 40); g.fillText(a.title || '', CELL_W / 2, a.sub ? 52 : CELL_H / 2);
  if (a.sub) { g.fillStyle = st.sub; fit(g, a.sub.toUpperCase(), 22, CELL_W - 50, '800'); g.fillText(a.sub.toUpperCase(), CELL_W / 2, 92); }
  g.restore();
}

function bannerAtlas(arches) {
  const rows = Math.ceil(arches.length / COLS), cv = canvasOf(CELL_W * COLS, rows * CELL_H), g = cv?.getContext?.('2d');
  if (!g) return null;
  arches.forEach((a, k) => drawCell(g, k, a));
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}

export function segmentArchModels(ctx) {
  const { local, L, S, host } = ctx;
  const H = (x, z) => L.heightAt(x, z);
  const T = new MeshBuilder();   // the banners' faces
  const cells = [];              // the atlas's cells: one per gantry
  const uvs = [];                // [first vertex, cell]
  let built = 0;

  /** The height of the nearest way's deck within r of (x, z) (its graph samples: host._segGrid), or the ground's. */
  const roadY = (x, z, r = 10) => {
    L.wayDist?.(x, z, 0);
    const grid = host?._segGrid; if (!grid) return H(x, z);
    let best = null, bd = r;
    const gx = Math.floor(x / 20), gz = Math.floor(z / 20), k = Math.ceil(r / 20) + 1;
    for (let a = -k; a <= k; a++) for (let b = -k; b <= k; b++) {
      const arr = grid.get(`${gx + a},${gz + b}`); if (!arr) continue;
      for (let q = 0; q < arr.length; q += 2) {
        const e = arr[q], i = arr[q + 1]; if (!e.ele) continue;
        const ax = e.x[i], az = e.z[i], dx = e.x[i + 1] - ax, dz = e.z[i + 1] - az, l2 = dx * dx + dz * dz || 1;
        const t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / l2)), d = Math.hypot(x - ax - dx * t, z - az - dz * t);
        if (d < bd) { bd = d; best = e.ele[i] + (e.ele[i + 1] - e.ele[i]) * t; }
      }
    }
    return best ?? H(x, z);
  };

  function gantry(a) {
    const c = local(a.at[0], a.at[1]), p0 = local(a.from[0], a.from[1]), p1 = local(a.to[0], a.to[1]);
    let dx = p1.x - p0.x, dz = p1.z - p0.z; const dl = Math.hypot(dx, dz);
    if (!(dl > 0.01)) return;
    dx /= dl; dz /= dl;
    const rx = -dz, rz = dx;   // across the road
    const yaw = Math.atan2(dx, dz);
    const road = roadY(c.x, c.z);
    if (!Number.isFinite(road)) return;
    const { halfSpan: X, clear, post, beamH, beamD, bannerW, bannerH } = GANTRY;
    const top = road + clear + beamH;
    const st = bannerStyle(a.kind, a.end);
    // the posts, down to the ground beside the road (or the road's own height where the ground falls away: a deck)
    for (const side of [-1, 1]) {
      const px = c.x + rx * X * side, pz = c.z + rz * X * side;
      const g = H(px, pz), foot = Math.min(road, Number.isFinite(g) ? g : road) - .3;
      S.color('#3a414c'); S.box(px, Math.max(foot, road - 3), pz, .9, .35, .9, yaw);   // (a ballast foot)
      S.color(st.post); S.box(px, Math.max(foot, road - 3), pz, post, top - Math.max(foot, road - 3), post, yaw);
    }
    S.color('#2b2f36'); S.box(c.x, top - beamH, c.z, 2 * X + post, beamH, beamD, yaw);
    // the banner, both faces, hung under the beam (the front faces the riders coming: −travel)
    const k = cells.push(a) - 1;
    const yb = top - beamH - bannerH + .05, yt = top - beamH + .05;
    for (const face of [-1, 1]) {
      const off = face * (beamD / 2 + .03);
      const P = (u, y) => new THREE.Vector3(c.x + rx * u + dx * off, y, c.z + rz * u + dz * off);
      // (each face's own left → right as its viewer sees it: the front's viewer looks along +travel, their right is +r)
      const l = face < 0 ? -bannerW / 2 : bannerW / 2, r = -l;
      uvs.push([T.count, k]);
      // (counter-clockwise seen from the viewer's side: its normal toward them — −travel for the front, +travel the back)
      T.quad(P(l, yb), P(r, yb), P(r, yt), P(l, yt), [0, 0, 1, 0, 1, 1, 0, 1]);
    }
    built++;
  }

  function lv_segarches(l) {
    for (const a of l.arches || []) {
      try { gantry(a); } catch (err) { console.warn(`Segment gantry ${a.sub || a.title}: ${err.message}`); }
    }
  }

  return {
    models: { lv_segarches },
    finish() {
      if (host) host.lvSegmentArches = { built };
      if (!T.count || !cells.length) return;
      const rows = Math.ceil(cells.length / COLS);
      for (const [v0, k] of uvs) {
        const col = k % COLS, row = Math.floor(k / COLS);
        for (let q = 0; q < 4; q++) { const i = (v0 + q) * 2, u = T.uv[i], w = T.uv[i + 1]; T.uv[i] = (col + u) / COLS; T.uv[i + 1] = 1 - (row + 1 - w) / rows; }
      }
      const tex = bannerAtlas(cells);
      if (!tex || !host?.group) return;
      const mat = litMaterial({ map: tex, side: THREE.FrontSide });
      const m = new THREE.Mesh(T.geometry(), host.own ? host.own(mat) : mat);
      m.name = 'Segment gantries · banners'; m.castShadow = true; m.receiveShadow = true;
      if (host.own) { host.own(tex); host.own(m.geometry); }
      host.group.add(m);
    },
  };
}
