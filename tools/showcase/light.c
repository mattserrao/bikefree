// The land's own shadow for one sun: ./light height.f32 east south degrees out.u8  (N x N, soft edged)
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define N 2048
static float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
int main(int c,char**v){float*H=malloc(N*N*4);FILE*f=fopen(v[1],"rb");if(!f||fread(H,4,N*N,f)!=N*N)return 1;fclose(f);float sx=atof(v[2]),sz=atof(v[3]),l=hypotf(sx,sz),te=tanf(atof(v[4])*M_PI/180);sx/=l;sz/=l;unsigned char*O=malloc(N*N);
 #pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<N;j++)for(int i=0;i<N;i++){float h=H[j*N+i],vis=1;for(float t=1.2f;t<1900;t*=1.03f,t+=.35f){float x=i+sx*t,y=j+sz*t;if(x<1||y<1||x>N-3||y>N-3)break;int a=x,b=y;float u=x-a,w=y-b;float*p=H+b*N+a;float hh=p[0]*(1-u)*(1-w)+p[1]*u*(1-w)+p[N]*(1-u)*w+p[N+1]*u*w,ray=h+.25f+t*2*te;if(ray>640)break;float e=(ray-hh)/(t*2*.024f+.5f);if(e<vis)vis=e;if(vis<-1)break;}vis=cl(vis*.5f+.5f,0,1);O[j*N+i]=255*vis*vis*(3-2*vis);}
 f=fopen(v[5],"wb");fwrite(O,1,N*N,f);fclose(f);return 0;}
