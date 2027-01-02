// A small PNG reader for the height tiles (8-bit grey, RGB or RGBA, not interlaced): the same code in a browser worker and in Node.
const inflate = async (bytes) => new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());

/** PNG bytes → { width, height, channels, data (Uint8Array, rows top to bottom) }. `unzip` may replace the built-in inflate (Node: zlib.inflateSync). */
export async function decodePng(bytes, unzip = inflate) {
  const v = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  if (v.getUint32(0) !== 0x89504e47) throw new Error('Not a PNG');
  let at = 8, width = 0, height = 0, depth = 0, type = 0, lace = 0; const parts = [];
  while (at < bytes.length) {
    const n = v.getUint32(at), name = String.fromCharCode(bytes[at + 4], bytes[at + 5], bytes[at + 6], bytes[at + 7]);
    if (name === 'IHDR') { width = v.getUint32(at + 8); height = v.getUint32(at + 12); depth = bytes[at + 16]; type = bytes[at + 17]; lace = bytes[at + 20]; }
    else if (name === 'IDAT') parts.push(bytes.subarray(at + 8, at + 8 + n));
    else if (name === 'IEND') break;
    at += 12 + n;
  }
  const channels = { 0: 1, 2: 3, 4: 2, 6: 4 }[type];
  if (depth !== 8 || !channels || lace) throw new Error(`PNG kind not read here (depth ${depth}, type ${type})`);
  const all = new Uint8Array(parts.reduce((s, p) => s + p.length, 0)); let o = 0; for (const p of parts) { all.set(p, o); o += p.length; }
  const raw = await unzip(all), stride = width * channels, data = new Uint8Array(stride * height);
  for (let y = 0, r = 0; y < height; y++) {
    const f = raw[r++], row = y * stride, up = row - stride;
    for (let x = 0; x < stride; x++, r++) {
      const a = x >= channels ? data[row + x - channels] : 0, b = y ? data[up + x] : 0, c = y && x >= channels ? data[up + x - channels] : 0;
      let p = 0;
      if (f === 1) p = a; else if (f === 2) p = b; else if (f === 3) p = (a + b) >> 1;
      else if (f === 4) { const q = a + b - c, pa = Math.abs(q - a), pb = Math.abs(q - b), pc = Math.abs(q - c); p = pa <= pb && pa <= pc ? a : pb <= pc ? b : c; }
      data[row + x] = (raw[r] + p) & 255;
    }
  }
  return { width, height, channels, data };
}
