// Out West — the range country between the heroes (11 Dec 2026, the map review: 10 of 11 rides 65–100 % empty, Johnson
// Canyon's 11.8 km gap; "Out West spends its detail on six hero sites and leaves the 5–12 km between them bare").
// Modelled on Long Valley's countryside builder (landmarks/longvalley/country.js). Placed by tools/outwest/country.py:
//
//   ow_country   the Blender kit's range-country pieces along the long empty roads — windmills turning over their stock
//                tanks, corrals and loading chutes, ranch gates with their boards, line shacks and hogans (lit at
//                night), BLM kiosks at the tracks' trailheads, wrecks and an old trailer, a mine headframe, petroglyph
//                boulders, mailbox clusters, hay bales, fence lines; cattle guards across the roads where the range is
//                fenced, with their OPEN RANGE signs; green mileposts along US 89; the welcome signs into Kanab
//
// The pieces come from models/outwest/country*.json (tools/blender/outwest/country.py), each with LOD1 and LOD2 copies,
// merged per 400 m cell and per reach — props, buildings, horizon landmarks — into three meshes shown in distance bands
// (graph-heroes.js distanceLods); nothing is drawn past a reach's last band. Heights are read at run time; a piece whose
// spots are all on a way, in water or too steep looks round its first spot for the flattest clear ground.
//   outwestCountryModels(ctx) → { models: { ow_country(l) }, finish(), tick(time) }
import * as THREE from '../../../../vendor/three.js';
import { appendKit, placeAt } from '../city/kit-loader.js';
import { MeshBuilder } from '../core/mesh-builder.js';
import { litMaterial } from '../materials/lit.js';

/** Distance bands per reach (m from the cell's bounding sphere): [LOD0 to, LOD1 to, LOD2 to]. */
export const OW_COUNTRY_BANDS = { prop: [110, 320, 700], bldg: [220, 800, 2600], hero: [380, 1500, 6500] };
const CELL_M = 400;
// the night glows of the lived-in pieces: [x, y, z] in the kit's own frame (metres; +z its front)
const GLOW = { ow_lineshack: [[1.05, 1.45, 1.95], [-.2, 2.35, 2.4]], ow_hogan: [[0, 1.9, 3.75]] };
// the printed faces: where each sign's face is on its kit piece (the kit's frame: x across, y up, z its front)
//   rect: [x0, x1, y0, y1, z]; diamond: [cx, cy, r, z] — the cell's inscribed diamond on the sign's
const FACE = { ow_milepost: { rect: [-.16, .16, .99, 1.61, .041], box: [128, 248] }, ow_rangesign: { diamond: [0, 2.35, .64, -.0], box: [128, 128] },
  ow_ranchgate: { rect: [-1.62, 1.62, 3.83, 4.61, .045], box: [512, 124] }, ow_townsign: { rect: [-2.08, 2.08, .7, 2.2, .055], box: [356, 128] } };
const ATLAS = 1024, CELL = 128, COLS = ATLAS / CELL, MAX_FACES = COLS * 12;
const canvasOf = (w, h) => (typeof document !== 'undefined' ? Object.assign(document.createElement('canvas'), { width: w, height: h }) : typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(w, h) : null);
const fit = (g, text, size, w, weight = 'bold', fam = 'sans-serif') => { g.font = `${weight} ${size}px ${fam}`; while (g.measureText(text).width > w && size > 8) { size -= 1; g.font = `${weight} ${size}px ${fam}`; } return size; };

/** The faces' atlas: a cell each (128 × 128), each drawn in its own box (a sign's aspect) squeezed into the cell. */
function signAtlas(faces) {
  const rows = Math.ceil(faces.length / COLS), cv = canvasOf(ATLAS, rows * CELL), g = cv?.getContext?.('2d'); if (!g) return null;
  faces.forEach((f, k) => {
    const [W, Hh] = FACE[f.a].box;
    g.save(); g.translate((k % COLS) * CELL, Math.floor(k / COLS) * CELL); g.scale(CELL / W, CELL / Hh);
    g.textAlign = 'center'; g.textBaseline = 'middle';
    if (f.a === 'ow_milepost') {   // green, a white border, MILE over the number
      g.fillStyle = '#1f6a3d'; g.fillRect(0, 0, W, Hh); g.strokeStyle = '#f2f2ee'; g.lineWidth = 7; g.strokeRect(8, 8, W - 16, Hh - 16);
      g.fillStyle = '#f2f2ee'; fit(g, 'MILE', 30, W - 30); g.fillText('MILE', W / 2, 62); fit(g, f.lines[0], 92, W - 26); g.fillText(f.lines[0], W / 2, 160);
    } else if (f.a === 'ow_rangesign') {   // the yellow diamond (the quad maps the cell's inscribed diamond), OPEN RANGE and a cow
      g.fillStyle = '#e9b81f'; g.beginPath(); g.moveTo(W / 2, 0); g.lineTo(W, Hh / 2); g.lineTo(W / 2, Hh); g.lineTo(0, Hh / 2); g.closePath(); g.fill();
      g.strokeStyle = '#1b1b1b'; g.lineWidth = 3; g.beginPath(); g.moveTo(W / 2, 6); g.lineTo(W - 6, Hh / 2); g.lineTo(W / 2, Hh - 6); g.lineTo(6, Hh / 2); g.closePath(); g.stroke();
      g.fillStyle = '#1b1b1b'; fit(g, f.lines[0], 17, 70); g.fillText(f.lines[0], W / 2, 38); fit(g, f.lines[1] || '', 17, 80); g.fillText(f.lines[1] || '', W / 2, 92);
      // (the cow: a body, a head, four legs)
      g.fillRect(46, 55, 30, 14); g.fillRect(76, 50, 9, 10); for (const x of [48, 53, 69, 74]) g.fillRect(x, 68, 3, 9);
    } else if (f.a === 'ow_ranchgate') {   // branded into the board: burnt letters on the wood
      g.fillStyle = '#5b4532'; g.fillRect(0, 0, W, Hh);
      for (let i = 0; i < 6; i++) { g.fillStyle = i % 2 ? '#654d38' : '#523d2c'; g.fillRect(0, i * Hh / 6, W, Hh / 6 - 2); }
      g.fillStyle = '#e8d9b8'; fit(g, f.lines[0], 64, W - 40, 'bold', 'serif'); g.fillText(f.lines[0], W / 2, Hh / 2 + 4);
    } else {   // the town sign: cream letters routed into the brown plank, a line over and under
      g.fillStyle = '#5e4632'; g.fillRect(0, 0, W, Hh); g.fillStyle = '#6b513a'; for (let i = 0; i < 4; i++) g.fillRect(i * W / 4 + 2, 0, W / 4 - 4, Hh);
      g.fillStyle = '#f1e6cf'; fit(g, f.lines[0], 26, W - 40); g.fillText(f.lines[0], W / 2, 28);
      g.fillStyle = '#f6c36b'; fit(g, f.lines[1], 54, W - 30, 'bold', 'serif'); g.fillText(f.lines[1], W / 2, 70);
      g.fillStyle = '#f1e6cf'; fit(g, f.lines[2] || '', 20, W - 40, '600'); g.fillText(f.lines[2] || '', W / 2, 108);
    }
    g.restore();
  });
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}

export function outwestCountryModels(ctx) {
  const { local, L, host, glows } = ctx;
  const H = (x, z) => L.heightAt(x, z);
  const kitGeo = (name, lv = 0) => (lv ? host.kits?.get(`${name}-lod${lv}`) : null) || host.kits?.get(name) || null;
  const cells = new Map(), wheels = [], owned = [], tris = {};
  const T = new MeshBuilder(), faces = [], uvs = [];
  let missing = 0, skipped = 0;
  const cellOf = (reach, x, z) => {
    const key = `${reach}:${Math.floor(x / CELL_M)},${Math.floor(z / CELL_M)}`;
    let c = cells.get(key);
    if (!c) { c = { reach, lods: [0, 1, 2].map(() => { const B = new MeshBuilder({ aTrim: 2 }); B.cur.aTrim = [0, -1000]; return B; }) }; cells.set(key, c); }
    return c;
  };
  const put = (name, reach, x, y, z, yaw, s = 1) => {
    const g = kitGeo(name); if (!g) { missing++; return false; }
    const c = cellOf(reach, x, z), m = placeAt(x, y, z, yaw, s);
    for (let lv = 0; lv < 3; lv++) appendKit(c.lods[lv], kitGeo(name, lv), m);
    tris[name] = (tris[name] || 0) + g.attributes.position.count / 3;
    (host.owCountryPlaced ||= []).push([name, Math.round(x), Math.round(z)]);   // (QC: where each piece went)
    return true;
  };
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
  const houseAt = (x, z, r) => { const kg = host.keepGrid; host.keepGrid = null; try { return !!host.buildingNear?.(x, z, r); } finally { host.keepGrid = kg; } };
  const clearOf = (x, z, r) => (L.wayDist ? L.wayDist(x, z, r + 3) >= Math.min(r, 6) + 1 : true) && !houseAt(x, z, r);
  const faceYaw = (dx, dz) => Math.atan2(dx, dz);   // (the kit's front, the scene's +Z, toward (dx, dz))
  /** The height of the nearest way's deck within r of (x, z), or the ground's. */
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
  const addGlows = (name, x, y, z, yaw, s) => {
    const G = GLOW[name]; if (!G || !glows) return;
    const c = Math.cos(yaw), sn = Math.sin(yaw);
    for (const [lx, ly, lz] of G) glows.push({ x: x + (lx * c + lz * sn) * s, y: y + ly * s, z: z + (-lx * sn + lz * c) * s, size: 1.6, color: '#ffcf8f' });
  };
  /** The windmill's wheel: on the tower's hub (the kit's (0, 10.4, 0.95)), turning about the tower's front axis. */
  function addWheel(x, y, z, yaw, s) {
    const g0 = kitGeo('ow_windmill_wheel'); if (!g0) return;
    const group = new THREE.Group(); group.position.set(x + Math.sin(yaw) * .95 * s, y + 10.4 * s, z + Math.cos(yaw) * .95 * s); group.rotation.y = yaw; group.scale.setScalar(s);
    const rotor = new THREE.Group(); group.add(rotor);
    const meshes = [0, 1].map((lv) => {
      const B = new MeshBuilder({ aTrim: 2 }); B.cur.aTrim = [0, -1000]; appendKit(B, kitGeo('ow_windmill_wheel', lv), new THREE.Matrix4());
      const m = new THREE.Mesh(B.geometry(), host.lvTrimMaterial || host.solidMaterial); m.name = `Out West windmill wheel${lv ? ' lod1' : ''}`; m.castShadow = lv === 0;
      owned.push(m.geometry); rotor.add(m); return m;
    });
    host.group.add(group);
    wheels.push({ rotor, meshes, speed: .9 + ((x * 7 + z * 13) % 1 + 1) % 1 * .8 });
    (host.distanceLods ||= []).push({ x: group.position.x, z: group.position.z, r: 3 * s, bands: [[meshes[0], 0, OW_COUNTRY_BANDS.bldg[0]], [meshes[1], OW_COUNTRY_BANDS.bldg[0], OW_COUNTRY_BANDS.bldg[1]]] });
  }
  /** A printed face on a placed piece (the atlas cell for its text; one per distinct text). */
  function addFace(a, lines, m) {
    const F = FACE[a]; if (!F) return;
    const key = `${a}|${lines.join('|')}`;
    let k = faces.findIndex((q) => q.key === key);
    if (k < 0) { if (faces.length >= MAX_FACES) return; k = faces.push({ key, a, lines }) - 1; }
    const c = k % COLS, r = Math.floor(k / COLS), v = (x, y, z) => new THREE.Vector3(x, y, z).applyMatrix4(m);
    uvs.push([T.count, c, r]);
    if (F.rect) { const [x0, x1, y0, y1, zf] = F.rect; T.quad(v(x0, y0, zf), v(x1, y0, zf), v(x1, y1, zf), v(x0, y1, zf), [0, 0, 1, 0, 1, 1, 0, 1]); }
    else { const [cx, cy, R] = F.diamond, zf = .045; T.quad(v(cx, cy - R, zf), v(cx + R, cy, zf), v(cx, cy + R, zf), v(cx - R, cy, zf), [.5, 0, 1, .5, .5, 1, 0, .5]); }
  }
  const finishPlace = (it, x, y, z, yaw, s) => {
    addGlows(it.a, x, y, z, yaw, s);
    host.addKeepOut?.(x, z, ground(kitGeo(it.a), x, z, yaw, s).r + (it.reach === 'hero' ? 18 : it.reach === 'bldg' ? 5 : 1));
    if (it.a === 'ow_windmill') addWheel(x, y, z, yaw, s);
    if (it.face) addFace(it.a, it.face, placeAt(x, y, z, yaw, s));
  };

  /** One placement: the first of its spots that's dry, clear of the ways and not too steep (pushed further off the road
   *  in steps if it sits on one), on the lowest ground under it; else the flattest clear ground 20–90 m round. */
  function placeItem(it) {
    const g = kitGeo(it.a); if (!g) { missing++; return; }
    const s = it.s || 1, f = it.f ? local(it.f[0], it.f[1]) : null;
    const spots = it.p.map(([la, lo]) => local(la, lo));
    for (const p0 of spots) {
      const ox = f ? p0.x - f.x : 0, oz = f ? p0.z - f.z : 0, ol = Math.hypot(ox, oz) || 1;
      for (let push = 0; push <= 24; push += 6) {
        const x = p0.x + ox / ol * push, z = p0.z + oz / ol * push;
        const yaw = it.yaw != null ? it.yaw : f ? faceYaw(f.x - x, f.z - z) : 0;
        const gd = ground(g, x, z, yaw, s);
        if (!clearOf(x, z, gd.r * .8) || wet(x, z)) continue;
        if (gd.rise > Math.max(it.reach === 'bldg' ? 2 : 3, gd.r * (it.reach === 'bldg' ? .25 : .5))) continue;
        const y = gd.lo - .12 * Math.max(1, gd.rise);
        if (!put(it.a, it.reach, x, y, z, yaw, s)) return;
        finishPlace(it, x, y, z, yaw, s);
        return;
      }
    }
    if (it.reach !== 'prop' && f) {
      let best = null;
      for (let r = 20; r <= 90; r += 14) for (let a = 0; a < 6.283; a += .5236) {
        const x = spots[0].x + Math.cos(a) * r, z = spots[0].z + Math.sin(a) * r, yaw = it.yaw != null ? it.yaw : faceYaw(f.x - x, f.z - z);
        const gd = ground(g, x, z, yaw, s); if (!clearOf(x, z, gd.r * .8) || wet(x, z)) continue;
        if (!best || gd.rise < best.gd.rise) best = { x, z, yaw, gd };
      }
      if (best && best.gd.rise < Math.max(4, best.gd.r * .6)) {
        const { x, z, yaw, gd } = best, y = gd.lo - .12 * Math.max(1, gd.rise);
        if (put(it.a, it.reach, x, y, z, yaw, s)) { finishPlace(it, x, y, z, yaw, s); return; }
      }
    }
    skipped++; (host.owCountrySkipped ||= []).push(it.a);
  }
  /** A piece across the road (a cattle guard): at the way's centre, its +X along the road, on the deck; scaled to the
   *  road's width. */
  function placeCross(it) {
    const c = local(it.c[0], it.c[1]), d = local(it.d[0], it.d[1]), dx = d.x - c.x, dz = d.z - c.z;
    if (wet(c.x, c.z)) { skipped++; return; }
    const s = Math.max(.8, Math.min(1.6, (it.w || 7) / 7.6)), yaw = Math.atan2(-dz, dx);
    put(it.a, 'prop', c.x, roadY(c.x, c.z, 4) + .03, c.z, yaw, s);
  }
  /** A roadside sign (milepost, range sign, town sign): out across the verge until it's ~1.2 m clear of the way's edge,
   *  facing the riders it's for; its words printed on its face. */
  function placeSign(sg) {
    const g = kitGeo(sg.a); if (!g) { missing++; return; }
    const f = local(sg.f[0], sg.f[1]), c0 = sg.c ? local(sg.c[0], sg.c[1]) : null;
    for (const [la, lo] of [sg.p, sg.side].filter(Boolean)) {
      let { x, z } = local(la, lo);
      if (c0) { const ox = x - c0.x, oz = z - c0.z, ol = Math.hypot(ox, oz) || 1; for (let k = 0; k < 16 && L.wayDist && L.wayDist(x, z, 4) < (sg.clear ?? 1.2); k++) { x += ox / ol * .5; z += oz / ol * .5; } }
      if (wet(x, z)) continue;
      const yaw = faceYaw(f.x - x, f.z - z), y = Math.min(H(x, z), roadY(x, z) + .3) - .08;
      if (!put(sg.a, sg.reach || 'prop', x, y, z, yaw)) return;
      addFace(sg.a, sg.lines, placeAt(x, y, z, yaw));
      return;
    }
    skipped++;
  }

  function ow_country(l) {
    for (const it of l.items || []) placeItem(it);
    for (const it of l.cross || []) placeCross(it);
    for (const sg of l.signs || []) placeSign(sg);
  }

  return {
    models: { ow_country },
    finish() {
      for (const [key, c] of cells) {
        const meshes = c.lods.map((B, lv) => {
          if (!B.count) return null;
          const m = new THREE.Mesh(B.geometry(), host.lvTrimMaterial || host.solidMaterial);
          m.name = `Out West country ${key}${lv ? ` lod${lv}` : ''}`; m.castShadow = lv === 0 && c.reach !== 'prop'; m.receiveShadow = true;
          owned.push(m.geometry); host.group.add(m); tris[`cells ${c.reach} lod${lv}`] = (tris[`cells ${c.reach} lod${lv}`] || 0) + B.i.length / 3;
          return m;
        });
        for (const B of c.lods) B.free?.();
        if (!meshes[0]) continue;
        const bs = meshes[0].geometry.boundingSphere, edges = [0, ...OW_COUNTRY_BANDS[c.reach]];
        const bands = [];
        for (let i = 0; i < 3; i++) { if (meshes[i]) bands.push([meshes[i], edges[i], edges[i + 1]]); else bands[bands.length - 1][2] = edges[i + 1]; }
        (host.distanceLods ||= []).push({ x: bs.center.x, z: bs.center.z, r: bs.radius, bands });
      }
      cells.clear();
      if (T.count && faces.length) {
        const rows = Math.ceil(faces.length / COLS);
        for (const [v0, c, r] of uvs) for (let q = 0; q < 4; q++) { const i = (v0 + q) * 2, u = T.uv[i], w = T.uv[i + 1]; T.uv[i] = (c + u) / COLS; T.uv[i + 1] = 1 - (r + 1 - w) / rows; }
        const tex = signAtlas(faces);
        if (tex) {
          const m = new THREE.Mesh(T.geometry(), host.own(litMaterial({ map: host.own(tex), polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 })));
          m.name = 'Out West sign faces'; owned.push(m.geometry); host.group.add(m); tris.signFaces = T.i.length / 3;
        }
      }
      for (const g of owned) host.own(g);
      host.owCountryStats = { ...tris, missing, skipped };
      if (missing) console.warn(`Out West country: ${missing} kit pieces missing`);
    },
    tick(time) {
      for (const w of wheels) if (w.meshes[0].visible || w.meshes[1].visible) w.rotor.rotation.z = -time * w.speed;
    },
  };
}
