// The engine's light for a hall: what lit.js is to the open air. Every solid thing indoors is a MeshStandardMaterial dressed by indoor(): the lamps under the
// roof (one key light with a shadow), a wash of colour of the hall's own on each side, the dark under a bridge and the light in it, a spotlight that keeps with the rider,
// and a little haze. How bright each is comes from the hall's uniforms (HALL), so a whole hall dims in one step. [velodrome treatment, 26 Dec 2026]
//
//   indoor(mat, { surface: GLSL that may set alb, rough, metal, nW (world normal), glow (its own light), wash (how much of the side's colour it takes), house (how much of the lamps' light);
//                 pars, vpars, vertex (GLSL after begin_vertex), vnormal, uniforms, key, twoSided, keepMap })
//   setGrid(true)                whether what is built from now on takes the hall's own bounce light (traced beforehand: tools/velodrome/light); loadGrid(url) fetches it
//   setHall({ tints: [finish, east, back, west], tunnel: { x, z, rx, rz, halfM, halfW, top } })
import * as THREE from '../../vendor/three.js';
import { anchor } from '../world/toolbox/core/shader-patch.js';
import { HASH_GLSL } from '../world/toolbox/materials/glsl-noise.js';

export const HALL = {
  uHouse: { value: 1 }, uSpotK: { value: 0 }, uGala: { value: 0 }, uHallT: { value: 0 }, uHallRider: { value: new THREE.Vector3() },
  uTint: { value: [new THREE.Color(), new THREE.Color(), new THREE.Color(), new THREE.Color()] }, uTunA: { value: new THREE.Vector4(1, 0, 0, 1) }, uTunB: { value: new THREE.Vector4(1, 1, 1, 0) },
};
// The light that has gone round the hall, for a grid of places in its air: from the lamps (rgb, and the share of them seen: under a stand or a tent none) and from all that glows, each with
// the way it mostly comes from. [velodrome broadcast, 28 Dec 2026]
export const GRID = { n: [96, 14, 36], lo: [-224, .05, -84], hi: [224, 30, 84], lamps: .8, glow: 1.2 };
const tex3 = (d, [x, y, z]) => { const t = new THREE.Data3DTexture(d, x, y, z); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = t.wrapR = THREE.ClampToEdgeWrapping; t.unpackAlignment = 1; t.needsUpdate = true; return t; };
const plain = (...c) => tex3(new Uint8Array(c), [1, 1, 1]);
Object.assign(HALL, { uGridA: { value: plain(128, 124, 116, 255) }, uGridB: { value: plain(128, 170, 128, 255) }, uGridC: { value: plain(20, 18, 16, 255) }, uGridD: { value: plain(128, 128, 128, 255) }, uTunRun: { value: new THREE.Vector2(0, 0) }, uSpotOwn: { value: 0 } });
let grid = false; export function setGrid(on) { grid = !!on; }
export async function loadGrid(url) {
  const r = await fetch(url); if (!r.ok) throw new Error(`light ${r.status}`); const raw = new Uint8Array(await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()), [x, y, z] = GRID.n, k = x * y * z * 4;
  ['uGridA', 'uGridB', 'uGridC', 'uGridD'].forEach((u, i) => { HALL[u].value.dispose(); HALL[u].value = tex3(raw.slice(i * k, (i + 1) * k), GRID.n); });
}
export function setHall({ tints, tunnel: t }) { tints.forEach((c, i) => HALL.uTint.value[i].set(c)); HALL.uTunA.value.set(t.x, t.z, t.rx, t.rz); HALL.uTunB.value.set(t.halfM, t.halfW, t.top, 0); }

export const HALL_GLSL = /* glsl */`
${HASH_GLSL}
uniform float uHouse, uSpotK, uGala, uHallT; uniform vec3 uHallRider, uTint[4]; uniform vec4 uTunA, uTunB;
/** The colour of the hall's side a place is on. */
vec3 sideTint(vec3 w){ float e = smoothstep(45., 125., w.x), v = smoothstep(45., 125., -w.x), n = smoothstep(14., -14., w.z); return mix(mix(mix(uTint[2], uTint[0], n), uTint[1], e), uTint[3], v); }
/** 1 inside the tunnel under the bridge, soft at its ends. */
float inTunnel(vec3 w){ float a = abs(dot(w.xz, uTunA.xy)), d = abs(dot(w.xz, uTunA.zw)); return smoothstep(uTunB.x + 5., uTunB.x - 4., a) * step(d, uTunB.y + .35) * step(w.y, uTunB.z - .12); }
// (the light that runs ahead of you through the tunnel: x where along it (m), y how strong)
uniform vec2 uTunRun; uniform float uSpotOwn;
float tunRun(vec3 w){ float d = (dot(w.xz, uTunA.xy) - uTunRun.x) * sign(uTunRun.y); return abs(uTunRun.y) * exp(-d * d / (d > 0. ? 9. : 60.)); }
vec3 TUN_C(){ return mix(vec3(1., .86, .68), vec3(1., .78, .54), uGala); }
#ifdef HALL_GRID
uniform highp sampler3D uGridA, uGridB, uGridC, uGridD;
vec3 gridAt(vec3 w){ return (w - vec3(${GRID.lo.map((v) => v.toFixed(2)).join(', ')})) / vec3(${GRID.hi.map((v, i) => (v - GRID.lo[i]).toFixed(2)).join(', ')}); }
/** What arrives at a place of the hall on a side turned to n: from the lamps (1 on the open boards) and from what glows; seen: the share of the lamps in view. */
void gridLight(vec3 w, vec3 n, out vec3 lampsE, out vec3 glowE, out float seen){ vec3 g = gridAt(w + n * 1.7); vec4 a = texture(uGridA, g), c = texture(uGridC, g); vec3 b = texture(uGridB, g).xyz * 2. - 1., d = texture(uGridD, g).xyz * 2. - 1.;
  lampsE = a.rgb * a.rgb * ${(GRID.lamps * Math.PI).toFixed(3)} * max(.06, 1. + 2. * dot(b, n)); glowE = c.rgb * c.rgb * ${(GRID.glow * Math.PI).toFixed(3)} * max(.10, 1. + 2. * dot(d, n)); seen = a.a; }
#endif
/** The haze of a full hall. */
vec3 haze(vec3 c, vec3 w){ float L = distance(w, cameraPosition), f = (1. - exp(-max(L - 14., 0.) * .0021)) * (1. - .8 * inTunnel(cameraPosition)); vec3 h = mix(vec3(.050, .052, .060), sideTint(w) * .16, .55) * (.25 + .75 * uHouse) * (1. + .8 * uGala); return mix(c, h, f); }`;

export function indoor(mat, o = {}) {
  const prev = mat.onBeforeCompile, g = grid; if (g) (mat.defines ||= {}).HALL_GRID = '';
  mat.onBeforeCompile = (sh, r) => {
    prev?.call(mat, sh, r); Object.assign(sh.uniforms, HALL, o.uniforms || {});
    sh.vertexShader = sh.vertexShader.replace(anchor('#include <common>'), `#include <common>\n${o.vcommon ? HALL_GLSL : ''}\nvarying vec3 vW;\n${o.vpars || ''}`)
      .replace(anchor('#include <fog_vertex>'), '#include <fog_vertex>\n{ vec4 q = vec4(transformed, 1.);\n#ifdef USE_INSTANCING\nq = instanceMatrix * q;\n#endif\nvW = (modelMatrix * q).xyz; }');
    // (a figure's own shader has already moved its corners: only what is asked for is patched there)
    if (o.vnormal) sh.vertexShader = sh.vertexShader.replace(anchor('#include <beginnormal_vertex>'), `#include <beginnormal_vertex>\n${o.vnormal}`); if (o.vertex) sh.vertexShader = sh.vertexShader.replace(anchor('#include <begin_vertex>'), `#include <begin_vertex>\n${o.vertex}`);
    let f = sh.fragmentShader.replace(anchor('#include <common>'), `#include <common>\n${HALL_GLSL}\nvarying vec3 vW; vec3 hKey = vec3(0.), hRaw = vec3(0.), glow = vec3(0.); float wash = .45, house = 1., hSeen = 1.;\n${o.pars || ''}`)
      .replace(anchor('#include <lights_fragment_begin>'), `#ifdef HALL_GRID
 vec3 gLamps, gGlow; gridLight(vW, inverseTransformDirection(normal, viewMatrix), gLamps, gGlow, hSeen);\n#endif\n#include <lights_fragment_begin>`)
      // the lamps: none of them reaches into the tunnel
      .replace(anchor('#include <lights_fragment_begin>'), THREE.ShaderChunk.lights_fragment_begin
        .replace(anchor('getDirectionalLightInfo( directionalLight, directLight );'), `getDirectionalLightInfo( directionalLight, directLight ); directLight.color *= uHouse * house * (.80 + .26 * vn2(vW.xz / 11. + 3.7)) * (1. - .985 * inTunnel(vW))${g ? ' * hSeen * .74' : ''}; hRaw = hKey = directLight.color;`)
        // (a spotlight of the show's own: none of it in the tunnel)
        .replace(anchor('getSpotLightInfo( spotLight, geometryPosition, directLight );'), 'getSpotLightInfo( spotLight, geometryPosition, directLight ); directLight.color *= 1. - inTunnel(vW);')
        .replace(/(\? getShadow\( directionalShadowMap[^;]*;)/, '$1\n hKey = directLight.color;'))
      .replace(anchor('#include <lights_fragment_end>'), `#include <lights_fragment_end>
        { vec3 N = inverseTransformDirection(normal, viewMatrix), D = material.diffuseColor * RECIPROCAL_PI; float tun = inTunnel(vW), shade = hRaw.g > 1e-4 ? clamp(hKey.g / hRaw.g, 0., 1.) : 1., open = mix(1., .10, tun) * mix(.13, 1., uHouse);
          
          #ifdef HALL_GRID
            reflectedLight.indirectDiffuse = D * (gLamps * 1.72 * uHouse * house * mix(1., .05, tun) + gGlow * 1.5 * (1. - tun)); reflectedLight.indirectSpecular *= open * house * mix(.30, 1., hSeen); wash *= .62 * mix(.35, 1., hSeen);
          #else
            reflectedLight.indirectDiffuse *= open * house; reflectedLight.indirectSpecular *= open * house;
          #endif
          // each side's own colour on what stands there
          reflectedLight.indirectDiffuse += D * sideTint(vW) * wash * (1. - tun) * (.55 + .45 * abs(N.y)) * (.42 * mix(.45, 1., uHouse) + .70 * uGala);
          // the tunnel's two lines of light along its upper corners and the glow off its walls
          if (tun > 0.) { float d = dot(vW.xz, uTunA.zw); vec3 L1 = vec3(uTunA.z, 0., uTunA.w), T = TUN_C() * (.55 + .45 * max(N.y, 0.)); for (int i = 0; i < 2; i++) { float s = i == 0 ? 1. : -1.; vec2 q = vec2(s * (uTunB.y - .35) - d, uTunB.z - 1. - vW.y); float r2 = dot(q, q) + .5; vec3 dir = normalize(L1 * q.x + vec3(0., q.y, 0.)); T += TUN_C() * (.42 + .58 * max(dot(N, dir), 0.)) * 11.5 / r2; } reflectedLight.indirectDiffuse += D * T * tun * (.72 + .4 * uGala + 1.15 * tunRun(vW)) * mix(.72, 1., shade); }
          // the spotlight that keeps with you
          if (uSpotK > 0.) { vec3 q = vW - uHallRider; float r = length(q.xz - vec2(0.)), pool = smoothstep(5.6, 2.4, r) * smoothstep(5., 2.6, abs(q.y)) * (1. - tun); reflectedLight.directDiffuse += D * vec3(1., .955, .88) * pool * uSpotK * mix(3.9, 1.0, uSpotOwn) * (.35 + .65 * max(N.y, 0.)) * mix(.32, 1., shade); } }`)
      .replace(anchor('#include <emissivemap_fragment>'), '#include <emissivemap_fragment>\ntotalEmissiveRadiance += glow;')
      .replace(anchor('#include <tonemapping_fragment>'), 'gl_FragColor.rgb = haze(gl_FragColor.rgb, vW);');
    if (o.surface) f = f.replace(anchor('#include <map_fragment>'), `${o.keepMap ? '#include <map_fragment>' : ''}\nvec3 alb = diffuseColor.rgb, nW = normalize(inverseTransformDirection(normalize(vNormal), viewMatrix)); float rough = roughness, metal = metalness;\n${o.twoSided ? 'if (!gl_FrontFacing) nW = -nW;' : ''}\n${o.surface}\ndiffuseColor.rgb = alb;`)
      .replace(anchor('#include <roughnessmap_fragment>'), 'float roughnessFactor = rough;').replace(anchor('#include <metalnessmap_fragment>'), 'float metalnessFactor = metal;')
      .replace(anchor('#include <normal_fragment_maps>'), 'normal = normalize((viewMatrix * vec4(nW, 0.)).xyz);');
    sh.fragmentShader = f;
  };
  const k0 = mat.customProgramCacheKey?.bind(mat); mat.customProgramCacheKey = () => `hall${g ? '-grid' : ''}:${o.key || ''}:${prev && k0 ? k0() : ''}`; return mat;
}
/** Everything in a group that is lit at all, dressed for the hall (the rider, the bunch, the figures). */
export function dressFor(group, { cast = false } = {}) {
  group?.traverse((o) => { if (!o.isMesh || !o.material?.isMeshStandardMaterial || o.material.userData.hall) return; o.material.userData.hall = 1; indoor(o.material, { key: 'model' }); o.material.needsUpdate = true; if (cast) o.castShadow = o.receiveShadow = true; });
}
/** What the glossy things mirror and what fills the shade: a rough model of the hall, drawn once: dark walls, rows of lamps, a warm floor. */
export function hallEnvironment(renderer, { lamps = 5 } = {}) {
  const S = new THREE.Scene(), B = (w, h, d, x, y, z, c, k = 1) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: THREE.DoubleSide })); m.position.set(x, y, z); S.add(m); return m; };
  B(120, .1, 90, 0, -3, 0, '#85745e', .55); B(120, 24, 90, 0, 9, 0, '#3a4252', .55); B(119, .1, 89, 0, 20, 0, '#5e564c', .55);
  for (let i = -lamps; i <= lamps; i++) for (let j = -3; j <= 3; j++) B(6, .2, .9, i * 9, 15.5, j * 10, '#fff2dc', 26);
  const P = new THREE.PMREMGenerator(renderer), t = P.fromScene(S, .012, .1, 300); P.dispose(); S.traverse((o) => { o.geometry?.dispose(); o.material?.dispose(); }); return t;
}
