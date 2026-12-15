// Reflections (visual rework, 6 Dec 2026): water, lakes and the wet road reflect a small cube capture of the world round
// the camera on High, and the sky environment map elsewhere. Replaces the planar water reflection (a second render of
// almost the whole scene every 2nd–3rd frame) and the screen-space reflections from last frame's picture.
//
// The capture: a 256² half-float cube, one face drawn every few frames into the back cube while the front one is read
// (no feedback), swapped when all six are done — the whole cube refreshes about every 0.6 s at 60 fps (a face every 6th frame). Each face is a
// small, cheap view: the far plane short of the horizon ring and no shadows of its own (the scene's are reused).
//
// Materials include REFLECT_GLSL with REFLECT's uniforms and call bfSSR(P, R) / bfSSRFar(P, R) (the old names, so the
// water, lake and wet-road shaders kept their calls): (colour, weight) — weight 0 leaves the material's own sky.
import * as THREE from '../../../../vendor/three.js';

// ([8 Dec] user: the far mountain over the sea "blinking") bfCubePrev, bfCubeBlend: the capture before, faded out over ~0.3 s
//  after each new one comes in — a hard swap every ~0.6 s had flashed the sea's whole reflection at once
export const REFLECT = { bfCube: { value: null }, bfCubeOn: { value: 0 }, bfCubePos: { value: new THREE.Vector3() }, bfCubePrev: { value: null }, bfCubeBlend: { value: 1 } };

export const REFLECT_GLSL = /* glsl */`
  uniform samplerCube bfCube, bfCubePrev; uniform float bfCubeOn, bfCubeBlend; uniform vec3 bfCubePos;
  // (a reflected ray's colour from the capture; P is the surface point, unused for the far look-up: what a lake or a
  //  puddle mirrors is mostly far — trees across the water, the hills, the sky — so a capture at the camera reads true)
  vec4 bfSSR(vec3 P, vec3 R) {
    if (bfCubeOn < .5) return vec4(0.);
    vec3 c = textureCube(bfCube, R).rgb;   // (a render-target cube: three reads it unflipped)
    if (bfCubeBlend < .999) c = mix(textureCube(bfCubePrev, R).rgb, c, bfCubeBlend);
    return vec4(c, 1.);
  }
  // ([8 Dec] a rough reflection: the capture's mip lod — far water's waves blur what it mirrors)
  vec4 bfSSRLod(vec3 P, vec3 R, float lod) {
    if (bfCubeOn < .5) return vec4(0.);
    vec3 c = textureLod(bfCube, R, lod).rgb;
    if (bfCubeBlend < .999) c = mix(textureLod(bfCubePrev, R, lod).rgb, c, bfCubeBlend);
    return vec4(c, 1.);
  }
  vec4 bfSSRFar(vec3 P, vec3 R) { return bfSSR(P, R); }`;

/** The capture for a world on High: probe.update(renderer, scene, camera) once a frame; probe.dispose(). */
export class ReflectProbe {
  constructor({ size = 128, far = 900, every = 6 } = {}) {   // ([perf pass, 8 Dec] 256 → 128: the water reads it at a blur lod of 1 by 50 m and up to 5.5 beyond — a quarter of the fill for a mirror the waves already blur)   // ([open items, 6 Dec] far 1500 → 900: past it a 256-px face shows the sky and the far terrain, which the capture keeps)
    const mk = () => new THREE.WebGLCubeRenderTarget(size, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
    this.front = mk(); this.back = mk(); this.prev = mk();   // (prev: the capture fading out)
    this.cam = new THREE.CubeCamera(1, far, this.back);
    this.face = 0; this.every = every; this.t = 0; this.ready = false;
  }
  /** One face every `every` frames; the cube swaps in when all six are new. `skip`: objects hidden from the capture. */
  update(renderer, scene, camera, skip = []) {
    // (the fade from the last capture to the new one, a step every frame)
    if (REFLECT.bfCubeBlend.value < 1) REFLECT.bfCubeBlend.value = Math.min(1, REFLECT.bfCubeBlend.value + 1 / 18);
    if (this.t++ % this.every) return;
    if (this.face === 0) { this.cam.position.copy(camera.position); this.cam.updateMatrixWorld(); this._pos = camera.position.clone(); }
    const cams = this.cam.children, prevT = renderer.getRenderTarget(), shadow = renderer.shadowMap.autoUpdate;
    const was = skip.map((o) => o.visible); skip.forEach((o) => { o.visible = false; });
    renderer.shadowMap.autoUpdate = false;
    // ([1.4.0] owner: "Shadow on bike is stuttering / flashing" — Pico, High: the map asked for this frame (needsUpdate) was
    //  drawn here, with the rider hidden from the capture, and not again for the frame itself — the rider's shadow gone
    //  every capture frame. The map waits for the frame's own draw.)
    const want = renderer.shadowMap.needsUpdate; renderer.shadowMap.needsUpdate = false;
    const on = REFLECT.bfCubeOn.value; REFLECT.bfCubeOn.value = 0;   // (water drawn into the capture shows the sky only)
    this.cam.renderTarget = this.back;
    renderer.setRenderTarget(this.back, this.face);
    renderer.render(scene, cams[this.face]);
    REFLECT.bfCubeOn.value = on;
    renderer.shadowMap.autoUpdate = shadow; renderer.shadowMap.needsUpdate = want;
    skip.forEach((o, i) => { o.visible = was[i]; });
    renderer.setRenderTarget(prevT);
    if (++this.face === 6) {
      this.face = 0;
      // (the new capture in front, the old one fading out behind it, the oldest drawn into next)
      [this.prev, this.front, this.back] = [this.front, this.back, this.prev];
      this.front.texture.needsPMREMUpdate = false;
      REFLECT.bfCube.value = this.front.texture; REFLECT.bfCubePos.value.copy(this._pos); REFLECT.bfCubeOn.value = 1;
      REFLECT.bfCubePrev.value = this.ready ? this.prev.texture : this.front.texture; REFLECT.bfCubeBlend.value = this.ready ? 0 : 1; this.ready = true;
    }
  }
  dispose() {
    if ([this.front, this.back, this.prev].some((t) => REFLECT.bfCube.value === t.texture)) { REFLECT.bfCube.value = null; REFLECT.bfCubePrev.value = null; REFLECT.bfCubeBlend.value = 1; REFLECT.bfCubeOn.value = 0; }
    this.front.dispose(); this.back.dispose(); this.prev.dispose();
  }
}
/** No capture (Balanced, phones): the materials keep their own sky reflection. */
export function reflectOff() { REFLECT.bfCubeOn.value = 0; REFLECT.bfCube.value = null; REFLECT.bfCubePrev.value = null; REFLECT.bfCubeBlend.value = 1; }
