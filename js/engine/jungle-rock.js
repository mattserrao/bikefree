// Wet green rock of a cloud forest: black water stains run down it, moss and small ferns hold on in cushions, only the sheerest faces are bare; far off a cliff is a patchwork of hanging forest and dark scars, never even bands.
// A route's ENGINE_ROUTES entry: ground: { jungle: { moss: two greens, amount: 0–1 how much of it is grown over (.55), wet: 0–1 (.6), far: the colour of a far overgrown wall, scar: and of its bare streaks } }. It dresses the route's own bare ground
// (ground.js, after its rock) and the rock of a ledge (toolbox/roadside/ledge-rock.js, by adopt.js). Off unless given: a route that does not ask keeps its shaders to the letter. [deathroad treatment, 24 Dec 2026]
import * as THREE from '../../vendor/three.js';

const col = (c) => new THREE.Color(c);
export const jungleUniforms = (p) => { const q = p.jungle; if (!q) return {}; const m = q.moss || ['#1f3510', '#5d7a26']; return { cMossA: { value: col(m[0]) }, cMossB: { value: col(m[1]) }, cFarWall: { value: col(q.far || '#2a3d1c') }, cScar: { value: col(q.scar || '#3a3b33') }, uJungle: { value: new THREE.Vector2(q.amount ?? .55, q.wet ?? .6) } }; };
export const JUNGLE_PARS = /* glsl */`uniform vec3 cMossA, cMossB, cFarWall, cScar; uniform vec2 uJungle;
// a noise laid on a wall whichever way it looks: across by x or by z, and up; never one coordinate mixed from both, which would ring round every bend of the slope
float jFlat;      // (and laid flat on what lies flat: the moss at a wall's foot)
vec4 wallN(vec3 p, float wx, float across, float up, float o){ vec4 w = mix(texture2D(uNoise, vec2(p.x / across + o, p.y / up)), texture2D(uNoise, vec2(p.z / across + o, p.y / up)), wx); return jFlat > .01 ? mix(w, texture2D(uNoise, p.xz / across + o), jFlat) : w; }
Surf jungleOn(Surf s, inout vec3 n, vec3 p, vec3 nG, float far, float grow){
  jFlat = smoothstep(.55, .80, abs(nG.y)); float wx = smoothstep(.30, .70, nG.x * nG.x / max(dot(nG.xz, nG.xz), 1e-4)); vec4 thin = wallN(p, wx, 3.7, 71., .13), broad = wallN(p, wx, 19., 160., .41), patch_ = wallN(p, wx, 11., 9., .73), lump = wallN(p, wx, 1.9, 1.7, .29), fine = wallN(p, wx, .57, .53, .57);
  float run = smoothstep(.50, .64, thin.r * .55 + broad.g * .45) * uJungle.y, damp = smoothstep(.40, .62, broad.b) * uJungle.y; s.a *= mix(1., .62, damp) * mix(1., .42, run); s.r = mix(s.r, .30, max(run, damp * .4)); s.a *= .82 + .36 * lump.b;
  s.a *= mix(1., .66, smoothstep(40., 220., far)); float k = smoothstep(.41, .63, patch_.g * .38 + lump.r * .24 + fine.g * .06 + broad.r * .32 + (uJungle.x - .5 + grow) * .42 + nG.y * .22 - run * .10), h = lump.g * .55 + fine.r * .45; vec3 moss = mix(cMossA, cMossB, smoothstep(.30, .72, h * .75 + patch_.b * .25)) * (.55 + .85 * h);
  float close = 1. - smoothstep(50., 260., far); s.a = mix(s.a, mix(mix(cMossA, cMossB, .42) * .95, moss, close), k * .94); s.r = mix(s.r, .92, k); s.o *= mix(1., .55 + .45 * h, k * close); vec3 q = vec3(lump.r - .5, lump.b - .5, fine.g - .5); n = normalize(n + (q - nG * dot(q, nG)) * k * 1.1 * close);
  float ff = smoothstep(260., 900., far); if (ff > .01) { vec4 a = wallN(p, wx, 210., 330., .17), b = wallN(p, wx, 61., 210., .62); float scar = smoothstep(.52, .66, a.g * .5 + b.r * .5 - (uJungle.x - .5) * .25); s.a = mix(s.a, mix(cFarWall * (.70 + .62 * b.b), cScar * (.75 + .5 * b.g), scar * .85), ff * .92); s.r = mix(s.r, .95, ff); }
  return s; }`;
/** After the ground's own rock: s the surface, n its normal, rock how much of it is bare. */
const LATE = /* glsl */`
      float jk = max(rock, smoothstep(1.15, 1.65, slm + (nz.r - .5) * .3) * (1. - smoothstep(260., 620., far))); if (jk > .01) { vec3 jn = rock > .3 ? n : nW; Surf jq = stone(vW, nW, far); jq = jungleOn(jq, jn, vW, nW, far, 0.); jq.a *= mix(.58, 1., smoothstep(150., 420., far)); s = mixS(s, jq, jk); n = normalize(mix(n, jn, jk)); }   // (steep land under a mapped wood too: crowns seen from above would stretch down it in rows of dots)`;
export const jungleGround = (U) => (U.cMossA ? { key: '-jungle', pars: JUNGLE_PARS, late: LATE } : { key: '', pars: '', late: '' });
/** The ledge's own rock (vertex colours: its light and dark) in the ground's stone. */
export const LEDGE_SKIN = /* glsl */`{ bfRock = 1.; vec3 nG = normalize(inverseTransformDirection(normalize(vNormal), viewMatrix)); float fr = distance(vW, uCam), own = dot(diffuseColor.rgb, vec3(.3, .59, .11)) / max(dot(vLedge.yzw, vec3(.3, .59, .11)), .2); Surf q = stone(vW, nG, fr); vec3 jn = q.n; q.a *= clamp(own / .055, .74, 1.30); q.a *= vLedge.yzw; q = jungleOn(q, jn, vW, nG, min(fr, 420.), vLedge.x); diffuseColor.rgb = q.a * mix(1., .62, uLook.y * .5); ao *= q.o; bfGn = jn - nG; bfGloss = mix(.45, 1., smoothstep(.6, .25, q.r)); }`;
export const ledgeSkin = (U) => ({ key: 'ad-ledge', uniforms: U, vpars: 'attribute vec4 aLedge; varying vec4 vLedge;', vertex: 'vLedge = aLedge;', pars: null, after: LEDGE_SKIN, normal: 'normal = normalize(normal + (viewMatrix * vec4(bfGn, 0.)).xyz);' });
/** Its leaves: light comes through them, dark near the wall. */
export const LEAF_SKIN = /* glsl */`{ vec4 nz = texture2D(uNoise, vW.xz / 9. + vW.y / 13.); diffuseColor.rgb *= (.74 + .52 * nz.r) * mix(1., .72, uLook.y * .4); thru = diffuseColor.rgb * vec3(1.1, 1.25, .5) * .8; bfGloss = .55; }`;
