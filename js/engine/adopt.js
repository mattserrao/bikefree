// The route's own models (houses, walls, bridges, signs) under the engine's light: every standard material is dressed once,
// with the grain and grime its kind should have. New ones, as the ride streams them in, are caught within a few frames.
import { lit, SURF } from './lit.js';
import { TINT } from './ground.js';
import { splitInstances, nearOnly } from './split.js';

const GRAIN = /* glsl */`{ vec3 nG = normalize(inverseTransformDirection(normalize(vNormal), viewMatrix)); float farG = distance(vW, uCam); if (farG < 160.) { Surf q = triS(vW, nG, BF_M, BF_L); float lum = dot(q.a, vec3(.333)), mean = dot(textureLod(uAlb, vec3(.5, .5, BF_L), 12.).rgb, vec3(.333)); mean = max(mean * mean, .01); float k = smoothstep(160., 60., farG) * BF_K; diffuseColor.rgb *= mix(1., clamp(lum / mean, .55, 1.6), k); ao *= mix(1., q.o, k); bfGn = mix(vec3(0.), q.n - nG, k); }
  vec4 nzG = texture2D(uNoise, vec2(vW.x + vW.z, vW.y * .35) / 17.), nyG = texture2D(uNoise, vW.xz / 29. + vW.y / 13.); diffuseColor.rgb *= .94 + .12 * nyG.r; diffuseColor.rgb *= mix(vec3(1.), vec3(.80, .77, .72), smoothstep(.56, .82, nzG.g) * .32 * (1. - abs(nG.y))); }`;
const WALL = /* glsl */`{ vec3 nG = normalize(inverseTransformDirection(normalize(vNormal), viewMatrix)); Surf q = triS(vW, nG, 1.5, 9.); vec4 nw = texture2D(uNoise, vec2(vW.x + vW.z, vW.y * .5) / 11.); vec3 m = meanA(9.); diffuseColor.rgb = mix(cRock, cRock2, nw.r) * 1.75 * (q.a / m) * (.82 + .3 * nw.b); diffuseColor.rgb = mix(diffuseColor.rgb, cTurf * .55, smoothstep(.55, .8, nw.g) * .55 * smoothstep(-.2, .6, nG.y + .3)); ao *= q.o; bfGn = (q.n - nG) * 1.1; }`;
const kindOf = (path) => (/tunnel|gallery|guard ?wall|hairpin wall|retaining|headwall|footings/i.test(path) ? ['wall'] : /shoreline rocks|wet rock|_isla|_geroell|_cantera|sea stack|crag/i.test(path) ? ['rock', 0, 3.2, .95] : /bridge structure|bridge parapet|viaduct|abutment|pier\b|\bdam\b|arches/i.test(path) ? ['masonry', 9, 2.4, .8] : /paving|sidewalk|apron/i.test(path) ? ['slab', 8, 2.6, .7] : /house|home|building|front|town houses|settle|lodge|placed/i.test(path) ? ['plaster', 8, 3.2, .42] : null);
const stats = { patched: 0, other: new Set() };
export const adoptStats = stats;
export function adopt(world) {
  if (world.rockParts) nearOnly(world.rockParts, world.view?.position || world.camera.position, 700);
  const walk = (o, path) => {
    if (o.userData.replaced || /^Engine/.test(o.name)) return; const here = o.name ? `${path}/${o.name}` : path;
    if (o.isMesh && o.material) for (const m of Array.isArray(o.material) ? o.material : [o.material]) {
      if (m.userData.eng) continue; m.userData.eng = 1; if (!m.isMeshStandardMaterial) { stats.other.add(`${m.type} ${here.slice(-60)}`); continue; }
      const rider = /rider|pacer|ghost/i.test(here), k = rider ? null : kindOf(here); stats.patched++;
      lit(m, k?.[0] === 'wall' ? { key: 'ad-wall', uniforms: world.U3, pars: `vec3 bfGn = vec3(0.); ${SURF}${TINT}`, after: WALL, normal: 'normal = normalize(normal + (viewMatrix * vec4(bfGn, 0.)).xyz);' } : k ? { key: `ad-${k[0]}`, pars: `vec3 bfGn = vec3(0.); ${SURF}`, after: GRAIN.replaceAll('BF_M', k[2].toFixed(1)).replaceAll('BF_L', `${k[1]}.`).replaceAll('BF_K', k[3].toFixed(2)), normal: 'normal = normalize(normal + (viewMatrix * vec4(bfGn, 0.)).xyz);' } : { key: 'ad-plain' }); m.needsUpdate = true; m.envMapIntensity = 1; if (rider) m.shadowSide = 2;
    }
    if (o.isMesh && !o.userData.engS) { o.userData.engS = 1; const m = Array.isArray(o.material) ? o.material[0] : o.material; if (m && !m.transparent && m.isMeshStandardMaterial) { o.receiveShadow = true; o.castShadow = !/paving|street|sidewalk|apron|marking|paint|light|shoreline|sea stack/i.test(o.name); } }
    if (o.isInstancedMesh && !o.userData.cut && /^Shoreline rocks/.test(o.name) && o.count > 40) { o.userData.cut = o.userData.replaced = 1; o.visible = false; const parts = splitInstances(o, 300); (world.rockParts ||= []).push(...parts); for (const q of parts) { q.userData.cut = q.userData.engS = 1; q.castShadow = false; o.parent.add(q); } }
    for (const c of [...o.children]) walk(c, here);
  };
  walk(world.scene, '');
}
