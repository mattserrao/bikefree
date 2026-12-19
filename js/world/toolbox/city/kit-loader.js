// The cities' Blender kits — Long Valley's (tools/blender/longvalley/*.py → models/longvalley/<area>.json) and a route
// scene's (scene "kits": Osnabrück's models/osnabrueck/<area>.json, city.kits) — "bikefree-scenery-1"
// with any positionScale): vertex-coloured meshes, each asset with up to three LODs (<name>, <name>-lod1, <name>-lod2).
// Loaded once before the landmarks are built (js/world/graph-heroes.js: the heroes JSON's "kits"), so the builders
// stay synchronous.
//
//   const kits = await loadKits(['models/longvalley/coast.json', …])   → { get(name) → BufferGeometry | null, names }
//   appendKit(S, geometry, matrix)   the kit's triangles into a MeshBuilder (merged into its one draw), transformed
import * as THREE from '../../../../vendor/three.js';
import { QC_HOOK } from './hero-geom.js';

const unpack = (text, Type) => { const b = Uint8Array.from(atob(text), (c) => c.charCodeAt(0)); return new Type(b.buffer); };

export async function loadKits(paths = []) {
  const geos = new Map(), pillars = new Map();
  await Promise.all(paths.map(async (p) => {
    try {
      const r = await fetch(new URL(`../../../../${p}`, import.meta.url));
      if (!r.ok) throw new Error(`${r.status}`);
      const data = await r.json();
      // ([4 Dec, pass 2] Long Valley's hero pillars: indexed archetypes with LODs, their own format — longvalley/pillar-kit.js)
      if (data.format === 'bikefree-pillars-1') { for (const [k, v] of (await import('../landmarks/longvalley/pillar-kit.js')).parsePillars(data)) pillars.set(k, v); return; }
      if (data.format !== 'bikefree-scenery-1') throw new Error('not a scenery kit');
      const scale = data.positionScale || 100;
      for (const [name, part] of Object.entries(data.assets)) {
        const pos = unpack(part.position, Int16Array), col = unpack(part.color, Uint8Array);
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(Float32Array.from(pos, (v) => v / scale), 3));
        g.setAttribute('normal', new THREE.BufferAttribute(fixZeroNormals(unpack(part.normal, Int8Array), g.attributes.position.array), 3, true));
        const lin = new Float32Array(col.length), c = new THREE.Color();
        for (let i = 0; i < col.length; i += 3) { c.setRGB(col[i] / 255, col[i + 1] / 255, col[i + 2] / 255, THREE.SRGBColorSpace); lin[i] = c.r; lin[i + 1] = c.g; lin[i + 2] = c.b; }
        g.setAttribute('color', new THREE.BufferAttribute(lin, 3));
        // (a textured kit — tools/blender/nyc: per-vertex UVs into the kit's "atlas" image, v down: texture.flipY = false)
        // ([review] keyed on the kit's atlas: Long Valley's kits carry a "uv" of their own format, left to their loader)
        if (part.uv && data.atlas) { const uv = unpack(part.uv, Uint16Array); g.setAttribute('uv', new THREE.Float32BufferAttribute(Float32Array.from(uv, (v) => v / 65535), 2)); g.userData.atlas = data.atlas; }
        // ([4 Dec, Long Valley's detail pass] optional: the trim-sheet cell of each vertex (+ 1; 0 = plain) and its box-projected
        //  UV in metres — tools/blender/longvalley/kitlib.py; js/world/toolbox/materials/lv-trim.js reads them as aTrim and uv)
        if (part.trim && part.uv) {
          const tb = unpack(part.trim, Uint8Array), uvb = unpack(part.uv, Int16Array), us = data.uvScale || 64;
          const tr = new Float32Array(tb.length * 2), uv = new Float32Array(tb.length * 2);
          for (let i = 0; i < tb.length; i++) { tr[i * 2] = tb[i]; tr[i * 2 + 1] = -1000; uv[i * 2] = uvb[i * 2] / us; uv[i * 2 + 1] = uvb[i * 2 + 1] / us; }
          g.setAttribute('aTrim', new THREE.BufferAttribute(tr, 2)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
        }
        // [osn detail] the trim-sheet cell and baked stain a corner (tools/blender/osnabrueck/kitlib.py trim_pass): kept for appendKit
        if (part.osTrim) g.userData.osTrim = unpack(part.osTrim, Uint8Array);
        if (part.people) g.userData.people = part.people;   // [people v2] who stands at it: [x, y, z, degrees, 's' | 'c' seated] (tools/people/lift_people.py → life/scene-people.js)
        if (part.fx) g.userData.fx = unpack(part.fx, Uint8Array);   // [route polish 4] the front row's houses: what a corner is (tools/blender/fronts/frontlib.py)
        g.computeBoundingSphere();
        geos.set(name, g);
      }
    } catch (err) { console.warn(`kit ${p}: ${err.message}`); }
  }));
  return { get: (n) => geos.get(n) || null, names: [...geos.keys()], pillars, dispose() { for (const g of geos.values()) g.dispose(); for (const a of pillars.values()) for (const g of a.lods) g.dispose(); } };
}

/**
 * [10 Dec audit: "black squares near the Pont des Brumes and the street lamps"] Some exported vertices carry a zero normal
 * (int8 0, 0, 0: the export's degenerate or sliver faces — Kerbrume's lamp has 114, the tunnel portal 48, the pillars a few
 * dozen a LOD). The lit shaders normalize it to NaN; the NaN pixel then spreads through the post pass's blur chain into
 * black squares. Each such vertex gets its face's normal (from the positions, given as its index triples or, with none,
 * as plain triangles), or straight up where the face has no area either. In place; returns the array.
 */
export function fixZeroNormals(n, pos, index = null) {
  const tri = index ? index.length / 3 : pos.length / 9, at = (t, k) => (index ? index[t * 3 + k] : t * 3 + k);
  let bad = 0;
  for (let i = 0; i < n.length; i += 3) if (Math.abs(n[i]) + Math.abs(n[i + 1]) + Math.abs(n[i + 2]) < 3) bad++;
  if (!bad) return n;
  const acc = new Float32Array(n.length);
  for (let t = 0; t < tri; t++) {
    const a = at(t, 0) * 3, b = at(t, 1) * 3, c = at(t, 2) * 3;
    const ux = pos[b] - pos[a], uy = pos[b + 1] - pos[a + 1], uz = pos[b + 2] - pos[a + 2], vx = pos[c] - pos[a], vy = pos[c + 1] - pos[a + 1], vz = pos[c + 2] - pos[a + 2];
    const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    for (const v of [a, b, c]) { acc[v] += nx; acc[v + 1] += ny; acc[v + 2] += nz; }
  }
  for (let i = 0; i < n.length; i += 3) {
    if (Math.abs(n[i]) + Math.abs(n[i + 1]) + Math.abs(n[i + 2]) >= 3) continue;
    const l = Math.hypot(acc[i], acc[i + 1], acc[i + 2]);
    if (l < 1e-12) { n[i] = 0; n[i + 1] = 127; n[i + 2] = 0; continue; }
    n[i] = Math.round(acc[i] / l * 127); n[i + 1] = Math.round(acc[i + 1] / l * 127); n[i + 2] = Math.round(acc[i + 2] / l * 127);
  }
  return n;
}

const _v = new THREE.Vector3(), _n = new THREE.Vector3(), _m3 = new THREE.Matrix3();
/** Append a kit geometry (non-indexed triangles) into MeshBuilder S, transformed by matrix (a Matrix4). tint: an
 *  optional colour multiplier [r, g, b]. */
export function appendKit(S, g, matrix, tint = null) {
  if (!g) return 0;
  const P = g.attributes.position, N = g.attributes.normal, C = g.attributes.color;
  _m3.getNormalMatrix(matrix);
  const base = S.count;
  // ([4 Dec] a kit with trim cells and UVs into a builder that has the aTrim attribute — Long Valley's landmarks: the cell,
  //  the UV scaled with the placement; the builder's own current trim is put back after; S.authoredUV lists the ranges so
  //  the box projection of the procedural parts (lv-trim.js projectTrimUVs) leaves them alone)
  const TR = g.attributes.aTrim, UV = g.attributes.uv, withTrim = !!(TR && UV && S.extra?.aTrim), keepTrim = S.cur.aTrim, us = withTrim ? matrix.getMaxScaleOnAxis() : 1;
  if (S.extra?.aTrim && !withTrim) S.cur.aTrim = [0, -1000];   // (a kit piece with none — a pine — is plain)
  // [osn detail] a builder made with the extra attribute aTS (city.kitBuilder) takes each corner's trim-sheet cell + stain
  // (x: cell + stain/256) and its height above the kit's foot (y, metres): the shader's wall-foot and door bands
  const trim = S.extra?.aTS ? g.userData.osTrim || null : undefined;
  for (let i = 0; i < P.count; i++) {
    _v.fromBufferAttribute(P, i).applyMatrix4(matrix); _n.fromBufferAttribute(N, i).applyMatrix3(_m3).normalize();
    if (trim !== undefined) S.cur.aTS = trim ? [(trim[i] & 15) + (trim[i] >> 4) * 17 / 256, P.getY(i)] : [0, 0];
    S.cur.color = tint ? [C.getX(i) * tint[0], C.getY(i) * tint[1], C.getZ(i) * tint[2]] : [C.getX(i), C.getY(i), C.getZ(i)];
    if (withTrim) S.cur.aTrim = [TR.getX(i), -1000];
    S.vertex(_v.x, _v.y, _v.z, _n.x, _n.y, _n.z, withTrim ? UV.getX(i) * us : 0, withTrim ? UV.getY(i) * us : 0);
  }
  if (S.extra?.aTrim) S.cur.aTrim = keepTrim;
  if (withTrim) (S.authoredUV ||= []).push([base, base + P.count]);
  for (let i = 0; i + 2 < P.count; i += 3) S.tri(base + i, base + i + 1, base + i + 2);
  if (trim !== undefined) S.cur.aTS = [0, 0];   // (what a builder draws next is not a kit's)
  // (QC, under ?qc=1: the piece's foot and top as the map QC's floating check reads them — tools/qc-map.js — so a kit
  //  piece standing on nothing is found like any other landmark piece)
  if (QC_HOOK.rec) {
    if (!g.boundingBox) g.computeBoundingBox();
    const b = g.boundingBox.clone().applyMatrix4(matrix), c = b.getCenter(new THREE.Vector3());
    // ([2 Dec] a kit's origin is its foot — a pine's trunk, not the middle of a crown that leans out over a ledge's
    //  edge: read from there when it is at the piece's base)
    const o = new THREE.Vector3().applyMatrix4(matrix), lb = g.boundingBox;
    if (lb.min.x <= 0 && lb.max.x >= 0 && lb.min.z <= 0 && lb.max.z >= 0 && lb.min.y > -1.2 && lb.min.y <= .05) c.set(o.x, o.y, o.z); else c.y = b.min.y;   // (and its height: the origin, not a root's tip under it)
    QC_HOOK.rec({ x: c.x, z: c.z, y: c.y, top: b.max.y, r: Math.max(b.max.x - b.min.x, b.max.z - b.min.z) / 2, foot: Math.min(b.max.x - b.min.x, b.max.z - b.min.z) / 2, what: 'kit' });
  }
  return P.count / 3;
}

/** A placement matrix: at (x, y, z), turned yaw (radians, about +Y), uniformly scaled. */
export function placeAt(x, y, z, yaw = 0, scale = 1) {
  return new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), yaw), new THREE.Vector3(scale, scale, scale));
}
