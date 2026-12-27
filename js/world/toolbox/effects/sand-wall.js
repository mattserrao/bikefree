// A wall of sand on the wind: it stands across the plain ahead, grows until it hangs over the road, swallows the rider and lets him out again at its far side. [merzouga treatment, 26 Dec 2026]
//
//   scene "sandWall": { "fromM", "toM": the stretch of road inside it, "highM": 170, "wideM": how far it reaches to either side, 2600, "seenM": from how far off it is seen, 2600, "color": "#b98456", "dark": its folds, "#7d5233", "thick": 0–1 how much it hides inside, .9, "windDeg": the compass way it blows, 118, "bright": .8, "foot": the plain's colour, that its foot goes over into }
//   const W = new SandWall(parent, cfg, { frameAt, heightAt, ride: () => metre | null, low })      W.tick(dt, camera) · W.dispose()
// Outside it is a curtain of rolling cloud, drawn in one piece; inside, a few thin veils of blown sand round the camera, near ones and far ones, so that what is close still shows. Two draws, only one of them at a time but at its edge; fewer veils on Light. Silent.
import * as THREE from '../../../../vendor/three.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';

const ss = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
/** How deep the rider is in it at metre s (0–1), and how much of the curtain is there        pure */
export function wallAt(c, s) { const e = c.easeM ?? 70, inside = Math.min(ss(c.fromM - e * .35, c.fromM + e, s), ss(c.toM + e * .6, c.toM - e, s)), seen = s < c.fromM ? ss(c.fromM - (c.seenM ?? 2600), c.fromM - (c.seenM ?? 2600) * .8, s) * ss(c.fromM + 4, c.fromM - 46, s) : 0; return { inside, seen }; }
const NOISE = /* glsl */`${HASH_GLSL}
  float wn(vec2 p){ return vn2(p); }
  float fb(vec2 p){ float s = 0., a = .5; for (int i = 0; i < 5; i++) { s += a * wn(p); p = mat2(.8, .6, -.6, .8) * p * 2.07 + 3.1; a *= .5; } return s; }
  float puff(vec2 p){ float s = 0., a = .55; for (int i = 0; i < 4; i++) { s += a * (1. - abs(2. * wn(p) - 1.)); p = mat2(.8, .6, -.6, .8) * p * 2.1 + 1.7; a *= .5; } return s; }`;
const END = '#include <tonemapping_fragment>\n#include <colorspace_fragment>';

export class SandWall {
  constructor(parent, cfg, { frameAt, heightAt, ride = () => null, low = false }) {
    this.c = { highM: 170, wideM: 2600, seenM: 2600, thick: .9, ...cfg }; this.ride = ride; this.heightAt = heightAt; const c = this.c, F = frameAt(c.fromM), U = this.U = { uT: { value: 0 }, uC: { value: new THREE.Color(c.color || '#b98456') }, uD: { value: new THREE.Color(c.dark || '#7d5233') }, uF: { value: new THREE.Color(c.foot || c.dark || '#7d5233') }, uK: { value: 0 }, uIn: { value: 0 }, uB: { value: c.bright ?? .8 }, uH: { value: c.highM } }; this.group = new THREE.Group(); this.group.name = 'Sand wall'; parent.add(this.group);
    // the curtain: bowed towards the rider's sides, its head and its face pushed out in rolls
    const n = low ? 60 : 130, m = low ? 8 : 18, pos = [], uv = [], idx = []; for (let j = 0; j <= m; j++) for (let i = 0; i <= n; i++) { const u = i / n * 2 - 1, v = j / m, l = u * c.wideM, away = 14 + Math.abs(u) ** 1.7 * c.wideM * .30 + v * v * 26, x = F.x + F.fx * away - F.fz * l, z = F.z + F.fz * away + F.fx * l; pos.push(x, (j ? 0 : -30) + heightAt(x, z) * 0 + F.y, z); uv.push(l, v); }
    for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { const a = j * (n + 1) + i; idx.push(a, a + 1, a + n + 1, a + 1, a + n + 2, a + n + 1); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); const f3 = `vec3(${F.fx.toFixed(4)}, 0., ${F.fz.toFixed(4)})`;
    this.curtain = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: U, vertexShader: /* glsl */`
      #include <common>
      #include <logdepthbuf_pars_vertex>
      uniform float uT, uH; varying vec2 vP; varying float vV; ${NOISE}
      void main(){ vec3 p = position; float l = uv.x, v = uv.y, top = uH * (.72 + .42 * wn(vec2(l / 310., 3.)) + .22 * wn(vec2(l / 97. + uT * .02, 9.))) * (1. - .55 * smoothstep(1500., 2600., abs(l))); p.y += v * top; p -= ${f3} * (puff(vec2(l / 260., v * 1.5 - uT * .012)) * 60. * v * (1.3 - v)); vP = vec2(l, v * top); vV = v;
        vec4 mvPosition = viewMatrix * vec4(p, 1.); gl_Position = projectionMatrix * mvPosition;
        #include <logdepthbuf_vertex>
      }`, fragmentShader: /* glsl */`
      #include <common>
      #include <logdepthbuf_pars_fragment>
      uniform float uT, uK, uB; uniform vec3 uC, uD, uF; varying vec2 vP; varying float vV; ${NOISE}
      void main(){
        #include <logdepthbuf_fragment>
        vec2 q = vec2(vP.x / 92., vP.y / 74. - uT * .055); vec2 w = vec2(fb(q * .7 + uT * .02), fb(q * .7 + 5.2)) - .5; float b = puff(q * .55 + w * .9), f = puff(q * 1.7 + w * 1.3 + 7.), h = b * .68 + f * .32, up = puff(q * .55 + w * .9 + vec2(.05, .10));
        float lit = clamp(.52 + (b - up) * 2.1 + (h - .5) * .5, 0., 1.); vec3 c = mix(uD, uC, lit) * mix(.72, 1.16, smoothstep(0., .9, vV)); c = mix(c, uC * 1.22, smoothstep(.72, 1., vV) * .5);
        c = mix(uF / uB, c, smoothstep(-.02, .11 + .10 * fb(vec2(vP.x / 41., 2.) + uT * .03), vV - .02));      // (its foot takes the plain's own colour, unevenly, so that it stands in the dust and not on a line)
        float edge = vV + (h - .55) * .55; float a = smoothstep(1.0, .70, edge) * smoothstep(-.02, .05, vV + .06) * smoothstep(1., .62, abs(vP.x) / ${c.wideM.toFixed(1)} + (h - .5) * .25); if (a * uK < .004) discard; gl_FragColor = vec4(c * uB, a * uK);
        ${END}
      }` })); this.curtain.name = 'Sand wall curtain'; this.curtain.frustumCulled = false; this.curtain.renderOrder = 4;
    // the veils: open cylinders round the camera, each its own depth, the sand running across them
    const R = low ? [16, 46, 120] : [7, 15, 27, 46, 78, 135, 240], vp = [], vq = [], vr = [], vi = [], N = 40; R.forEach((r, k) => { const o = vp.length / 3; for (let j = 0; j <= 6; j++) for (let i = 0; i <= N; i++) { const a = i / N * Math.PI * 2, e = -.42 + 1.9 * (j / 6) ** 1.25; vp.push(Math.sin(a) * r * Math.cos(e), Math.sin(e) * r, Math.cos(a) * r * Math.cos(e)); vq.push(a, e); vr.push(r, k / (R.length - 1)); } for (let j = 0; j < 6; j++) for (let i = 0; i < N; i++) { const a = o + j * (N + 1) + i; vi.unshift(a, a + 1, a + N + 1, a + 1, a + N + 2, a + N + 1); } });
    const v = new THREE.BufferGeometry(); v.setAttribute('position', new THREE.Float32BufferAttribute(vp, 3)); v.setAttribute('uv', new THREE.Float32BufferAttribute(vq, 2)); v.setAttribute('aR', new THREE.Float32BufferAttribute(vr, 2)); v.setIndex(vi); const wd = (c.windDeg ?? 118) * Math.PI / 180;
    this.veils = new THREE.Mesh(v, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { ...U, uEye: this.eye = { value: new THREE.Vector3() }, uThick: { value: c.thick / R.length }, uFoot: this.foot = { value: 0 } }, vertexShader: /* glsl */`
      #include <common>
      #include <logdepthbuf_pars_vertex>
      attribute vec2 aR; uniform vec3 uEye; varying vec3 vW; varying vec2 vR, vU;
      void main(){ vW = position + uEye; vR = aR; vU = uv; vec4 mvPosition = viewMatrix * vec4(vW, 1.); gl_Position = projectionMatrix * mvPosition;
        #include <logdepthbuf_vertex>
      }`, fragmentShader: /* glsl */`
      #include <common>
      #include <logdepthbuf_pars_fragment>
      uniform float uT, uIn, uThick, uB, uFoot; uniform vec3 uC, uD; varying vec3 vW; varying vec2 vR, vU; ${NOISE}
      void main(){
        #include <logdepthbuf_fragment>
        vec2 w = vec2(${Math.sin(wd).toFixed(4)}, ${(-Math.cos(wd)).toFixed(4)}); float s = 1. / (.34 * vR.x + 3.), al = dot(vW.xz, w) - uT * (15. + 5. * vR.y), ac = dot(vW.xz, vec2(-w.y, w.x)); vec2 q = vec2(al * s * .32 + ac * s * .7, vW.y * s * 1.9 + ac * s * .4); float n = fb(q), g = fb(q * vec2(.9, 3.4) + 7.);
        float low_ = smoothstep(.55, -.15, vU.y), a = mix(.30, 1.75, smoothstep(.22, .72, n)) * mix(1., .55 + g, .6) * mix(1., 1.25, low_) * (mix(.75, 1.9, vR.y) + 16. * smoothstep(.80, 1., vR.y)); a = 1. - exp(-a * uThick * 3.1); a *= smoothstep(0., .16 * min(vR.x, 16.) + .4, vW.y - uFoot) * smoothstep(-.42, -.06, vU.y); vec3 c = mix(uD, uC, clamp(.35 + .75 * smoothstep(-.2, 1.1, vU.y) + (n - .5) * 1.1, 0., 1.)); gl_FragColor = vec4(c * uB, a * uIn);
        ${END}
      }` })); this.veils.name = 'Sand wall veils'; this.veils.frustumCulled = false; this.veils.renderOrder = 7; for (const q of [this.curtain, this.veils]) { q.visible = false; q.userData.bake = false; q.userData.noShadow = true; this.group.add(q); }
  }
  tick(dt, camera) {
    const e = camera?.position || camera, s = this.ride(); if (!e || s == null) { this.curtain.visible = this.veils.visible = false; return; } const { inside, seen } = wallAt(this.c, s); this.U.uT.value = (this.U.uT.value + Math.min(dt || 0, .1)) % 4000; this.U.uK.value = seen; this.U.uIn.value = inside; this.curtain.visible = seen > .004; this.veils.visible = inside > .004; if (this.veils.visible) { this.eye.value.set(e.x, e.y, e.z); this.foot.value = this.heightAt(e.x, e.z); } this.inside = inside;
  }
  dispose() { for (const q of [this.curtain, this.veils]) { q.geometry.dispose(); q.material.dispose(); } this.group.removeFromParent(); }
}
