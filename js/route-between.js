// [menu review, 11 Dec] The map planner's routing (js/app/planner.js): the way between two junctions of a ride network.
// Pure, so the tests use it (test/planner-route.test.mjs).
import { travKey, endNode } from './network.js';

// the cost of a metre by the way's kind: trails and quiet roads first, main roads a little avoided
const KIND_W = { cycleway: .8, path: .85, footway: .9, track: .9, trail: .8, rail_bed: .85, living_street: .9, residential: 1, service: 1.05, unclassified: 1, tertiary: 1.05, secondary: 1.15, primary: 1.3, trunk: 1.6 };
const wOf = (e) => KIND_W[e.kind] ?? 1;
/** The way from junction a to junction b as traversal keys (Dijkstra), or null. */
export function routeBetween(net, a, b) {
  if (a === b) return [];
  const dist = new Map([[a, 0]]), prev = new Map(), done = new Set();
  const heap = [[0, a]];
  const push = (d, n) => { heap.push([d, n]); let i = heap.length - 1; while (i > 0) { const p = (i - 1) >> 1; if (heap[p][0] <= heap[i][0]) break; [heap[p], heap[i]] = [heap[i], heap[p]]; i = p; } };
  const pop = () => { const top = heap[0], last = heap.pop(); if (heap.length) { heap[0] = last; let i = 0; for (;;) { const l = 2 * i + 1, r = l + 1; let m = i; if (l < heap.length && heap[l][0] < heap[m][0]) m = l; if (r < heap.length && heap[r][0] < heap[m][0]) m = r; if (m === i) break; [heap[m], heap[i]] = [heap[i], heap[m]]; i = m; } } return top; };
  while (heap.length) {
    const [d, n] = pop();
    if (done.has(n)) continue;
    done.add(n);
    if (n === b) break;
    for (const arm of net.nodes.get(n)?.arms || []) {
      const t = { e: arm.e, dir: arm.dir }, to = endNode(t), nd = d + arm.e.len * wOf(arm.e);
      if (nd < (dist.get(to) ?? Infinity)) { dist.set(to, nd); prev.set(to, { from: n, key: travKey(t) }); push(nd, to); }
    }
  }
  if (!prev.has(b)) return null;
  const keys = [];
  for (let n = b; n !== a; n = prev.get(n).from) keys.push(prev.get(n).key);
  return keys.reverse();
}
