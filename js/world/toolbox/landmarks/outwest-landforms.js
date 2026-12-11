// Out West — the landforms made to read from the road (11 Dec 2026, the map review: US 89's canyon climb read as open
// sand hills with no walls, Butte Valley's horizon as a flat pale band with no Vermilion Cliffs, the Coral Pink dunes
// as flat sand). Placed by tools/outwest/landforms.py:
//
//   ow_landforms  · cliff bands (RockBuilder.cliffBand, the shared red-rock material): Kanab Creek canyon's walls up
//                   US 89, the Vermilion Cliffs north of US 89 east, Johnson Canyon's east wall
//                 · the Coral Pink dunes: barchanoid ridges across the wind, a gentle stoss slope, the steep slip face
//                   and the horns down-wind, coral sand (merged per 600 m cell, two LODs in distance bands)
//                 · sand blowing off the crests nearest the tracks, dust devils over the open flats (toolbox
//                   landscape/desert-air.js: Long Valley's desert's, shared)
//   outwestLandformModels(ctx) → { models: { ow_landforms(l) }, finish() }
import * as THREE from '../../../../vendor/three.js';
import { RockBuilder, redRockMaterial, ROCK } from '../landscape/redrock.js';
import { sandMaterial, devilMaterial, dustDevilGeometry } from '../landscape/desert-air.js';
import { litMaterial } from '../materials/lit.js';

const CELL_M = 600, DUNE_BANDS = [[0, 900], [900, 4000]];
const hash = (k) => { const s = Math.sin(k * 12.9898 + 78.233) * 43758.5453; return s - Math.floor(s); };

/** One dune's grid (nu × the v samples): positions and colours into the arrays; heights on the ground (H). */
export function duneGrid(d, H, { nu = 16, lod = 0 } = {}) {
  const { x: cx, z: cz, len, wid, h, wx, wz } = d, cxv = -wz, czv = wx;   // (w: down-wind; c: along the crest)
  const vc = .4, ws = Math.min(.55, h / .62 / (wid / 2));   // (the crest nearer the lee; the slip face at ~32°)
  const vs = lod ? [-1, -.5, 0, vc, vc + ws * .5, Math.min(1, vc + ws + .02), 1] : [-1, -.8, -.6, -.4, -.2, 0, .2, .3, vc, vc + ws * .3, vc + ws * .65, vc + ws, Math.min(1, vc + ws + .1), 1];
  for (let k = vs.length - 1; k > 0; k--) if (vs[k] - vs[k - 1] < .02) vs.splice(k - (k === vs.length - 1 ? 1 : 0), 1);   // (no two samples on one spot)
  const n = lod ? Math.max(6, nu >> 1) : nu, pos = [], col = [], tmp = new THREE.Color();
  const base = new THREE.Color('#dcaf8d'), lee = new THREE.Color('#c99a7b'), crest = new THREE.Color('#e9c4a3');
  for (let i = 0; i < n; i++) {
    const u = -1 + 2 * i / (n - 1), env = Math.pow(Math.max(0, 1 - Math.pow(Math.abs(u), 2.2)), .7), horn = u * u * wid * .38;
    for (const v of vs) {
      const z0 = v <= vc ? Math.pow((v + 1) / (vc + 1), 1.3) : Math.max(0, 1 - (v - vc) / ws);
      const x = cx + cxv * u * len / 2 + wx * (v * wid / 2 + horn), z = cz + czv * u * len / 2 + wz * (v * wid / 2 + horn);
      const g = H(x, z) ?? 0;
      pos.push(x, g + h * z0 * env - .45, z);
      const c = v > vc + .01 ? tmp.copy(base).lerp(lee, .7) : tmp.copy(base).lerp(crest, Math.max(0, z0 * env - .6) * 2);
      c.multiplyScalar(.96 + .08 * hash(x * .13 + z * .07)); col.push(c.r, c.g, c.b);
    }
  }
  return { pos, col, rows: n, cols: vs.length };
}

export function outwestLandformModels({ local, L, host }) {
  const H = (x, z) => L.heightAt(x, z), meshes = [], owned = [], tris = {};
  const cells = new Map();   // key → [lod0 {pos, col, idx}, lod1]
  const spouts = [], devils = [];
  let wind = { x: .7, z: -.7 }, uTime = host.uniforms?.uTime || { value: 0 };
  const own = (x) => { owned.push(x); return x; };

  function cliffs(list) {
    for (const c of list || []) {
      const cols = c.path.map(([la, lo], k) => { const q = local(la, lo), b = c.back[k]; return { x: q.x, z: q.z, bx: b[0], bz: -b[1], base: c.base[k] }; });   // (back: east, north → the scene's x, −z)
      const R = new RockBuilder();
      R.cliffBand(cols, H, { H: c.H, depth: c.depth, seed: c.seed, pal: ROCK[c.pal] || ROCK.chelly });
      const m = R.mesh(redRockMaterial(), `Out West cliffs ${c.seed}`); if (!m) continue;
      meshes.push(m); tris.cliffs = (tris.cliffs || 0) + R.tris;
      // (the city's trees, shrubs and poles keep off the talus and the wall)
      for (let k = 0; k < cols.length; k += 2) { const q = cols[k]; for (const d of [-c.H * .35, c.depth * .4]) host.addKeepOut?.(q.x + q.bx * d, q.z + q.bz * d, c.H * .4 + 10); }
    }
  }

  function dunes(l) {
    // (the wind's bearing, from north: the sand moves down-wind, toward bearing + 180°; north is −z)
    for (const d of l.dunes || []) {
      const q = local(d.c[0], d.c[1]), a = (d.windDeg + 180) * Math.PI / 180, wx = Math.sin(a), wz = -Math.cos(a);
      wind = { x: wx, z: wz };
      const key = `${Math.floor(q.x / CELL_M)},${Math.floor(q.z / CELL_M)}`;
      if (!cells.has(key)) cells.set(key, [0, 1].map(() => ({ pos: [], col: [], idx: [] })));
      const spec = { x: q.x, z: q.z, len: d.len, wid: d.wid, h: d.h, wx, wz };
      cells.get(key).forEach((B, lod) => {
        const gd = duneGrid(spec, H, { lod }), b0 = B.pos.length / 3;
        B.pos.push(...gd.pos); B.col.push(...gd.col);
        for (let i = 0; i + 1 < gd.rows; i++) for (let j = 0; j + 1 < gd.cols; j++) {
          const a = b0 + i * gd.cols + j, b = a + 1, c = a + gd.cols, e = c + 1;
          B.idx.push(a, c, b, b, c, e);   // (wound to face up)
        }
      });
      host.addKeepOut?.(q.x, q.z, Math.max(d.len, d.wid) * .45);
      for (const s of [-.3, .3]) host.addKeepOut?.(q.x - wz * s * d.len, q.z + wx * s * d.len, d.wid * .4);
    }
    for (const [la, lo] of l.spouts || []) {
      const q = local(la, lo), g = H(q.x, q.z); if (g == null) continue;
      for (let k = 0; k < 22; k++) { const r = (n) => hash(q.x * .37 + q.z * .11 + k * 7.1 + n); spouts.push([q.x + (r(1) - .5) * 40, g + 3 + r(2) * 6, q.z + (r(3) - .5) * 40, r(4), 6 + r(5) * 6, 30 + r(6) * 40, 2.6 + r(7) * 3.4]); }
    }
    for (const [la, lo] of l.devils || []) { const q = local(la, lo); devils.push([q.x, H(q.x, q.z) ?? 0, q.z, hash(q.x + q.z) * 50]); }
  }

  function ow_landforms(l) { cliffs(l.cliffs); dunes(l); }

  return {
    models: { ow_landforms },
    finish() {
      for (const m of meshes) { host.group.add(m); own(m.geometry); }
      if (cells.size) {
        const mat = own(litMaterial({ vertexColors: true, roughness: 1 }, 'sand'));
        for (const [key, lods] of cells) {
          const ms = lods.map((B, lod) => {
            const g = new THREE.BufferGeometry();
            g.setAttribute('position', new THREE.Float32BufferAttribute(B.pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(B.col, 3));
            g.setIndex(B.idx); g.computeVertexNormals(); g.computeBoundingSphere();
            const m = new THREE.Mesh(own(g), mat); m.name = `Coral Pink dunes ${key}${lod ? ' lod1' : ''}`; m.receiveShadow = true; m.castShadow = lod === 0;
            host.group.add(m); tris[`dunes lod${lod}`] = (tris[`dunes lod${lod}`] || 0) + B.idx.length / 3;
            return m;
          });
          const bs = ms[0].geometry.boundingSphere;
          (host.distanceLods ||= []).push({ x: bs.center.x, z: bs.center.z, r: bs.radius, bands: ms.map((m, k) => [m, ...DUNE_BANDS[k]]) });
        }
        cells.clear();
      }
      if (spouts.length) {
        const g = new THREE.BufferGeometry(), P = new Float32Array(spouts.length * 3), A = new Float32Array(spouts.length * 4);
        spouts.forEach((s, k) => { P.set(s.slice(0, 3), k * 3); A.set(s.slice(3, 7), k * 4); });
        g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('aSeed', new THREE.BufferAttribute(A, 4));
        g.computeBoundingSphere(); g.boundingSphere.radius += 80;
        const mat = own(sandMaterial(uTime, wind)); mat.uniforms.uCol.value.set('#e2b896');   // (the coral sand's)
        const m = new THREE.Points(own(g), mat); m.name = 'Blowing sand'; m.renderOrder = 3; host.group.add(m); tris.sandPoints = spouts.length;
      }
      if (devils.length) {
        const g = dustDevilGeometry(devils);
        const m = new THREE.Mesh(own(g), own(devilMaterial(uTime))); m.name = 'Dust devils'; m.frustumCulled = false; m.renderOrder = 4; host.group.add(m); tris.devils = g.index.count / 3;
      }
      for (const o of owned) host.own?.(o);
      host.owLandformStats = tris;
    },
  };
}
