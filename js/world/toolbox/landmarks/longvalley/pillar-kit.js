// Long Valley's hero pillars (pass 2, 4 Dec 2026: tools/longvalley/pillar_sdf.py + tools/blender/longvalley/pillars.py →
// models/longvalley/pillars.json, format "bikefree-pillars-1"): eight archetypes, each three LODs of one indexed mesh
// (int16 positions × positionScale, int8 normals, RGB bytes with the field's ambient occlusion baked in) and the flat
// spots where pines can stand (sockets, in the archetype's own metres: ledges and tops).
//
//   parsePillars(data) → Map name → { r, h, hero, lods: [BufferGeometry ×3], sockets: [{ x, y, z, top }] }
//   kit-loader.js loadKits() hands any "bikefree-pillars-1" file to it (kits.pillars)
import * as THREE from '../../../../../vendor/three.js';
import { fixZeroNormals } from '../../city/kit-loader.js';

const unpack = (text, Type) => { const b = Uint8Array.from(atob(text), (c) => c.charCodeAt(0)); return new Type(b.buffer); };

export function parsePillars(data) {
  const out = new Map(), scale = data.positionScale || 50, c = new THREE.Color();
  for (const [name, a] of Object.entries(data.assets || {})) {
    const lods = a.lods.map((L) => {
      const pos = unpack(L.position, Int16Array), col = unpack(L.color, Uint8Array), index = L.index32 ? unpack(L.index, Uint32Array) : unpack(L.index, Uint16Array);
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(Float32Array.from(pos, (v) => v / scale), 3));
      // ([10 Dec audit] a few dozen zero normals a LOD: lit to NaN — the black squares by the Ponts — kit-loader.js fixZeroNormals)
      g.setAttribute('normal', new THREE.BufferAttribute(fixZeroNormals(unpack(L.normal, Int8Array), pos, index), 3, true));
      const lin = new Float32Array(col.length);
      for (let i = 0; i < col.length; i += 3) { c.setRGB(col[i] / 255, col[i + 1] / 255, col[i + 2] / 255, THREE.SRGBColorSpace); lin[i] = c.r; lin[i + 1] = c.g; lin[i + 2] = c.b; }
      g.setAttribute('color', new THREE.BufferAttribute(lin, 3));
      g.setIndex(new THREE.BufferAttribute(index, 1));
      g.computeBoundingSphere(); g.computeBoundingBox();
      g.userData.tris = L.tris;
      return g;
    });
    const sockets = [];
    if (a.nSockets) {
      const sp = unpack(a.sockets, Int16Array), kind = unpack(a.socketKind, Uint8Array);
      for (let i = 0; i < a.nSockets; i++) sockets.push({ x: sp[i * 3] / scale, y: sp[i * 3 + 1] / scale, z: sp[i * 3 + 2] / scale, top: !!kind[i] });
    }
    out.set(name, { r: a.r, h: a.h, hero: !!a.hero, lods, sockets });
  }
  return out;
}
