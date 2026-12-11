// Long Valley — the countryside (10 Dec 2026, Project doc claude/long-valley-variety-plan.md; user: "Find other areas that
// lack variety or interest", "Adding small houses or little buildings that dot the countryside. Use blender for assets",
// horizon landmarks — "windmill on a ridge, field chapels with spires, ruined abbey or castle, standing stones" — and
// "climb km signs with gradient, numbered hairpins, road graffiti"). Placed by tools/longvalley/placements/country.py:
//
//   lv_country   the kit's pieces along the rides' empty stretches (the Corniche plateau's windmill and hamlet, the abbey
//                over the Route de la Brume, the keep on the Haut-Col, Combe de Fer's clearing with its dolmen and menhirs,
//                the Lande's alignment and chapel, the château and its terraces on the Route des Vignes, the lake's
//                pontoon, the headland's customs hut and sailors' chapel, the desert's caravanserai and arches…); the
//                windmill's sails turning (tick); the climbs' km bornes (the next km's gradient), numbered bends, road paint
//
// The pieces come from the Blender kits models/longvalley/country.json and countryprops.json (tools/blender/longvalley/
// country.py, countryprops.py), each with LOD1 and LOD2 copies. Rendering by distance (the LOD guidelines): the pieces are
// merged per 400 m cell and per reach — props, buildings, horizon landmarks — into three meshes (LOD0, LOD1, LOD2) shown in
// distance bands (graph-heroes.js distanceLods); nothing is drawn past a reach's last band. Heights are read at run time.
import * as THREE from '../../../../../vendor/three.js';
import { appendKit, placeAt } from '../../city/kit-loader.js';
import { MeshBuilder } from '../../core/mesh-builder.js';
import { litMaterial } from '../../materials/lit.js';
import { roadPaint } from '../../effects/road-paint.js';
import { staticCrowdMesh, figureMaterial, randomLook, CLIP } from '../../life/figures/people.js';   // ([11 Dec] the cafés' customers)

/** Distance bands per reach (m from the cell's bounding sphere): [LOD0 to, LOD1 to, LOD2 to]. */
export const COUNTRY_BANDS = { prop: [110, 320, 650], bldg: [220, 800, 2400], hero: [380, 1500, 6500] };
const CELL_M = 400;
// the printed faces: an atlas of 8 × 8 cells of 128 × 128 (the bornes: white, a yellow cap with the summit's name; the bend
// boards: the blue-on-white "VIRAGE n")
const ATLAS = 1024, CELL = 128, COLS = ATLAS / CELL, MAX_FACES = COLS * 16;   // (up to 1024 × 2048: the bornes, bends, village and direction signs)
const canvasOf = (w, h) => (typeof document !== 'undefined' ? Object.assign(document.createElement('canvas'), { width: w, height: h }) : typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(w, h) : null);
const fit = (g, text, size, w, weight = 'bold') => { g.font = `${weight} ${size}px sans-serif`; while (g.measureText(text).width > w && size > 8) { size -= 1; g.font = `${weight} ${size}px sans-serif`; } return size; };

function signAtlas(faces) {
  const rows = Math.ceil(faces.length / COLS), cv = canvasOf(ATLAS, rows * CELL), g = cv?.getContext?.('2d'); if (!g) return null;
  faces.forEach((f, k) => {
    const x = (k % COLS) * CELL, y = Math.floor(k / COLS) * CELL;
    g.save(); g.translate(x, y);
    g.textAlign = 'center'; g.textBaseline = 'middle';
    if (f.kind === 'borne') {
      g.fillStyle = '#f4f1ea'; g.fillRect(0, 0, CELL, CELL);
      g.fillStyle = '#e3b21f'; g.fillRect(0, 0, CELL, 40);
      g.fillStyle = '#1d1d1f'; fit(g, f.lines[0], 17, CELL - 10); g.fillText(f.lines[0], CELL / 2, 20);
      fit(g, f.lines[1], 14, CELL - 12, '600'); g.fillText(f.lines[1], CELL / 2, 54);
      g.fillStyle = '#b0261e'; fit(g, f.lines[2], 18, CELL - 10); g.fillText(f.lines[2], CELL / 2, 80);
      g.fillStyle = '#1d1d1f'; fit(g, f.lines[3], 17, CELL - 10); g.fillText(f.lines[3], CELL / 2, 106);
      g.strokeStyle = '#2a2a2a'; g.lineWidth = 3; g.strokeRect(1.5, 1.5, CELL - 3, CELL - 3);
    } else {
      // (the boards' panel is 3:2: drawn in a 192 × 128 box squeezed into the cell, so the letters read upright on it)
      const W = 192; g.scale(CELL / W, 1);
      g.fillStyle = '#ffffff'; g.fillRect(0, 0, W, CELL);
      if (f.kind === 'direction') {   // ([11 Dec] the junctions' white French signs: a black border, a row per place with its arrow)
        g.fillStyle = '#ffffff'; g.fillRect(0, 0, W, CELL); g.strokeStyle = '#1d1d1f'; g.lineWidth = 5; g.strokeRect(4, 4, W - 8, CELL - 8);
        const n = f.lines.length, rh = (CELL - 16) / n;
        f.lines.forEach((ln, i) => {
          const y = 8 + rh * (i + .5), [arrow, ...rest] = ln.split(' '), km = rest.pop(), name = rest.join(' ');
          g.fillStyle = '#1d1d1f'; g.textAlign = 'left'; fit(g, arrow, Math.min(30, rh * .8), 28); g.fillText(arrow, 12, y + 1);
          fit(g, name, Math.min(24, rh * .62), W - 90, '600'); g.fillText(name, 40, y + 1);
          g.textAlign = 'right'; fit(g, km, Math.min(24, rh * .62), 40); g.fillText(km, W - 12, y + 1);
          if (i) { g.fillRect(8, 8 + rh * i - 1, W - 16, 2); }
        });
        g.textAlign = 'center';
      } else if (f.kind === 'virage') {
        g.strokeStyle = '#1f4fa0'; g.lineWidth = 8; g.strokeRect(7, 7, W - 14, CELL - 14);
        g.fillStyle = '#1f4fa0'; fit(g, f.lines[0], 26, W - 30); g.fillText(f.lines[0], W / 2, 34);
        fit(g, f.lines[1], 64, W - 40); g.fillText(f.lines[1], W / 2, 84);
      } else {
        g.strokeStyle = '#c8102e'; g.lineWidth = 12; g.strokeRect(9, 9, W - 18, CELL - 18);
        g.fillStyle = '#1d1d1f'; fit(g, f.lines[0], 34, W - 40); g.fillText(f.lines[0], W / 2, CELL / 2 + 2);
        if (f.out) { g.strokeStyle = '#c8102e'; g.lineWidth = 9; g.beginPath(); g.moveTo(18, CELL - 22); g.lineTo(W - 18, 22); g.stroke(); }
      }
    }
    g.restore();
  });
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}

export function countryModels(ctx) {
  const { local, L, host, glows } = ctx;
  // ([11 Dec] user: "time-of-day life — lit windows and lamps at dusk") the lamps by the doors and the lit windows on the
  // kit's lived-in buildings: across the front as fractions of the piece's width, at a height in m (the night glows)
  const GLOW = { lv_clongere: [[-.25, 1.9], [.22, 1.9]], lv_cchateau: [[-.3, 2.2], [0, 2.4], [.3, 2.2], [-.15, 5.6], [.15, 5.6]],
    lv_cchapel_gable: [[0, 2.7]], lv_cchapel_spire: [[0, 2.7]], lv_csailors_chapel: [[0, 2.5]], lv_ccustoms_hut: [[.2, 1.8]],
    lv_cwindmill: [[0, 2.4]], lv_cciderpress: [[0, 2.3]], lv_lcafe: [[-.35, 2.4], [0, 2.4], [.35, 2.4]] };
  const addGlows = (name, x, y, z, yaw, s) => {
    const G = GLOW[name], g = kitGeo(name); if (!G || !g || !glows) return;
    if (!g.boundingBox) g.computeBoundingBox();
    const b = g.boundingBox, w = (b.max.x - b.min.x) * s, c = Math.cos(yaw), sn = Math.sin(yaw), fz = b.max.z * s + .25;
    for (const [fx, h] of G) { const lx = fx * w; glows.push({ x: x + lx * c + fz * sn, y: y + h * s, z: z - lx * sn + fz * c, size: 1.7, color: '#ffd49a' }); }
  };
  const tris = {};
  const H = (x, z) => L.heightAt(x, z);
  const kitGeo = (name, lv = 0) => (lv ? host.kits?.get(`${name}-lod${lv}`) : null) || host.kits?.get(name) || null;
  const cells = new Map();       // `${reach}:${cx},${cz}` → { reach, lods: [MeshBuilder ×3] }
  // ([11 Dec] user: "Seated café people") the café terraces' customers: the kit's chairs round its three tables (found in
  // the lv_lcafe geometry: seats at ~0.47 m, tables at ~0.75 m), about three in five taken, facing their table
  const CAFE = { tables: [[-2.1, -.3], [0, .1], [2, -.3]], seats: [[-2, .4, 0], [-2.1, -.75, 0], [-2.6, -.25, 0], [-.25, .68, 1], [.15, -.5, 1], [.65, .15, 1], [1.95, -.78, 2], [2.25, .3, 2]] };
  const sitters = [];
  let sRand = 9137; const rnd2 = () => { sRand = (sRand * 16807) % 2147483647; return sRand / 2147483647; };
  const addCafePeople = (x, y, z, yaw, s) => {
    const c = Math.cos(yaw), sn = Math.sin(yaw), W = (lx, lz) => [x + (lx * c + lz * sn) * s, z + (-lx * sn + lz * c) * s];
    for (const [sx, sz, t] of CAFE.seats) {
      if (rnd2() > .62) continue;
      const [px, pz] = W(sx, sz), [tx, tz] = W(...CAFE.tables[t]);
      sitters.push({ look: randomLook(rnd2, { kids: .08 }), x: px, y, z: pz, yaw: Math.atan2(tx - px, tz - pz), clip: CLIP.sit, phase: rnd2(), rate: 1 / 7 });
    }
  };
  const sails = [];              // the windmills' sails: { group, rotor, meshes }
  const T = new MeshBuilder();   // the signs' printed faces
  const Pn = new MeshBuilder();  // the road paint
  const RP = roadPaint({ seed: 41 });
  const faces = [];              // atlas cells (unique texts)
  const uvs = [];                // [first vertex, column, row]: the faces' UVs, set once the atlas's height is known
  const owned = [];
  let missing = 0, skipped = 0;

  const cellOf = (reach, x, z) => {
    const key = `${reach}:${Math.floor(x / CELL_M)},${Math.floor(z / CELL_M)}`;
    let c = cells.get(key);
    if (!c) { c = { reach, lods: [0, 1, 2].map(() => { const B = new MeshBuilder({ aTrim: 2 }); B.cur.aTrim = [0, -1000]; return B; }) }; cells.set(key, c); }
    return c;
  };
  /** A kit piece into its cell's three LOD builders (scaled, turned, at (x, y, z)). */
  const put = (name, reach, x, y, z, yaw, s = 1) => {
    const g = kitGeo(name); if (!g) { missing++; return false; }
    const c = cellOf(reach, x, z), m = placeAt(x, y, z, yaw, s);
    for (let lv = 0; lv < 3; lv++) appendKit(c.lods[lv], kitGeo(name, lv), m);
    tris[name] = (tris[name] || 0) + g.attributes.position.count / 3;   // (approx.: vertices / 3 for the LOD0 piece)
    return true;
  };
  /** The lowest ground under a piece's footprint (its bounding box turned by yaw), and the rise across it. */
  const ground = (g, x, z, yaw, s = 1) => {
    if (!g.boundingBox) g.computeBoundingBox();
    const b = g.boundingBox, c = Math.cos(yaw), sn = Math.sin(yaw);
    let lo = Infinity, hi = -Infinity;
    for (const fx of [0, .5, 1]) for (const fz of [0, .5, 1]) {
      const a = (b.min.x + (b.max.x - b.min.x) * fx) * s, bz = (b.min.z + (b.max.z - b.min.z) * fz) * s;
      const h = H(x + a * c + bz * sn, z - a * sn + bz * c); lo = Math.min(lo, h); hi = Math.max(hi, h);
    }
    return { lo, rise: hi - lo, r: Math.hypot(b.max.x - b.min.x, b.max.z - b.min.z) * s / 2 };
  };
  const wet = (x, z) => (L.waterAt ? L.waterAt(x, z) : 0);
  const clearOf = (x, z, r) => (L.wayDist ? L.wayDist(x, z, r + 3) >= Math.min(r, 6) + 1 : true) && !houseAt(x, z, r);
  /** A house's footprint within r of (x, z) (the map's own buildings: the farmsteads and cottages world.py adds nearby). */
  const houseAt = (x, z, r) => { const kg = host.keepGrid; host.keepGrid = null; try { return !!host.buildingNear?.(x, z, r); } finally { host.keepGrid = kg; } };
  /** The yaw that turns a piece's front (the kit's −Y, the scene's +Z) toward (dx, dz). */
  const faceYaw = (dx, dz) => Math.atan2(dx, dz);
  /** The height of the nearest way's deck within r of (x, z) (its graph samples), or the ground's. */
  const roadY = (x, z, r = 12) => {
    L.wayDist?.(x, z, 0);
    let best = null, bd = r;
    const grid = host._segGrid; if (!grid) return H(x, z);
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

  /** One placement: the first of its spots that's dry, clear of the ways and not too steep (pushed further off the road
   *  if it sits on one), on the lowest ground under it. */
  function placeItem(it) {
    const g = kitGeo(it.a); if (!g) { missing++; return; }
    const s = it.s || 1, f = it.f ? local(it.f[0], it.f[1]) : null;
    let spots = it.p.map(([la, lo]) => local(la, lo));
    if (it.tag === 'seaward' && spots.length > 1) spots.sort((a, b) => H(a.x, a.z) - H(b.x, b.z));
    if (it.tag === 'shore') return placeShore(it, g, f, spots);
    if (it.edge != null) return placeEdge(it, g, f, spots[0]);
    if (it.front) return placeFront(it, g, f, spots[0]);
    for (const p0 of spots) {
      // (pushed away from the road in steps until it's clear: a piece never sits on a way)
      const ox = f ? p0.x - f.x : 0, oz = f ? p0.z - f.z : 0, ol = Math.hypot(ox, oz) || 1;
      for (let push = 0; push <= 24; push += 6) {
        const x = p0.x + ox / ol * push, z = p0.z + oz / ol * push;
        const yaw = it.yaw != null ? it.yaw : f ? faceYaw(f.x - x, f.z - z) : 0;
        const gd = ground(g, x, z, yaw, s);
        if (!clearOf(x, z, gd.r * .8) || wet(x, z)) continue;
        if (gd.rise > Math.max(it.reach === 'bldg' ? 2 : 3, gd.r * (it.reach === 'bldg' ? .25 : .5))) continue;   // (too steep here: further off, or the other spot — a bank barn's uphill wall in the slope is fine, a hall floating is not)
        if (!put(it.a, it.reach, x, gd.lo - .12 * Math.max(1, gd.rise), z, yaw, s)) return;
        addGlows(it.a, x, gd.lo - .12 * Math.max(1, gd.rise), z, yaw, s);
        if (it.a === 'lv_lcafe') addCafePeople(x, gd.lo - .12 * Math.max(1, gd.rise), z, yaw, s);
        host.addKeepOut?.(x, z, gd.r + (it.reach === 'hero' ? 22 : it.reach === 'bldg' ? 6 : 1));   // (a landmark stands in its own clearing: the woods keep back)
        (host.lvCountryPlaced ||= []).push([it.a, Math.round(x), Math.round(z)]);   // (QC: where each piece went)
        if (it.tag === 'windmill') addSails(x, gd.lo - .12 * Math.max(1, gd.rise), z, yaw, s);
        return;
      }
    }
    // (no spot as given: a landmark or a building looks round its first spot, 20–90 m out, for the flattest clear ground)
    if (it.reach !== 'prop' && f) {
      let best = null;
      for (let r = 20; r <= 90; r += 14) for (let a = 0; a < 6.283; a += .5236) {
        const x = spots[0].x + Math.cos(a) * r, z = spots[0].z + Math.sin(a) * r, yaw = it.yaw != null ? it.yaw : faceYaw(f.x - x, f.z - z);
        const gd = ground(g, x, z, yaw, s); if (!clearOf(x, z, gd.r * .8) || wet(x, z)) continue;
        if (!best || gd.rise < best.gd.rise) best = { x, z, yaw, gd };
      }
      if (best && best.gd.rise < Math.max(4, best.gd.r * .6)) {
        const { x, z, yaw, gd } = best, y = gd.lo - .12 * Math.max(1, gd.rise);
        if (put(it.a, it.reach, x, y, z, yaw, s)) {
          addGlows(it.a, x, y, z, yaw, s); if (it.a === 'lv_lcafe') addCafePeople(x, y, z, yaw, s); host.addKeepOut?.(x, z, gd.r + (it.reach === 'hero' ? 22 : 6));
          (host.lvCountryPlaced ||= []).push([it.a, Math.round(x), Math.round(z)]);
          if (it.tag === 'windmill') addSails(x, y, z, yaw, s);
          return;
        }
      }
    }
    skipped++; (host.lvCountrySkipped ||= []).push(it.a);
  }
  /** ([11 Dec] Phase 1 check: the cafés had been pushed back behind the houses, out of sight) a piece that belongs on the
   *  street — a café terrace, a memorial: in the open between the road and the houses, 5–12 m from the road's centre,
   *  looked for up to 70 m either way along the road; facing it. */
  function placeFront(it, g, f, p0) {
    const s = it.s || 1, ox = p0.x - f.x, oz = p0.z - f.z, ol = Math.hypot(ox, oz) || 1, nx = ox / ol, nz = oz / ol, tx = -nz, tz = nx;
    for (const along of [0, 8, -8, 16, -16, 24, -24, 34, -34, 46, -46, 58, -58, 70, -70]) for (const side of [1, -1]) for (const d of [Math.min(ol, 16), 6, 8, 10, 12]) {
      const x = f.x + tx * along + nx * d * side, z = f.z + tz * along + nz * d * side, yaw = faceYaw(-nx * side, -nz * side);
      const gd = ground(g, x, z, yaw, s);
      if (wet(x, z) || gd.rise > 1.2 || houseAt(x, z, gd.r * .9) || (L.wayDist && L.wayDist(x, z, gd.r + 3) < gd.r * .7)) continue;
      const y = gd.lo - .04;
      if (!put(it.a, it.reach, x, y, z, yaw, s)) return;
      addGlows(it.a, x, y, z, yaw, s); if (it.a === 'lv_lcafe') addCafePeople(x, y, z, yaw, s);
      host.addKeepOut?.(x, z, gd.r + 1); (host.lvCountryPlaced ||= []).push([it.a, Math.round(x), Math.round(z)]);
      return;
    }
    skipped++; (host.lvCountrySkipped ||= []).push(it.a);
  }
  /** A piece at the road's edge (snow poles, the bends' parapets): stepped out from the road's centre until it's `edge` m
   *  clear of the way, at the ground there; its yaw as given (along the road). */
  function placeEdge(it, g, f, p) {
    let { x, z } = p; const ox = x - f.x, oz = z - f.z, ol = Math.hypot(ox, oz) || 1;
    for (let k = 0; k < 12 && L.wayDist && L.wayDist(x, z, it.edge + 2) < it.edge; k++) { x += ox / ol * .4; z += oz / ol * .4; }
    if (wet(x, z)) { skipped++; return; }
    const y = Math.min(H(x, z), roadY(x, z) + .2) - .06;
    put(it.a, 'prop', x, y, z, it.yaw ?? 0, it.s || 1);
  }
  /** The pontoon: from the shore out over the water — the first wet ground on the line from the road through its spots. */
  function placeShore(it, g, f, spots) {
    for (const p of spots) {
      const dx = p.x - f.x, dz = p.z - f.z, l = Math.hypot(dx, dz) || 1;
      for (let d = 6; d < 160; d += 2) {
        const x = f.x + dx / l * d, z = f.z + dz / l * d;
        if (!wet(x, z)) continue;
        const y = L.poolAt ? L.poolAt(x, z) : H(x, z);
        put(it.a, 'prop', x - dx / l * 4, y - .25, z - dz / l * 4, Math.atan2(-dz, dx), it.s || 1);   // (its +X out over the water)
        return;
      }
    }
    skipped++;
  }
  /** The windmill's sails: their hub on the tower (the kit's hub at Blender (0, −3, 11): the scene's (0, 11, 3)), turning
   *  about the tower's front axis; LOD0 near, LOD1 to the tower's own reach. */
  function addSails(x, y, z, yaw, s) {
    const g0 = kitGeo('lv_cwindmill_sails'); if (!g0) return;
    const group = new THREE.Group(); group.position.set(x + Math.sin(yaw) * 3 * s, y + 11 * s, z + Math.cos(yaw) * 3 * s); group.rotation.y = yaw; group.scale.setScalar(s);
    const rotor = new THREE.Group(); group.add(rotor);
    const meshes = [0, 1].map((lv) => {
      const B = new MeshBuilder({ aTrim: 2 }); B.cur.aTrim = [0, -1000]; appendKit(B, kitGeo('lv_cwindmill_sails', lv), new THREE.Matrix4());
      const m = new THREE.Mesh(B.geometry(), host.lvTrimMaterial || host.solidMaterial); m.name = `Long Valley windmill sails${lv ? ' lod1' : ''}`; m.castShadow = lv === 0;
      owned.push(m.geometry); rotor.add(m); return m;
    });
    host.group.add(group);
    sails.push({ group, rotor, meshes, x: group.position.x, z: group.position.z });
    (host.distanceLods ||= []).push({ x: group.position.x, z: group.position.z, r: 12 * s, bands: [[meshes[0], 0, COUNTRY_BANDS.hero[0]], [meshes[1], COUNTRY_BANDS.hero[0], COUNTRY_BANDS.hero[1]]] });
    tris['lv_cwindmill_sails'] = g0.attributes.position.count / 3;
  }

  /** A borne or a bend board: the Blender piece, and its printed face on the kit's front (the scene's +Z). */
  function placeSign(sg) {
    const name = sg.kind === 'borne' ? 'lv_cborne' : 'lv_csignpost', g = kitGeo(name); if (!g) { missing++; return; }
    const f = local(sg.f[0], sg.f[1]);
    const c0 = sg.c ? local(sg.c[0], sg.c[1]) : null;
    for (const [la, lo] of [sg.p, sg.side]) {
      let { x, z } = local(la, lo);
      // (out across the verge until it's ~1.2 m clear of the way's edge: from the road's centre through the spot)
      if (c0) { const ox = x - c0.x, oz = z - c0.z, ol = Math.hypot(ox, oz) || 1; for (let k = 0; k < 16 && L.wayDist && L.wayDist(x, z, 4) < 1.2; k++) { x += ox / ol * .5; z += oz / ol * .5; } }
      if (wet(x, z)) continue;
      const yaw = faceYaw(f.x - x, f.z - z), y = Math.min(H(x, z), roadY(x, z) + .3) - .08;
      const ss = sg.kind === 'borne' ? 1.3 : 1;   // ([11 Dec] user: the km markers 1.3× — readable at ~25 m, still believable)
      if (!put(name, 'prop', x, y, z, yaw, ss)) return;
      // the face: its atlas cell (one per text); a village's board has its back too (leaving: the name struck through)
      if (!g.boundingBox) g.computeBoundingBox();
      const b = g.boundingBox, m = placeAt(x, y, z, yaw, ss);
      // (the borne: the face on its front, the top half of the stone; the boards: the panel the kit leaves blank, 0.9 × 0.6 at 2 m)
      const [x0, x1, y0, y1, zf] = sg.kind === 'borne' ? [b.min.x * .82, b.max.x * .82, b.max.y * .4, b.max.y * .93, b.max.z + .012] : [-.45, .45, 1.7, 2.3, .062];
      const quad = (lines, out, back) => {
        const key = `${sg.kind}|${out ? 'out|' : ''}${lines.join('|')}`;
        let k = faces.findIndex((q) => q.key === key);
        if (k < 0) { if (faces.length >= MAX_FACES) return; k = faces.push({ key, kind: sg.kind, lines, out }) - 1; }
        const c = k % COLS, r = Math.floor(k / COLS);
        const z0 = back ? (sg.kind === 'borne' ? b.min.z - .012 : -.062) : zf, v = (a, c_) => new THREE.Vector3(back ? -a : a, c_, z0).applyMatrix4(m);
        uvs.push([T.count, c, r]);
        T.quad(v(x0, y0), v(x1, y0), v(x1, y1), v(x0, y1), [0, 0, 1, 0, 1, 1, 0, 1]);
      };
      quad(sg.lines, false, false);
      if (sg.kind === 'village') quad(sg.lines, true, true);
      return;
    }
    skipped++;
  }

  function lv_country(l) {
    for (const it of l.items || []) placeItem(it);
    for (const sg of l.signs || []) placeSign(sg);
    // the fans' words on the climbs, their foot toward the riders coming up
    let seed = 4111; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
    for (const p of l.paint || []) {
      const a = local(p.p[0], p.p[1]), b = local(p.d[0], p.d[1]), dx = b.x - a.x, dz = b.z - a.z, dl = Math.hypot(dx, dz) || 1;
      const dir = { x: dx / dl, z: dz / dl }, x = a.x - dir.z * p.o, z = a.z + dir.x * p.o;
      RP.place(Pn, { x, y: roadY(x, z, 6) + .12, z }, dir, RP.pick(rnd));
    }
  }

  return {
    models: { lv_country },
    finish() {
      for (const [key, c] of cells) {
        const meshes = c.lods.map((B, lv) => {
          if (!B.count) return null;
          const m = new THREE.Mesh(B.geometry(), host.lvTrimMaterial || host.solidMaterial);
          m.name = `Long Valley country ${key}${lv ? ` lod${lv}` : ''}`; m.castShadow = lv === 0 && c.reach !== 'prop'; m.receiveShadow = true;
          owned.push(m.geometry); host.group.add(m); tris[`cells ${c.reach} lod${lv}`] = (tris[`cells ${c.reach} lod${lv}`] || 0) + B.i.length / 3;
          return m;
        });
        B_free(c.lods);
        if (!meshes[0]) continue;
        const bs = meshes[0].geometry.boundingSphere, edges = [0, ...COUNTRY_BANDS[c.reach]];
        // (a LOD the kit didn't give: the next nearer one stretches over its band)
        const bands = []; let last = null;
        for (let i = 0; i < 3; i++) { if (meshes[i]) { last = meshes[i]; bands.push([last, edges[i], edges[i + 1]]); } else bands[bands.length - 1][2] = edges[i + 1]; }
        (host.distanceLods ||= []).push({ x: bs.center.x, z: bs.center.z, r: bs.radius, bands });
      }
      cells.clear();
      if (T.count && faces.length) {
        const rows = Math.ceil(faces.length / COLS);
        for (const [v0, c, r] of uvs) for (let q = 0; q < 4; q++) { const i = (v0 + q) * 2, u = T.uv[i], w = T.uv[i + 1]; T.uv[i] = (c + u) / COLS; T.uv[i + 1] = 1 - (r + 1 - w) / rows; }
        const tex = signAtlas(faces);
        if (tex) {
          const m = new THREE.Mesh(T.geometry(), host.own(litMaterial({ map: host.own(tex), polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 })));
          m.name = 'Long Valley climb signs'; owned.push(m.geometry); host.group.add(m); tris.signFaces = T.i.length / 3;
        }
      }
      if (Pn.count) {
        const m = new THREE.Mesh(Pn.geometry(), host.own(RP.material())); m.name = 'Long Valley climb paint'; owned.push(m.geometry); host.group.add(m); tris.paint = Pn.i.length / 3;
        host.own(RP.texture());
      }
      if (sitters.length) {
        const mesh = staticCrowdMesh(sitters, host.own(figureMaterial(host.uniforms.uTime)), 'Long Valley café people', 'lo');
        host.group.add(mesh); owned.push(mesh.geometry);
        const bs = mesh.boundingSphere;
        (host.distanceLods ||= []).push({ x: bs.center.x, z: bs.center.z, r: bs.radius, bands: [[mesh, 0, 160]] });
        tris.cafePeople = sitters.length;
      }
      for (const g of owned) host.own(g);
      host.lvCountryStats = { ...tris, missing, skipped, cells: Object.keys(tris).filter((k) => k.startsWith('cells')).length };
      if (missing) console.warn(`Long Valley country: ${missing} kit pieces missing`);
    },
    tick(time) {
      for (const s of sails) if (s.meshes[0].visible || s.meshes[1].visible) s.rotor.rotation.z = -time * .55;
    },
  };
}
const B_free = (list) => { for (const B of list) B.free?.(); };
