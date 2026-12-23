// Toolbox landmarks: a far city — the block field of a distant city seen from a route's climb, and the landmarks on its
// hills. [ascenso polish, 12 Dec 2026] (owner: "build the far view of Cali") Ascenso: Cali spread over the valley floor
// below the Vía al Mar, Cristo Rey on the Cerro de los Cristales and Las Tres Cruces above the north.
//
//   "farCity": { file, maxBlocks, nearM, tiers: ['balanced', 'high'], landmarks: [{ kind: 'cristo' | 'cruces', lat, lon,
//                heightM }] }
//   file: tools/build_far_city.py's records [lat, lon, footprint m, storeys, turn] (ESA WorldCover built-up, resampled).
//
// One instanced box per block (five faces, ten triangles; ≤ 60k triangles, one draw call) in pale render, terracotta
// and white, darker at the foot; the landmarks one merged mesh. The blocks stand 1.5 km and more from the road (the
// builder's clearM), past the detailed town. Not on the Low tier.
import * as THREE from '../../../../vendor/three.js';
import { MeshBuilder } from '../core/mesh-builder.js';
import { litMaterial } from '../materials/lit.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';
import { anchor } from '../core/shader-patch.js';

const WALLS = ['#e8e2d6', '#ddd5c6', '#efe9de', '#d8cbb6', '#cfc4b3', '#e2d3bd', '#c9b49a', '#f2efe8'];

/** A unit block: the four walls and the roof, its foot at y 0 (10 triangles). Colour per vertex: the foot darker. */
function blockGeometry(mansard = false) {
  const p = [], c = [], idx = [];
  const face = (a, b, cc, d, shadeTop, shadeFoot) => {
    const o = p.length / 3;
    for (const [v, k] of [[a, shadeFoot], [b, shadeFoot], [cc, shadeTop], [d, shadeTop]]) { p.push(...v); c.push(k, k, k); }
    idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
  };
  const h = .5;
  face([-h, 0, h], [h, 0, h], [h, 1, h], [-h, 1, h], 1, .72);
  face([h, 0, -h], [-h, 0, -h], [-h, 1, -h], [h, 1, -h], 1, .72);
  face([h, 0, h], [h, 0, -h], [h, 1, -h], [h, 1, h], .92, .66);
  face([-h, 0, -h], [-h, 0, h], [-h, 1, h], [-h, 1, -h], .92, .66);
  if (!mansard) face([-h, 1, h], [h, 1, h], [h, 1, -h], [-h, 1, -h], 1.05, 1.05);
  else {   // ([france] a zinc mansard over the cornice: four steep slopes and a flat top, blue-grey whatever the wall's colour)
    const k = .42, t = 1.2, zinc = (o) => { for (let i = o; i < p.length / 3; i++) { c[i * 3] *= .6; c[i * 3 + 1] *= .67; c[i * 3 + 2] *= .78; } }, o = p.length / 3;
    face([-h, 1, h], [h, 1, h], [k, t, k], [-k, t, k], 1, .9); face([h, 1, -h], [-h, 1, -h], [-k, t, -k], [k, t, -k], 1, .9);
    face([h, 1, h], [h, 1, -h], [k, t, -k], [k, t, k], .92, .84); face([-h, 1, -h], [-h, 1, h], [-k, t, k], [-k, t, -k], .92, .84);
    face([-k, t, k], [k, t, k], [k, t, -k], [-k, t, -k], 1.08, 1.08); zinc(o);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3));
  g.setIndex(idx); g.computeVertexNormals();
  return g;
}

/** Cristo Rey: a stone pedestal, the robed figure, the arms out (26 m with its 5 m pedestal). */
function cristo(M, h) {   // (MeshBuilder boxes stand on their y)
  const k = h / 26;
  M.color('#b8b2a6'); M.box(0, 0, 0, 5 * k, 5 * k, 5 * k);
  M.color('#e9e6de');
  M.box(0, 5 * k, 0, 3.6 * k, 11 * k, 2.6 * k);        // the robe
  M.box(0, 16 * k, 0, 2.6 * k, 4 * k, 2 * k);          // the chest
  M.box(0, 18.3 * k, 0, 13 * k, 1.5 * k, 1.4 * k);     // the arms, held out
  M.box(0, 20 * k, 0, 1.4 * k, 1.9 * k, 1.4 * k);      // the head
}

/** Las Tres Cruces: a central cross of 26 m × 11 m and two of 22 m × 8 m on a 420 m² base. */
function cruces(M, h) {
  const k = h / 26;
  M.color('#c7c3ba'); M.box(0, 0, 0, 24 * k, 1.2 * k, 17 * k);
  M.color('#f1efe9');
  for (const [x, H, W] of [[0, 26, 11], [-8.5, 22, 8], [8.5, 22, 8]]) {
    M.box(x * k, 1.2 * k, 0, 1.5 * k, H * k, 1.5 * k);
    M.box(x * k, H * .72 * k, 0, W * k, 1.4 * k, 1.4 * k);
  }
}

export class FarCity {
  /**
   * @param parent   the scenery group
   * @param data     the file's { blocks }
   * @param toLocal  (lat, lon) → { x, z }
   * @param heightAt (x, z) → ground height (m); a value under floorM (off the terrain grid) is taken as floorM
   */
  constructor(parent, data, cfg, toLocal, heightAt) {
    this.group = new THREE.Group(); this.group.name = 'Far city'; parent.add(this.group);
    const floor = cfg.floorM ?? 960, ground = (x, z) => { const y = heightAt(x, z); return Number.isFinite(y) && y > floor ? y : floor; };
    const blocks = (data?.blocks || []).slice(0, cfg.maxBlocks ?? 6000);
    this.material = litMaterial({ vertexColors: true }, 'concrete');
    // [japan, 16 Dec] farCity.dusk (0–1): the blocks' windows lit — a grid of panes off each wall's own size, two in five with a lamp on
    if (cfg.dusk) {
      const prev = this.material.onBeforeCompile, key = this.material.customProgramCacheKey?.bind(this.material);
      this.material.onBeforeCompile = (sh, r) => {
        prev?.call(this.material, sh, r); sh.uniforms.uDusk = cfg.duskU || { value: cfg.dusk };
        sh.vertexShader = sh.vertexShader.replace(anchor('#include <common>'), '#include <common>\nvarying vec3 vFc; varying vec2 vFcN;')
          .replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\n vFc = vec3(position.x * length(instanceMatrix[0].xyz), position.y * length(instanceMatrix[1].xyz), position.z * length(instanceMatrix[2].xyz)); vFcN = vec2(abs(normal.x), normal.y); vFcSeed = fract(instanceMatrix[3].x * .0131 + instanceMatrix[3].z * .0173);')
          .replace('varying vec2 vFcN;', 'varying vec2 vFcN; varying float vFcSeed;');
        sh.fragmentShader = sh.fragmentShader.replace(anchor('#include <common>'), `#include <common>\n${HASH_GLSL}\nvarying vec3 vFc; varying vec2 vFcN; varying float vFcSeed; uniform float uDusk;`)
          .replace(anchor('#include <emissivemap_fragment>'), `#include <emissivemap_fragment>
          ${cfg.duskU ? 'diffuseColor.rgb *= mix(1., .42, smoothstep(.3, 1., uDusk));' : ''}
          if (vFcN.y < .5) {
            vec2 q = vec2(mix(vFc.x, vFc.z, step(.5, vFcN.x)) / 3.4 + 40., vFc.y / 3.3), c = floor(q), f = fract(q);
            float h = hw21(c + vFcSeed * 91.7), px = max(fwidth(q.x), fwidth(q.y));
            float pane = smoothstep(.16, .2, f.x) * (1. - smoothstep(.8, .84, f.x)) * smoothstep(.28, .32, f.y) * (1. - smoothstep(.78, .82, f.y));
            float lit = mix(step(.6, h) * pane, .16, smoothstep(.35, 1.1, px));
            totalEmissiveRadiance += mix(vec3(1., .74, .42), vec3(.86, .92, 1.), step(.86, h)) * lit * uDusk${cfg.duskU ? ' * vec3(.42, .36, .28)' : ''};
          }`);
      };
      this.material.customProgramCacheKey = () => `${key ? key() : ''}-fc-dusk${cfg.duskU ? '-live' : ''}`;
    }
    this.geometry = blockGeometry(!!cfg.mansard);
    const mesh = new THREE.InstancedMesh(this.geometry, this.material, Math.max(1, blocks.length));
    const m = new THREE.Matrix4(), q = new THREE.Quaternion(), p = new THREE.Vector3(), s = new THREE.Vector3(), col = new THREE.Color(), up = new THREE.Vector3(0, 1, 0);
    blocks.forEach(([lat, lon, fw, st, turn], i) => {
      const L = toLocal(lat, lon), h = st * 3.1 + (st > 3 ? 2 : .6);
      p.set(L.x, ground(L.x, L.z) - .5, L.z); q.setFromAxisAngle(up, turn); s.set(fw, h, fw * (st > 3 ? 1 : .8));
      mesh.setMatrixAt(i, m.compose(p, q, s));
      // roofs: most a pale render, the low houses' terracotta here and there (seen from above, the city reads warm)
      const W = cfg.walls || WALLS;
      col.set(!cfg.walls && st <= 2 && (i * 2654435761 >>> 0) % 5 < 2 ? '#b8735a' : W[i % W.length]);
      mesh.setColorAt(i, col);
    });
    mesh.count = blocks.length; mesh.name = 'Far city blocks'; mesh.castShadow = mesh.receiveShadow = false;
    mesh.computeBoundingSphere(); this.group.add(mesh); this.blocks = mesh;
    // the landmarks: a mesh each (two draw calls)
    this.landmarks = [];
    for (const lm of cfg.landmarks || []) {
      const L = toLocal(lm.lat, lm.lon), y = ground(L.x, L.z), M = new MeshBuilder();
      (lm.kind === 'cruces' ? cruces : cristo)(M, lm.heightM ?? 26);
      const g = M.geometry(); g.translate(L.x, y - .3, L.z);
      const mesh2 = new THREE.Mesh(g, litMaterial({ vertexColors: true }, 'concrete'));
      mesh2.name = lm.kind === 'cruces' ? 'Las Tres Cruces' : 'Cristo Rey'; this.group.add(mesh2); this.landmarks.push(mesh2);
    }
    this.triangles = blocks.length * 10;
  }

  dispose() {
    this.geometry.dispose(); this.material.dispose();
    for (const l of this.landmarks) { l.geometry.dispose(); l.material.dispose(); }
    this.group.removeFromParent();
  }
}
