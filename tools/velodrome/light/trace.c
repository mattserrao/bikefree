// The velodrome's bounce light: for a grid of places in the air of the hall, the light that arrives there from every side, by paths traced through the hall's own triangles
// (export.mjs). Two lights apart, so that the game may dim them apart: the lamps under the roof, and all that glows by itself (lines of light, windows, the tunnel's tubes).
//   gcc -O3 -march=native -ffast-math -fopenmp trace.c -lm -o trace && ./trace hall.bin out.bin [rays]
//   out: NX*NY*NZ*16 bytes: lamps rgb (square root) + the share of the lamps seen; lamps' way (xyz) + 0; glow rgb + 0; glow's way + 0
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <stdint.h>
#define NX 96
#define NY 14
#define NZ 36
#define X0 -224.f
#define Y0 0.05f
#define Z0 -84.f
#define X1 224.f
#define Y1 30.f
#define Z1 84.f
typedef struct { float x, y, z; } V; static inline V v(float x, float y, float z){ V r = {x,y,z}; return r; }
static inline V add(V a, V b){ return v(a.x+b.x,a.y+b.y,a.z+b.z); } static inline V sub(V a, V b){ return v(a.x-b.x,a.y-b.y,a.z-b.z); } static inline V mul(V a, float k){ return v(a.x*k,a.y*k,a.z*k); } static inline V vm(V a, V b){ return v(a.x*b.x,a.y*b.y,a.z*b.z); }
static inline float dot(V a, V b){ return a.x*b.x+a.y*b.y+a.z*b.z; } static inline V cross(V a, V b){ return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x); } static inline V nor(V a){ return mul(a, 1.f/sqrtf(dot(a,a)+1e-20f)); }
typedef struct { V a, e1, e2, n, c; float g; } T; typedef struct { V lo, hi; int l, r, i, n; } N; static T *tr; static int nt; static N *nd; static int nn; static float *cen;
static int build(int i, int n){ int me = nn++; N *q = &nd[me]; V lo = v(1e9,1e9,1e9), hi = v(-1e9,-1e9,-1e9), cl = lo, ch = hi; for (int k = i; k < i+n; k++) { T *t = &tr[k]; V p[3] = { t->a, add(t->a,t->e1), add(t->a,t->e2) }; V c = mul(add(add(p[0],p[1]),p[2]),1/3.f); for (int j = 0; j < 3; j++) { lo.x=fminf(lo.x,p[j].x); lo.y=fminf(lo.y,p[j].y); lo.z=fminf(lo.z,p[j].z); hi.x=fmaxf(hi.x,p[j].x); hi.y=fmaxf(hi.y,p[j].y); hi.z=fmaxf(hi.z,p[j].z); } cl.x=fminf(cl.x,c.x); cl.y=fminf(cl.y,c.y); cl.z=fminf(cl.z,c.z); ch.x=fmaxf(ch.x,c.x); ch.y=fmaxf(ch.y,c.y); ch.z=fmaxf(ch.z,c.z); }
  q->lo = lo; q->hi = hi; q->i = i; q->n = n; q->l = q->r = -1; if (n <= 4) return me; V d = sub(ch, cl); int ax = d.x > d.y && d.x > d.z ? 0 : d.y > d.z ? 1 : 2; float a0 = ax==0?cl.x:ax==1?cl.y:cl.z, w = ax==0?d.x:ax==1?d.y:d.z; if (w < 1e-6f) return me;
  // sixteen bins by surface
  int B = 16, cnt[16] = {0}; V bl[16], bh[16]; for (int b = 0; b < B; b++) { bl[b] = v(1e9,1e9,1e9); bh[b] = v(-1e9,-1e9,-1e9); }
  #define CE(t) (ax==0 ? (t).a.x+((t).e1.x+(t).e2.x)/3 : ax==1 ? (t).a.y+((t).e1.y+(t).e2.y)/3 : (t).a.z+((t).e1.z+(t).e2.z)/3)
  #define BI(t) (int)fminf(B-1, fmaxf(0, (CE(t)-a0)/w*B))
  for (int k = i; k < i+n; k++) { int b = BI(tr[k]); cnt[b]++; V p[3] = { tr[k].a, add(tr[k].a,tr[k].e1), add(tr[k].a,tr[k].e2) }; for (int j = 0; j < 3; j++) { bl[b].x=fminf(bl[b].x,p[j].x); bl[b].y=fminf(bl[b].y,p[j].y); bl[b].z=fminf(bl[b].z,p[j].z); bh[b].x=fmaxf(bh[b].x,p[j].x); bh[b].y=fmaxf(bh[b].y,p[j].y); bh[b].z=fmaxf(bh[b].z,p[j].z); } }
  float best = 1e30f; int cut = -1; for (int s = 1; s < B; s++) { V l1=v(1e9,1e9,1e9),h1=v(-1e9,-1e9,-1e9),l2=l1,h2=h1; int c1=0,c2=0; for (int b = 0; b < B; b++) { V *L = b<s?&l1:&l2, *H = b<s?&h1:&h2; if (!cnt[b]) continue; if (b<s) c1+=cnt[b]; else c2+=cnt[b]; L->x=fminf(L->x,bl[b].x); L->y=fminf(L->y,bl[b].y); L->z=fminf(L->z,bl[b].z); H->x=fmaxf(H->x,bh[b].x); H->y=fmaxf(H->y,bh[b].y); H->z=fmaxf(H->z,bh[b].z); } if (!c1||!c2) continue; V a = sub(h1,l1), z = sub(h2,l2); float k = c1*(a.x*a.y+a.y*a.z+a.z*a.x)+c2*(z.x*z.y+z.y*z.z+z.z*z.x); if (k < best) { best = k; cut = s; } }
  int m = i; if (cut < 0) return me; for (int k = i; k < i+n; k++) if (BI(tr[k]) < cut) { T t = tr[k]; tr[k] = tr[m]; tr[m++] = t; } if (m == i || m == i+n) return me; int l = build(i, m-i), r = build(m, i+n-m); nd[me].l = l; nd[me].r = r; nd[me].n = 0; return me; }
static int hit(V o, V d, float tm, float *th, int any){ V iv = v(1/d.x,1/d.y,1/d.z); int st[64], sp = 0, best = -1; st[sp++] = 0; while (sp) { N *q = &nd[st[--sp]]; float a=(q->lo.x-o.x)*iv.x,b=(q->hi.x-o.x)*iv.x,c=(q->lo.y-o.y)*iv.y,e=(q->hi.y-o.y)*iv.y,f=(q->lo.z-o.z)*iv.z,g=(q->hi.z-o.z)*iv.z; float t0=fmaxf(fmaxf(fminf(a,b),fminf(c,e)),fminf(f,g)),t1=fminf(fminf(fmaxf(a,b),fmaxf(c,e)),fmaxf(f,g)); if (t1 < fmaxf(t0,0) || t0 > tm) continue;
    if (q->l < 0) { for (int k = q->i; k < q->i+q->n; k++) { T *t = &tr[k]; V p = cross(d,t->e2); float det = dot(t->e1,p); if (fabsf(det) < 1e-9f) continue; float id = 1/det; V s = sub(o,t->a); float u = dot(s,p)*id; if (u < 0 || u > 1) continue; V r = cross(s,t->e1); float w = dot(d,r)*id; if (w < 0 || u+w > 1) continue; float z = dot(t->e2,r)*id; if (z > 1e-3f && z < tm) { if (any) { if (t->g > .5f) continue; return k; } tm = z; best = k; } } } else { st[sp++] = q->l; st[sp++] = q->r; } } *th = tm; return best; }
static inline float rnd(uint32_t *s){ *s ^= *s<<13; *s ^= *s>>17; *s ^= *s<<5; return (*s>>8)/16777216.f; }
static float *lamp; static int nl; static int *em; static float *ecdf; static int ne; static float etot;
#define LY 18.55f
#define LL 6.4f
#define LW .62f
static V kelvin = {1.f,.955f,.89f};
/* what the lamps give a surface (irradiance), k of them chosen */
static V direct(V p, V n, uint32_t *s, int which){ V E = v(0,0,0); if (which == 0) { int K = 5; for (int k = 0; k < K; k++) { int i = (int)(rnd(s)*nl); if (i >= nl) i = nl-1; V q = v(lamp[i*2]+(rnd(s)-.5f)*LL, LY, lamp[i*2+1]+(rnd(s)-.5f)*LW), d = sub(q,p); float r2 = dot(d,d), r = sqrtf(r2); d = mul(d,1/r); float c = dot(n,d), cl = d.y; if (c <= 0 || cl <= 0) continue; float t; if (hit(add(p,mul(n,.02f)),d,r-.25f,&t,1) >= 0) continue; E = add(E, mul(kelvin, c*cl/(r2+.5f)*LL*LW*nl/K)); } }
  else { int K = 3; for (int k = 0; k < K; k++) { float u = rnd(s)*etot; int a = 0, b = ne-1; while (a < b) { int m = (a+b)/2; if (ecdf[m] < u) a = m+1; else b = m; } T *t = &tr[em[a]]; float x = rnd(s), y = rnd(s); if (x+y > 1) { x = 1-x; y = 1-y; } V q = add(t->a, add(mul(t->e1,x),mul(t->e2,y))), d = sub(q,p); float r2 = dot(d,d), r = sqrtf(r2); d = mul(d,1/r); float c = dot(n,d), cl = fabsf(dot(t->n,d)); if (c <= 0) continue; float z; if (hit(add(p,mul(n,.02f)),d,r-.08f,&z,1) >= 0) continue; float lum = (t->c.x+t->c.y+t->c.z)/3*t->g; E = add(E, mul(t->c, t->g*c*cl/(r2+.6f)*etot/(lum+1e-6f)/K)); } } return E; }
static V cosdir(V n, uint32_t *s){ float a = 6.2831853f*rnd(s), z = 2*rnd(s)-1, r = sqrtf(fmaxf(0,1-z*z)); return nor(add(n, v(r*cosf(a),r*sinf(a),z))); }
int main(int ac, char **av){ int rays = ac > 3 ? atoi(av[3]) : 256; FILE *f = fopen(av[1],"rb"); int32_t h[2]; if (fread(h,4,2,f) != 2) return 1; nt = h[0]; nl = h[1]; float *b = malloc(nt*52); if (fread(b,52,nt,f) != (size_t)nt) return 1; lamp = malloc(nl*8); if (fread(lamp,8,nl,f) != (size_t)nl) return 1; fclose(f);
  tr = malloc(sizeof(T)*nt); int m = 0; for (int i = 0; i < nt; i++) { float *q = b+i*13; V a = v(q[0],q[1],q[2]); T t; t.a = a; t.e1 = sub(v(q[3],q[4],q[5]),a); t.e2 = sub(v(q[6],q[7],q[8]),a); V n = cross(t.e1,t.e2); if (dot(n,n) < 1e-12f) continue; t.n = nor(n); t.c = v(q[9],q[10],q[11]); t.g = q[12]; tr[m++] = t; } nt = m; nd = malloc(sizeof(N)*nt*2); build(0,nt);
  em = malloc(4*nt); ecdf = malloc(4*nt); for (int i = 0; i < nt; i++) if (tr[i].g > .15f) { V n = cross(tr[i].e1,tr[i].e2); float w = .5f*sqrtf(dot(n,n))*(tr[i].c.x+tr[i].c.y+tr[i].c.z)/3*tr[i].g; etot += w; em[ne] = i; ecdf[ne++] = etot; } fprintf(stderr,"%d triangles, %d nodes, %d glowing (%.1f), %d lamps\n",nt,nn,ne,etot,nl);
  int P = NX*NY*NZ; float *O = calloc(P,sizeof(float)*14); int done = 0;
  #pragma omp parallel for schedule(dynamic,64)
  for (int p = 0; p < P; p++) { int ix = p%NX, iy = (p/NX)%NY, iz = p/NX/NY; uint32_t s = 7919u*p+13; V o = v(X0+(ix+.5f)*(X1-X0)/NX, Y0+(iy+.5f)*(Y1-Y0)/NY, Z0+(iz+.5f)*(Z1-Z0)/NZ); float *q = O+p*14; int back = 0;
    // the lamps themselves, all of them, and how many are seen
    float un = 0, seen = 0; for (int i = 0; i < nl; i++) { V l = v(lamp[i*2]+(rnd(&s)-.5f)*LL, LY, lamp[i*2+1]), d = sub(l,o); float r2 = dot(d,d), r = sqrtf(r2); d = mul(d,1/r); if (d.y <= 0) continue; float k = d.y/(r2+1.f)*LL*LW; un += k*d.y; float t; if (hit(o,d,r-.25f,&t,1) >= 0) continue; seen += k*d.y; k /= 12.566f; q[0] += k*kelvin.x; q[1] += k*kelvin.y; q[2] += k*kelvin.z; q[3] += k*d.x; q[4] += k*d.y; q[5] += k*d.z; } q[12] = un > 0 ? seen/un : 1;
    for (int i = 0; i < 96; i++) { float u = (i+rnd(&s))/96*etot; int a = 0, c = ne-1; while (a < c) { int mm = (a+c)/2; if (ecdf[mm] < u) a = mm+1; else c = mm; } T *t = &tr[em[a]]; float x = rnd(&s), y = rnd(&s); if (x+y > 1) { x = 1-x; y = 1-y; } V l = add(t->a, add(mul(t->e1,x),mul(t->e2,y))), d = sub(l,o); float r2 = dot(d,d), r = sqrtf(r2), z; d = mul(d,1/r); if (hit(o,d,r-.08f,&z,1) >= 0) continue; float lum = (t->c.x+t->c.y+t->c.z)/3*t->g, k = fabsf(dot(t->n,d))/(r2+2.f)*etot/(lum+1e-6f)/96/12.566f*t->g; q[6] += k*t->c.x; q[7] += k*t->c.y; q[8] += k*t->c.z; float g = k*(t->c.x+t->c.y+t->c.z)/3; q[9] += g*d.x; q[10] += g*d.y; q[11] += g*d.z; }
    for (int r = 0; r < rays; r++) { float a = 2.39996323f*r+rnd(&s)*.3f, z = 1-2*(r+.5f)/rays, w = sqrtf(1-z*z); V d = v(w*cosf(a),z,w*sinf(a)), d0 = d, A = v(1,1,1), LH = v(0,0,0), LG = LH, x = o; for (int k = 0; k < 4; k++) { float t; int i = hit(x,d,1e3f,&t,0); if (i < 0) break; T *u = &tr[i]; if (k == 0 && dot(u->n,d) > 0 && u->g < .1f) back++; V n = dot(u->n,d) > 0 ? mul(u->n,-1) : u->n; x = add(x, mul(d,t)); V al = u->c; if (al.x > .9f) al.x = .9f; if (al.y > .9f) al.y = .9f; if (al.z > .9f) al.z = .9f; A = vm(A, al); LH = add(LH, mul(vm(A, direct(x,n,&s,0)),.31831f)); LG = add(LG, mul(vm(A, direct(x,n,&s,1)),.31831f)); d = cosdir(n,&s); x = add(x,mul(n,.01f)); }
      float mH = fmaxf(LH.x,fmaxf(LH.y,LH.z)); (void)mH; float g = 1.f/rays; q[0] += LH.x*g; q[1] += LH.y*g; q[2] += LH.z*g; float l = (LH.x+LH.y+LH.z)/3*g; q[3] += l*d0.x; q[4] += l*d0.y; q[5] += l*d0.z; if (LG.x > 3) LG.x = 3; if (LG.y > 3) LG.y = 3; if (LG.z > 3) LG.z = 3; q[6] += LG.x*g; q[7] += LG.y*g; q[8] += LG.z*g; l = (LG.x+LG.y+LG.z)/3*g; q[9] += l*d0.x; q[10] += l*d0.y; q[11] += l*d0.z; }
    q[13] = back > rays*.28f ? 0 : 1; if (p%4096 == 0) fprintf(stderr,"."); (void)done; }
  // places inside something solid take their neighbours'
  for (int it = 0; it < 12; it++) { float *Q = malloc(P*56); memcpy(Q,O,P*56); for (int p = 0; p < P; p++) if (O[p*14+13] < .5f) { int ix = p%NX, iy = (p/NX)%NY, iz = p/NX/NY; float s[13] = {0}; int n = 0; for (int k = 0; k < 6; k++) { int x = ix+(k==0)-(k==1), y = iy+(k==2)-(k==3), z = iz+(k==4)-(k==5); if (x<0||y<0||z<0||x>=NX||y>=NY||z>=NZ) continue; float *q = O+(x+NX*(y+NY*z))*14; if (q[13] < .5f) continue; for (int j = 0; j < 13; j++) s[j] += q[j]; n++; } if (n) { for (int j = 0; j < 13; j++) Q[p*14+j] = s[j]/n; Q[p*14+13] = 1; } } memcpy(O,Q,P*56); free(Q); }
  // scaled so that the open boards have 1 from the lamps
  double e = 0; int c = 0; for (int p = 0; p < P; p++) { int iy = (p/NX)%NY, ix = p%NX, iz = p/NX/NY; float x = X0+(ix+.5f)*(X1-X0)/NX, z = Z0+(iz+.5f)*(Z1-Z0)/NZ; if (iy == 1 && fabsf(x) < 150 && fabsf(z) < 40 && O[p*14+12] > .5f) { e += (O[p*14]+O[p*14+1]+O[p*14+2])/3 + 2*O[p*14+4]; c++; } } float kH = c/(e*3.14159f), top[2] = {0,0}; fprintf(stderr,"\nmean open light %.5f of %d places\n",e/c,c);
  for (int p = 0; p < P; p++) { for (int j = 0; j < 12; j++) O[p*14+j] *= j < 6 ? kH : 1.f; } float SH = .8f, SG = 1.2f; uint8_t *B = malloc(P*16); for (int p = 0; p < P; p++) { float *q = O+p*14; uint8_t *z = B+p*16; for (int g = 0; g < 2; g++) { float *a = q+g*6, S = g?SG:SH, l = (a[0]+a[1]+a[2])/3+1e-6f; for (int j = 0; j < 3; j++) { if (a[j] > top[g]) top[g] = a[j]; z[g*8+j] = (uint8_t)(255*sqrtf(fminf(1,a[j]/S))+.5f); float d = a[3+j]/l; z[g*8+4+j] = (uint8_t)(127.5f+127.5f*fmaxf(-1,fminf(1,d))); } } z[3] = (uint8_t)(255*q[12]+.5f); z[7] = z[11] = z[15] = 255; }
  fprintf(stderr,"most: lamps %.3f glow %.3f\n",top[0],top[1]); f = fopen(av[2],"wb"); int32_t H[4] = {NX,NY,NZ,0}; (void)H; fwrite(B,16,P,f); fclose(f); return 0; }
