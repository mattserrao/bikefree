// The render budgets the bench holds each fixed view to (tools/visual_bench.mjs; test/fidelity2.test.mjs).
/** [fidelity 2, item 8] the per-tier budgets at the fixed views (peak frames; SwiftShader counts are exact): a row over
 *  any of them is flagged OVER and the bench exits 1. Triangles in millions, heap in MB (Chrome only). */
export const BUDGETS = {
  balanced: { calls: 300, trisM: 4, programs: 140, heapMB: 900 },   // (triangles: Long Valley's 3.9 M is the peak)
  // (High triangles: an instanced draw counts all its instances, and the far tree cards are one instanced draw whose
  //  thinned and off-screen cards are dropped in the vertex shader — Out West's desert forest ~5.5 M as counted; a
  //  reflection-capture frame (one in six, maps with water) adds a cube face of the same: NYC ~4.3 M)
  high: { calls: 300, trisM: 6, programs: 150, heapMB: 1100 },
  low: { calls: 220, trisM: 1.5, programs: 120, heapMB: 700 },
};
export function overBudget(row, q) {
  const B = BUDGETS[q] || BUDGETS.balanced, out = [];
  if (row.calls > B.calls) out.push(`calls ${row.calls} > ${B.calls}`);
  if (row.triangles / 1e6 > B.trisM) out.push(`triangles ${(row.triangles / 1e6).toFixed(2)} M > ${B.trisM} M`);
  if (row.programs > B.programs) out.push(`programs ${row.programs} > ${B.programs}`);
  if (row.heapMB > B.heapMB) out.push(`heap ${row.heapMB} MB > ${B.heapMB} MB`);
  return out;
}

