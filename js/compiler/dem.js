// Heights from the AWS terrain tiles (terrarium) for the route compiler: tiles fetched once, holes filled from the coarser tile, bilinear lookup.
import { DEM_URL, tileX, tileY } from './geo.js';
import { decodePng } from './png.js';

const NODATA = -12000;
/** heights(io, unzip?) → { tile(z, x, y) → Float32Array(65536), mosaic(z) → { need(lat, lon) marks, load() fetches, at(lat, lon) } } */
export function makeDem(io, unzip) {
  const tiles = new Map();
  const tile = (z, x, y) => {
    const k = `${z}/${x}/${y}`; let p = tiles.get(k);
    if (!p) tiles.set(k, p = (async () => {
      const n = 2 ** z; x = ((x % n) + n) % n; if (y < 0 || y >= n) return new Float32Array(65536);
      const png = await decodePng(await io.bytes(DEM_URL(z, x, y)), unzip), c = png.channels, d = png.data, h = new Float32Array(65536); let bad = 0;
      for (let i = 0; i < 65536; i++) { h[i] = d[i * c] * 256 + d[i * c + 1] + d[i * c + 2] / 256 - 32768; if (h[i] < NODATA) bad++; }
      if (bad && z > 8) {   // a hole in the source: its quarter of the coarser tile, doubled
        const up = await tile(z - 1, x >> 1, y >> 1), ox = (x & 1) * 128, oy = (y & 1) * 128;
        for (let j = 0; j < 256; j++) for (let i = 0; i < 256; i++) if (h[j * 256 + i] < NODATA) h[j * 256 + i] = up[(oy + (j >> 1)) * 256 + ox + (i >> 1)];
      }
      return h;
    })());
    return p;
  };
  const mosaic = (z) => {
    const want = new Set(), have = new Map();
    const M = {
      z, count: () => want.size,
      need(lat, lon) { const fx = tileX(lon, z) * 256 - .5, fy = tileY(lat, z) * 256 - .5; for (const dx of [0, 1]) for (const dy of [0, 1]) want.add(((Math.floor(fx) + dx) >> 8) + '/' + ((Math.floor(fy) + dy) >> 8)); },
      needBox(north, west, south, east) { for (let x = Math.floor(tileX(west, z) - .003); x <= Math.floor(tileX(east, z) + .003); x++) for (let y = Math.floor(tileY(north, z) - .003); y <= Math.floor(tileY(south, z) + .003); y++) want.add(x + '/' + y); },
      async load() { await Promise.all([...want].filter((k) => !have.has(k)).map(async (k) => { const [x, y] = k.split('/').map(Number); have.set(k, await tile(z, x, y)); })); },
      px(gx, gy) { const t = have.get((gx >> 8) + '/' + (gy >> 8)); return t ? t[(gy & 255) * 256 + (gx & 255)] : 0; },
      /** bilinear; the place's tiles must have been marked with need() and loaded */
      at(lat, lon) {
        const fx = tileX(lon, z) * 256 - .5, fy = tileY(lat, z) * 256 - .5, x = Math.floor(fx), y = Math.floor(fy), a = fx - x, b = fy - y;
        return (M.px(x, y) * (1 - a) + M.px(x + 1, y) * a) * (1 - b) + (M.px(x, y + 1) * (1 - a) + M.px(x + 1, y + 1) * a) * b;
      } };
    return M;
  };
  return { tile, mosaic, count: () => tiles.size };
}
