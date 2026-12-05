#!/usr/bin/env node
// Long Valley's trim sheet, encoded (tools/longvalley/make_trims.py writes the PNGs under textures/src):
//   lv-trimlite   (Balanced, High)  UASTC + zstd, 1024 x 1280 px (4 x 5 cells): ONE read — normal x,y · detail luminance · roughness
//   lv-trim-albedo (Ultra, lazily)  ETC1S, 1024 px: sRGB colour, A = height
//   lv-trim-nra   (Ultra, lazily)   UASTC + zstd, 1024 px: normal x,y · roughness · AO
// Writes textures/ktx2/lv-*.ktx2 and textures/ktx2/manifest-longvalley.json (files with bytes and GPU bytes, the cells'
// mean colours and tile sizes) — the shared manifest.json is left alone, so another map's texture build can't conflict.
//   node tools/longvalley/build_lv_textures.mjs
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { encodeToKTX2 } from 'ktx2-encoder';
import { execFileSync } from 'node:child_process';

const imageDecoder = async (_buf, path) => {
  const raw = execFileSync('python3', ['-c', 'import sys;from PIL import Image;im=Image.open(sys.argv[1]).convert("RGBA");sys.stdout.buffer.write(im.size[0].to_bytes(4,"little")+im.size[1].to_bytes(4,"little")+im.tobytes())', path], { maxBuffer: 1 << 28 });
  return { width: raw.readUInt32LE(0), height: raw.readUInt32LE(4), data: new Uint8Array(raw.buffer, raw.byteOffset + 8, raw.length - 8) };
};
const ROOT = fileURLToPath(new URL('../../', import.meta.url));
const SRC = join(ROOT, 'textures/src'), OUT = join(ROOT, 'textures/ktx2');
await mkdir(OUT, { recursive: true });
const JOBS = [
  { name: 'lv-trimlite', tier: 'base', srgb: false, uastc: true },
  { name: 'lv-trim-albedo', tier: 'ultra', srgb: true, uastc: false },
  { name: 'lv-trim-nra', tier: 'ultra', srgb: false, uastc: true },
  { name: 'lv-cloud', tier: 'base', srgb: false, uastc: true, w: 512, h: 512 },     // the cloud sea's four octaves, one read
  { name: 'lv-ridge', tier: 'base', srgb: false, uastc: true, w: 2048, h: 128 },    // the horizon ring's three ranges, one read
  { name: 'lv-pillar-imp', tier: 'base', srgb: false, uastc: true, w: 384, h: 1152 },   // [pass 3] the far pillars' normal-atlas impostors (tools/longvalley/pillar_impostors.py)
];
const meta = JSON.parse(await readFile(join(SRC, 'lv-trim.json'), 'utf8'));
const files = {};
for (const j of JOBS) {
  const path = join(SRC, `${j.name}.png`), t0 = Date.now();
  const decode = (b) => imageDecoder(b, path);
  const ktx = await encodeToKTX2(new Uint8Array(await readFile(path)), j.uastc
    ? { imageDecoder: decode, isUASTC: true, needSupercompression: true, uastcLDRQualityLevel: 2, enableRDO: true, rdoQualityLevel: 2, generateMipmap: true, isSetKTX2SRGBTransferFunc: false, isPerceptual: false, isNormalMap: false }
    : { imageDecoder: decode, isUASTC: false, qualityLevel: 160, compressionLevel: 2, generateMipmap: true, isSetKTX2SRGBTransferFunc: j.srgb, isPerceptual: true });
  await writeFile(join(OUT, `${j.name}.ktx2`), ktx);
  files[j.name] = { file: `textures/ktx2/${j.name}.ktx2`, tier: j.tier, bytes: ktx.byteLength, gpuBytes: Math.round((j.w || 1024) * (j.h || 1280) * 4 / 3) };   // (RGBA at 8 bpp, with its mips)
  console.log(`${j.name.padEnd(18)} ${(ktx.byteLength / 1024).toFixed(0).padStart(6)} KB  ${((Date.now() - t0) / 1000).toFixed(1)} s`);
}
const imp = JSON.parse(await readFile(join(SRC, 'lv-pillar-imp.json'), 'utf8'));
await writeFile(join(OUT, 'manifest-longvalley.json'), JSON.stringify({ ...meta, impostor: imp, files }, null, 1) + '\n');
const mb = (t) => Object.values(files).filter((f) => f.tier === t).reduce((a, f) => a + f.bytes, 0) / 1048576;
console.log(`base ${mb('base').toFixed(2)} MB download, Ultra extra ${mb('ultra').toFixed(2)} MB`);
