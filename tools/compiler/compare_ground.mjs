#!/usr/bin/env node
// Stage 2's check: the compiler's ground and places for a built-in route, made from the live sources, against the route's baked files.
//   node tools/compiler/compare_ground.mjs ventoux [--coarseZ 14] [--padM 9000] [--places]      BAKED=<file>: another baked grid (a fresh run of tools/build_terrain_grid.py, before any ground script reshaped it)
import fs from 'node:fs'; import zlib from 'node:zlib';
import { nodeIo, unzip, ROOT } from './node_io.mjs';
import { makeDem } from '../../js/compiler/dem.js'; import { makeGround } from '../../js/compiler/ground.js'; import { resample } from '../../js/compiler/geo.js';
import { parseTerrainGrid } from '../../js/terrain-grid.js';
import { corridorQuery, corridorKey, parseOsm } from '../../js/compiler/osm.js'; import { makePlaces } from '../../js/compiler/places.js'; import { OVERPASS } from '../../js/compiler/io.js';

const id = process.argv[2] || 'ventoux', opt = (k, d) => { const i = process.argv.indexOf('--' + k); return i > 0 ? +process.argv[i + 1] : d; };
const gpx = fs.readFileSync(`${ROOT}/routes/parks/${id}.gpx`, 'utf8'), raw = [...gpx.matchAll(/lat="([\d.-]+)" lon="([\d.-]+)"/g)].map((m) => [+m[1], +m[2]]), line = resample(raw, 10);
const io = nodeIo({ servers: [OVERPASS[1], OVERPASS[2], OVERPASS[0]] }), dem = makeDem(io, unzip);
const rows = (bytes, len) => { const out = new Uint16Array(bytes.length / 2); for (let k = 0, acc = 0; k < out.length; k++) { if (k % len === 0) acc = 0; acc = (acc + (bytes[2 * k] | (bytes[2 * k + 1] << 8))) & 0xffff; out[k] = acc; } return out; };
function sampler(g) {
  const C = g.coarse, Fi = g.fine, R = Fi.block + 1, c = rows(C.h, C.nx), f = rows(Fi.h, R), slot = new Int32Array(Fi.bnx * Fi.bny).fill(-1); Fi.blocks.forEach((b, k) => { slot[b] = k; });
  const sx = (Fi.nx - 1) / (g.east - g.west), sy = (Fi.ny - 1) / (g.north - g.south);
  return { at(lat, lon) { const u = (lon - g.west) * sx, v = (g.north - lat) * sy, bi = Math.floor(u / Fi.block), bj = Math.floor(v / Fi.block), s = bi >= 0 && bj >= 0 && bi < Fi.bnx && bj < Fi.bny ? slot[bj * Fi.bnx + bi] : -1;
    if (s >= 0) { const lu = u - bi * Fi.block, lv = v - bj * Fi.block, i = Math.min(Fi.block - 1, Math.floor(lu)), j = Math.min(Fi.block - 1, Math.floor(lv)), a = lu - i, b = lv - j, q = s * R * R + j * R + i; return { fine: true, h: g.base + g.scale * ((f[q] * (1 - a) + f[q + 1] * a) * (1 - b) + (f[q + R] * (1 - a) + f[q + R + 1] * a) * b) }; }
    const uu = Math.max(0, Math.min(C.nx - 1.001, u / C.step)), vv = Math.max(0, Math.min(C.ny - 1.001, v / C.step)), i = Math.floor(uu), j = Math.floor(vv), a = uu - i, b = vv - j, q = j * C.nx + i;
    return { fine: false, h: g.base + g.scale * ((c[q] * (1 - a) + c[q + 1] * a) * (1 - b) + (c[q + C.nx] * (1 - a) + c[q + C.nx + 1] * a) * b) }; } };
}
const baked = parseTerrainGrid(new Uint8Array(zlib.gunzipSync(fs.readFileSync(process.env.BAKED || `${ROOT}/routes/scenes/${id}-terrain.grid.bin.gz`)))), Bk = sampler(baked);
const t0 = Date.now(), G = await makeGround(raw.length > line.length ? line : line, dem, null, { padM: opt('padM', 9000), coarseZ: opt('coarseZ', 12), fadeCells: opt('fadeCells', 16) }), ms = Date.now() - t0, Mine = sampler(G.grid);
const stat = (d) => { d.sort((a, b) => a - b); const n = d.length; return { cells: n, within05: +(d.filter((x) => x <= .5).length / n * 100).toFixed(2), median: +d[n >> 1].toFixed(2), p99: +d[Math.floor(n * .99)].toFixed(2), max: +d[n - 1].toFixed(1) }; };
const fine = [], faded = [], coarse = [], g = G.grid, Fi = g.fine;
for (let j = 0; j < Fi.ny; j += 3) for (let i = 0; i < Fi.nx; i += 3) {
  const lat = g.north - j * (g.north - g.south) / (Fi.ny - 1), lon = g.west + i * (g.east - g.west) / (Fi.nx - 1), a = Mine.at(lat, lon), b = Bk.at(lat, lon), d = Math.abs(a.h - b.h);
  if (a.fine && b.fine) fine.push(d); else if (!a.fine && !b.fine) coarse.push(d);
}
// cells within 600 m of the road (where the rider looks closest)
const near = []; for (let k = 0; k < line.length; k += 5) for (const off of [-600, -300, -100, -30, 0, 30, 100, 300, 600]) { const lat = line[k][0] + off / 111320, lon = line[k][1] + off * .7 / (111320 * Math.cos(line[k][0] * Math.PI / 180)); near.push(Math.abs(Mine.at(lat, lon).h - Bk.at(lat, lon).h)); }
console.log(JSON.stringify({ id, ms, stats: G.stats, downloadMB: +(io.stats.bytes / 1e6).toFixed(2), requests: io.stats.requests, fineCells: stat(fine), coarseCells: stat(coarse), nearRoad: stat(near), bakedBlocks: baked.fine.blocks.length, myBlocks: Fi.blocks.length, bakedLakes: baked.lakes?.list?.length ?? null }, null, 1));
if (process.argv.includes('--places')) {
  const bl = `${ROOT}/tools/compiler/benchmark/${id}.json`, pl = fs.existsSync(bl) ? JSON.parse(fs.readFileSync(bl)).line : line;   // (the benchmark's own line, whose map answer is in the cache)
  const F = parseOsm(await io.overpass(corridorQuery(pl), corridorKey(pl))), sc = JSON.parse(fs.readFileSync(`${ROOT}/routes/scenes/${id}.json`)), P = makePlaces(pl, F, { buildingsM: sc.places?.buildingsM ?? 250, corridorM: sc.osm?.corridorM ?? 1200 });
  const bp = parseTerrainGrid(new Uint8Array(zlib.gunzipSync(fs.readFileSync(`${ROOT}/routes/scenes/${id}-places.bin.gz`))));
  console.log(JSON.stringify({ buildings: { mine: P.buildings.length, baked: bp.buildings.length, diffPct: +((P.buildings.length - bp.buildings.length) / bp.buildings.length * 100).toFixed(1) }, landcover: { mine: [P.landcover.nx, P.landcover.ny], baked: [bp.landcover.nx, bp.landcover.ny] }, bakedCfg: { buildingsM: sc.places?.buildingsM, corridorM: sc.osm?.corridorM, landcover: sc.places?.landcover, none: (sc.places?.none || []).length } }));
}
