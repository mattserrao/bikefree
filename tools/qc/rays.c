// Leak rays for one mesh (route QC, 20 Dec 2026): for every ray, the first triangle it meets (-1: none), how far, and whether it met
// that triangle's back (by its winding). A back with a front within 2 mm of it (a face given a back) is a front.
// A small bounding-volume tree (median split, 4 triangles a leaf) makes a ray cost about log(n) box tests.
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct { float x, y, z; } v3;
static inline v3 sub(v3 a, v3 b) { v3 r = { a.x - b.x, a.y - b.y, a.z - b.z }; return r; }
static inline v3 cross(v3 a, v3 b) { v3 r = { a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x }; return r; }
static inline float dot(v3 a, v3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
typedef struct { float lo[3], hi[3]; int left, count; } node;   // leaf: count > 0, triangles idx[left .. left+count); inner: children left, left+1
static const float *TT; static int *idx; static node *nodes; static int nn; static float *cen;
static void bounds(int s, int n, float *lo, float *hi) {
  for (int k = 0; k < 3; k++) { lo[k] = 1e30f; hi[k] = -1e30f; }
  for (int i = s; i < s + n; i++) { const float *p = TT + 9 * idx[i]; for (int v = 0; v < 3; v++) for (int k = 0; k < 3; k++) { float q = p[3 * v + k]; if (q < lo[k]) lo[k] = q; if (q > hi[k]) hi[k] = q; } }
}
static int axis_; static int cmp(const void *a, const void *b) { float x = cen[3 * *(int *)a + axis_], y = cen[3 * *(int *)b + axis_]; return (x > y) - (x < y); }
static int build2(int me, int s, int n) {
  node *d = &nodes[me]; bounds(s, n, d->lo, d->hi);
  if (n <= 4) { d->left = s; d->count = n; return 0; }
  float e[3] = { d->hi[0] - d->lo[0], d->hi[1] - d->lo[1], d->hi[2] - d->lo[2] }; axis_ = e[0] > e[1] ? (e[0] > e[2] ? 0 : 2) : (e[1] > e[2] ? 1 : 2);
  qsort(idx + s, n, sizeof(int), cmp); int h = n / 2, l = nn; nn += 2; nodes[me].left = l; nodes[me].count = 0;
  build2(l, s, h); build2(l + 1, s + h, n - h); return 0;
}
static inline int hitbox(const node *b, v3 o, v3 inv, float tmax) {
  float t0 = 0, t1 = tmax, oo[3] = { o.x, o.y, o.z }, ii[3] = { inv.x, inv.y, inv.z };
  for (int k = 0; k < 3; k++) { float a = (b->lo[k] - oo[k]) * ii[k], c = (b->hi[k] - oo[k]) * ii[k]; if (a > c) { float t = a; a = c; c = t; } if (a > t0) t0 = a; if (c < t1) t1 = c; if (t0 > t1) return 0; }
  return 1;
}
void cast(const float *T, int ntri, const float *O, const float *D, int nray, int *out_tri, unsigned char *out_back, float *out_t) {
  TT = T; idx = malloc(sizeof(int) * ntri); cen = malloc(sizeof(float) * 3 * ntri); nodes = malloc(sizeof(node) * (2 * ntri + 8)); nn = 1;
  for (int i = 0; i < ntri; i++) { idx[i] = i; for (int k = 0; k < 3; k++) cen[3 * i + k] = (T[9 * i + k] + T[9 * i + 3 + k] + T[9 * i + 6 + k]) / 3; }
  if (ntri) build2(0, 0, ntri);
  int stack[128];
  for (int r = 0; r < nray; r++) {
    v3 o = { O[3 * r], O[3 * r + 1], O[3 * r + 2] }, d = { D[3 * r], D[3 * r + 1], D[3 * r + 2] }, inv = { 1.f / d.x, 1.f / d.y, 1.f / d.z };
    float bf = 1e30f, bk = 1e30f; int fi = -1, ki = -1; int sp = 0; if (ntri) stack[sp++] = 0;
    while (sp) {
      const node *b = &nodes[stack[--sp]]; if (!hitbox(b, o, inv, (bf < bk ? bf : bk) + 2e-3f)) continue;
      if (b->count) {
        for (int j = b->left; j < b->left + b->count; j++) {
          int t = idx[j]; const float *p = T + 9 * t; v3 a = { p[0], p[1], p[2] }, bv = { p[3], p[4], p[5] }, c = { p[6], p[7], p[8] };
          v3 e1 = sub(bv, a), e2 = sub(c, a), h = cross(d, e2); float det = dot(e1, h); if (det > -1e-9f && det < 1e-9f) continue;
          float iv = 1.f / det; v3 s = sub(o, a); float u = dot(s, h) * iv; if (u < 0.f || u > 1.f) continue;
          v3 q = cross(s, e1); float v = dot(d, q) * iv; if (v < 0.f || u + v > 1.f) continue;
          float tt = dot(e2, q) * iv; if (tt <= 1e-4f) continue; if (dot(cross(e1, e2), d) > 0.f) { if (tt < bk) { bk = tt; ki = t; } } else if (tt < bf) { bf = tt; fi = t; }
        }
      } else if (sp < 126) { stack[sp++] = b->left; stack[sp++] = b->left + 1; }
    }
    // a back met first counts, unless a front lies within 2 mm of it (a face and the back given to it)
    if (ki >= 0 && bk < bf - 2e-3f) { out_tri[r] = ki; out_back[r] = 1; out_t[r] = bk; } else { out_tri[r] = fi; out_back[r] = 0; out_t[r] = bf; }
  }
  free(idx); free(cen); free(nodes);
}
