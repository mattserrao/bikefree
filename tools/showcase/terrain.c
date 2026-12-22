// The showcase island's land: a volcano, its gullies, coast and seabed, eroded, then cut to the road (js/showcase/course.js).
//   gcc -O3 -march=native -ffast-math -fno-finite-math-only -fopenmp terrain.c -o terrain -lm && ./terrain line.txt outdir
// Out (N x N, 2 m cells, centred on the island): height.f32, light.u8 (sun, sky, wet, road shade), shore.f32 (signed metres to the shoreline, + inland)
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define N 2048
#define CELL 2.0f
#define HALF 2048.0f
#define IDX(i,j) ((j)*N+(i))
static float *H,*S,*RD,*RY,*RF,*WET,*SED; static int LN; static float *lx,*ly,*lz;
static float cl(float x,float a,float b){return x<a?a:x>b?b:x;} static float ss(float a,float b,float x){float t=cl((x-a)/(b-a),0,1);return t*t*(3-2*t);} static float mixf(float a,float b,float t){return a+(b-a)*t;}
static unsigned hs(int x,int y,int s){unsigned h=x*374761393u+y*668265263u+s*2246822519u;h=(h^(h>>13))*1274126177u;return h^(h>>16);}
static float gr(int ix,int iy,float fx,float fy,int s){float a=(hs(ix,iy,s)&0xffff)*(6.2831853f/65536);return cosf(a)*fx+sinf(a)*fy;}
static float ns(float x,float y,int s){int i=floorf(x),j=floorf(y);float u=x-i,v=y-j,a=u*u*u*(u*(u*6-15)+10),b=v*v*v*(v*(v*6-15)+10);
 return 1.5f*mixf(mixf(gr(i,j,u,v,s),gr(i+1,j,u-1,v,s),a),mixf(gr(i,j+1,u,v-1,s),gr(i+1,j+1,u-1,v-1,s),a),b);}
static float fbm(float x,float y,int o,int s){float a=.5,r=0;for(int k=0;k<o;k++){r+=a*ns(x,y,s+k);float t=x*1.6f+y*1.2f;y=-x*1.2f+y*1.6f;x=t;a*=.5f;}return r;}
static float ridge(float x,float y,int o,int s){float a=.5,r=0,p=1;for(int k=0;k<o;k++){float n=1-fabsf(ns(x,y,s+k))*1.6f;n=n<0?0:n*n;r+=a*n*p;p=cl(n*1.4f,0,1);float t=x*1.6f+y*1.2f;y=-x*1.2f+y*1.6f;x=t;a*=.5f;}return r;}
static float px[600],pz[600];static int pn;
static void P(float x,float z){px[pn]=x*1.08f;pz[pn++]=z*1.08f;}
static float coast(float x,float z){float d=1e18;int in=0;for(int i=0,j=pn-1;i<pn;j=i++){float ex=px[j]-px[i],ez=pz[j]-pz[i],wx=x-px[i],wz=z-pz[i],t=cl((wx*ex+wz*ez)/(ex*ex+ez*ez),0,1),bx=wx-ex*t,bz=wz-ez*t,q=bx*bx+bz*bz;if(q<d)d=q;
 if((pz[i]>z)!=(pz[j]>z)&&x<(px[j]-px[i])*(z-pz[i])/(pz[j]-pz[i])+px[i])in=!in;}d=sqrtf(d);return in?d:-d;}
// 1 on the beaches, 0 on the cliffs, by the road's share of the lap along the south coast
static float beachAt(float f){return cl(ss(.0,.012,f)*(1-ss(.066,.078,f))+ss(.132,.146,f)*(1-ss(.182,.192,f)),0,1);}
int main(int c,char**v){
 FILE*f=fopen(v[1],"r");if(fscanf(f,"%d",&LN)!=1)return 1;lx=malloc(LN*4);ly=malloc(LN*4);lz=malloc(LN*4);for(int i=0;i<LN;i++)if(fscanf(f,"%f %f %f",lx+i,ly+i,lz+i)!=3)return 1;fclose(f);
 size_t M=(size_t)N*N;H=calloc(M,4);S=calloc(M,4);RD=malloc(M*4);RY=calloc(M,4);RF=calloc(M,4);WET=calloc(M,4);SED=calloc(M,4);
 for(size_t i=0;i<M;i++)RD[i]=1e9;
 for(int k=0;k<LN;k++){int ci=(lx[k]+HALF)/CELL,cj=(lz[k]+HALF)/CELL,R=90;for(int j=cj-R;j<=cj+R;j++)for(int i=ci-R;i<=ci+R;i++){if(i<0||j<0||i>=N||j>=N)continue;float X=i*CELL-HALF-lx[k],Z=j*CELL-HALF-lz[k],d=X*X+Z*Z;size_t q=IDX(i,j);if(d<RD[q]){RD[q]=d;
   int kn=(k+1)%LN;float ex=lx[kn]-lx[k],ez=lz[kn]-lz[k],t=(X*ex+Z*ez)/(ex*ex+ez*ez);t=cl(t,-1,1);int kb=(k+LN-1)%LN;RY[q]=t>=0?mixf(ly[k],ly[kn],t):mixf(ly[k],ly[kb],-t);RF[q]=(float)k/LN;}}}
 for(size_t i=0;i<M;i++)RD[i]=RD[i]<1e8?sqrtf(RD[i]):1e4;
 // the shoreline: off the road's right side along the south, by hand elsewhere
 for(int k=0;k<LN*.222;k+=14){int a=(k+LN-3)%LN,b=(k+3)%LN;float hx=lx[b]-lx[a],hz=lz[b]-lz[a],l=hypotf(hx,hz),fr=(float)k/LN,B=beachAt(fr);float o=mixf(24+7*sinf(fr*160),58+10*sinf(fr*95),B);px[pn]=lx[k]-hz/l*o;pz[pn++]=lz[k]+hx/l*o;}
 {float e[][2]={{1100,1240},{1030,1080},{985,870},{1010,640},{1110,440},{1235,330},{1300,262},{1390,205},{1470,110},{1500,-150},{1430,-480},{1330,-820},{1060,-1150},{650,-1330},{150,-1420},{-400,-1350},{-900,-1230},{-1350,-900},{-1560,-500},{-1650,-50},{-1680,420},{-1690,800},{-1640,1130},{-1500,1370},{-1330,1450}};for(int i=0;i<25;i++)P(e[i][0],e[i][1]);}
 const float vx=-140,vz=-216;                                        // the volcano
 #pragma omp parallel for schedule(dynamic,16)
 for(int j=0;j<N;j++)for(int i=0;i<N;i++){float x=i*CELL-HALF,z=j*CELL-HALF;size_t q=IDX(i,j);float nr=ss(20,110,RD[q]);
  float wx=x+nr*(150*fbm(x/420,z/420,5,11))+3.5f*fbm(x/26,z/26,3,14),wz=z+nr*(150*fbm(x/420,z/420,5,12))+3.5f*fbm(x/26,z/26,3,15);float dc=coast(wx,wz);S[q]=dc;
  float dx=x-vx,dz=z-vz,r=hypotf(dx,dz)+.01f,north=.5f-.5f*dz/(r+1);float Rr=392+22*ns(dx/260,dz/260,31)+60*north*north;
  float rim=268+330*powf(north,1.7f)+26*ns(dx/r*2.2f+9,dz/r*2.2f,33);
  float h;
  if(dc>0){float t=dc/(dc+fmaxf(r-Rr,0)+1);
   float gul=ridge(x/330,z/330,5,41),mid=t*(1-t)*4;
   h=9*ss(0,60,dc)+14*ss(30,260,dc)+(rim-23)*powf(t,1.95f)*(1+.42f*(gul-.42f)*mid)+30*mid*fbm(x/240,z/240,5,51)+ss(20,120,dc)*(9*fbm(x/95,z/95,4,55)+7*(ridge(x/140,z/140,4,57)-.4f));
   if(r<Rr){float u=r/Rr,fl=118+10*fbm(x/70,z/70,4,61),wall=powf(ss(.50f,1.0f,u),1.25f);h=mixf(fl,rim+ (Rr-r<30?0:0),wall)+ (ridge(atan2f(dz,dx)*7,r/210,4,63)-.4f)*38*ss(.5,.72,u)*(1-ss(.9,1,u));}
   // La Aguja: a plug of old lava left standing by the south coast
   float ax=x-372,az=z-1098,ar=hypotf(ax*.86f,az*1.12f)*(1+.16f*ns(ax/90,az/90,71)),pk=1-ss(0,1,ar/330);float spire=300*powf(cl(1-ar/330,0,1),1.55f)+92*(1-ss(38,92,ar+12*ns(ax/30,az/30,73)));spire*=1+.20f*(ridge(x/120,z/120,4,75)-.4f)*ss(0,.3,pk);h=fmaxf(h,h*.55f+spire);
   // a green shoulder over the first beach
   float sx=x+500,sz=z-1290,sr=hypotf(sx*.45f,sz);h+=95*powf(cl(1-sr/300,0,1),1.4f)*(1+.5f*(ridge(x/150,z/150,4,81)-.4f))*ss(20,170,dc)*ss(18,130,RD[q]);
  }else{float d=-dc;h=-(1.0f*ss(0,14,d)+2.6f*ss(8,75,d)+11*ss(60,420,d)+34*ss(300,1300,d))+1.1f*fbm(x/60,z/60,4,91)*ss(20,120,d)+ss(60,200,d)*2.5f*ridge(x/90,z/90,3,95);if(h>-.4f*ss(0,20,d))h=-.4f*ss(0,20,d);}
  H[q]=h;}
 // water wears it down: droplets
 long drops=4200000;srand48(7);
 #pragma omp parallel
 {unsigned short xs[3]={1,2,(unsigned short)(size_t)&f};
 #pragma omp for schedule(static)
 for(long d=0;d<drops;d++){float x=erand48(xs)*(N-8)+4,y=erand48(xs)*(N-8)+4,dx=0,dy=0,sp=1,w=1,sed=0;
  for(int k=0;k<90;k++){int i=x,j=y;float u=x-i,vv=y-j;size_t q=IDX(i,j);float a=H[q],b=H[q+1],cc=H[q+N],e=H[q+N+1];float gx=(b-a)*(1-vv)+(e-cc)*vv,gy=(cc-a)*(1-u)+(e-b)*u,h=a*(1-u)*(1-vv)+b*u*(1-vv)+cc*(1-u)*vv+e*u*vv;if(h<.6f)break;
   dx=dx*.08f-gx*.92f;dy=dy*.08f-gy*.92f;float l=sqrtf(dx*dx+dy*dy);if(!(l>1e-4f))break;dx/=l;dy/=l;x+=dx;y+=dy;if(x<3||y<3||x>N-5||y>N-5)break;int i2=x,j2=y;float u2=x-i2,v2=y-j2;size_t q2=IDX(i2,j2);float h2=H[q2]*(1-u2)*(1-v2)+H[q2+1]*u2*(1-v2)+H[q2+N]*(1-u2)*v2+H[q2+N+1]*u2*v2,dh=h2-h;
   float cap=fmaxf(-dh*.5f,.012f)*sp*w*3.2f;if(sed>cap||dh>0){float am=dh>0?fminf(dh,sed):(sed-cap)*.28f;sed-=am;H[q]+=am*(1-u)*(1-vv);H[q+1]+=am*u*(1-vv);H[q+N]+=am*(1-u)*vv;H[q+N+1]+=am*u*vv;SED[q]+=am;}
   else{float am=fminf((cap-sed)*.24f,-dh);sed+=am;for(int jj=-1;jj<=2;jj++)for(int ii=-1;ii<=2;ii++){float ww=2.2f-hypotf(ii-u,jj-vv);if(ww>0)H[IDX(i+ii,j+jj)]-=am*ww*.085f;}}
   {float s2=sp*sp-dh*1.6f;sp=s2>0?sqrtf(s2>36?36:s2):0;}w*=.985f;WET[q]+=w;}}}
 // the road: benched into the land; the gorge's walls; the crater side's drop left open
 float *B=malloc(M*4);memcpy(B,H,M*4);
 #pragma omp parallel for schedule(dynamic,16)
 for(int j=0;j<N;j++)for(int i=0;i<N;i++){size_t q=IDX(i,j);float d=RD[q];if(d>200)continue;float x=i*CELL-HALF,z=j*CELL-HALF,fr=RF[q],y=RY[q],h=B[q];
  float g=ss(.352,.39,fr)*(1-ss(.485,.503,fr)),n=fbm(x/38,z/38,4,101),rr=ridge(x/64,z/64,4,103);
  if(g>0){float t=ss(9+5*n,64+26*n,d);float wall=y+(1.5f*ss(6,14,d)+82*t*(1+.55f*(rr-.4f)))*1.0f;h=mixf(h,fmaxf(h,wall),g*(1-ss(120,180,d)));float str=(1-ss(3,9,fabsf(d-13+3*n)));h=mixf(h,y-2.2f,str*g*.9f);}
  float tb=ss(.503,.511,fr)*(1-ss(.553,.561,fr));if(tb>0)h=mixf(h,fmaxf(h,y+34+16*rr),tb*(1-ss(70,150,d)));
  float under=ss(.226,.232,fr)*(1-ss(.312,.318,fr));                 // the reef tunnel lies on the seabed
  float dy=fabsf(h-y),w=11+dy*(h>y?.62f:1.25f)*(1+.5f*n);float k=1-ss(5.6f,fmaxf(w,12),d);float bed=y-.12f-(under>0?1.6f*under:0)-ss(4.2,7,d)*.22f;
  if(tb<=0)h=mixf(h,bed,k);H[q]=h;}
 // beaches: the sand's own long slope
 #pragma omp parallel for
 for(size_t q=0;q<M;q++){float d=RD[q];if(d>150)continue;float b=beachAt(RF[q]);if(b<=0||S[q]>70)continue;float s=S[q];float bh=s<0?fmaxf(-.02f-(-s)*.034f-ss(30,120,-s)*2.2f,H[q]-3):.045f*s+ss(14,38,s)*1.1f;float k=b*ss(9,24,d)*(1-ss(34,52,s));H[q]=mixf(H[q],bh,k);}
 // light: the sun's shadow (soft), the open sky
 float sx=.7236f,sz=.5557f,el=24*M_PI/180;{float l=hypotf(sx,sz);sx/=l;sz/=l;}float te=tanf(el);
 unsigned char*L=malloc(M*4);
 #pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<N;j++)for(int i=0;i<N;i++){size_t q=IDX(i,j);float h=H[q],vis=1;
  for(float t=1.2f;t<900;t*=1.035f,t+=.35f){float x=i+sx*t,y=j+sz*t;if(x<1||y<1||x>N-3||y>N-3)break;int a=x,b=y;float u=x-a,w=y-b;size_t p=IDX(a,b);float hh=H[p]*(1-u)*(1-w)+H[p+1]*u*(1-w)+H[p+N]*(1-u)*w+H[p+N+1]*u*w,ray=h+.25f+t*CELL*te;if(ray>640)break;float e=(ray-hh)/(t*CELL*.028f+.5f);if(e<vis)vis=e;if(vis<-1)break;}
  vis=ss(-1,1,vis);float sky=0;for(int a=0;a<16;a++){float ca=cosf(a*M_PI/8+.2f),sa=sinf(a*M_PI/8+.2f),mx=0;for(float t=1;t<140;t*=1.32f){float x=i+ca*t,y=j+sa*t;if(x<0||y<0||x>=N||y>=N)break;float s=(H[IDX((int)x,(int)y)]-h)/(t*CELL);if(s>mx)mx=s;}sky+=1/(1+mx*mx);}
  sky/=16;L[q*4]=255*vis;L[q*4+1]=255*sky;L[q*4+2]=255*cl(powf(WET[q]/60,.55f),0,1);L[q*4+3]=255*cl(SED[q]*.25f,0,1);}
 char p[500];
 #define OUT(n,a,b) sprintf(p,"%s/%s",v[2],n);f=fopen(p,"wb");fwrite(a,1,b,f);fclose(f);
 OUT("height.f32",H,M*4)OUT("light.u8",L,M*4)OUT("shore.f32",S,M*4)OUT("road.f32",RD,M*4)
 return 0;}
