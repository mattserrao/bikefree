// The route's own models (houses, walls, bridges, signs) under the engine's light: every standard material is dressed once,
// with the grain and grime its kind should have. New ones, as the ride streams them in, are caught within a few frames.
import * as THREE from '../../vendor/three.js';
import { lit, SURF } from './lit.js';
import { TINT } from './ground.js';
import { smoothNormals } from './smooth.js';
import { parapetGeometry } from './parapet.js';
import { splitInstances, nearOnly } from './split.js';

const GRAIN = /* glsl */`{ vec3 nG = normalize(inverseTransformDirection(normalize(vNormal), viewMatrix)); float farG = distance(vW, uCam); if (farG < 160.) { Surf q = triS(vW, nG, BF_M, BF_L); float lum = dot(q.a, vec3(.333)), mean = dot(textureLod(uAlb, vec3(.5, .5, BF_L), 12.).rgb, vec3(.333)); mean = max(mean * mean, .01); float k = smoothstep(160., 60., farG) * BF_K; diffuseColor.rgb *= mix(1., clamp(lum / mean, .55, 1.6), k); ao *= mix(1., q.o, k); bfGn = mix(vec3(0.), q.n - nG, k); }
  float leafG = smoothstep(1.04, 1.22, diffuseColor.g / max(diffuseColor.r, .004)) * smoothstep(1.05, 1.35, diffuseColor.g / max(diffuseColor.b, .004)) * smoothstep(.015, .04, diffuseColor.g) * smoothstep(120., 60., farG);
  if (leafG > .01) { Surf lf = triS(vW, nG, .85, 5.); float lm = dot(lf.a, vec3(.333)) / max(dot(textureLod(uAlb, vec3(.5, .5, 5.), 12.).rgb * textureLod(uAlb, vec3(.5, .5, 5.), 12.).rgb, vec3(.333)), .004); diffuseColor.rgb *= mix(1., clamp(lm, .35, 1.9), leafG * .85); ao *= mix(1., lf.o, leafG); bfGn = mix(bfGn, (lf.n - nG) * 1.3, leafG); thru = diffuseColor.rgb * .5 * leafG; }
  vec4 nzG = texture2D(uNoise, vec2(vW.x + vW.z, vW.y * .35) / 17.), nyG = texture2D(uNoise, vW.xz / 29. + vW.y / 13.); diffuseColor.rgb *= .94 + .12 * nyG.r; diffuseColor.rgb *= mix(vec3(1.), vec3(.80, .77, .72), smoothstep(.56, .82, nzG.g) * .32 * (1. - abs(nG.y))); }`;
const WALL = /* glsl */`{ vec3 nG = normalize(inverseTransformDirection(normalize(vNormal), viewMatrix)); Surf q = triS(vW, nG, 1.5, 9.); vec4 nw = texture2D(uNoise, vec2(vW.x + vW.z, vW.y * .5) / 11.); vec3 m = meanA(9.); diffuseColor.rgb = mix(cRock2 * 1.5, uWall, .55 + .45 * nw.r) * mix(vec3(1.), q.a / m, .8) * (.86 + .26 * nw.b); diffuseColor.rgb = mix(diffuseColor.rgb, cTurf * .55, smoothstep(.55, .8, nw.g) * .55 * smoothstep(-.2, .6, nG.y + .3)); ao *= q.o; bfGn = (q.n - nG) * 1.1; }`;
const PARA = /* glsl */`{ vec3 nG = normalize(inverseTransformDirection(normalize(vNormal), viewMatrix)); float cop = step(.79, vWy); Surf q = triS(vW, nG, 2.7, 9.), cs = triS(vW, nG, 1.7, 8.); vec4 nw = texture2D(uNoise, vec2(vW.x + vW.z, vW.y * .5) / 11.), ns = texture2D(uNoise, vW.xz / 2.7);
  vec3 wa = uWall * mix(vec3(1.), q.a / meanA(9.), .75) * (.84 + .3 * nw.b), ca = uWall * 1.14 * mix(vec3(1.), cs.a / meanA(8.), .6) * (.88 + .24 * ns.r); diffuseColor.rgb = mix(wa, ca, cop); diffuseColor.rgb *= mix(1., .72, smoothstep(.52, .78, nw.g) * (1. - cop) * .7); diffuseColor.rgb = mix(diffuseColor.rgb, cTurf * .6, smoothstep(.62, .82, ns.g) * .45 * smoothstep(.0, .7, nG.y) * smoothstep(.3, .8, uGreen));
  ao *= mix(q.o * smoothstep(-.1, .35, vWy) * smoothstep(.83, .70, vWy * (1. - cop) ), cs.o, cop); bfGn = mix(q.n - nG, (cs.n - nG) * .6, cop); }`;
/** Pavements lie on the finer ground the engine makes, not under it. */
const LIFT = 'vec4 lfW = modelMatrix * vec4(transformed, 1.); float lfD = land(lfW.xz) + .05 - lfW.y; if (lfD > 0. && lfD < 3.) transformed.y += lfD;';
/** Rock among the placed models: it keeps its broken faces and wears the ground's own rock. */
const ROCKY = /_(geroell|steinmann|cantera|isla|piedras|tunupa|rock[a-z]*|stack[a-z]?|muropiedra|pena|aguja|aacrag[a-z]?|bergvegg|skjerrock[a-z]?|svarock|steingard|beltstack|cairn|crag[a-z]?|cutstack|schistwall|macizofitz|mesas?|krans|palmrock|peakrock|stone|arch|apostelpeak[a-z]?)( |$)/i;
const ROCKSKIN = /* glsl */`{ vec3 nG = normalize(inverseTransformDirection(normalize(vNormal), viewMatrix)); float fr = distance(vW, uCam); vec3 own = diffuseColor.rgb; Surf q = stone(vW, nG, fr); float l = dot(q.a, vec3(.3, .59, .11)) / max(dot(mix(cRock, cRock2, .5), vec3(.3, .59, .11)), .01); float ol = dot(own, vec3(.3, .59, .11)); own *= min(1., .30 / max(ol, .01)); diffuseColor.rgb = mix(own * clamp(l, .3, 1.8), q.a, .35); ao *= q.o; bfGn = (q.n - nG); vec4 nm = texture2D(uNoise, vW.xz / 31.); diffuseColor.rgb = mix(diffuseColor.rgb, cTurf * .8, smoothstep(.62, .85, nG.y + (nm.g - .5) * .5) * uGreen * .8); }`;
const kindOf = (path) => (ROCKY.test(path) ? ['krag'] : /stone guardwalls/i.test(path) ? ['para'] : /tunnel|gallery|guard ?wall|hairpin wall|retaining|headwall|footings/i.test(path) ? ['wall'] : /shoreline rocks|wet rock|_isla|_geroell|_cantera|sea stack|crag/i.test(path) ? ['rock', 0, 3.2, .95] : /bridge structure|bridge parapet|viaduct|abutment|pier\b|\bdam\b|arches/i.test(path) ? ['masonry', 9, 2.4, .8] : /paving|sidewalk|apron/i.test(path) ? ['slab', 8, 2.6, .7] : /house|home|building|front|town houses|town things|furniture|settle|lodge|placed/i.test(path) ? ['plaster', 8, 3.2, .42] : null);
const stats = { patched: 0, other: new Set() };
export const adoptStats = stats;
export function adopt(world) {
  let room = world.land?.settled ? 6000 : 4e6;
  if (world.rockParts) nearOnly(world.rockParts, world.view?.position || world.camera.position, 700);
  const walk = (o, path) => {
    if (o.userData.replaced || /^Engine/.test(o.name)) return; const here = o.name ? `${path}/${o.name}` : path;
    // stonework with a shader of its own: a plain material in its place, for the engine's stone
    if (o.isMesh && !o.userData.stone && /guard ?walls$|guardwall footings|hairpin wall|headwalls/i.test(o.name) && !/w-beam|concrete/i.test(o.name)) { o.userData.stone = 1; world.stoneM ||= {}; const n = /^Stone guardwalls/.test(o.name) ? 'p' : 'w'; o.material = world.stoneM[n] ||= new THREE.MeshStandardMaterial({ roughness: .9 }); }
    if (o.isMesh && o.material) for (const m of Array.isArray(o.material) ? o.material : [o.material]) {
      if (m.userData.eng) continue; m.userData.eng = 1; if (!m.isMeshStandardMaterial) { stats.other.add(`${m.type} ${here.slice(-60)}`); continue; }
      const rider = /rider|pacer|ghost/i.test(here), k = rider ? null : kindOf(here); stats.patched++;
      if (/Stone guardwalls/.test(o.name)) { o.geometry = parapetGeometry(); o.computeBoundingSphere?.(); }
      lit(m, k?.[0] === 'para' ? { key: 'ad-para', uniforms: world.U3, vpars: 'varying float vWy;', vertex: 'vWy = position.y;', pars: `varying float vWy; vec3 bfGn = vec3(0.); ${SURF}${TINT}`, after: PARA, normal: 'normal = normalize(normal + (viewMatrix * vec4(bfGn, 0.)).xyz);' } : k?.[0] === 'krag' ? { key: 'ad-krag', uniforms: world.U3, pars: `vec3 bfGn = vec3(0.); ${SURF}${TINT}`, after: ROCKSKIN, normal: 'normal = normalize(normal + (viewMatrix * vec4(bfGn, 0.)).xyz);' } : k?.[0] === 'wall' ? { key: 'ad-wall', uniforms: world.U3, pars: `vec3 bfGn = vec3(0.); ${SURF}${TINT}`, after: WALL, normal: 'normal = normalize(normal + (viewMatrix * vec4(bfGn, 0.)).xyz);' } : k ? { key: `ad-${k[0]}`, ...(k[0] === 'slab' ? { vcommon: true, vertex: LIFT } : {}), pars: `vec3 bfGn = vec3(0.); ${SURF}`, after: (k[0] === 'slab' ? 'if (length(texture2D(uSlope, fieldUV(vW.xz)).rg) > .42 && distance(vW, uRider) > 9.) discard;\n' : '') + GRAIN.replaceAll('BF_M', k[2].toFixed(1)).replaceAll('BF_L', `${k[1]}.`).replaceAll('BF_K', k[3].toFixed(2)), normal: 'normal = normalize(normal + (viewMatrix * vec4(bfGn, 0.)).xyz);' } : { key: 'ad-plain' }); m.needsUpdate = true; m.envMapIntensity = 1; if (rider) m.shadowSide = 2;
    }
    if (o.isMesh && !o.userData.eng3 && room > 0 && /placed|furniture|things|verge|homes/i.test(here) && !ROCKY.test(here)) { o.userData.eng3 = 1; if (o.geometry?.attributes?.position?.count < 90000) room -= smoothNormals(o.geometry); }
    if (o.isMesh && !o.userData.engS) { o.userData.engS = 1; const m = Array.isArray(o.material) ? o.material[0] : o.material; if (m && !m.transparent && m.isMeshStandardMaterial) { o.receiveShadow = true; o.castShadow = !/paving|street|sidewalk|apron|marking|paint|light|shoreline|sea stack/i.test(o.name); } }
    if (o.isInstancedMesh && !o.userData.cut && /^Shoreline rocks/.test(o.name) && o.count > 40) { o.userData.cut = o.userData.replaced = 1; o.visible = false; const parts = splitInstances(o, 300); (world.rockParts ||= []).push(...parts); for (const q of parts) { q.userData.cut = q.userData.engS = 1; q.castShadow = false; o.parent.add(q); } }
    for (const c of [...o.children]) walk(c, here);
  };
  walk(world.scene, '');
}
