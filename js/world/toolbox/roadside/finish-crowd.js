// [1.3.1] The finish's crowd (owner: "Finish arch on every route — a banner, flags and a small crowd at the finish of
// every point-to-point route and race"): beside the FINISH arch (roadside/course-arches.js), people two deep behind
// metal barriers over the last stretch — thickest at the line, thinning back down the road — cheering, clapping and
// waving, and flags on poles along the run-in. Placed with the arch (no scene needed: any route, any look); cheap by
// construction: the crowd is one instanced mesh of the figures kit's mid detail (life/figures/people.js), the barriers
// one instanced mesh, the poles one and the flags one (a canvas atlas of flags, waving in the vertex shader).
//
//   const d = finishCrowd({ route, index, atM, ground: (x, z) => y | null, uTime, seed });   group: d.group; d.dispose()
import * as THREE from '../../../../vendor/three.js';
import { riderPose, wrapDist, ROAD_WIDTH, ROAD_LIFT } from '../core/road-frame.js';
import { randomSequence } from '../core/random.js';
import { anchor } from '../core/shader-patch.js';   // (T8: a missing shader anchor throws)
import { staticCrowdMesh, figureMaterial, randomLook, CLIP, clipRate } from '../life/figures/people.js';

export const FINISH_CROWD = {
  beforeM: 75, afterM: 16,   // the crowd from this far before the line to this far past it
  stepM: 1.25,               // one place per this along each side, per row…
  rows: 2, rowGap: .85,      // …two rows deep
  fromEdge: 1.35,            // the first row this far out from the road's edge (the barrier between)
  barrierM: [-55, 12],       // the barriers along both edges, from–to (metres from the line)
  flagsEveryM: 8, flagsFromM: -70,   // flag poles along the run-in, alternate sides
  maxDrop: 3,                // no one where the ground falls away further than this below the road (a bridge, a bank)
};
// flags (invented colours and the national tricolours the races ride through; no crests, no marks)
const FLAGS = [['v', '#0055a4', '#ffffff', '#ef4135'], ['h', '#000000', '#dd0000', '#ffce00'], ['co'], ['h', '#ff7a1a', '#ff7a1a', '#1f2a44'],
  ['us'], ['h', '#1d3f66', '#9fb4c8', '#1d3f66'], ['d', '#ffd21f', '#16181c'], ['h', '#2fa84f', '#ffffff', '#2fa84f']];

function flagAtlas() {
  const c = document.createElement('canvas'); c.width = 64 * FLAGS.length; c.height = 40;
  const g = c.getContext('2d');
  FLAGS.forEach(([dir, ...cols], i) => {
    const x = i * 64;
    if (dir === 'v') cols.forEach((col, k) => { g.fillStyle = col; g.fillRect(x + k * 64 / cols.length, 0, 64 / cols.length + 1, 40); });
    else if (dir === 'h') cols.forEach((col, k) => { g.fillStyle = col; g.fillRect(x, k * 40 / cols.length, 64, 40 / cols.length + 1); });
    else if (dir === 'co') { g.fillStyle = '#fcd116'; g.fillRect(x, 0, 64, 20); g.fillStyle = '#003893'; g.fillRect(x, 20, 64, 10); g.fillStyle = '#ce1126'; g.fillRect(x, 30, 64, 10); }
    else if (dir === 'us') { for (let k = 0; k < 7; k++) { g.fillStyle = k % 2 ? '#ffffff' : '#b22234'; g.fillRect(x, k * 40 / 7, 64, 40 / 7 + 1); } g.fillStyle = '#3c3b6e'; g.fillRect(x, 0, 28, 22); }
    else if (dir === 'd') { g.fillStyle = cols[0]; g.fillRect(x, 0, 64, 40); g.fillStyle = cols[1]; g.beginPath(); g.moveTo(x, 40); g.lineTo(x + 64, 0); g.lineTo(x + 64, 14); g.lineTo(x + 14, 40); g.fill(); }
  });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

/** One barrier panel (2.4 m): two rails, the bars between, two feet — merged boxes, grey metal. */
function barrierGeometry() {
  const parts = [];
  const add = (w, h, d, x, y, z) => { const b = new THREE.BoxGeometry(w, h, d); b.translate(x, y, z); parts.push(b); };
  add(2.36, .035, .035, 0, .98, 0); add(2.36, .035, .035, 0, .2, 0);
  for (let k = -1; k <= 1; k += .25) add(.018, .78, .018, k * 1.15, .59, 0);
  for (const s of [-1.1, 1.1]) add(.05, .05, .6, s, .02, 0);
  const pos = [], nrm = [], idx = [];
  let base = 0;
  for (const p of parts) {
    pos.push(...p.attributes.position.array); nrm.push(...p.attributes.normal.array);
    for (const i of p.index.array) idx.push(i + base);
    base += p.attributes.position.count; p.dispose();
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nrm, 3));
  g.setIndex(idx);
  return g;
}

export function finishCrowd({ route, index, atM, ground = () => null, uTime = { value: 0 }, seed = 1, people = true } = {}) {
  const C = FINISH_CROWD, rand = randomSequence((seed * 7919 + Math.round(atM)) | 0);
  const group = new THREE.Group(); group.name = 'Finish crowd';
  const at = (d) => (route.closed ? wrapDist(route, atM + d) : Math.max(0, Math.min(route.total, atM + d)));
  const frame = (d) => {
    const p = riderPose(route, index, at(d), 0);
    return { c: p.centre, f: p.flat, r: { x: -p.flat.z, z: p.flat.x }, road: p.centre.y + ROAD_LIFT };
  };
  const half = ROAD_WIDTH / 2;
  const owned = [];

  // the crowd: thickest at the line, thinning back down the road
  if (people) {
    const mat = figureMaterial(uTime), list = [];
    const clips = [CLIP.cheer, CLIP.cheer, CLIP.clap, CLIP.wave, CLIP.clap, CLIP.cheer];
    for (let d = -C.beforeM; d <= C.afterM; d += C.stepM) {
      const F = frame(d), near = d > -12 ? 1 : Math.max(.3, 1 + d / C.beforeM);
      for (const side of [-1, 1]) for (let row = 0; row < C.rows; row++) {
        if (rand() > near * (row ? .75 : .95)) continue;
        const out = half + C.fromEdge + row * C.rowGap + (rand() - .5) * .35, along = (rand() - .5) * C.stepM * .6;
        const x = F.c.x + F.r.x * side * out + F.f.x * along, z = F.c.z + F.r.z * side * out + F.f.z * along;
        const g = ground(x, z);
        if (g != null && F.road - g > C.maxDrop) continue;
        const y = g == null ? F.road - ROAD_LIFT : Math.max(F.road - ROAD_LIFT - .35, Math.min(F.road + .6, g));   // (a bank below the road: on its lip, seen over the barrier)
        const yaw = Math.atan2(-F.r.x * side, -F.r.z * side) + (rand() - .5) * .7;   // (facing the road, give or take)
        const clip = clips[(rand() * clips.length) | 0];
        list.push({ look: randomLook(rand, { kids: .08 }), x, y, z, yaw, clip, phase: rand(), rate: clipRate(clip) * (.85 + rand() * .3) });
      }
    }
    if (list.length) {
      const m = staticCrowdMesh(list, mat, 'Finish crowd people', 'lo');
      m.castShadow = true; group.add(m); owned.push(m, mat);
    }
    group.userData.people = list.length;
  }

  // the barriers along both edges
  const panels = [];
  for (let d = C.barrierM[0]; d <= C.barrierM[1]; d += 2.4) {
    const F = frame(d);
    for (const side of [-1, 1]) {
      const x = F.c.x + F.r.x * side * (half + .45), z = F.c.z + F.r.z * side * (half + .45);
      panels.push({ x, y: F.road - ROAD_LIFT + .02, z, yaw: Math.atan2(F.f.x, F.f.z) + Math.PI / 2 });
    }
  }
  const bGeo = barrierGeometry(), bMat = new THREE.MeshStandardMaterial({ color: '#b9bec6', metalness: .55, roughness: .45 });
  const bars = new THREE.InstancedMesh(bGeo, bMat, panels.length); bars.name = 'Finish barriers';
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1), v = new THREE.Vector3();
  panels.forEach((p, i) => bars.setMatrixAt(i, m4.compose(v.set(p.x, p.y, p.z), q.setFromAxisAngle(up, p.yaw), one)));
  bars.castShadow = true; bars.receiveShadow = true; group.add(bars); owned.push(bGeo, bMat);

  // flags on poles along the run-in, alternate sides
  const poles = [];
  let k = 0;
  for (let d = C.flagsFromM; d <= 4; d += C.flagsEveryM, k++) {
    const F = frame(d), side = k % 2 ? 1 : -1, out = half + .9;
    const x = F.c.x + F.r.x * side * out, z = F.c.z + F.r.z * side * out, g = ground(x, z);
    poles.push({ x, y: g == null ? F.road - ROAD_LIFT : Math.min(F.road, g), z, yaw: Math.atan2(F.f.x, F.f.z), flag: (rand() * FLAGS.length) | 0 });
  }
  const pGeo = new THREE.CylinderGeometry(.03, .04, 3.6, 6); pGeo.translate(0, 1.8, 0);
  const pMat = new THREE.MeshStandardMaterial({ color: '#d9dbde', metalness: .6, roughness: .4 });
  const pm = new THREE.InstancedMesh(pGeo, pMat, poles.length); pm.name = 'Finish flag poles';
  const fGeo = new THREE.PlaneGeometry(1.05, .68, 8, 1); fGeo.translate(.525, 3.22, 0);
  const tex = flagAtlas();
  const fMat = new THREE.MeshStandardMaterial({ map: tex, side: THREE.DoubleSide, roughness: .8 });
  fMat.onBeforeCompile = (sh) => {
    sh.uniforms.uTime = uTime;
    sh.vertexShader = sh.vertexShader
      .replace(anchor('#include <common>'), '#include <common>\nuniform float uTime; attribute float iFlag; attribute float iPhase;')
      .replace(anchor('#include <uv_vertex>'), `#include <uv_vertex>\n#ifdef USE_MAP\nvMapUv = vec2((vMapUv.x + iFlag) / ${FLAGS.length}., vMapUv.y);\n#endif`)
      .replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nfloat fx = clamp(position.x / 1.05, 0., 1.);\ntransformed.z += sin(uTime * 5.5 + fx * 4. + iPhase) * .1 * fx;');
  };
  fMat.customProgramCacheKey = () => 'bf-finish-flag';
  const fm = new THREE.InstancedMesh(fGeo, fMat, poles.length); fm.name = 'Finish flags';
  const iFlag = new Float32Array(poles.length), iPhase = new Float32Array(poles.length);
  poles.forEach((p, i) => {
    m4.compose(v.set(p.x, p.y, p.z), q.setFromAxisAngle(up, p.yaw), one);
    pm.setMatrixAt(i, m4); fm.setMatrixAt(i, m4);
    iFlag[i] = p.flag; iPhase[i] = rand() * 6.28;
  });
  fGeo.setAttribute('iFlag', new THREE.InstancedBufferAttribute(iFlag, 1));
  fGeo.setAttribute('iPhase', new THREE.InstancedBufferAttribute(iPhase, 1));
  pm.castShadow = true; fm.castShadow = true;
  group.add(pm, fm); owned.push(pGeo, pMat, fGeo, fMat, tex);
  for (const o of [bars, pm, fm]) { o.computeBoundingSphere(); o.userData.dynamic = true; }

  return {
    group,
    dispose() {
      group.removeFromParent();
      for (const o of owned) { if (o.isInstancedMesh) { o.geometry.dispose(); o.dispose(); } else { o.userData?.depth?.dispose?.(); o.dispose?.(); } }
    },
  };
}
