// [menu review, 11 Dec] the planner's routing between two points: the shortest way by the way's kind
import { test } from 'node:test';
import assert from 'node:assert/strict';

import { routeBetween } from '../js/route-between.js';

function net(edges) {
  const E = new Map(edges.map(([id, from, to, len, kind]) => [id, { id, from, to, len, kind }]));
  const nodes = new Map();
  const node = (id) => { if (!nodes.has(id)) nodes.set(id, { id, arms: [] }); return nodes.get(id); };
  for (const e of E.values()) { node(e.from).arms.push({ e, dir: 1 }); node(e.to).arms.push({ e, dir: -1 }); }
  return { nodes, edges: E };
}

test('the planner routes the shortest way, trails preferred over a main road', () => {
  // A→B direct on a primary road (1000 m) or A→C→B on a trail (2 × 560 m): the trail wins (1120 × .8 < 1000 × 1.3)
  const n = net([['e1', 'A', 'B', 1000, 'primary'], ['e2', 'A', 'C', 560, 'cycleway'], ['e3', 'C', 'B', 560, 'cycleway']]);
  assert.deepEqual(routeBetween(n, 'A', 'B'), ['e2+', 'e3+']);
  assert.deepEqual(routeBetween(n, 'B', 'A'), ['e3-', 'e2-']);
  assert.deepEqual(routeBetween(n, 'A', 'A'), []);
  assert.equal(routeBetween(net([['e1', 'A', 'B', 10, 'path'], ['e2', 'C', 'D', 10, 'path']]), 'A', 'D'), null);
});
