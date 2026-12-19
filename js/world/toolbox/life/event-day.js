// Event day in a city (Osnabrück first, work package C, 2 Dec 2026): the roads closed for a ride through town.
// Built on the city (toolbox/city) once it is up, from the scene's "eventDay" block:
//   - closures: every side street the route meets is closed a few metres off the route by a line of crowd-control
//     barriers (galvanised steel "Hamburger Gitter" panels, 2 m × 1.1 m); at the bigger junctions (primary to tertiary
//     streets, or wide ones) a red-and-white barrier board (Absperrschranke) and a "closed" sign (Zeichen 250 with a
//     "Straße gesperrt" plate) stand behind it, and marshals in hi-vis vests stand at the busy ones
//   - the start/finish gantry over the line (a truss arch, "START · ZIEL"), km boards for the lap (both ways: the way
//     back is the stick ridden in the other lane, out = mirrorM − s), banners across the Altstadt's streets
//   - spectators: the race-day kit's crowd (toolbox/life/race-day.js: people seeded by the road's buckets, impostor
//     cards near, the nearest few in 3D, crowd cards far; no live shadows past the front row), on the city's own
//     free ground (no building, water or street of the route's), dense or light by stretch ("crowd")
// No traffic and no parked cars: the city has no moving traffic (city/life.js MOVING_TRAFFIC) and parks cars only in
// street-kit zones, which this scene has none of.
//
// Cheap by construction: one atlas (canvas) for every flat thing — barrier panels (alpha cut-outs), boards, signs,
// km numbers, banners — merged per 2 km of road; posts, feet and the gantry in one vertex-coloured mesh per 2 km;
// marshals in one instanced draw; all hidden past a reach.
//
//   "eventDay": {
//     "name": "Radtag Osnabrück",            // on the banners
//     "startM": 0,                           // the start/finish gantry (outbound metres)
//     "crowd": [ { "fromM", "toM", "perM", "rows" } ],   // the race-day kit's crowd stretches
//     "banners": [7300, 7560],               // banners across the road (outbound metres)
//     "kmBoards": true, "closures": { "reachM": 6.4, "classes": [2, 3, 4, 5, 6, 7] }, "marshals": { "fromM", "toM" },
//     "flags": [ ["h", "#000000", "#dd0000", "#ffce00"], … ],   // the crowd's flags (race-day.js FLAGS entries; else its generic ones)
//     "barriers": [ { "fromM", "toM" } ],    // the race-day kit's crowd barriers along the road (the start's pens)
//     "camps": [ { "fromM", "toM", "perKm", "kinds": ["tent", "parasol"] } ]   // its tents and parasols
//   }
//
// Sources: Hamburger Gitter (Absperrgitter, DIN-style 2.0 × 1.1 m panels, galvanised); Absperrschranke and Zeichen 250
// (StVO Anlage 2, "Verbot für Fahrzeuge aller Art") with an added plate; RSA 21 for the red-white striping.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { Builder, M, box, cyl } from '../core/model-builder.js';
import { RaceDay } from './race-day.js';
import { randomLook, staticCrowdMesh, figureMaterial, CLIP, FIT, clipRate } from './figures/people.js';

const ROAD_HALF = 3.5;
const CHUNK_M = 2000;
const REACH = { kit: 900, marshals: 320 };
const CLEAR = ROAD_HALF + .9;   // nothing of ours nearer the route's centre line (the road's edge and a hand's width)
const PERSON_WALL = .9;         // [review 3 Dec] a spectator's distance from a facade (kit shopfronts stand up to .9 m proud)
// [review 3 Dec] the street kit's furniture, by kind: a footprint radius (metres) about its spot; a parked car is a box
const FURN_R = { bench: 1.05, waste: .45, bikeRack: 1, planter: .7, shelter: 2.2, busStop: .5, signal: .4, hydrant: .35, meter: .3,
  gantry: 1.1, post: .35, bollard: .3, streetSign: .3, pushButton: .3, picnic: 1.4, trailMarker: .3, postBox: .5, drinking: .5, treePit: .75, stopSign: .3 };

// the atlas: 2048 × 1024, rectangles in pixels [x, y, w, h]
const AW = 2048, AH = 1024;
const R = {
  gitter: [0, 0, 256, 140], board: [256, 0, 512, 64], sign: [768, 0, 128, 128], plate: [896, 0, 256, 80], back: [1152, 0, 64, 64],
  arch: [0, 160, 1024, 192], banner: [1024, 160, 1024, 128], km: [0, 384, 128, 128],   // km n: cell n−1 in rows of 16 from y 384
  // [osn detail] the barrier panels with a printed fabric banner cable-tied over their lower part (three designs, fictional event branding)
  gitB0: [0, 660, 256, 140], gitB1: [256, 660, 256, 140], gitB2: [512, 660, 256, 140],
};
const BANNER_VARIANTS = ['gitB0', 'gitB1', 'gitB2'];

function atlas(cfg) {
  const c = document.createElement('canvas'); c.width = AW; c.height = AH;
  const x = c.getContext('2d');
  // Hamburger Gitter: a galvanised tube frame, vertical bars every ~10 cm, the feet's uprights (alpha: the rest clear)
  {
    const [X, Y, W, H] = R.gitter, px = W / 2, py = H / 1.1, top = (m) => Y + H - m * py;
    x.fillStyle = '#b7bbbd';
    x.fillRect(X, top(1.1), W, 6); x.fillRect(X, top(.2) - 3, W, 6);   // top and bottom rails
    x.fillRect(X, top(1.1), 6, top(0) - top(1.1)); x.fillRect(X + W - 6, top(1.1), 6, top(0) - top(1.1));   // the end posts down to the feet
    for (let k = 1; k < 19; k++) x.fillRect(X + 6 + k * (W - 12) / 19 - 1, top(1.08), 2.4, top(.2) - top(1.08));
    x.fillStyle = '#8d9193'; x.fillRect(X, top(.05), 30, 5); x.fillRect(X + W - 30, top(.05), 30, 5);   // the flat feet
  }
  // [osn detail] fabric banners on the Gitter: the same frame (top rail, posts, feet) with a printed cloth tied over its lower part. Fictional event
  // branding only (the event's name, river waves, wheel and chevron motifs): no real sponsors, no real logos.
  BANNER_VARIANTS.forEach((key, v) => {
    const [X, Y, W, H] = R[key], py = H / 1.1, top = (m) => Y + H - m * py;
    const cx0 = X + 10, cx1 = X + W - 10, cy0 = top(.98), cy1 = top(.14);
    // the frame behind: top rail, end posts, feet (as the plain panel)
    x.fillStyle = '#b7bbbd'; x.fillRect(X, top(1.1), W, 6); x.fillRect(X, top(1.1), 6, top(0) - top(1.1)); x.fillRect(X + W - 6, top(1.1), 6, top(0) - top(1.1));
    x.fillStyle = '#8d9193'; x.fillRect(X, top(.05), 30, 5); x.fillRect(X + W - 30, top(.05), 30, 5);
    x.save(); x.beginPath(); x.rect(cx0, cy0, cx1 - cx0, cy1 - cy0); x.clip();
    const bg = ['#1d4f91', '#f2b705', '#f4f1e8'][v], fg = ['#f4f1e8', '#1d4f91', '#1d4f91'][v], ac = ['#f2b705', '#c8102e', '#f2b705'][v];
    x.fillStyle = bg; x.fillRect(cx0, cy0, cx1 - cx0, cy1 - cy0);
    if (v === 0) { x.fillStyle = ac; x.fillRect(cx0, cy1 - 12, cx1 - cx0, 12); x.fillRect(cx0, cy0, cx1 - cx0, 8); }
    if (v === 1) { x.fillStyle = fg; for (let k = -2; k < 14; k++) { x.beginPath(); x.moveTo(cx0 + k * 22, cy0); x.lineTo(cx0 + k * 22 + 11, cy0); x.lineTo(cx0 + k * 22 + 28, cy0 + 12); x.lineTo(cx0 + k * 22 + 17, cy0 + 12); x.fill(); } }
    if (v === 2) { x.strokeStyle = '#2a73b8'; x.lineWidth = 3; for (let r = 0; r < 3; r++) { x.beginPath(); for (let k = 0; k <= 48; k++) { const px = cx0 + k * (cx1 - cx0) / 48, py2 = cy1 - 12 - r * 11 + Math.sin(k * .7 + r) * 3.5; k ? x.lineTo(px, py2) : x.moveTo(px, py2); } x.stroke(); } }
    // a wheel (spokes) at the end, the event's name over it
    const wx = v === 1 ? cx1 - 34 : cx0 + 34, wy = (cy0 + cy1) / 2;
    x.strokeStyle = ac; x.lineWidth = 3.5; x.beginPath(); x.arc(wx, wy, 19, 0, 7); x.stroke(); x.lineWidth = 1.2;
    for (let k = 0; k < 10; k++) { x.beginPath(); x.moveTo(wx, wy); x.lineTo(wx + Math.cos(k * .628) * 18, wy + Math.sin(k * .628) * 18); x.stroke(); }
    x.fillStyle = fg; x.font = 'bold 27px sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle';
    x.fillText((cfg.name || 'Radtag').toUpperCase(), X + W / 2 + (v === 1 ? -22 : 22), wy - 3, W - 100);
    x.font = 'bold 11px sans-serif'; x.fillStyle = ac; x.fillText((cfg.taglines || ['', '', ''])[v] || '', X + W / 2 + (v === 1 ? -22 : 22), wy + 17, W - 100);
    // the cloth's folds (soft vertical light and shade) and the cable ties
    for (let k = 0; k < 9; k++) { x.fillStyle = k % 2 ? 'rgba(255,255,255,.06)' : 'rgba(0,0,0,.07)'; x.fillRect(cx0 + k * (cx1 - cx0) / 9, cy0, (cx1 - cx0) / 9 * .55, cy1 - cy0); }
    x.restore();
    x.fillStyle = '#e8e8e4'; for (const px of [cx0 + 4, (cx0 + cx1) / 2, cx1 - 4]) for (const py2 of [cy0 + 2, cy1 - 3]) x.fillRect(px - 2, py2 - 2, 4, 4);
  });
  // Absperrschranke: red and white diagonal stripes (RSA), a dark rim
  {
    const [X, Y, W, H] = R.board;
    x.save(); x.beginPath(); x.rect(X, Y, W, H); x.clip();
    x.fillStyle = '#f4f4f0'; x.fillRect(X, Y, W, H);
    x.fillStyle = '#c8102e';
    for (let k = -2; k < 18; k++) { x.beginPath(); x.moveTo(X + k * 40, Y + H); x.lineTo(X + k * 40 + 20, Y + H); x.lineTo(X + k * 40 + 20 + H, Y); x.lineTo(X + k * 40 + H, Y); x.fill(); }
    x.restore(); x.strokeStyle = '#3a3a3a'; x.lineWidth = 3; x.strokeRect(X + 1.5, Y + 1.5, W - 3, H - 3);
  }
  // Zeichen 250: a white disc in a red ring (alpha outside)
  {
    const [X, Y, W] = R.sign, cx = X + W / 2, cy = Y + W / 2;
    x.fillStyle = '#c8102e'; x.beginPath(); x.arc(cx, cy, W / 2 - 2, 0, 7); x.fill();
    x.fillStyle = '#f6f6f2'; x.beginPath(); x.arc(cx, cy, W / 2 - 16, 0, 7); x.fill();
  }
  // the plate: "Straße gesperrt"
  {
    const [X, Y, W, H] = R.plate;
    x.fillStyle = '#f6f6f2'; x.fillRect(X, Y, W, H); x.strokeStyle = '#111'; x.lineWidth = 4; x.strokeRect(X + 4, Y + 4, W - 8, H - 8);
    x.fillStyle = '#111'; x.font = 'bold 34px sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('Straße gesperrt', X + W / 2, Y + H / 2 + 2, W - 20);
  }
  { const [X, Y, W, H] = R.back; x.fillStyle = '#8a8e91'; x.fillRect(X, Y, W, H); }   // the back of a sign or board
  // the gantry's banner: START · ZIEL on the event's colours ([osn detail] chevron field, the Hase's waves, a chequered band, soft folds;
  // fictional branding only)
  {
    const [X, Y, W, H] = R.arch;
    x.save(); x.beginPath(); x.rect(X, Y, W, H); x.clip();
    x.fillStyle = '#1d4f91'; x.fillRect(X, Y, W, H);
    x.fillStyle = 'rgba(255,255,255,.07)';
    for (let k = -2; k < 34; k++) { x.beginPath(); x.moveTo(X + k * 36, Y); x.lineTo(X + k * 36 + 18, Y); x.lineTo(X + k * 36 + 54, Y + H * .5); x.lineTo(X + k * 36 + 18, Y + H); x.lineTo(X + k * 36, Y + H); x.lineTo(X + k * 36 + 36, Y + H * .5); x.fill(); }
    x.strokeStyle = '#2f86d0'; x.lineWidth = 3;
    for (let r = 0; r < 3; r++) { x.beginPath(); for (let k = 0; k <= 128; k++) { const px = X + k * W / 128, py = Y + 118 - r * 9 + Math.sin(k * .45 + r * 1.3) * 3.2; k ? x.lineTo(px, py) : x.moveTo(px, py); } x.stroke(); }
    x.fillStyle = '#f2b705'; x.fillRect(X, Y + H - 26, W, 26);
    for (let k = 0; k < 64; k++) { x.fillStyle = k % 2 ? '#111' : '#fff'; x.fillRect(X + k * 16, Y + H - 26 + (k % 2 ? 0 : 13), 16, 13); x.fillRect(X + k * 16, Y + H - 26 + (k % 2 ? 13 : 0), 16, 13); }
    x.font = 'bold 96px sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle';
    x.fillStyle = 'rgba(0,0,0,.35)'; x.fillText('START · ZIEL', X + W / 2 + 3, Y + 75, W - 60);
    x.fillStyle = '#ffffff'; x.fillText('START · ZIEL', X + W / 2, Y + 72, W - 60);
    x.font = 'bold 30px sans-serif'; x.fillStyle = '#f2b705'; x.fillText((cfg.name || 'Radtag').toUpperCase(), X + W / 2, Y + 140, W - 60);
    for (let k = 0; k < 8; k++) { x.fillStyle = k % 2 ? 'rgba(255,255,255,.05)' : 'rgba(0,0,0,.08)'; x.fillRect(X + k * W / 8, Y, W / 16, H); }   // (the cloth's folds)
    x.restore();
  }
  // the Altstadt's banners
  {
    const [X, Y, W, H] = R.banner;
    x.fillStyle = '#f2b705'; x.fillRect(X, Y, W, H);
    x.fillStyle = '#1d4f91'; x.fillRect(X, Y, W, 14); x.fillRect(X, Y + H - 14, W, 14);
    x.fillStyle = 'rgba(29,79,145,.12)'; for (let k = -1; k < 30; k++) { x.beginPath(); x.moveTo(X + k * 40, Y + 14); x.lineTo(X + k * 40 + 20, Y + 14); x.lineTo(X + k * 40 + 44, Y + H / 2); x.lineTo(X + k * 40 + 20, Y + H - 14); x.lineTo(X + k * 40, Y + H - 14); x.lineTo(X + k * 40 + 24, Y + H / 2); x.fill(); }
    x.fillStyle = '#1d4f91'; x.font = 'bold 64px sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(cfg.name || 'Radtag', X + W / 2, Y + H / 2 + 2, W - 60);
    for (let k = 0; k < 10; k++) { x.fillStyle = k % 2 ? 'rgba(255,255,255,.08)' : 'rgba(0,0,0,.06)'; x.fillRect(X + k * W / 10, Y, W / 20, H); }
  }
  // km boards 1…32: white, a blue band with "km", the number big
  for (let n = 1; n <= 32; n++) {
    const X = R.km[0] + ((n - 1) % 16) * 128, Y = R.km[1] + Math.floor((n - 1) / 16) * 128;
    x.fillStyle = '#ffffff'; x.fillRect(X + 2, Y + 2, 124, 124);
    x.fillStyle = '#1d4f91'; x.fillRect(X + 2, Y + 2, 124, 30);
    x.fillStyle = '#ffffff'; x.font = 'bold 24px sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('km', X + 64, Y + 18);
    x.fillStyle = '#111'; x.font = 'bold 68px sans-serif'; x.fillText(String(n), X + 64, Y + 82, 116);
    x.strokeStyle = '#1d4f91'; x.lineWidth = 4; x.strokeRect(X + 2, Y + 2, 124, 124);
    x.strokeStyle = '#f2b705'; x.lineWidth = 2; x.beginPath(); x.arc(X + 108, Y + 17, 9, 0, 7); x.stroke(); x.beginPath(); x.moveTo(X + 99, Y + 17); x.lineTo(X + 117, Y + 17); x.moveTo(X + 108, Y + 8); x.lineTo(X + 108, Y + 26); x.stroke();   // [osn detail] a wheel mark
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}
const uvOf = ([x, y, w, h]) => [x / AW, 1 - (y + h) / AH, (x + w) / AW, 1 - y / AH];   // u0 v0 u1 v1 (canvas y down)
const kmRect = (n) => [R.km[0] + ((n - 1) % 16) * 128, R.km[1] + Math.floor((n - 1) / 16) * 128, 128, 128];

/** Quads into a merged textured mesh: centre c (bottom middle), across-axis r (unit, horizontal), facing n. */
class Quads {
  constructor() { this.P = []; this.N = []; this.U = []; this.I = []; }
  add(c, r, w, h, rect, nrm, { flip = false } = {}) {
    const [u0, v0, u1, v1] = uvOf(rect), b = this.P.length / 3, hw = w / 2;
    const pts = [[-hw, 0], [hw, 0], [hw, h], [-hw, h]];
    const uv = flip ? [[u1, v0], [u0, v0], [u0, v1], [u1, v1]] : [[u0, v0], [u1, v0], [u1, v1], [u0, v1]];
    pts.forEach(([a, y], k) => { this.P.push(c.x + r.x * a + nrm.x * .002, c.y + y, c.z + r.z * a + nrm.z * .002); this.N.push(nrm.x, 0, nrm.z); this.U.push(...uv[k]); });
    this.I.push(b, b + 1, b + 2, b, b + 2, b + 3);
  }
  /** A two-faced board: its face toward n (read from there), its back (the back rect, or the face mirrored). */
  board(c, r, w, h, rect, n, back = R.back) {
    this.add(c, r, w, h, rect, n);
    this.add(c, { x: -r.x, z: -r.z }, w, h, back || rect, { x: -n.x, z: -n.z });   // (its own axis reversed: reads from behind too)
  }
  geometry() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.N, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.U, 2)); g.setIndex(this.I); g.computeBoundingSphere();
    return g;
  }
}

export class EventDay {
  constructor(parent, city, route, index, uniforms, config = {}, quality = 'balanced', renderer = null) {
    this.city = city; this.L = city.landscape; this.route = route; this.index = index; this.cfg = config;
    this.group = new THREE.Group(); this.group.name = 'Event day'; parent.add(this.group);
    this.end = route.turnS || route.total;
    this.chunks = []; this.dispose_ = [];
    const L = this.L;
    // the road frame by outbound metres (as real terrain's frameAt: x, y, z and the flat forward)
    const end = route.turnIdx || route.dist.length - 1;
    this.frameAt = (s) => {
      const i = Math.min(end - 1, Math.max(0, Math.floor(s / 10))), j = i + 1;
      const f = Math.max(0, Math.min(1, (s - route.dist[i]) / (route.dist[j] - route.dist[i] || 1)));
      const dx = index.xs[j] - index.xs[i], dz = index.zs[j] - index.zs[i], l = Math.hypot(dx, dz) || 1;
      return { x: index.xs[i] + dx * f, z: index.zs[i] + dz * f, y: route.ele[i] + (route.ele[j] - route.ele[i]) * f, fx: dx / l, fz: dz / l };
    };
    // free ground for a person, a post or a panel: off the route's road (true distance, every pass), out of the
    // buildings, the water and the heroes' ground
    // [review 3 Dec] and out of the street kit's furniture (benches, bins, planters, racks, shelters, parked cars: as
    // placed, and as planned for chunks not yet dressed), the street trees and lamps, and what the building kit adds
    // outside its footprints (porches, steps, dressing); a person keeps PERSON_WALL off a facade (shopfronts stand
    // up to .9 m proud of the wall)
    this.furn = new Map(); this._newFurn = [];
    this._hookKit(city.streetKit);
    this.clear = (x, z, pad = 0, wall = .45, person = false) => {
      const r = L.routeDist(x, z);
      if (r && r.d < CLEAR + pad) return false;
      const c = L.landAt(x, z);
      if ((c === 3 && !L.bridgeAt(x, z, 0)) || c === 9 || L.pondAt?.(x, z, 1)) return false;   // (LAND.water, LAND.pond)
      // [review 3 Dec] the lakes and rivers of the water field (Rubbenbruchsee is one: not a LAND.water cell), with a
      // margin, and wherever the drawn ground dips under a water level (a bank's edge)
      if (L.waterAt?.(x, z) > .3) return false;
      { const lv = L.waterLevelAt?.(x, z); if (Number.isFinite(lv) && L.heightAt(x, z) < lv + .2) return false; }
      const w = person ? Math.max(wall, PERSON_WALL) : wall;
      if (L.woodsAt?.(x, z)) return false;   // [osn-v2a] (a scene's routeWoods) never inside the woods: the crowd stands in the gaps
      if (city.buildingNear(x, z, w)) return false;
      if (city.heroes?.covers?.(x, z, w)) return false;
      if (city.nearWall?.(x, z, person ? PERSON_WALL : .6)) return false;
      if (person && city.buildingKit?.occupied?.(x, z, .35)) return false;   // (a post or a banner pole may stand under the eaves)
      if (this.furnitureNear(x, z, person ? .35 : .15)) return false;
      const kit = city.streetKit;
      if (kit && (kit.treeNear(x, z, person ? .75 : .4) || kit.lampNear(x, z, person ? .55 : .3))) return false;
      return true;
    };
    // the ground a foot stands on: a street's or a sidewalk's top where there is one (city.js draws them .1–.26 and
    // .06 over the street's line), else the ground
    this.surfaceAt = (x, z) => {
      let h = L.heightAt(x, z);
      for (const o of L.streetsNear(x, z, 2.6)) {
        const st = city.streets[o.k];
        if (st.bridge) continue;
        if (o.edge < .05) h = Math.max(h, o.y + .1 + (city.streetSlots?.[o.k] ?? 0) * .02);
        else if (st.cls >= 2 && st.cls <= 6) h = Math.max(h, o.y + .07);
      }
      return h;
    };
    const rand = randomSequence(5150);
    this.tex = this._own(atlas(config));
    this.mat = this._own(new THREE.MeshStandardMaterial({ map: this.tex, alphaTest: .5, side: THREE.DoubleSide, roughness: .6, metalness: .1 }));
    this.solidMat = this._own(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .55, metalness: .25 }));
    this.quads = new Map(); this.solids = new Map();
    this.stats = { closures: 0, panels: 0, boards: 0, signs: 0, marshals: 0, kmBoards: 0, banners: 0 };
    const marshals = [];
    if (config.closures !== false) this._closures(rand, marshals);
    if (config.startM != null) this._gantry(config.startM);
    if (config.kmBoards !== false) this._kmBoards();
    for (const at of config.banners || []) this._banner(at);
    this._flush();
    if (marshals.length) {
      // one instanced draw per 2 km of road, shown within REACH.marshals (no shadows: the bake has none for them either)
      const mat = this._own(figureMaterial(uniforms.uTime)), by = new Map();
      for (const p of marshals) (by.get(Math.floor(p.s / CHUNK_M)) || by.set(Math.floor(p.s / CHUNK_M), []).get(Math.floor(p.s / CHUNK_M))).push(p);
      this.marshals = [...by].map(([k, list]) => {
        const im = staticCrowdMesh(list, mat, `Marshals (hi-vis) ${(k * CHUNK_M / 1000).toFixed(0)} km`, 'lo');
        im.castShadow = false; im.userData.bake = false; this.group.add(im);
        return im;
      });
      this.stats.marshals = marshals.length;
    }
    // spectators: the race-day kit on the city's free ground (its own banners off: the gantry is ours)
    if (config.crowd?.length) {
      const land = Object.create(L);
      land.frameAt = this.frameAt;
      land.heightAt = this.surfaceAt;
      land.canPlant = (x, z) => this.clear(x, z, .3, PERSON_WALL, true);
      land.creekAt = () => null;
      this.crowd = new RaceDay(this.group, land, route, index, uniforms, { crowd: config.crowd, banners: false, peopleReachM: config.peopleReachM, cardReachM: config.cardReachM ?? 900,
        fromM: config.crowdFromM ?? 0, flags: config.flags, barriers: config.barriers, camps: config.camps, campReachM: 700, shadows: city.route?.scene?.crowdShadows !== false }, quality, renderer);
    }
  }

  _own(x) { this.dispose_.push(x); return x; }

  /**
   * [review 3 Dec] The street kit's furniture, for clear(): a 10 m grid of footprints. The pieces it has planned (OSM
   * points, trail benches, junction corners) go in now; the ones its chunks place as they are dressed (the sidewalks'
   * benches, bins and planters, parked cars) as they are placed — the kit's place() is wrapped on this instance only,
   * so other scenes are untouched. A piece placed after a crowd bucket near it was made drops that bucket (made again,
   * clear of it, on the next frame).
   */
  _hookKit(kit) {
    if (!kit) return;
    for (const b of kit.pending?.values() || []) for (const f of b.furniture || []) if (f.kind && f.kind !== 'car') this._addFurn(f.kind, f.x, f.z, f.yaw || 0, false);
    if (kit.place.eventDay) return;
    const place = kit.place, self = this;
    const watched = function (C, kind, x, z, yaw, opts) {
      const ok = place.call(this, C, kind, x, z, yaw, opts);
      if (ok) self._addFurn(kind, x, z, yaw, true);
      return ok;
    };
    watched.eventDay = true;
    kit.place = watched;
    this._unhook = () => { if (kit.place === watched) kit.place = place; };
  }
  _addFurn(kind, x, z, yaw, placed) {
    const car = kind === 'car', r = car ? 2.5 : FURN_R[kind] ?? .5, k = `${Math.floor(x / 10)},${Math.floor(z / 10)}`;
    let a = this.furn.get(k); if (!a) this.furn.set(k, (a = []));
    a.push({ x, z, r, car, sx: Math.sin(yaw), cz: Math.cos(yaw) });
    if (placed) this._newFurn.push(x, z);
  }
  /** Is (x, z) within `pad` of a piece of the street kit's furniture? */
  furnitureNear(x, z, pad = 0) {
    for (let gx = Math.floor((x - 3) / 10); gx <= Math.floor((x + 3) / 10); gx++) for (let gz = Math.floor((z - 3) / 10); gz <= Math.floor((z + 3) / 10); gz++) {
      for (const f of this.furn.get(`${gx},${gz}`) || []) {
        const dx = x - f.x, dz = z - f.z;
        if (f.car) { const a = dx * f.sx + dz * f.cz, b = dx * f.cz - dz * f.sx; if (Math.abs(a) < 2.4 + pad && Math.abs(b) < 1 + pad) return true; }
        else if (dx * dx + dz * dz < (f.r + pad) * (f.r + pad)) return true;
      }
    }
    return false;
  }
  _q(s) { const k = Math.floor(s / CHUNK_M); if (!this.quads.has(k)) this.quads.set(k, new Quads()); return this.quads.get(k); }
  _b(s) { const k = Math.floor(s / CHUNK_M); if (!this.solids.has(k)) this.solids.set(k, new Builder()); return this.solids.get(k); }

  /** Side streets: where each city street leaves the route's road, a barrier line across it (and more at the big ones). */
  _closures(rand, marshals) {
    const L = this.L, cfg = this.cfg.closures || {}, D = cfg.reachM ?? 6.4, classes = new Set(cfg.classes || [1, 2, 3, 4, 5, 6, 7]);
    const mz = this.cfg.marshals || {};
    const done = [];
    this.city.streets.forEach((st, k) => {
      if (!classes.has(st.cls) || st.pts.length < 2) return;
      // the street every metre, with its distance to the route's road
      const P = [];
      for (let i = 1; i < st.pts.length; i++) {
        const a = st.pts[i - 1], b = st.pts[i], n = Math.max(1, Math.ceil(Math.hypot(b.x - a.x, b.z - a.z)));
        for (let j = i === 1 ? 0 : 1; j <= n; j++) { const f = j / n, x = a.x + (b.x - a.x) * f, z = a.z + (b.z - a.z) * f; const r = L.routeDist(x, z); P.push({ x, z, d: r ? r.d : Infinity, i: r ? r.i : -1 }); }
      }
      const touch = P.map((p) => p.d < ROAD_HALF + .4);
      if (!touch.some(Boolean) || touch.every(Boolean)) return;
      // each run of the street on the route's road: walk out of both ends to where it is D off the road
      for (let a = 0; a < P.length; a++) {
        if (!touch[a] || (a > 0 && touch[a - 1])) continue;
        let b = a; while (b + 1 < P.length && touch[b + 1]) b++;
        for (const [from, dir] of [[a, -1], [b, 1]]) {
          let j = from;
          while (j + dir >= 0 && j + dir < P.length && !touch[j + dir] && P[j].d < D) j += dir;
          if (P[j].d < D || touch[j]) continue;   // the street ends (or comes back) before it is clear of the road
          let far = j; while (far + dir >= 0 && far + dir < P.length && P[far].d < D + 4) far += dir;
          if (P[far].d < D + 3) continue;          // a stub
          const p = P[j], q = P[Math.max(0, Math.min(P.length - 1, j + dir * 2))], o = P[Math.max(0, Math.min(P.length - 1, j - dir * 2))];
          const tx = q.x - o.x, tz = q.z - o.z, tl = Math.hypot(tx, tz) || 1;
          const s = this.route.dist[Math.max(0, p.i)] ?? 0;
          if (s > this.end || done.some((c) => Math.hypot(c.x - p.x, c.z - p.z) < 4)) continue;
          done.push({ x: p.x, z: p.z });
          this._closeAt(p.x, p.z, tx / tl * dir, tz / tl * dir, st, s, rand, marshals, mz);
        }
        a = b;
      }
    });
  }

  /** A barrier line across a street at (x, z), the street leading away from the route along (ox, oz). */
  _closeAt(x, z, ox, oz, st, s, rand, marshals, mz) {
    const L = this.L, rx = -oz, rz = ox, H = this.surfaceAt;   // across the street
    const big = st.cls <= 4 || st.width >= 9;
    const W = Math.min(16, st.width + (st.cls <= 6 ? 2.2 : 1)), n = Math.max(1, Math.round(W / 2)), q = this._q(s), b = this._b(s);
    let placed = 0;
    for (let k = 0; k < n; k++) {
      const a0 = -W / 2 + k * W / n, a1 = a0 + W / n;
      const A = { x: x + rx * a0, z: z + rz * a0 }, B = { x: x + rx * a1, z: z + rz * a1 }, C = { x: (A.x + B.x) / 2, z: (A.z + B.z) / 2 };
      if (![A, B, C].every((p) => this.clear(p.x, p.z, 0, .3))) continue;
      const cy = Math.min(H(A.x, A.z), H(B.x, B.z), H(C.x, C.z)) - .02;
      // [osn detail] about every third panel of a closure carries a banner (a stable pick by the street's metre and the panel)
      const hs = Math.abs(Math.sin((s * .37 + k * 7.3) * 12.9898) * 43758.5453) % 1, pick = this.cfg.barrierBanners === false ? 3 : Math.floor(hs * 3 + (k % 2 ? .4 : 0));   // (not the seeded `rand`: the rest of the event's placing stays as it was)
      q.add({ x: C.x, y: cy, z: C.z }, { x: rx, z: rz }, Math.hypot(B.x - A.x, B.z - A.z), 1.1, pick < 3 && big ? R[BANNER_VARIANTS[pick]] : R.gitter, { x: -ox, z: -oz });
      placed++;
    }
    if (!placed) return;
    this.stats.closures++; this.stats.panels += placed;
    if (big) {
      // the red-white board 1.4 m further out, on two feet, and the sign at the street's right-hand edge facing the traffic
      const bx = x + ox * 1.4, bz = z + oz * 1.4, bw = Math.min(3, W * .45);
      if (this.clear(bx, bz) && this.clear(bx + rx * bw / 2, bz + rz * bw / 2) && this.clear(bx - rx * bw / 2, bz - rz * bw / 2)) {
        const by = H(bx, bz);
        q.board({ x: bx, y: by + .75, z: bz }, { x: -rx, z: -rz }, bw, .28, R.board, { x: ox, z: oz }, R.board);
        for (const a of [-bw / 2 + .15, bw / 2 - .15]) {
          const fx = bx + rx * a, fz = bz + rz * a;
          b.add(box(.05, .78, .05), M(fx, by, fz), '#d9d9d4'); b.add(box(.5, .08, .25), M(fx, by, fz, 1, 1, 1, Math.atan2(ox, oz)), '#c8102e');
        }
        this.stats.boards++;
      }
      const side = st.oneway ? 1 : 1, sx = x + ox * 2.4 - rx * (W / 2 + .3) * side, sz = z + oz * 2.4 - rz * (W / 2 + .3) * side;
      if (this.clear(sx, sz, .4)) {
        const sy = H(sx, sz);
        b.add(cyl(.035, .035, 2.6, 6), M(sx, sy, sz), '#9a9d9f'); this._addFurn('post', sx, sz, 0, false);
        const face = { x: ox, z: oz }, across = { x: -rx, z: -rz };
        q.board({ x: sx + ox * .05, y: sy + 1.95, z: sz + oz * .05 }, across, .6, .6, R.sign, face);
        q.board({ x: sx + ox * .05, y: sy + 1.55, z: sz + oz * .05 }, across, .62, .2, R.plate, face);
        this.stats.signs++;
      }
    }
    (this.closedAt ||= []).push(Math.round(s));
    // marshals: at the big junctions and in the marshals' stretches (the Altstadt, the east loop), at the barrier line's
    // ends, the route side ("marshals": one { fromM, toM } or a list of them)
    if (big || (Array.isArray(mz) ? mz : [mz]).some((m) => s >= (m.fromM ?? Infinity) && s <= (m.toM ?? -Infinity))) {
      const count = big ? 2 : 1;
      for (let m = 0; m < count; m++) {
        const side = m ? -1 : 1, px = x - ox * .9 + rx * side * (W / 2 - .6), pz = z - oz * .9 + rz * side * (W / 2 - .6);
        if (!this.clear(px, pz, .4)) continue;
        const look = randomLook(rand, { kids: 0, skirts: 0, caps: .2, packs: 0, jackets: 0, hoodies: 0 });
        look.top = 'vest'; look.fixed = true; look.shirt = new THREE.Color('#d7e824'); look.bits |= FIT.JACKET | FIT.SLEEVES | FIT.LONG_PANTS; look.bits &= ~FIT.SKIRT; look.pants = new THREE.Color('#23272e');
        const clip = rand() < .35 ? CLIP.wave : rand() < .5 ? CLIP.look : CLIP.idle;
        marshals.push({ s, look, x: px, y: H(px, pz), z: pz, yaw: Math.atan2(-ox, -oz) + (rand() - .5) * .6, clip, phase: rand(), rate: clipRate(clip) * (.85 + rand() * .3) });
      }
    }
  }

  /** The start/finish gantry: two truss towers clear of the road, a beam and the two-faced banner. */
  _gantry(at) {
    const f = this.frameAt(at), rx = -f.fz, rz = f.fx, H = this.surfaceAt;
    let half = 6.3;
    while (half < 9 && ![1, -1].every((sd) => this.clear(f.x + rx * half * sd, f.z + rz * half * sd, .3, .2))) half += .3;
    const top = 6.2, b = this._b(at), q = this._q(at), yaw = Math.atan2(f.fx, f.fz);
    const yb = Math.max(f.y, ...[1, -1].map((sd) => H(f.x + rx * half * sd, f.z + rz * half * sd)));
    for (const sd of [1, -1]) {
      const tx = f.x + rx * half * sd, tz = f.z + rz * half * sd, ty = H(tx, tz);
      this._addFurn('gantry', tx, tz, 0, false);   // (the crowd keeps off its towers and ballast)
      // a 40 cm square truss: four chords and rungs, on a ballast block
      for (const [cx, cz] of [[-.2, -.2], [.2, -.2], [.2, .2], [-.2, .2]]) b.add(box(.06, f.y + top - ty + .4, .06), M(tx + rx * cx + f.fx * cz, ty, tz + rz * cx + f.fz * cz), '#d6d9dc');
      for (let h = .5; h < f.y + top - ty; h += .5) b.add(box(.44, .04, .44), M(tx, ty + h, tz, 1, 1, 1, yaw), '#c9ccd0');
      b.add(box(1.1, .5, 1.1), M(tx, ty - .05, tz, 1, 1, 1, yaw), '#7d8287');
    }
    const span = half * 2 + .4;
    b.add(box(span, .45, .45), M(f.x, yb + top, f.z, 1, 1, 1, yaw), '#d6d9dc');   // (box x along the road's right)
    q.board({ x: f.x, y: yb + top - 1.55, z: f.z }, { x: rx, z: rz }, Math.min(span - 1.2, 9), 1.55, R.arch, { x: -f.fx, z: -f.fz }, null);
    this.stats.gantry = { atM: at, halfSpanM: half };
  }

  /** Km boards for the lap, on the rider's right: the way out at s, the way back (s > turnS) at mirrorM − s, left. */
  _kmBoards() {
    const r = this.route, total = r.total, turn = r.turnS || total, mirror = r.mirrorM ?? total;
    for (let n = 1; n * 1000 < total - 150 && n <= 32; n++) {
      const s = n * 1000, back = s > turn, out = back ? mirror - s : s;
      if (out < 0 || out > this.end) continue;
      const f = this.frameAt(out), side = back ? -1 : 1, rx = -f.fz * side, rz = f.fx * side, fx = f.fx * side, fz = f.fz * side;
      let lat = CLEAR + .5, x, z;
      for (; lat < 9; lat += .4) { x = f.x + rx * lat; z = f.z + rz * lat; if (this.clear(x, z, .3, .3)) break; }
      if (lat >= 9) continue;
      const y = this.surfaceAt(x, z), b = this._b(out), q = this._q(out);
      b.add(cyl(.04, .04, 2.1, 6), M(x, y, z), '#8a8e91'); this._addFurn('post', x, z, 0, false);
      q.board({ x, y: y + 1.55, z }, { x: rx, z: rz }, .75, .75, kmRect(n), { x: -fx, z: -fz });
      this.stats.kmBoards++;
    }
  }

  /** A banner across the road on two poles (the Altstadt). */
  _banner(at0) {
    // (its poles clear of the street kit's furniture, trees and lamps: where they can't stand, a few metres on or back)
    let at = at0, f, rx, rz, half = 9;
    for (const d of [0, 3, -3, 6, -6, 9, -9]) {
      at = at0 + d; f = this.frameAt(at); rx = -f.fz; rz = f.fx; half = 4.8;
      while (half < 9 && ![1, -1].every((sd) => this.clear(f.x + rx * half * sd, f.z + rz * half * sd, .2, 0))) half += .3;   // (a pole may stand against a facade)
      if (half < 9) break;
    }
    if (half >= 9) return;
    const b = this._b(at), q = this._q(at), top = 5.4;
    for (const sd of [1, -1]) { const x = f.x + rx * half * sd, z = f.z + rz * half * sd, y = this.surfaceAt(x, z); this._addFurn('post', x, z, 0, false); b.add(cyl(.06, .07, f.y + top - y + .4, 6), M(x, y, z), '#3d4652'); }
    q.board({ x: f.x, y: f.y + top - 1, z: f.z }, { x: rx, z: rz }, Math.min(half * 2 - .6, 8), 1, R.banner, { x: -f.fx, z: -f.fz }, null);
    this.stats.banners++;
  }

  _flush() {
    for (const [k, q] of this.quads) {
      if (!q.I.length) continue;
      const g = this._own(q.geometry()), m = new THREE.Mesh(g, this.mat);
      m.name = `Event day: barriers, boards and signs ${(k * CHUNK_M / 1000).toFixed(0)} km`; m.userData.bake = false; m.userData.sign = true;
      this.group.add(m); this.chunks.push(m);
    }
    for (const [k, b] of this.solids) {
      if (!b.pos.length) continue;
      const g = this._own(b.build()); g.computeBoundingSphere();
      const m = new THREE.Mesh(g, this.solidMat);
      m.name = `Event day: posts and gantry ${(k * CHUNK_M / 1000).toFixed(0)} km`; m.userData.bake = false; m.castShadow = true;
      this.group.add(m); this.chunks.push(m);
    }
  }

  tick(dt, camera) {
    const cam = camera.position || camera;
    for (const m of this.chunks) { const b = m.geometry.boundingSphere; m.visible = !b || Math.hypot(b.center.x - cam.x, b.center.z - cam.z) - b.radius < REACH.kit; }
    for (const m of this.marshals || []) { const b = m.boundingSphere; m.visible = !b || Math.hypot(b.center.x - cam.x, b.center.z - cam.z) - b.radius < REACH.marshals; }
    if (this._newFurn.length && this.crowd?.pool) this._dropBuckets();
    this.crowd?.tick(dt, camera);
  }

  /** [review 3 Dec] Furniture placed since the last frame: the crowd buckets made near it are made again (clear of it). */
  _dropBuckets() {
    const F = this._newFurn, cr = this.crowd;
    this._newFurn = [];
    let dropped = 0;
    for (const b of cr.buckets) {
      if (!b.people) continue;
      for (let i = 0; i < F.length; i += 2) {
        if (Math.abs(F[i] - b.x) > 24 || Math.abs(F[i + 1] - b.z) > 24) continue;
        b.people = null; b.block = null; cr.cache--; dropped++;
        break;
      }
    }
    if (dropped) { cr.frontBuckets = (cr.frontBuckets || []).filter((b) => b.people); cr._waiting = true; }
  }

  dispose() {
    this._unhook?.();
    this.crowd?.dispose(); for (const m of this.marshals || []) m.dispose?.();
    this.dispose_.forEach((x) => x.dispose?.());
    this.group.removeFromParent();
  }
}
