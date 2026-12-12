// Long Valley — the map-wide pieces (the coordinator's; see index.js):
//   lv_rails   the parapets along every drop beside a way (tools/longvalley/qc_longvalley.mjs finds the drops and
//              writes them; its unguardedDrop check holds the map to having one): a dry-stone wall on the edge on the
//              open side — low and capped, its stones a granite grey with a lichen cast; a timber-and-steel guardrail
//              where the way is a hairpin road high up (the Wall, the Sky Bridges' fins), so the view stays open
import * as THREE from '../../../../../vendor/three.js';
import { setTrim } from '../../materials/lv-trim.js';   // [4 Dec] the trim sheet

export function commonModels({ S, local, host, L }) {
  const hash = (k) => { const s = Math.sin(k * 12.9898 + 78.233) * 43758.5453; return s - Math.floor(s); };
  const models = {
    lv_rails(l) {
      let seed = 1;
      for (const run of l.runs || []) {
        const pts = run.path.map(([a, o, y]) => { const q = local(a, o); return { x: q.x, z: q.z, y }; });
        const off = run.hw + 0.55, high = /Mur|Ponts|Corniche|Vignes|Combe|Haut-Col|Pic/.test(run.name);
        for (let i = 0; i + 1 < pts.length; i++) {
          const p = pts[i], q = pts[i + 1];
          const dx = q.x - p.x, dz = q.z - p.z, len = Math.hypot(dx, dz) || 1;
          // (side 1: right of the edge's direction — in the map's x east / z south frame, right of (dx, dz) is (-dz, dx))
          const nx = -dz / len * run.side, nz = dx / len * run.side;
          const a = new THREE.Vector3(p.x + nx * off, p.y, p.z + nz * off), b = new THREE.Vector3(q.x + nx * off, q.y, q.z + nz * off);
          if (high) {
            // a guardrail: posts every ~4 m, a steel W-beam and a timber top rail
            // (each post down to the ground under it — over a drop the ground is well below the road: [2 Dec] QC floating)
            setTrim(S, 'iron'); S.color('#6f6a62'); for (let k = 0; k < Math.max(1, Math.round(len / 4)); k++) { const t = k / Math.max(1, Math.round(len / 4)); const c = a.clone().lerp(b, t); const hAt = (x, z) => L?.heightAt?.(x, z) ?? c.y, g = Math.min(c.y - 0.6, hAt(c.x, c.z), hAt(c.x + 1.5, c.z), hAt(c.x - 1.5, c.z), hAt(c.x, c.z + 1.5), hAt(c.x, c.z - 1.5), hAt(c.x + 3, c.z), hAt(c.x - 3, c.z), hAt(c.x, c.z + 3), hAt(c.x, c.z - 3)) - 1.8; /* (the lowest ground round it, and well in: the drawn ground is a coarser grid on a steep drop) */ S.box(c.x, g, c.z, 0.16, c.y + 0.75 - g, 0.16); }
            S.color('#a9acae'); S.beam(a.clone().setY(a.y + 0.55), b.clone().setY(b.y + 0.55), 0.06, 0.32);
            setTrim(S, 'timber'); S.color('#6b5037'); S.beam(a.clone().setY(a.y + 0.82), b.clone().setY(b.y + 0.82), 0.12, 0.1);
          } else {
            // a dry-stone parapet: 0.65 m, a cap of flat stones
            const g = hash(seed++) * .08;
            setTrim(S, 'lichen');   // (the dry-stone parapets: the shared granite, lichened)
            // ([cdb polish, 11 Dec] review item 22, "stretched pebble texture": in ~2.4 m lengths — the sheet's stone at its own
            //  scale on each, each length its own shade, the cap's stones set apart — not one face stretched over 10 m)
            const nP = Math.max(1, Math.round(len / 2.4));
            for (let k = 0; k < nP; k++) {
              const A = a.clone().lerp(b, k / nP), B = a.clone().lerp(b, (k + 1) / nP), gk = hash(seed * 7.3 + k) * .07;
              S.color(new THREE.Color('#8f8a80').offsetHSL(0, 0, g + gk - .07)); S.beam(A.clone().setY(A.y - 0.3), B.clone().setY(B.y - 0.3), 0.45, 1.8);   // (from 1.2 m down the drop to 0.6 m up)
              S.color(new THREE.Color('#a7a296').offsetHSL(0, 0, gk - .035)); S.beam(A.clone().lerp(B, .02).setY(A.y + 0.65), B.clone().lerp(A, .02).setY(B.y + 0.65), 0.55, 0.12);
            }
          }
        }
      }
      setTrim(S, null);
    },
  };
  return { models, finish() {} };
}
