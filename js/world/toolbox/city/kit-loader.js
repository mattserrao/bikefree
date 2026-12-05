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
  const geos = new Map();
  await Promise.all(paths.map(async (p) => {
    try {
      const r = await fetch(new URL(`../../../../${p}`, import.meta.url));
      if (!r.ok) throw new Error(`${r.status}`);
      const data = await r.json();
      if (data.format !== 'bikefree-scenery-1') throw new Error('not a scenery kit');
      const scale = data.positionScale || 100;
      for (const [name, part] of Object.entries(data.assets)) {
        const pos = unpack(part.position, Int16Array), col = unpack(part.color, Uint8Array);
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(Float32Array.from(pos, (v) => v / scale), 3));
        g.setAttribute('normal', new THREE.BufferAttribute(unpack(part.normal, Int8Array), 3, true));
        const lin = new Float32Array(col.length), c = new THREE.Color();
        for (let i = 0; i < col.length; i += 3) { c.setRGB(col[i] / 255, col[i + 1] / 255, col[i + 2] / 255, THREE.SRGBColorSpace); lin[i] = c.r; lin[i + 1] = c.g; lin[i + 2] = c.b; }
        g.setAttribute('color', new THREE.BufferAttribute(lin, 3));
        // (a textured kit — tools/blender/nyc: per-vertex UVs into the kit's "atlas" image, v down: texture.flipY = false)
        // ([review] keyed on the kit's atlas: Long Valley's kits carry a "uv" of their own format, left to their loader)
        if (part.uv && data.atlas) { const uv = unpack(part.uv, Uint16Array); g.setAttribute('uv', new THREE.Float32BufferAttribute(Float32Array.from(uv, (v) => v / 65535), 2)); g.userData.atlas = data.atlas; }
        // [osn detail] the trim-sheet cell and baked stain a corner (tools/blender/osnabrueck/kitlib.py trim_pass): kept for appendKit
        if (part.osTrim) g.userData.osTrim = unpack(part.osTrim, Uint8Array);
        g.computeBoundingSphere();
        geos.set(name, g);
      }
    } catch (err) { console.warn(`kit ${p}: ${err.message}`); }
  }));
  return { get: (n) => geos.get(n) || null, names: [...geos.keys()], dispose() { for (const g of geos.values()) g.dispose(); } };
}

const _v = new THREE.Vector3(), _n = new THREE.Vector3(), _m3 = new THREE.Matrix3();
/** Append a kit geometry (non-indexed triangles) into MeshBuilder S, transformed by matrix (a Matrix4). tint: an
 *  optional colour multiplier [r, g, b]. */
export function appendKit(S, g, matrix, tint = null) {
  if (!g) return 0;
  const P = g.attributes.position, N = g.attributes.normal, C = g.attributes.color;
  _m3.getNormalMatrix(matrix);
  const base = S.count;
  // [osn detail] a builder made with the extra attribute aTS (city.kitBuilder) takes each corner's trim-sheet cell + stain
  // (x: cell + stain/256) and its height above the kit's foot (y, metres): the shader's wall-foot and door bands
  const trim = S.extra?.aTS ? g.userData.osTrim || null : undefined;
  for (let i = 0; i < P.count; i++) {
    _v.fromBufferAttribute(P, i).applyMatrix4(matrix); _n.fromBufferAttribute(N, i).applyMatrix3(_m3).normalize();
    if (trim !== undefined) S.cur.aTS = trim ? [(trim[i] & 15) + (trim[i] >> 4) * 17 / 256, P.getY(i)] : [0, 0];
    S.cur.color = tint ? [C.getX(i) * tint[0], C.getY(i) * tint[1], C.getZ(i) * tint[2]] : [C.getX(i), C.getY(i), C.getZ(i)];
    S.vertex(_v.x, _v.y, _v.z, _n.x, _n.y, _n.z);
  }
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
