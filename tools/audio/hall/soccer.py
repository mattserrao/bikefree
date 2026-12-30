from lib import *; from beds import tame,hk
from sounds2 import warm,ride_level
import sys
W=set(sys.argv[1:]); job=lambda n: not W or n in W
F=lambda n,a,b: raw('../fans/'+n+'.mp3',a,b)
def fan(name,f,a,b,db=-18,wet=.3,k=.8,flip=False,i=.7,o=2.2,cut=110):
  x=F(f,a,b); 
  if flip: x[:,1]*=-1
  clip=(np.abs(x)>.985).mean(); x=ride_level(filt(x,cut),amt=.45); x=verb(warm(lev(x,-20),k),wet); print(f'  clipped {clip*100:.2f}%',end=' '); out(name,fade(x[:int((b-a+1.2)*SR)],i,o),db)
def horn(l,f0,rs,near=0.): # one plastic horn: buzzing lips, a cone of overtones, a scoop into the note, breath that wavers
  n=int(l*SR); t=np.arange(n)/SR; scoop=-rs.uniform(.03,.09)*np.exp(-t/rs.uniform(.03,.08)); drop=-rs.uniform(.01,.04)*np.clip((t-(l-.12))/.12,0,1)
  wob=np.convolve(rs.normal(size=n//480+3),np.ones(5)/5,'same'); wob=np.interp(np.arange(n)/480,np.arange(len(wob)),wob); f=f0*(1+scoop+drop+.0045*wob+.003*np.sin(2*np.pi*rs.uniform(4,7)*t)); ph=2*np.pi*np.cumsum(f)/SR
  blow=np.minimum(1,t/rs.uniform(.03,.08))*np.minimum(1,(l-t)/.06)*(1+.12*wob); blow=np.clip(blow,0,1.3); y=np.zeros(n)
  A=[1,.95,.85,.62,.5,.36,.27,.2,.14,.1,.07,.05,.035,.025]
  for h,a in enumerate(A,1): y+=a*rs.uniform(.8,1.2)*blow**(1+.22*h)*np.sin(h*ph+rs.uniform(0,6.3))
  buzz=filt(rs.normal(size=n),400,3000,1)*np.maximum(0,np.sin(ph))**3; return np.tanh((y*.32+buzz*.10*blow)*1.3)
def swarm(L,n,seed,start=(0,2.),busy=.62,width=1.,level=lambda t:1.):
  rs=np.random.default_rng(seed); x=np.zeros((int(L*SR),2))
  for q in range(n):
    f0=233*2**(rs.normal(0,.32)/12); d=rs.uniform()**.5; pan=np.clip(rs.uniform(-1,1)*width,-1,1); t=rs.uniform(*start); g=(1-.8*d)*rs.uniform(.6,1)
    while t<L-.3:
      l=min(rs.gamma(5,.3)+.25,L-t-.05); y=filt(horn(l,f0,rs),170,7000-5200*d,1); add(x,y,t,g*level(t),pan); t+=l+rs.gamma(2,.5*(1-busy)*2)
  return x
if __name__=='__main__':
  if job('fans'):
    fan('soc-turkey-whistles','22882_26577',162,178,db=-17,wet=.2); fan('soc-turkey-song','22882_26577',104,121,wet=.2)
    fan('soc-chile-1','69520_80941',23,40,wet=.2); fan('soc-chile-2','69520_80941',45,62,wet=.2)
    fan('soc-german-1','56207_64266',3,20,wet=.35); fan('soc-german-2','56207_64266',257,273,wet=.35); fan('soc-german-3','56207_64266',120,136,wet=.35)
    fan('soc-portugal-goal','22905_26605',104.5,124,db=-16,wet=.15,i=.4,o=3); fan('soc-france-goal','71477_85111',76,99,db=-16.5,wet=.15,i=1.2,o=4)
    fan('soc-spain-nearmiss','29058_33453',15,33,db=-17.5,wet=.3); fan('soc-italy','60413_69392',112,129,wet=.4); fan('soc-poland','67028_77555',241,257,wet=.35); fan('soc-czech','64483_74420',29,45,wet=.4,flip=True)
  if job('oohs'):
    import subprocess,urllib.parse as u
    for o,i,n in (('ooh.mp3','SSE_Library_CROWDS','REACTION/CRWDReac_Crowd reactions; oohs; ahh; cheering; laughing;_CS_USC.mp3'),('huge.mp3','SSE_Library_CROWDS','SPORT/CRWDSprt_Football cheers; huge excited crowd responds_CS_USC.mp3')):
      if not os.path.exists('src/raw/'+o): subprocess.run(['curl','-sL','-m','200','-o','src/raw/'+o,f'https://archive.org/download/{i}/'+u.quote(n)])
  if job('horns'):
    real=lambda a,b:lev(ride_level(filt(F('51204_58438',a,b),140)),-24)
    x=swarm(17,130,1,start=(-1,3)); r=real(92,109); x=lev(x,-20); x[:len(r)]+=r*1.; y=verb(x,.5); out('vuvu-wall',fade(warm(y,.4)[:int(17.5*SR)],1.5,3),-19)
    # a few neighbours tooting a figure, the swarm behind
    rs=np.random.default_rng(6); b=60/126; x=np.zeros((int(15*SR),2)); T=[(0,.42),(1,.42),(2,.22),(2.5,.22),(3,.6)]
    for q in range(11):
      f0=233*2**(rs.normal(0,.28)/12); pan=rs.uniform(-.9,.9); off=rs.normal(0,.035); j=rs.integers(0,3); d=rs.uniform(.0,.6)
      for bar in range(j,7):
        for p,l in T:
          if rs.uniform()>.08: add(x,filt(horn(l*b*1.7*rs.uniform(.9,1.1),f0,rs),170,7000-4500*d,1),.2+(bar*4+p)*b+off+rs.normal(0,.018),(1-.7*d)*.8,pan)
    s=swarm(15,60,9,start=(0,8)); x=lev(x,-20)+lev(s,-26); r=real(26,41); x[:len(r)]+=r*.8; out('vuvu-toots',fade(warm(verb(x,.45),.4)[:int(15.5*SR)],.3,2.2),-19)
    g=F('22905_26605',104.5,122); g=lev(filt(g,110),-18); L=len(g)/SR; s=swarm(L,150,12,start=(.2,2.2),busy=.8,level=lambda t:np.interp(t,[0,2,8,L],[.6,1.15,1,.35])); x=g+lev(s[:len(g)],-21); out('vuvu-goal',fade(warm(verb(x,.35),.5)[:int((L+1)*SR)],.3,3.5),-16)
  if job('ooh'):
    from beds import wide
    a=wide('ooh.mp3',46,54.5,5.2); b=wide('ooh.mp3',7,15.5,5); n=min(len(a),len(b)); x=lev(filt(a[:n],110),-20)+lev(filt(b[:n],110),-23); out('ooh',fade(warm(verb(x,.35),.6)[:n+SR],.15,2.5),-19)
