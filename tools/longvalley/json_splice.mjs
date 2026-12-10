// Long Valley's graph file (routes/cities/longvalley.json) rewritten in place: a top-level key's value replaced, the rest
// of the file — its compact form, its numbers — left as it is ([desert, 9 Dec]: the build's graph scripts had anchored
// on the key that followed ("presets"), which a fresh build hasn't written yet).
//   splice(text, { nodes: [...], edges: [...], profile: {...} }) → text
export function splice(text, values) {
  // (each top-level key's value range, by bracket matching at depth 1)
  const ranges = new Map(); let d = 0, q = false;
  for (let k = 0; k < text.length; k++) {
    const c = text[k];
    if (q) { if (c === '\\') k++; else if (c === '"') q = false; continue; }
    if (c === '"') {
      if (d === 1) {
        const e = text.indexOf('"', k + 1), key = text.slice(k + 1, e);
        if (text[e + 1] === ':' && key in values) {
          let j = e + 2, dd = 0, qq = false;
          for (; j < text.length; j++) { const cj = text[j]; if (qq) { if (cj === '\\') j++; else if (cj === '"') qq = false; continue; } if (cj === '"') qq = true; else if (cj === '[' || cj === '{') dd++; else if (cj === ']' || cj === '}') { if (!dd) break; dd--; if (!dd) { j++; break; } } else if (cj === ',' && !dd) break; }
          ranges.set(key, [e + 2, j]); k = j - 1; continue;
        }
      }
      q = true; continue;
    }
    if (c === '{' || c === '[') d++; else if (c === '}' || c === ']') d--;
  }
  const missing = Object.keys(values).filter((k) => !ranges.has(k));
  if (missing.length) throw new Error(`json_splice: no top-level ${missing.join(', ')}`);
  let out = text;
  for (const [key, [a, b]] of [...ranges].sort((x, y) => y[1][0] - x[1][0])) out = out.slice(0, a) + JSON.stringify(values[key]) + out.slice(b);
  return out;
}
