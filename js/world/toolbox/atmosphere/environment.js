// Toolbox: the sky as environment light (fidelity plan, step 4). The world's own sky dome (sky-dome.js: its gradient,
// sun glow and clouds) is rendered into a prefiltered environment map (PMREM) and set as scene.environment, so every
// PBR material (materials/lit.js) gets its ambient light and its reflections from the sky it stands under: blue from
// above, warm from the sun's side, the horizon's haze in a wet road. Rebuilt when the light changes (time of day) and
// otherwise left alone: a fixed-time map builds it once, behind the loader.
//
//   const env = new SkyEnvironment(renderer)
//   env.update(sky, ground)    rebuild from the sky dome's current look (call after sky.set) over the ground's colour
//   env.texture, env.dispose()
import * as THREE from '../../../../vendor/three.js';

// [pixel reads, 4 Dec] (user: "How can we reduce the pixel reads?") the sky's diffuse light as nine spherical-harmonic
// coefficients (shared uniforms: the bake's patch gives them to rough scenery, baked-light.js lean): the soft light from
// the sky and ground is smooth enough that nine numbers carry it, so a rough surface's ambient is a few multiply-adds,
// not a read of the environment cube. Projected from a small cube of the same sky each time the map is rebuilt
// (16 px a face, read back once); on a GPU that can't read a float target back, bfSHOn stays 0 and the cube is read.
export const SKY_SH = { bfSH: { value: Array.from({ length: 9 }, () => new THREE.Vector3()) }, bfSHOn: { value: 0 } };
export const SKY_SH_GLSL = /* glsl */`
#ifndef BF_SKY_SH
#define BF_SKY_SH
uniform vec3 bfSH[9]; uniform float bfSHOn;
#endif
`;
const SH_FACE = 16;

export class SkyEnvironment {
  constructor(renderer) {
    this.renderer = renderer;
    this.pmrem = new THREE.PMREMGenerator(renderer);
    this.scene = new THREE.Scene();
    // the lower half: the ground's colour (bounce light from below), not the sky's haze
    this.groundMat = new THREE.MeshBasicMaterial({ color: 0x6b6a58, side: THREE.DoubleSide, toneMapped: false });
    this.ground = new THREE.Mesh(new THREE.CircleGeometry(20000, 32).rotateX(-Math.PI / 2), this.groundMat);
    this.ground.position.y = -2;
    this.texture = null;
  }
  /** Render the sky dome's mesh (shared geometry and material, at the origin) into a new PMREM. */
  update(sky, groundColor = null) {
    if (!sky?.mesh) return this.texture;
    const m = new THREE.Mesh(sky.mesh.geometry, sky.mesh.material);
    m.frustumCulled = false;
    if (groundColor) this.groundMat.color.set(groundColor);
    this.scene.clear(); this.scene.add(m, this.ground);
    const rt = this.pmrem.fromScene(this.scene, 0, 1, (sky.mesh.geometry.boundingSphere?.radius || 9000) * 2);
    this.rt?.dispose(); this.rt = rt;
    this.texture = rt.texture;
    try { this._sh(); } catch (e) { SKY_SH.bfSHOn.value = 0; }
    return this.texture;
  }
  /** [pixel reads] The same sky into a small cube, read back and projected on the nine SH basis functions. */
  _sh() {
    if (globalThis.BF_NO_SH) { SKY_SH.bfSHOn.value = 0; return; }
    const r = this.renderer;
    if (!this.cube) {
      const type = r.extensions?.has?.('EXT_color_buffer_float') ? THREE.FloatType : THREE.HalfFloatType;
      this.cube = new THREE.WebGLCubeRenderTarget(SH_FACE, { type, generateMipmaps: false });
      this.cubeCam = new THREE.CubeCamera(1, 40000, this.cube);
      this.px = type === THREE.FloatType ? new Float32Array(SH_FACE * SH_FACE * 4) : new Uint16Array(SH_FACE * SH_FACE * 4);
    }
    const prevTone = r.toneMapping; r.toneMapping = THREE.NoToneMapping;
    this.cubeCam.update(r, this.scene);
    r.toneMapping = prevTone;
    const sh = new THREE.SphericalHarmonics3(), basis = new Array(9), dir = new THREE.Vector3(), col = new THREE.Color();
    const half = this.px instanceof Uint16Array, N = SH_FACE; let total = 0;
    for (let face = 0; face < 6; face++) {
      r.readRenderTargetPixels(this.cube, 0, 0, N, N, this.px, face);
      for (let i = 0; i < N * N; i++) {
        const x = i % N, y = Math.floor(i / N);
        // the face's texel → a direction (three's cube layout, as LightProbeGenerator.fromCubeRenderTarget)
        const u = (2 * (x + .5)) / N - 1, v = 1 - (2 * (y + .5)) / N;   // (rows come back bottom-up)
        const w = 4 / ((1 + u * u + v * v) ** 1.5);   // the texel's solid angle (up to a constant)
        switch (face) {
          case 0: dir.set(1, v, -u); break;
          case 1: dir.set(-1, v, u); break;
          case 2: dir.set(u, 1, -v); break;
          case 3: dir.set(u, -1, v); break;
          case 4: dir.set(u, v, 1); break;
          default: dir.set(-u, v, -1);
        }
        dir.normalize();
        const k = i * 4, R = half ? THREE.DataUtils.fromHalfFloat(this.px[k]) : this.px[k], G = half ? THREE.DataUtils.fromHalfFloat(this.px[k + 1]) : this.px[k + 1], B = half ? THREE.DataUtils.fromHalfFloat(this.px[k + 2]) : this.px[k + 2];
        col.setRGB(R, G, B, THREE.LinearSRGBColorSpace);
        THREE.SphericalHarmonics3.getBasisAt(dir, basis);
        for (let j = 0; j < 9; j++) { sh.coefficients[j].x += basis[j] * col.r * w; sh.coefficients[j].y += basis[j] * col.g * w; sh.coefficients[j].z += basis[j] * col.b * w; }
        total += w;
      }
    }
    const norm = (4 * Math.PI) / total;
    let finite = true;
    for (let j = 0; j < 9; j++) { SKY_SH.bfSH.value[j].copy(sh.coefficients[j]).multiplyScalar(norm); if (!Number.isFinite(SKY_SH.bfSH.value[j].x)) finite = false; }
    SKY_SH.bfSHOn.value = finite && sh.coefficients[0].length() > 0 ? 1 : 0;
  }
  dispose() { this.rt?.dispose(); this.cube?.dispose(); this.pmrem.dispose(); this.scene.clear(); this.ground.geometry.dispose(); this.groundMat.dispose(); }
}
