// The compiler's downloads in Node: a disk cache under tools/.cache/compiler (so a benchmark line is fetched once), zlib for the height tiles.
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import crypto from 'node:crypto'; import { fileURLToPath } from 'node:url';
import { makeIo } from '../../js/compiler/io.js';
export const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const DIR = path.join(ROOT, 'tools', '.cache', 'compiler');
export const unzip = async (b) => new Uint8Array(zlib.inflateSync(b));
export function nodeIo(o = {}) {
  fs.mkdirSync(DIR, { recursive: true });
  const file = (key) => path.join(DIR, crypto.createHash('sha1').update(key).digest('hex') + (key.startsWith('overpass:') ? '.json' : '.bin'));
  const cache = { get: async (k) => { try { return new Uint8Array(fs.readFileSync(file(k))); } catch { return null; } }, put: async (k, b) => { fs.writeFileSync(file(k), b); } };
  return makeIo({ cache, offline: !!process.env.BIKEFREE_OFFLINE, offlineMap: !!process.env.BIKEFREE_NO_MAP, log: (m) => console.error('  ' + m), ...o });
}
