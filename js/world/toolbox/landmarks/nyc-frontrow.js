// The Fifth Avenue / Central Park West front row (NYC detail pass, item 3, user 5 Dec 2026): the OSM shells that face the
// park get the pre-war limestone co-op's pieces from the Blender kit (tools/blender/nyc/frontrow.py, models/nyc/frontrow.json):
// a bracketed cornice along each park-facing roof edge, a rooftop water tank and bulkhead, a doorman's awning at street level,
// and a limestone or brick wall tone — appended into the building chunk's one mesh (no draw call of their own).
// Profile: frontRow: { reachM: 70 (how near the park wall a shell is), minH: 18, maxH: 170, cornice: 5 (m a bay) }.
import * as THREE from '../../../../vendor/three.js';
import { hash } from '../core/mesh-builder.js';

const PALETTE = ['#cbbd9f', '#c2b08c', '#d2c6a8', '#b99f84', '#c4a98c', '#bfb49b'];   // limestone, buff, and a few brick-red-brown co-ops
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _p = new THREE.Vector3(), _s = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0);

export function makeFrontRow(host, cfg, outline) {
  const K = host.kits, g = (n) => K?.get(n);
  if (!g('nyc_fr_cornice-lod1')) return null;
  const reach = cfg.reachM ?? 70, minH = cfg.minH ?? 18, maxH = cfg.maxH ?? 170, bay = cfg.cornice ?? 5;
  const park = outline.map((q) => host.D.proj.toLocal(q[0], q[1]));
  const near = (x, z) => {
    let best = { d: Infinity, x: 0, z: 0 };
    for (let i = 0; i < park.length; i++) {
      const a = park[i], b = park[(i + 1) % park.length], dx = b.x - a.x, dz = b.z - a.z, l2 = dx * dx + dz * dz || 1, t = Math.max(0, Math.min(1, ((x - a.x) * dx + (z - a.z) * dz) / l2)), px = a.x + dx * t, pz = a.z + dz * t, d = Math.hypot(x - px, z - pz);
      if (d < best.d) best = { d, x: px, z: pz };
    }
    return best;
  };
  const inPark = (x, z) => { let ins = false; for (let i = 0, j = park.length - 1; i < park.length; j = i++) { const a = park[i], b = park[j]; if ((a.z > z) !== (b.z > z) && x < (b.x - a.x) * (z - a.z) / (b.z - a.z) + a.x) ins = !ins; } return ins; };
  const cand = (b) => {
    if (b._fr !== undefined) return b._fr;
    const n = near(b.cx, b.cz);
    return (b._fr = b.h >= minH && b.h <= maxH && b.kind !== 12 && n.d < reach && !inPark(b.cx, b.cz) ? n : null);
  };
  const put = (B, geo, x, y, z, yaw, sx = 1, sy = 1) => {
    _m.compose(_p.set(x, y, z), _q.setFromAxisAngle(UP, yaw), _s.set(sx, sy, sy));
    // (appendKit takes a uniform scale through placeAt; this is the stretched bay: the same loop with the matrix given)
    return appendStretched(B, geo, _m);
  };
  return {
    /** The wall tone of a front-row shell (before its walls are drawn). */
    recolor(b, base) {
      if (!cand(b)) return;
      base.set(PALETTE[Math.floor(hash(b.k * 3.7) * PALETTE.length)]).multiplyScalar(.93 + hash(b.k * 1.9) * .12);
    },
    /** Its pieces, after the roof: ring wound outward, roof at y1, street level `ground`. */
    dress(B, b, ring, ground, y1) {
      const n = cand(b); if (!n) return;
      const cx = b.cx, cz = b.cz, toPark = { x: n.x - cx, z: n.z - cz }, tl = Math.hypot(toPark.x, toPark.z) || 1; toPark.x /= tl; toPark.z /= tl;
      const corn = g('nyc_fr_cornice') || g('nyc_fr_cornice-lod1'), awn = g('nyc_fr_awning') || g('nyc_fr_awning-lod1');
      let awnings = 0;
      for (let i = 0; i < ring.length; i++) {
        const a = ring[i], c = ring[(i + 1) % ring.length], len = Math.hypot(c.x - a.x, c.z - a.z);
        if (len < 6) continue;
        let nx = (c.z - a.z) / len, nz = -(c.x - a.x) / len;
        const mx = (a.x + c.x) / 2, mz = (a.z + c.z) / 2;
        if ((mx - cx) * nx + (mz - cz) * nz < 0) { nx = -nx; nz = -nz; }
        if (nx * toPark.x + nz * toPark.z < .45) continue;   // (only the faces that look at the park)
        const tx = -nz, tz = nx, yaw = Math.atan2(-nx, -nz), segs = Math.max(1, Math.round(len / bay)), seg = len / segs;
        // ([review] read from the drive, 100–300 m off: the crowning cornice 1.9× its depth and height, and a belt course where
        //  a pre-war co-op's base ends (about a quarter up) — the horizontal banding that names them from the park)
        for (let k = 0; k < segs; k++) put(B, corn, mx - tx * len / 2 + tx * seg * k, y1 - .45, mz - tz * len / 2 + tz * seg * k, yaw, seg / 3, 1.9);
        const yb = ground + Math.min(14, (y1 - ground) * .26);
        if (y1 - ground > 30) for (let k = 0; k < segs; k++) put(B, corn, mx - tx * len / 2 + tx * seg * k, yb, mz - tz * len / 2 + tz * seg * k, yaw, seg / 3, 1.1);
        if (awn && awnings < 2 && len > 12 && hash(b.k * 5.3 + i) < .6) {
          awnings++; const u = (hash(b.k * 2.1 + i) - .5) * (len - 8);
          put(B, awn, mx + tx * u - tx * 2, ground, mz + tz * u - tz * 2, yaw, 1);
        }
      }
      if (b.h >= 26 && cand(b)) {
        const tank = g('nyc_fr_tank-lod1'), bulk = g('nyc_fr_bulkhead-lod1'), ax = ring[0].x, az = ring[0].z;
        if (tank && hash(b.k * 7.7) < .8) put(B, tank, cx + (ax - cx) * .35, y1, cz + (az - cz) * .35, hash(b.k) * 6.28);
        if (bulk && hash(b.k * 4.1) < .6) put(B, bulk, cx - (ax - cx) * .3, y1, cz - (az - cz) * .3, hash(b.k * 2.3) * 3.14);
      }
    },
  };
}

const _v = new THREE.Vector3(), _n = new THREE.Vector3(), _m3 = new THREE.Matrix3();
/** Append a kit geometry into MeshBuilder B through any matrix (kit-loader's appendKit, with a stretched bay's scale). */
function appendStretched(B, g, matrix) {
  const P = g.attributes.position, N = g.attributes.normal, C = g.attributes.color, base = B.count;
  _m3.getNormalMatrix(matrix);
  for (let i = 0; i < P.count; i++) {
    _v.fromBufferAttribute(P, i).applyMatrix4(matrix); _n.fromBufferAttribute(N, i).applyMatrix3(_m3).normalize();
    B.cur.color = [C.getX(i), C.getY(i), C.getZ(i)];
    B.vertex(_v.x, _v.y, _v.z, _n.x, _n.y, _n.z);
  }
  for (let i = 0; i + 2 < P.count; i += 3) B.tri(base + i, base + i + 1, base + i + 2);
  return P.count / 3;
}
