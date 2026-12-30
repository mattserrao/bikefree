from lib import *
M=['am_adam','am_echo','am_eric','am_fenrir','am_liam','am_michael','am_onyx','am_puck','bm_daniel','bm_fable','bm_george','bm_lewis','em_alex','im_nicola','pm_alex','hm_omega']
F=['af_alloy','af_aoede','af_bella','af_heart','af_jessica','af_kore','af_nova','af_sarah','af_sky','bf_alice','bf_emma','bf_isabella','ff_siwis','if_sara']
V=[(v,0) for v in M]+[(v,1) for v in F]
def shout(word,v,dur,f0,rs=None,push=1.,formant=1.):
  """one voice shouting or singing a word at a set pitch and length"""
  rs=rs or rng; a=trim(tts(word+('!' if word[-1].isalpha() else ''),v),.05); f,sp,ap=world(a,(word,v)); n=len(f); m=max(8,int(dur/.005))
  # keep the start as spoken, stretch the rest
  k=min(int(n*.3),int(m*.4)); s=np.concatenate([np.arange(k),np.linspace(k,n-1,m-k)]) if m>n else np.linspace(0,n-1,m)
  i=np.clip(np.round(s+rs.normal(0,.6,m)).astype(int),0,n-1); vo=(f[i]>0)
  t=np.arange(m)*.005; g=np.interp(t,[0,.06,dur*.75,dur],[.86,1.05,1.,.8]) if np.isscalar(f0) else 1
  c=np.interp(t,[0,.05],[.95,1.])*(f0 if np.isscalar(f0) else np.interp(t,*f0))*g*(1+.012*np.sin(2*np.pi*rs.uniform(4.5,6)*t+rs.uniform(0,6)))*2**(np.cumsum(rs.normal(0,.004,m))/12)
  S=sp[i]; fr=np.arange(S.shape[1]); 
  if formant!=1: S=np.stack([np.interp(fr/formant,fr,q) for q in S])
  hz=fr*12000/(S.shape[1]-1); S=S*(10**(np.interp(hz,[0,500,1500,3500,7000,12000],[-4,0,6,8,3,0])*push/10))[None,:]
  AP=np.clip(ap[i]+np.interp(hz,[0,800,3000,12000],[.0,.12,.35,.45])[None,:],0,1)
  y=pw.synthesize(np.where(vo,c,0.).astype(np.float64),np.ascontiguousarray(S),np.ascontiguousarray(AP),24000)
  y=y/(np.abs(y).max()+1e-9); return np.tanh(y*2.6)*.75
def crowd(buf,word,t,dur,note=200,n=60,g=1.,spread=.035,center=0.,width=1.,detune=1.7,seed=0):
  rs=np.random.default_rng(seed+int(t*1000)+len(word)); order=np.random.default_rng(99).permutation(len(V)*3)[:n]
  for q in order:
    v,fem=V[q%len(V)]; base=note*(1.75 if fem else 1)*(1 if not isinstance(note,tuple) else 1)
    y=shout(word,v,dur*rs.uniform(.9,1.1),base*2**(rs.normal(0,detune)/12),rs,formant=rs.uniform(.94,1.08))
    d=rs.uniform(0,1)**.7; y=filt(up(y),180,7000-4500*d,1)
    add(buf,y,max(0,t+rs.normal(0,spread)+.03*d),g*(.55-.35*d)*rs.uniform(.6,1.2),np.clip(center+rs.uniform(-1,1)*width,-1,1))
def claps(buf,t,n=90,g=.5,spread=.022,center=0,width=1,seed=0):
  rs=np.random.default_rng(seed+int(t*977))
  for _ in range(n):
    m=int(SR*rs.uniform(.012,.03)); x=rs.normal(size=m)*np.exp(-np.arange(m)/m*rs.uniform(4,7)); x=filt(x,rs.uniform(500,1100),rs.uniform(2200,6500),1)
    add(buf,x,max(0,t+rs.normal(0,spread)),g*rs.uniform(.2,1)*.5,np.clip(center+rs.uniform(-1,1)*width,-1,1))
def drum(buf,t,f=70,l=.35,g=1.,pan=0,snap=.25):
  n=int(l*SR*2); x=np.arange(n)/SR; y=np.sin(2*np.pi*(f*x+f*.9*.035*(1-np.exp(-x/.035))))*np.exp(-x/(l*.45)); y+=snap*filt(rng.normal(size=n)*np.exp(-x/.018),800,5000,1); add(buf,y,t,g,pan)
def rattle(buf,t,l=.09,g=.3,pan=0,lo=1800):
  n=int(l*3*SR); x=np.arange(n)/SR; add(buf,filt(rng.normal(size=n)*np.exp(-x/l),lo,9000,1)+.4*np.sin(2*np.pi*190*x)*np.exp(-x/.05),t,g,pan)
def whistle(buf,t,l=.3,g=.12,pan=0,f=2750):
  n=int(l*SR); x=np.arange(n)/SR; y=(np.sin(2*np.pi*f*x+3*np.sin(2*np.pi*38*x))+.3*filt(rng.normal(size=n),2000,4500,1)); add(buf,fade(y,.01,.03),t,g,pan)
B=lambda s:np.zeros((int(s*SR),2))
ROAR=None
def fin(name,x,db=-18,wet=.4,cut=9000,real=-7):
  global ROAR
  from scipy.ndimage import uniform_filter1d
  if ROAR is None:
    a=np.vstack([raw('hockey.mp3',463,474),raw('hockey.mp3',1322,1330)]); ROAR=filt(lev(np.vstack([a,a[::-1]*0+a]),-20),250,None,1); ROAR/=np.sqrt(np.maximum(0,uniform_filter1d((ROAR**2).mean(1),SR//2)))[:,None]+.005
  from scipy.ndimage import uniform_filter1d
  np.save('cache/dry-'+name+'.npy',x.astype(np.float32)); v=np.sqrt(np.maximum(0,uniform_filter1d((filt(x,300,3000)**2).mean(1),int(.06*SR)))); r=np.resize(ROAR,x.shape); 
  if real: x=x+r*v[:,None]*10**(real/20)
  y=verb(x,wet); y=filt(y,110,cut,1); y=peakeq(y,2200,2); i=np.where(np.abs(y).max(1)>.002*np.abs(y).max())[0][-1]; out(name,fade(y[:i],0,.6),db)
import sys
W=sys.argv[1:]
def job(n): return not W or n in W
if __name__=='__main__':
  if job('1'): # 1 Let's go, rider: starts in one stand, then the hall
    b=60/104; x=B(b*8*4+3)
    for r in range(4):
      t=.1+r*8*b*1.0; n=[12,30,62,84][r]; c=[-.6,-.4,0,0][r]; w=[.25,.6,1,1][r]
      crowd(x,"let's",t,b*.8,215,n,center=c,width=w); crowd(x,'go',t+b,b*.95,215,n,center=c,width=w)
      crowd(x,'rye',t+2*b,b*.95,[205,212,220,228][r],n,center=c,width=w); crowd(x,'duh',t+3*b,b*.8,[180,185,190,195][r],n,center=c,width=w)
      for p in (4,5,6,6.5,7): claps(x,t+p*b,[25,60,120,160][r],.75,center=c,width=w)
    fin('chant-letsgo',x)
  if job('2'): # 2 call and answer
    b=60/100; x=B(b*8*3+3); rs=np.random.default_rng(3)
    for r,(call,ans) in enumerate([('one more lap',['one','more','lap']),('give me power',['pow','er']),('one more lap',['one','more','lap'])]):
      t=.1+r*8*b
      for j,w in enumerate(call.split()):
        y=filt(up(shout(w,'am_fenrir',b*[.8,.8,1.5][j],[260,275,300][j],rs)),500,3600,2); y=np.tanh(y*3)*.5; add(x,y,t+j*b,.9,.35)
      if len(ans)==3:
        for j,w in enumerate(ans): crowd(x,w,t+(4+j)*b,b*[.8,.8,1.3][j],[205,215,235][j],80)
      else: crowd(x,'power',t+4*b,b*1.4,225,84); crowd(x,'power',t+6*b,b*1.5,240,84)
      for p in (0,1,2,4,5,6): drum(x,t+p*b,75,.3,.8,.35)
    fin('chant-call',x)
  if job('3'): # 3 Allez, with cowbells
    b=60/126; x=B(b*8*3+3); cb=raw('zz_R25-19-Foley_Cow_Bell.mp3',28.4,33)[:,0]
    for r in range(3):
      t=.1+r*8*b
      for p,d,nn in ((0,1.8,210),(2,1.8,210),(4,.95,235),(5,.95,235),(6,1.7,210)): [crowd(x,w,t+(p+o)*b,l*b,nn*m,[30,60,84][r],center=.4-.2*r,width=.5+.25*r) for w,o,l,m in (('ah',0,.42,.9),('lay',.42,d-.45,1.05))]
      for p in range(8): claps(x,t+p*b,[20,45,80][r],.4)
    for t0 in (0,4.6,9): add(x,fade(filt(cb,500),.1,.6),t0,2.2,.6); add(x,fade(filt(cb[::1],700),.1,.6),t0+.21,1.4,-.7)
    fin('chant-allez',x)
  if job('4'): # 4 sung: an original tune
    b=60/112; N=dict(D=146.8,E=164.8,G=196.,A=220.,B=246.9,d=293.7); tune=[('D',0,1),('G',1,1),('G',2,.5),('A',2.5,.5),('B',3,2),('A',5,1),('G',6,2)]; tune2=[('D',0,1),('G',1,1),('B',2,.5),('A',2.5,.5),('G',3,2),('E',5,1),('D',6,2)]; tune3=[('B',0,1),('B',1,1),('A',2,.5),('G',2.5,.5),('A',3,2),('E',5,1),('G',6,2.4)]
    x=B(b*32+3.5)
    for r,tn in enumerate([tune,tune2,tune,tune3]):
      t=.1+r*8*b; n=[14,34,60,84][r]
      for nn,p,d in tn: crowd(x,'oh',t+p*b,d*b*1.02,N[nn],n,spread=.045,detune=.55,center=[.7,.5,.1,0][r],width=[.2,.45,.9,1][r])
      for p in range(8): 
        if r: drum(x,t+p*b,62 if p%2==0 else 95,.35,.8 if p%2==0 else .45,.5)
        if r>1 and p%2: claps(x,t+p*b,110,.6)
    fin('chant-song',x)
  if job('5'): # 5 rally: one fan, a section, the hall
    x=B(17); t=.2; k=0; ts=[]
    while t<13.6: ts.append(t); t+=np.interp(t,[0,5,13.6],[.86,.72,.2]); 
    for t in ts:
      n=int(np.interp(t,[0,2.4,3.2,7,13],[1,1,10,70,200])); w=np.interp(t,[0,3,9],[.02,.25,1]); claps(x,t,n,np.interp(t,[0,2.9,3.1,13],[2.4,2.2,.8,.62]),spread=np.interp(t,[0,3,13],[.001,.018,.028]),center=-.5+.5*min(1,t/8),width=w)
      if t>2.6: drum(x,t,55,.22,np.interp(t,[2.6,10],[.12,.7]),0,.05)
    y=filt(up(shout('come on','am_eric',.7,250)),200,5000,1); add(x,y,1.35,.5,-.5)
    for t0,n in ((6.6,25),(9.4,50),(11.7,84)): crowd(x,'come on',t0,.75,220,n,width=.4+t0/20)
    r=raw('hockey.mp3',1262.2,1267); add(x,fade(lev(r,-16),1.2,2.4),12.1,1.6)
    fin('chant-rally',x)
  if job('6'): # 6 party stand: drums and whistles
    b=60/118; x=B(b*32+2.5)
    for bar in range(8):
      t=.1+bar*4*b
      for p in range(4): drum(x,t+p*b,58 if p%2 else 72,.4,(.95 if p%2 else .6),.1)
      for q in range(16): rattle(x,t+q*b/4+(.012 if q%2 else 0),.05,.34 if q in(0,3,6,10,12) else .13,-.35,2500)
      if bar>=2:
        for q in (0,3,6,8,11,14): rattle(x,t+q*b/4,.06,.4,.5,900)
      if bar in(1,3,5,7):
        for q,l in ((2,.2),(2.5,.2),(3,.45)): whistle(x,t+q*b,l,.10,-.6)
      if bar>=4 and bar%2==1: crowd(x,'hey',t+2*b,.3,235,60); crowd(x,'hey',t+3*b,.4,235,60)
    fin('chant-drums',x)
  if job('7'): # 7 the hall counts down the last ten seconds
    x=B(13.5)
    for i,w in enumerate('ten nine eight seven six five four three two one'.split()): crowd(x,w,.1+i,.62,205+i*5,34+i*6,g=.7+.04*i,spread=.03)
    fin('countdown',x,-17)
