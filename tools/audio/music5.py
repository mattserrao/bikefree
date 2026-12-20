"""Round four, electronic side: original pieces, clean synths over Good Legs' harmony. Built note by note offline, not live in the browser."""
from music4 import *
import functools
def env(n,a,d,s,r,h):   # seconds; h = held length
    t=np.arange(n)/SR; e=np.minimum(1,t/a)*(s+(1-s)*np.exp(-t/d)); return e*np.where(t>h,np.exp(-(t-h)/r),1)
@functools.lru_cache(4000)
def tone(midi,held,kind,cut):
    """band-limited saw stack whose low-pass is a per-harmonic gain, so it never aliases or zips"""
    f=440*2**((midi-69)/12); a,d,s,r,voices,det,fd=dict(pluck=(.004,.16,.0,.10,3,.07,.10),pad=(.35,1,1,.5,5,.11,9),bass=(.006,.35,.55,.06,1,0,.18),lead=(.02,.5,.55,.18,3,.05,.5))[kind]
    n=int((held+r*6+(.5 if kind=='pluck' else 0))*SR); t=np.arange(n)/SR; out=np.zeros((n,2)); rg=np.random.default_rng(midi*7+len(kind))
    fc=cut*(.35+.65*np.exp(-t/fd)) if kind!='pad' else np.full(n,cut)
    for v in range(voices):
        c=0 if voices==1 else (v/(voices-1)*2-1); ff=f*2**(c*det/12); y=np.zeros(n); p0=rg.random()*6.28
        for k in range(1,min(48,int(15000/ff))+1):
            if k*ff>cut*5: break
            w=(1/k if kind!='lead' else (1/k**1.6 if k%2 else .25/k**1.6)); y+=w*np.sin(2*np.pi*k*ff*t+p0*k)/(1+(k*ff/fc)**4)**.5
        out[:,0]+=y*np.cos((c*.8+1)*np.pi/4); out[:,1]+=y*np.sin((c*.8+1)*np.pi/4)
    out*=env(n,a,d,s,r,held)[:,None]; e=min(600,n); out[-e:]*=np.linspace(1,0,e)[:,None]
    m=int(min(n,.5*SR)); return (out*(.1/np.sqrt((out[:m]**2).mean()))).astype(np.float32)
def syn(s,kind,x,b,d,g,pan=0,cut=2500,send=.25,duck=0,echo=0):
    m=nm(x) if isinstance(x,str) else x; y=tone(m,round(d*s.b,3),kind,cut)
    if duck: ph=((np.arange(len(y))/SR/s.b+b)%1)*s.b; y=y*(1-duck*np.exp(-(ph/.13)**1.5))[:,None]   # breathes with the kick
    s.add(y,(b+1)*s.b,g,pan,send)
    for i in range(1,4 if echo else 1): s.add(y,(b+1+.75*i)*s.b,g*echo**i,(.55 if i%2 else -.55),send)
def drum():
    t=np.arange(int(.32*SR))/SR; y=np.sin(2*np.pi*(47*t+ (105/34)*(1-np.exp(-34*t))))*np.exp(-t/.10)*np.minimum(1,t/.002); y[-800:]*=np.linspace(1,0,800); return np.repeat(y[:,None],2,1).astype(np.float32)
def noise(d,hp,seed=0):
    n=int(d*6*SR); y=np.random.default_rng(seed).normal(size=(n,2)); y=sosfilt(butter(3,hp,'high',fs=SR,output='sos'),y,axis=0)*np.exp(-np.arange(n)/SR/d)[:,None]; return (y/np.abs(y).max()*.5).astype(np.float32)
KICK,HAT,OPEN=drum(),noise(.016,7000),noise(.06,6500,1)
def kick4(s,b,g): [s.add(KICK,(b+j+1)*s.b,g,0,.03) for j in range(4)]
def hats(s,b,g,e=True): [s.add(HAT,(b+j*.5+1)*s.b,2.2*g*(1 if j%2 else .5),.25,.08) for j in range(8)]; e and [s.add(OPEN,(b+j+.5+1)*s.b,1.1*g,-.2,.1) for j in range(4)]
def rise(s,b,g=.05):
    n=int(4*s.b*SR); y=np.random.default_rng(3).normal(size=(n,2)); y=sosfilt(butter(2,[900,6000],'band',fs=SR,output='sos'),y,axis=0)*(np.linspace(0,1,n)**2.5)[:,None]; s.add((y/np.abs(y).max()).astype(np.float32),(b-3)*s.b,g,0,.4)
def electro(bpm,ib,ch,riff,tune,lead='lead',acoustic=False,seed=41):
    def pl(s,b,h,l,cut,every):
        h=h.split()
        for st,q,o in riff:
            if st%every: continue
            x=nm(h[q%len(h)])+12*o
            syn(s,'pluck',x,b+st/4,.2,.40*l*(1.15 if st%4==0 else 1),-.12+.08*q,cut,.3,0,.34)
            if acoustic: s.n('vapi',x,b+st/4,.5,.5,.5*l,.3-.2*q,.003)
    def intro(s):
        for i in range(ib):
            lo,h=ch[(i+(4-ib%4))%4]; u=i/(ib-1); pl(s,i*4,h,.75+.2*u,700*3.2**u,2 if i<2 and not acoustic else 1)
            if i>=1:
                for x in h.split(): syn(s,'pad',x,i*4,4,.10+.12*u,0,450*2.4**u,.5)
            if i>=2: hats(s,i*4,.05+.05*u,False)
            if i>=ib-2: syn(s,'bass',low(lo),i*4,3.6,.45,0,320,.02)
        rise(s,ib*4)
    def body(s):
        for i in range(32):
            lo,h=ch[i%4];b=i*4;sec=i//8;brk=sec==2; pl(s,b,h,[1,.95,.9,1][sec],[2300,2600,1500,2900][sec],1)
            for x in h.split(): syn(s,'pad',x,b,4,.27 if not brk else .3,0,[1100,1300,900,1500][sec],.5,.55 if not brk else .2)
            if not brk or i%8>=6: kick4(s,b,.42)
            hats(s,b,.11 if not brk else .06,not brk)
            if not brk:
                for j in(1,3): s.hit(CL+'Clap_rr*.wav',b+j,.085,.1,.4)
            for j,d in((.5,.4),(1.5,.4),(2.5,.4),(3.5,.4)) if not brk else ((0,3.6),): syn(s,'bass',low(lo),b+j,d,.62 if not brk else .45,0,420,.02)
            if i==31: rise(s,b+4,.035)
        for b,m in((32,tune[0]),(48,tune[1]),(96,tune[0]),(112,tune[1])):
            bb=b
            for x,d in m:
                if x and lead=='lead': syn(s,'lead',x,bb,d*.9,.30,.05,2200,.4,0,.25)
                elif x: s.n(lead,x,bb,d*.95,.48,.85,.1)
                bb+=d
    return render(bpm,ib,32,intro,body,1.9,.75,-20,seed)
R8=[(0,0,1),(2,2,1),(4,1,1),(6,2,1),(8,0,1),(10,2,1),(12,1,1),(14,2,1)]
RS=[(0,0,1),(3,2,1),(6,1,1),(8,2,1),(10,0,2),(13,2,1),(14,1,1)]
RG=[(0,3,1),(2,1,1),(3,2,1),(6,3,1),(7,0,2),(10,2,1),(12,1,1),(14,3,1)]
CG=[('F#1','F#3 A3 C#4 E4'),('D2','F#3 A3 D4 E4'),('A1','E3 A3 C#4 E4'),('E2','E3 G#3 B3 F#4')]
TG=([(None,1),('E5',1),('F#5',2),('E5',1.5),('C#5',2.5),('B4',1),('C#5',3),('B4',4)],[(None,1),('E5',1),('F#5',2),('A5',1.5),('F#5',2.5),('E5',1),('C#5',3),('B4',4)])
W={'legs_synth':lambda:electro(116,6,P,RS,T1,seed=41),'legs_hybrid':lambda:electro(112,6,P,R8,T1,'piano',True,42),'glide':lambda:electro(118,6,CG,RG,TG,seed=43)}
if __name__=='__main__':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    J=json.load(open('out/m4.json'));fig,ax=plt.subplots(3,1,figsize=(16,10))
    for a,(f,g) in zip(ax,W.items()):
        y,i=g(); sf.write(f'out/{f}.wav',y,SR); J[f]=i; s,e=int(round(i['start']*SR)),int(round(i['end']*SR)); m=y.mean(1); X=np.abs(np.fft.rfft(m))**2;fr=np.fft.rfftfreq(len(m),1/SR);T=X.sum();q=fr>90;pc=np.bincount(np.round(12*np.log2(fr[q]/440)+69).astype(int)%12,X[q],12)/X[q].sum()
        print(f,{a_:round(b,1) for a_,b in i.items()},loud(y),'loop',round(float(np.abs(y[s:s+SR]-y[e:e+SR]).max()),4),'4s',[round(20*np.log10(np.sqrt((m[t*SR:(t+4)*SR]**2).mean()))) for t in range(0,72,4)],'bands',[round(10*np.log10(X[(fr>=p)&(fr<q_)].sum()/T)) for p,q_ in((30,80),(80,200),(200,500),(500,1200),(1200,3000),(3000,7000),(7000,15000))],{n:round(float(v),2) for n,v in zip('C C# D D# E F F# G G# A A# B'.split(),pc) if v>.03})
        a.specgram(m+1e-9,NFFT=4096,Fs=SR,noverlap=2048,vmin=-150,vmax=-50,cmap='magma');a.set_ylim(0,10000);a.set_title(f)
    json.dump(J,open('out/m4.json','w'));plt.tight_layout();plt.savefig('spec5.png',dpi=55)
