// A baked cloud sky: one grey picture of three strips (sunlit, skylit, cover) → one texture's red, green and blue. Packed by the graphics
// card, the picture decoded off the page's thread: reading 12 million pixels back to sort them took the page a quarter of a second.
import * as THREE from '../../vendor/three.js';
import { buildAhead } from '../world/toolbox/core/shader-gate.js';
import { grey } from './grey.js';

const W = 4096, H = 1024;
async function onPage(url) { const d = await grey(url, W, H * 3), a = new Uint8Array(W * H * 4); for (let c = 0; c < 3; c++) for (let i = 0, o = c * W * H * 4; i < W * H; i++) a[i * 4 + c] = d[o + i * 4]; const t = new THREE.DataTexture(a, W, H, THREE.RGBAFormat, THREE.UnsignedByteType); t.needsUpdate = true; return t; }
export async function cloudMap(renderer, url) {
  const O = { minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: true, anisotropy: 4, wrapS: THREE.RepeatWrapping };
  if (typeof createImageBitmap !== 'function' || renderer.capabilities.maxTextureSize < W) return Object.assign(await onPage(url), O);
  const res = await fetch(url); if (!res.ok) throw new Error(`${url}: ${res.status}`); const bmp = await createImageBitmap(await res.blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' });
  const src = new THREE.Texture(bmp, THREE.UVMapping, THREE.ClampToEdgeWrapping, THREE.ClampToEdgeWrapping, THREE.NearestFilter, THREE.NearestFilter, THREE.RedFormat); src.generateMipmaps = false; src.flipY = false; src.unpackAlignment = 1; src.needsUpdate = true;
  const rt = new THREE.WebGLRenderTarget(W, H, { ...O, depthBuffer: false }), scene = new THREE.Scene(), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), m = new THREE.ShaderMaterial({ uniforms: { uT: { value: src } }, depthTest: false, depthWrite: false, vertexShader: 'void main(){ gl_Position = vec4(position.xy, 0., 1.); }',
    fragmentShader: `precision highp float; uniform highp sampler2D uT; void main(){ ivec2 i = ivec2(gl_FragCoord.xy); gl_FragColor = vec4(texelFetch(uT, i, 0).r, texelFetch(uT, i + ivec2(0, ${H}), 0).r, texelFetch(uT, i + ivec2(0, ${H * 2}), 0).r, 0.); }` }), q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m); q.frustumCulled = false; scene.add(q);
  await buildAhead(renderer, scene, cam, q, [m], rt).wait(); const prev = renderer.getRenderTarget(), auto = renderer.shadowMap.autoUpdate; renderer.shadowMap.autoUpdate = false; renderer.setRenderTarget(rt); renderer.render(scene, cam); renderer.setRenderTarget(prev); renderer.shadowMap.autoUpdate = auto;
  src.dispose(); bmp.close(); m.dispose(); q.geometry.dispose(); const t = rt.texture; t.dispose = () => rt.dispose(); return t;
}
