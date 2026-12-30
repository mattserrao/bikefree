from lib import *; from beds import wide,mix,hk,tame,loopfix
from scipy.ndimage import uniform_filter1d
import sys
F=lambda n,a,b: raw('../fans/'+n+'.mp3',a,b)
def warm(x,k=1.): # body instead of edge
  x=peakeq(x,260,4*k,.7); x=peakeq(x,560,2.5*k,.8); x=peakeq(x,3300,-3.5*k,.7); return filt(x,70,10500,1)
def ride_level(x,s=2.5,amt=.6): # even out a distant recording
  e=np.sqrt(np.maximum(1e-12,uniform_filter1d((x**2).mean(1),int(s*SR)))); return x*((e.mean()/e)**amt)[:,None]
W=set(sys.argv[1:]) if __name__=="__main__" else {"none"}; job=lambda n: not W or n in W
if job('beds'):
  hum=mix((tame(hk(668,698),1.5),-26),(wide('R08-10-Large_Crowd_Murmur.mp3',1,31,4),-26),(wide('G28-05-Low_Murmuring_Crowd.mp3',4,34,28),-34)); out('hum',warm(loopfix(hum),.7),-24)
  life=mix((wide('R08-38-Cheering_Crowd_at_Sporting_Event.mp3',9,41,55),-25),(tame(np.vstack([hk(1301,1317),hk(1200,1216)]),1.7),-24),(wide('G28-32-Crowd_Cheers_at_Sporting_Event.mp3',5,37,10),-32)); out('life',warm(loopfix(life),.8),-20)
  roar=mix((wide('R08-38-Cheering_Crowd_at_Sporting_Event.mp3',44,68,34),-22),(wide('G29-38-Giant_Crowd_Cheering.mp3',3,30,4),-24),(wide('R02-08-Applause_and_Cheering.mp3',3,27,15),-26),(np.vstack([hk(464,474),hk(1297,1301),hk(1323,1329),hk(464,470)]),-21)); out('roar',warm(loopfix(roar),.8),-16)
def fan(name,f,a,b,db=-18,wet=.35,k=1.,i=.8,o=2.2):
  x=F(f,a,b) if not f.endswith('.mp3') else raw(f,a,b); x=filt(x,110); x=ride_level(x); x=verb(warm(lev(x,-20),k),wet); out(name,fade(x[:int((b-a+1.2)*SR)],i,o),db)
if job('fans'):
  fan('fan-french1','67760_78437',94,110); fan('fan-french2','67770_78449',86,102); fan('fan-french3','67760_78437',798,813)
  fan('fan-belgian','67866_78558',197,212,wet=.25); fan('fan-basket','30415_35002',197,212,wet=.15); fan('fan-english','38280_43777',214,228); fan('fan-finnish','50632_57733',40,54); fan('fan-letsgo','hockey.mp3',1041,1058,wet=.1)
if job('drums'):
  bed=lambda n:np.resize(lev(warm(np.vstack([hk(1301,1317),hk(1200,1216)])),-32),(n,2))
  for nm,f,a,b in (('drum-samba','73443_85833',30,46),('drum-march','74192_86825',156,172),('drum-fast','66168_76494',152,168)):
    x=F(f,a,b); x=lev(warm(filt(x,55),.6),-21); x=x+bed(len(x)); out(nm,fade(verb(x,.35)[:len(x)+SR],.6,2.2),-18)
# single real claps, cut from a recording of two people clapping
def clapbank():
  x=raw('R02-14-One_or_Two_People_Clapping.mp3').mean(1); B=[]
  for t in (2.18,2.41,2.85,3.07,3.3,3.7,3.94,4.17,4.38,5.06,5.28,7.1,7.36,8.03,8.25,8.97,9.21,9.68,10.41,10.52,11.35,12.33,12.55,12.77,12.99):
    s=x[int((t-.006)*SR):int((t+.13)*SR)]; s=filt(s,220,9000,1)*np.exp(-np.arange(len(s))/(.045*SR)); B.append(s/np.abs(s).max())
  return B
def people(buf,times,n,seed,g=1.,width=1.,join=None,leave=None): # everyone has their own hands, seat and sense of time
  B=clapbank(); rs=np.random.default_rng(seed)
  for q in range(n):
    c=B[rs.integers(len(B))]; r=rs.uniform(.86,1.16); c=np.interp(np.arange(0,len(c)-1,r),np.arange(len(c)),c); d=rs.uniform()**.6; c=filt(c,None,8500-5500*d,1); pan=np.clip(rs.uniform(-1,1)*width,-1,1); off=rs.normal(0,.016)+.035*d; j=join(rs) if join else 0
    for t in times:
      if t<j or rs.uniform()<.07: continue
      add(buf,c,max(0,t+off+rs.normal(0,.013)),g*(1-.75*d)*rs.uniform(.6,1),pan)
def stomp(buf,t,g=1.,seed=0): # many feet on a wooden stand
  rs=np.random.default_rng(seed+int(t*1000))
  for _ in range(16):
    n=int(.3*SR); u=np.arange(n)/SR; f=rs.uniform(62,120); y=np.sin(2*np.pi*f*u*(1-.25*u))*np.exp(-u/rs.uniform(.03,.07))+.35*filt(rs.normal(size=n),180,900,1)*np.exp(-u/.03); add(buf,y,max(0,t+rs.normal(0,.014)),g*rs.uniform(.1,.3),rs.uniform(-1,1))
bz=lambda s:np.zeros((int(s*SR),2))
def finish(name,x,db=-18,wet=.45,o=1.): y=warm(verb(x,wet),.6); out(name,fade(y,0,o),db)
if job('claps'):
  # stamp stamp clap-clap clap, gathering
  b=60/108; x=bz(8*4*b+1.6); 
  for r in range(4):
    for p in (0,1): stomp(x,.1+(r*8+p)*b,1.3+.3*r); stomp(x,.1+(r*8+4+p)*b,1.3+.3*r)
  T=[.1+(r*4+p)*b for r in range(8) for p in (2,2.5,3)]; people(x,T,90,5,.5,1,join=lambda q:q.uniform(-4,10)); x+=np.resize(lev(warm(hk(1301,1317)),-30),x.shape)*np.linspace(.4,1.3,len(x))[:,None]; finish('clap-stamp',x)
  # football clap: one long build of the same figure
  b=60/132; x=bz(6*8*b+2); T=[.1+(r*8+p)*b for r in range(6) for p in (0,1,2,2.5,3,4,4.5,5,5.5,6)]; people(x,T,110,8,.5,1,join=lambda q:q.uniform(-6,9)); x+=np.resize(lev(warm(hk(1200,1216)),-30),x.shape)*np.linspace(.4,1.3,len(x))[:,None]; finish('clap-figure',x)
if job('rally'):
  # when you fade: one stubborn pair of hands, a few neighbours, a stand, the hall; it breaks into cheering instead of stopping
  T=[.4]; 
  while T[-1]<14.5: T.append(T[-1]+np.interp(T[-1],[0,3.5,8,12,14.5],[.92,.86,.62,.40,.27]))
  x=bz(21); people(x,T,1,1,1.5,.05); people(x,T,7,2,.8,.35,join=lambda q:q.uniform(2.6,5)); people(x,T,45,3,.55,.7,join=lambda q:4.5+4*q.uniform()**.7); people(x,T,130,4,.42,1,join=lambda q:7+5*q.uniform()**.8)
  for t in T:
    if t>8: stomp(x,t,np.interp(t,[8,14],[.3,1.4]))
  l=tame(np.vstack([hk(1301,1317),hk(1301,1306)]),1.6); add(x,lev(warm(l),-22)*np.interp(np.arange(len(l))/SR,[0,5,12,15,21],[.12,.2,.8,1.3,.5])[:,None],0)
  add(x,fade(lev(hk(1262.2,1268),-15),.8,2.5),13.2); add(x,fade(lev(wide('R07-29-Loud_Applause_and_Cheering.mp3',.5,8,2),-19),1.5,3),13.4)
  finish('rally',x,-18.5,.4,2.5)
if job('bell'):
  # a real bell, swung hard the way an official rings the last lap
  s=raw('zz_G20-22-Fight_Bell.mp3',18.12,20.6).mean(1); s2=raw('zz_G20-22-Fight_Bell.mp3',11.98,13.6).mean(1); rs=np.random.default_rng(4); x=bz(8.5); t=.05; k=0
  while t<4.6:
    q=s if k%3 else s2; q=q/np.abs(q).max(); r=1+(.012 if k%2 else -.006)+rs.normal(0,.002); q=np.interp(np.arange(0,len(q)-1,r),np.arange(len(q)),q); add(x,fade(q,0,.4),t,(.8 if k%2 else .55)*rs.uniform(.85,1.1),.1); t+=(.215 if k%2 else .27)*rs.uniform(.94,1.07)*np.interp(t,[0,.6,3.6,4.6],[1.12,1,1,1.3]); k+=1
  x=filt(x,140); x=peakeq(x,420,3,.8); out('bell',fade(verb(np.tanh(x*1.2)*.8,.45),0,2.5),-19)
if job('count'):
  # one push from the real crowd on every second, each bigger than the last
  P=[(463.0,.8),(1262.6,.8),(1268.0,.8),(1276.2,.8),(1296.3,.8),(1322.4,.8),(1318.2,.8),(464.4,.8),(1297.6,.8),(462.2,.9)]; x=bz(11.2)
  for i,(a,l) in enumerate(P):
    y=lev(warm(hk(a,a+l)),-20); n=len(y); y=y*np.interp(np.arange(n)/SR,[0,.05,.3,l],[0,1.25,.8,.1])[:,None]; add(x,y,i,np.interp(i,[0,9],[.45,1.7]))
  for i in range(10): stomp(x,i+.02,np.interp(i,[0,9],[.8,2.2])); people(x,[i+.03],110,20+i,np.interp(i,[0,9],[.3,.6]))
  for i in (6.5,7.5,8.5,9.25,9.5,9.75): stomp(x,i,1.1); people(x,[i],90,40+int(i*4),.35)
  l=np.vstack([hk(464,475)]); add(x,lev(warm(l),-24)*np.linspace(.15,1.6,len(l))[:,None]**1.5,0); finish('countcrowd',x[:int(10.3*SR)],-18,.3,.5)
