// Engine switch linter: checks every route's entry in js/engine/routes.js (ENGINE_ROUTES) against js/engine/route-fields.js.
//
//   npm run lint:engine                        # or: node tools/lint_engine_routes.mjs
//
// Errors (exit 1): an unknown switch, an unknown key inside one (both with a "did you mean"), a wrong type, and a route
// that stands twice in the table: JavaScript then silently takes the later entry (it happened to Central Park).
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { ENGINE_FIELDS } from '../js/engine/route-fields.js';

const distance = (a, b) => {
  const d = Array.from({ length: a.length + 1 }, (_, i) => [i, ...Array(b.length).fill(0)]);
  for (let j = 1; j <= b.length; j++) d[0][j] = j;
  for (let i = 1; i <= a.length; i++) for (let j = 1; j <= b.length; j++) d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1].toLowerCase() === b[j - 1].toLowerCase() ? 0 : 1));
  return d[a.length][b.length];
};
const suggest = (name, options) => {
  const best = options.map((o) => [o, distance(name, o)]).sort((a, b) => a[1] - b[1])[0];
  return best && best[1] <= Math.max(2, name.length / 3) ? ` (did you mean "${best[0]}"?)` : '';
};
const typeOf = (v) => (Array.isArray(v) ? 'array' : v === null ? 'null' : v instanceof RegExp ? 'regexp' : typeof v);

/** The keys of the object literal that opens at `from` in a source text, in order, repeats and all: strings, comments and patterns are stepped over. */
export function literalKeys(src, from) {
  const keys = []; let depth = 0, want = false, last = '';
  for (let i = from; i < src.length; i++) {
    const c = src[i];
    if (/\s/.test(c)) continue;
    if (c === '/' && src[i + 1] === '/') { const e = src.indexOf('\n', i); if (e < 0) break; i = e; continue; }
    if (c === '/' && src[i + 1] === '*') { i = src.indexOf('*/', i) + 1; if (!i) break; continue; }
    if (want && c !== '}') {
      want = false;
      const m = /^(?:([\w$]+)|'([^']*)'|"([^"]*)")\s*:/.exec(src.slice(i, i + 200));
      if (m) { keys.push(m[1] ?? m[2] ?? m[3]); i += m[0].length - 1; last = ':'; continue; }
    }
    if (c === "'" || c === '"' || c === '`') { for (i++; i < src.length && src[i] !== c; i++) if (src[i] === '\\') i++; last = c; continue; }
    if (c === '/' && '(,=:[!&|?{};>'.includes(last)) { for (let set = false, j = ++i; j < src.length; i = ++j) { if (src[j] === '\\') j++; else if (src[j] === '[') set = true; else if (src[j] === ']') set = false; else if (src[j] === '/' && !set) break; } last = '/'; continue; }
    if ('{[('.includes(c)) { depth++; if (depth === 1) want = true; } else if ('}])'.includes(c)) { if (!--depth) return keys; } else if (c === ',' && depth === 1) want = true;
    last = c;
  }
  throw new Error('the table does not close');
}

/** Lint a table of routes' settings; source: the text of routes.js, looked through for routes that stand there twice. Returns { errors: [] }. */
export function lintEngineRoutes(routes, source = null) {
  const errors = [], known = Object.keys(ENGINE_FIELDS);
  for (const [id, own] of Object.entries(routes)) for (const [key, value] of Object.entries(own)) {
    const spec = Object.hasOwn(ENGINE_FIELDS, key) ? ENGINE_FIELDS[key] : null, is = typeOf(value);
    if (!spec) { errors.push(`${id}: unknown switch "${key}"${suggest(key, known)}`); continue; }
    if (!spec.type.split('|').includes(is)) { errors.push(`${id}: "${key}" should be ${spec.type.split('|').join(' or ')}, not ${is}`); continue; }
    if (spec.open || !spec.keys) continue;
    for (const item of is === 'array' ? value : [value]) if (typeOf(item) === 'object') for (const k of Object.keys(item)) {
      if (!spec.keys.includes(k)) errors.push(`${id}: unknown key "${key}.${k}"${suggest(k, spec.keys)}`);
    }
  }
  if (source != null) {
    const open = /export const ENGINE_ROUTES = (?=\{)/.exec(source);
    if (!open) errors.push('routes.js: "export const ENGINE_ROUTES = {" not found');
    else { const ids = literalKeys(source, open.index + open[0].length); for (const id of new Set(ids.filter((k, i) => ids.indexOf(k) !== i))) errors.push(`${id}: stands twice in ENGINE_ROUTES (the later entry wins silently)`); }
  }
  return { errors };
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  const at = new URL('../js/engine/routes.js', import.meta.url), { ENGINE_ROUTES } = await import(at.href);
  const { errors } = lintEngineRoutes(ENGINE_ROUTES, readFileSync(at, 'utf8'));
  for (const e of errors) console.log(`error  ${e}`);
  console.log(`${Object.keys(ENGINE_ROUTES).length} routes, ${Object.keys(ENGINE_FIELDS).length} switches: ${errors.length} errors`);
  process.exitCode = errors.length ? 1 : 0;
}
