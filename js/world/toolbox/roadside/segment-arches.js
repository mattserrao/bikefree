// Timed segments' gantries (11 Dec 2026, owner: "KOMs and sprints" — js/segments.js, routes/cities/<map>-segments.json):
// a light gantry over the road at each segment's start and finish, its banner facing the riders coming up to it —
//   climb   start "KOM" (white with red polka dots, the name, length and grade), finish the summit's ("SOMMET", "SUMMIT")
//   sprint  start "SPRINT" (green), finish the line's ("ARRIVÉE", "FINISH", "ZIEL": chequered)
// (the words: the segments file's `banner` { kom, summit, sprint, finish } — tools/segments/maps.mjs; French without one)
// Two posts and a beam per gantry into a solid builder (one draw for all of them), the banners' faces into one textured
// mesh (one canvas atlas). 60 triangles a gantry, 4 for its banner. Not a CourseArches (roadside/course-arches.js): that
// one is ~5k triangles; a map has ~10–26 of these.
//
// Three ways in:
//   graph maps (Long Valley's lv_segarches, placed by tools/longvalley/placements/segment_arches.py; every other graph map's
//     `segarches`, added by js/world/graph-heroes.js from the map's segments file): segmentArchModels(ctx) — a landmark
//     model in the graph's landmark builder (ctx.local, ctx.L.heightAt, ctx.S, ctx.host: toolbox/landmarks/pgh-landmarks.js)
//     with { arches: [{ seg, kind, end, title, sub, at: [lat, lon], from: [lat, lon], to: [lat, lon] }] } (from → to: the
//     riding direction at the gantry) — archesFromSegments(doc) makes that list from a segments file
//   scene routes (js/world/stylized-terrain.js): SceneSegmentArches — on the route's frame (landscape.frameAt, outbound
//     metres) from the segments' `route: { fromM, toM }` (fromM > toM: ridden on the way back); a gantry where the scene
//     already has a banner (raceDay's summit banners and finish: life/race-day.js) is left to that one
import * as THREE from '../../../../vendor/three.js';
import { MeshBuilder } from '../core/mesh-builder.js';
import { litMaterial } from '../materials/lit.js';

export const GANTRY = { halfSpan: 5.6, clear: 5.4, post: .32, beamH: .55, beamD: .4, bannerW: 7.4, bannerH: 1.5 };
export const BANNER_FR = { kom: 'KOM', summit: 'SOMMET', sprint: 'SPRINT', finish: 'ARRIVÉE' };
const CELL_W = 512, CELL_H = 128, COLS = 2;
const canvasOf = (w, h) => (typeof document !== 'undefined' ? Object.assign(document.createElement('canvas'), { width: w, height: h }) : typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(w, h) : null);
const fit = (g, text, size, w, weight = '900') => { g.font = `${weight} ${size}px "Helvetica Neue", Helvetica, Arial, sans-serif`; while (g.measureText(text).width > w && size > 10) { size -= 1; g.font = `${weight} ${size}px "Helvetica Neue", Helvetica, Arial, sans-serif`; } };

/** The banners' look: [background, ink, post colour] by segment kind and end. */
export function bannerStyle(kind, end) {
  if (kind === 'climb') return { bg: '#fbfaf6', dots: '#d3202a', ink: '#c2151f', sub: '#1d1d1f', post: '#d3202a' };
  if (end === 'finish') return { bg: '#fbfbf8', chequer: true, ink: '#16181c', sub: '#1f8a3b', post: '#16181c' };
  return { bg: '#1f8a3b', ink: '#ffffff', sub: '#e9f7ec', post: '#1f8a3b' };
}

/** A segment's two banners' words: [start, finish] each { title, sub }. */
export function bannerTexts(s, banner = BANNER_FR) {
  const B = { ...BANNER_FR, ...(banner || {}) }, L = s.lengthM || 0;
  const length = L >= 1000 ? `${(L / 1000).toFixed(1)} KM` : `${Math.round(L)} M`;
  return s.kind === 'climb'
    ? [{ title: B.kom, sub: `${s.name} · ${length} · ${(s.avgGradePct || 0).toFixed(1)} %` }, { title: B.summit, sub: s.name }]
    : [{ title: B.sprint, sub: `${s.name} · ${length}` }, { title: B.finish, sub: s.name }];
}

/** A segments file ("bikefree-segments-1") → the gantries at its segments' ends (as segment_arches.py's for Long Valley). */
export function archesFromSegments(doc) {
  const out = [];
  for (const s of doc?.segments || []) {
    const P = s.path || [];
    if (P.length < 4) continue;
    const [start, finish] = bannerTexts(s, doc.banner);
    out.push({ seg: s.id, kind: s.kind, end: 'start', ...start, at: P[0], from: P[0], to: P[2] });
    out.push({ seg: s.id, kind: s.kind, end: 'finish', ...finish, at: P[P.length - 1], from: P[P.length - 3], to: P[P.length - 1] });
  }
  return out;
}

let mapsIndex = null;   // (routes/cities/segment-maps.json: the maps with a segments file — no request for one without)
/** A map's or scene's segments file (routes/cities/<id>-segments.json), or null: none, or offline. */
export async function loadSegmentsFile(id, fetcher = globalThis.fetch) {
  if (!id || typeof fetcher !== 'function') return null;
  const url = (p) => new URL(`../../../../routes/cities/${p}`, import.meta.url);
  try {
    mapsIndex ||= fetcher(url('segment-maps.json')).then((r) => (r.ok ? r.json() : null)).catch(() => null);
    const list = (await mapsIndex)?.maps;
    if (list && !list.some((m) => m.id === id && m.segments > 0)) return null;
    const r = await fetcher(url(`${id}-segments.json`));
    return r.ok ? await r.json() : null;
  } catch { return null; }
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

/**
 * The gantries' builder: gantry(a, c, dir, road, H) puts one over the road at c ({ x, z }) facing riders going along dir
 * ({ x, z } unit), the road's deck at height `road`, the ground H(x, z); finish() → the banners' mesh (or null).
 */
function gantryKit(S) {
  const T = new MeshBuilder();   // the banners' faces
  const cells = [], uvs = [];
  let built = 0;
  return {
    get built() { return built; },
    gantry(a, c, d, road, H) {
      const dx = d.x, dz = d.z;
      const rx = -dz, rz = dx;   // across the road
      const yaw = Math.atan2(dx, dz);
      const { clear, post, beamH, beamD, bannerW, bannerH } = GANTRY;
      const X = Math.max(GANTRY.halfSpan, (a.acrossM || 0) + .6), top = road + clear + beamH;
      const st = bannerStyle(a.kind, a.end);
      // the posts, down to the ground beside the road (or the road's own height where the ground falls away: a deck)
      for (const side of [-1, 1]) {
        const px = c.x + rx * X * side, pz = c.z + rz * X * side;
        // ([cdb polish, 11 Dec, bridges review item 10] over a deck or a drop — the ground more than 1.5 m under the road — the
        //  leg stands on the deck, not down through it toward the water)
        const g = H(px, pz), onDeck = Number.isFinite(g) && g < road - 1.5, foot = onDeck ? road - .05 : Math.max(Math.min(road, Number.isFinite(g) ? g : road) - .3, road - 3);
        S.color('#3a414c'); S.box(px, foot, pz, .9, .35, .9, yaw);   // (a ballast foot)
        S.color(st.post); S.box(px, foot, pz, post, top - foot, post, yaw);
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
    },
    /** The banners' mesh: one atlas, one draw ({ mesh, tex } or null). */
    finish() {
      if (!T.count || !cells.length) return null;
      const rows = Math.ceil(cells.length / COLS);
      for (const [v0, k] of uvs) {
        const col = k % COLS, row = Math.floor(k / COLS);
        for (let q = 0; q < 4; q++) { const i = (v0 + q) * 2, u = T.uv[i], w = T.uv[i + 1]; T.uv[i] = (col + u) / COLS; T.uv[i + 1] = 1 - (row + 1 - w) / rows; }
      }
      const tex = bannerAtlas(cells);
      if (!tex) return null;
      const mat = litMaterial({ map: tex, side: THREE.FrontSide });
      const mesh = new THREE.Mesh(T.geometry(), mat);
      mesh.name = 'Segment gantries · banners'; mesh.castShadow = true; mesh.receiveShadow = true;
      return { mesh, tex, mat };
    },
  };
}

/** Graph maps: the landmark models (lv_segarches: Long Valley's placement; segarches: any graph map's, the same). */
export function segmentArchModels(ctx) {
  const { local, L, S, host } = ctx;
  const H = (x, z) => L.heightAt(x, z);
  const kit = gantryKit(S);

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
    const dx = p1.x - p0.x, dz = p1.z - p0.z, dl = Math.hypot(dx, dz);
    if (!(dl > 0.01)) return;
    const road = roadY(c.x, c.z);
    if (!Number.isFinite(road)) return;
    kit.gantry(a, c, { x: dx / dl, z: dz / dl }, road, H);
  }

  function segarches(l) {
    for (const a of l.arches || []) {
      try { gantry(a); } catch (err) { console.warn(`Segment gantry ${a.sub || a.title}: ${err.message}`); }
    }
  }

  return {
    models: { lv_segarches: segarches, segarches },
    finish() {
      if (host) host.lvSegmentArches = host.segmentArches = { built: kit.built };
      const out = kit.finish();
      if (!out || !host?.group) return;
      const m = out.mesh;
      if (host.own) { host.own(out.tex); host.own(m.geometry); m.material = host.own(out.mat); }
      host.group.add(m);
    },
  };
}

/**
 * Scene routes: the gantries of a segments file on the route's frame. `skipM`: outbound metres where the scene already
 * hangs a banner (race day's summits and finish) — a finish within 150 m of one is left to it.
 */
export class SceneSegmentArches {
  constructor(parent, landscape, doc, { skipM = [], acrossM = null, skipStartM = [] } = {}) {
    this.group = new THREE.Group(); this.group.name = 'Segment gantries'; parent.add(this.group);
    this.dispose_ = [];
    const S = new MeshBuilder(), kit = gantryKit(S);
    const end = landscape.routeEnd ?? Infinity;
    const H = (x, z) => landscape.heightAt(x, z);
    this.skipped = 0;
    for (const s of doc?.segments || []) {
      const r = s.route;
      if (s.arch === false || !r || !Number.isFinite(r.fromM) || !Number.isFinite(r.toM)) continue;
      const dir = r.toM >= r.fromM ? 1 : -1;
      const [start, finish] = bannerTexts(s, doc.banner), over = (m) => { const y = (q) => landscape.frameAt(Math.max(0, Math.min(end, q)))?.y ?? -1e9, y0 = y(m); for (let q = m + 100; q <= Math.min(end, m + 2000); q += 100) if (y(q) > y0 + 30) return true; return false; };
      if (s.kind === 'climb' && dir > 0 && over(r.toM)) finish.title = start.title;      // [shared faults, 27 Dec 2026] (a timed climb that ends half way up is no summit: the road climbs on past its gate)
      for (const [m, words, kind] of [[r.fromM, start, 'start'], [r.toM, finish, 'finish']]) {
        if ((kind === 'finish' && skipM.some((k) => Math.abs(k - m) < 150)) || (kind === 'start' && skipStartM.some((k) => Math.abs(k - m) < 150))) { this.skipped++; continue; }      // (skipStartM: scene noStartGantryM, denali treatment)
        if (kind === 'start' && skipM.some((k) => Math.abs(k?.start - m) < 150)) { this.skipped++; continue; }   // [atlantic treatment] { "start": metres }: no gate where a sight first shows
        const f = landscape.frameAt(Math.max(0, Math.min(end, m)));
        if (!f || !Number.isFinite(f.y)) continue;
        try { kit.gantry({ seg: s.id, kind: s.kind, end: kind, acrossM: acrossM?.(m) || 0, ...words }, { x: f.x, z: f.z }, { x: f.fx * dir, z: f.fz * dir }, f.y, H); } catch (err) { console.warn(`Segment gantry ${s.name}: ${err.message}`); }
      }
    }
    this.count = kit.built;
    if (S.count) {
      const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .55, metalness: .25 });
      const m = new THREE.Mesh(S.geometry(), mat); m.name = 'Segment gantries · frames'; m.castShadow = true;
      this.group.add(m); this.dispose_.push(m.geometry, mat);
    }
    const out = kit.finish();
    if (out) { this.group.add(out.mesh); this.dispose_.push(out.mesh.geometry, out.tex, out.mat); }
  }
  dispose() { for (const x of this.dispose_) x.dispose?.(); this.group.removeFromParent(); }
}
