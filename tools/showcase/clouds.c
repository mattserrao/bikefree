// The showcase island's clouds: trade-wind cumulus marched once, offline, for the ride's fixed sun. The sky's upper half as
// 4096 x 1024 (x: heading, y: sqrt of the height above the horizon), r = sunlight scattered to the eye, g = skylight, b = cover.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define G 128
static float *A,*B,DC=0,CI=0;static float cl(float x,float a,float b){return x<a?a:x>b?b:x;}static float ss(float a,float b,float x){float t=cl((x-a)/(b-a),0,1);return t*t*(3-2*t);}
static unsigned hs(int x,int y,int z,int s){unsigned h=x*374761393u+y*668265263u+z*1274126177u+s*2246822519u;h=(h^(h>>13))*1274126177u;h^=h>>15;h*=2654435761u;return h^(h>>16);}
static float worley(float x,float y,float z,int p,int s){x*=p;y*=p;z*=p;int i=floorf(x),j=floorf(y),k=floorf(z);float d=9;for(int c=-1;c<2;c++)for(int b=-1;b<2;b++)for(int a=-1;a<2;a++){int I=((i+a)%p+p)%p,J=((j+b)%p+p)%p,K=((k+c)%p+p)%p;float u=i+a+(hs(I,J,K,s)&65535)/65536.f-x,v=j+b+(hs(I,J,K,s+1)&65535)/65536.f-y,w=k+c+(hs(I,J,K,s+2)&65535)/65536.f-z;float q=u*u+v*v+w*w;if(q<d)d=q;}return 1-cl(sqrtf(d),0,1);}
static float gr(int i,int j,int k,int p,float x,float y,float z,int s){unsigned h=hs((i%p+p)%p,(j%p+p)%p,(k%p+p)%p,s);float a=(h&0xffff)*(6.28318f/65536),c=((h>>16)/65536.f)*2-1,r=sqrtf(1-c*c);return r*cosf(a)*x+r*sinf(a)*y+c*z;}
static float perl(float x,float y,float z,int p,int s){x*=p;y*=p;z*=p;int i=floorf(x),j=floorf(y),k=floorf(z);float u=x-i,v=y-j,w=z-k;
#define F(t) (t*t*t*(t*(t*6-15)+10))
float a=F(u),b=F(v),c=F(w),r=0;for(int n=0;n<8;n++){int I=n&1,J=n>>1&1,K=n>>2;r+=(I?a:1-a)*(J?b:1-b)*(K?c:1-c)*gr(i+I,j+J,k+K,p,u-I,v-J,w-K,s);}return r;}
static float tex(float*T,float x,float y,float z){x-=floorf(x);y-=floorf(y);z-=floorf(z);x*=G;y*=G;z*=G;int i=x,j=y,k=z;float u=x-i,v=y-j,w=z-k;i&=G-1;j&=G-1;k&=G-1;int I=(i+1)&(G-1),J=(j+1)&(G-1),K=(k+1)&(G-1);
#define T3(a,b,c) T[((c)*G+(b))*G+(a)]
float p=T3(i,j,k)*(1-u)+T3(I,j,k)*u,q=T3(i,J,k)*(1-u)+T3(I,J,k)*u,r=T3(i,j,K)*(1-u)+T3(I,j,K)*u,s=T3(i,J,K)*(1-u)+T3(I,J,K)*u;return (p*(1-v)+q*v)*(1-w)+(r*(1-v)+s*v)*w;}
#define BASE 950.f
#define TOP 2700.f
static float dens(float x,float y,float z,int fine){float h=(y-BASE)/(TOP-BASE);if(h<=0||h>=1)return 0;
 float isl=expf(-((x-200)*(x-200)+(z+1900)*(z+1900))/(2*3000.f*3000.f)),r=sqrtf(x*x+z*z);
 float c=tex(A,x/21000+.31f,.37f,z/21000+.17f)*.62f+tex(A,x/7600+.1f,.71f,z/7600+.4f)*.38f;float cov=DC+c+.13f*isl-.30f*(1-ss(2200,8000,r));
 float top=.22f+1.9f*cl(cov-.50f,0,.45f),pr=ss(0,.07f,h)*(1-ss(top*.55f,top,h));float s=(tex(A,x/3300,y/2600,z/3300)*.6f+tex(A,x/1450+.3f,y/1300,z/1450)*.4f);
 float d=cl((cov-.52f)*4.2f,0,1)*pr;d=d-(1-s)*.62f*(1-.35f*d);if(d<=0)return 0;
 if(fine){float e=tex(B,x/820,y/820,z/820)*.6f+tex(B,x/270,y/270,z/270)*.4f;d-=(1-e)*.52f*(1-cl(d*1.3f,0,1)*.62f);d-=.018f*(cov<.56f);if(d<=0)return 0;}
 return cl(d*3.2f,0,1);}
int main(int c,char**v){int W=4096,H=1024;A=malloc(G*G*G*4);B=malloc(G*G*G*4);
 #pragma omp parallel for
 for(int k=0;k<G;k++)for(int j=0;j<G;j++)for(int i=0;i<G;i++){float x=(i+.5f)/G,y=(j+.5f)/G,z=(k+.5f)/G;float p=0,a=.55f;for(int o=0,f=4;o<4;o++,f*=2,a*=.5f)p+=a*perl(x,y,z,f,o*7);p=cl(p*.95f+.5f,0,1);
  float w=worley(x,y,z,4,50)*.6f+worley(x,y,z,8,60)*.27f+worley(x,y,z,16,70)*.13f;A[(k*G+j)*G+i]=cl(p*.55f+w*.55f,0,1);B[(k*G+j)*G+i]=cl(worley(x,y,z,6,80)*.55f+worley(x,y,z,12,90)*.3f+worley(x,y,z,24,99)*.25f,0,1);}
 float el=(c>4?atof(v[4]):24)*M_PI/180,sx=c>2?atof(v[2]):.7236f,sz=c>3?atof(v[3]):.5557f;if(c>5)DC=atof(v[5]);if(c>6)CI=atof(v[6]);float l=hypotf(sx,sz);sx=sx/l*cosf(el);sz=sz/l*cosf(el);float sy=sinf(el);unsigned char*O=calloc(W*H,4);
 #pragma omp parallel for schedule(dynamic,2)
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){float e=(j+.5f)/H;e=e*e*M_PI/2;float a=(i+.5f)/W*2*M_PI,dx=cosf(a)*cosf(e),dz=sinf(a)*cosf(e),dy=sinf(e);
  // (a curved earth: the far clouds sink to the horizon)
  const float R=6371000.f;float b=R*dy,t0=-b+sqrtf(b*b+2*R*BASE+BASE*BASE),t1=-b+sqrtf(b*b+2*R*TOP+TOP*TOP);if(t0>85000)continue;if(t1>t0+26000)t1=t0+26000;
  int n=190;float dt=(t1-t0)/n;if(dt<9){dt=9;n=(t1-t0)/dt;}float T=1,D=0,S=0,mu=dx*sx+dy*sy+dz*sz;float t=t0+dt*((hs(i,j,3,3)&1023)/1024.f);
  #define HG(g) ((1-g*g)/powf(1+g*g-2*g*mu,1.5f))
  float ph=.62f*HG(.62f)+.38f*HG(-.18f),pm=.7f*HG(.3f)+.3f;
  for(int k=0;k<n&&T>.012f;k++,t+=dt){float x=dx*t,z=dz*t,y=dy*t+(x*x+z*z)/(2*R);float d=dens(x,y,z,1);if(d<=0)continue;float od=0,q=26;for(int m=0;m<9;m++){float s=q*.6f;x+=sx*s;y+=sy*s;z+=sz*s;od+=dens(x,y,z,m<4)*q;x+=sx*(q-s);y+=sy*(q-s);z+=sz*(q-s);q*=1.62f;}
   float sig=.052f*d,Ti=expf(-sig*dt),ex=od*.052f,h=cl((dy*t+(dx*dx+dz*dz)*t*t/(2*R)-BASE)/(TOP-BASE),0,1);
   float sun=ph*expf(-ex)+pm*.75f*expf(-ex*.25f)+.62f*expf(-ex*.06f);sun*=1-.55f*expf(-d*5.f)*(mu>0?.4f:1);
   D+=T*(1-Ti)*sun;S+=T*(1-Ti)*(.58f+.42f*ss(0,.45f,h));T*=Ti;}
  float far=1-ss(38000,84000,t0);
  // cirrus, high and thin
  float tc=8500/(dy+.06f),cx=dx*tc,cz=dz*tc;float w=tex(A,cx/52000+cz/140000,.13f,cz/19000-cx/70000)*.6f+tex(A,cx/15000+cz/52000,.6f,cz/5200-cx/21000)*.4f;float ci=ss(.50f-CI,.80f-CI,w)*.34f*ss(.03f,.25f,dy);
  float al=(1-T)*far;D=D*far+T*ci*(.55f*HG(.5f)+.5f);S=S*far+T*ci*.9f;al=al+(1-al)*ci;
  unsigned char*o=O+((size_t)j*W+i)*4;o[0]=255*sqrtf(cl(D/6,0,1));o[1]=255*cl(S,0,1);o[2]=255*cl(al,0,1);}
 char p[500];sprintf(p,"%s/clouds.u8",v[1]);FILE*f=fopen(p,"wb");fwrite(O,1,(size_t)W*H*4,f);fclose(f);return 0;}
