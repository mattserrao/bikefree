"""Round three: upbeat, simple, starts small, lifts 12-15 s in, then holds back. The opening plays once; the body loops."""
import sys,json; from music import *
class Part(Song):   # one lead beat, so a note played a hair early on beat 0 is kept
    def __init__(s,bpm,beats,seed): super().__init__(bpm,beats+1,seed,tail=6)
    def n(s,ins,x,b,*a,**k): super().n(ins,x,b+1,*a,**k)
    def hit(s,p,b,*a,**k): super().hit(p,b+1,*a,**k)
def render(bpm,ib,bb,intro,body,rev,wet,lufs,seed):
    A,B=Part(bpm,ib*4,seed),Part(bpm,bb*4,seed+50); intro(A); body(B)
    lead=int(A.b*SR); I=int(round(ib*4*A.b*SR)); BL=int(round(bb*4*A.b*SR)); X=int(8*SR)
    def wetmix(s):
        n=int(rev*1.5*SR); r=np.random.default_rng(9); t=np.arange(n)/SR; ir=np.zeros((n+900,2))
        for lo,hi,k in((120,700,1.),(700,3000,.8),(3000,9000,.38)): ir[900:]+=sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),r.normal(size=(n,2)),axis=0)*np.exp(-6.9*t/(rev*k))[:,None]*(1-np.exp(-t/.012))[:,None]
        ir/=np.sqrt((ir**2).sum(0)); y=s.dry+wet*np.stack([fftconvolve(s.wet[:,c],ir[:,c]) for c in(0,1)],1)[:len(s.dry)]
        k=SR//2; y[-k:]*=np.linspace(1,0,k)[:,None]; return y
    out=np.zeros((lead+I+BL+X,2))
    for y,at in((wetmix(A),0),(wetmix(B),I),(wetmix(B),I+BL)): m=min(len(y),len(out)-at); out[at:at+m]+=y[:m]
    out=sosfilt(butter(2,34,'high',fs=SR,output='sos'),out,axis=0); out=out+.45*sosfilt(butter(1,2600,'high',fs=SR,output='sos'),out,axis=0)
    y=master(out,lufs)[lead-200:]; f=SR//100; y[:200]*=np.linspace(0,1,200)[:,None]
    ls=(I+200+int(6.8*SR))/SR; return y,dict(start=ls,end=ls+BL/SR,lift=I/SR)
def shake(s,b,l,e=8):
    for j in range(e): s.hit(SH+('Mid_ShakerDouble_Down_rr*.wav' if j%2==0 else 'Mid_ShakerDouble_Up_rr*.wav'),b+j*4/e,(.13 if j%2 else .08)*l,.4,.1,.2)
def kick(s,b,l,js=(0,2.5)):
    for j in js: s.hit(CJ+'Cajon_hit1_f_rr*.wav',b+j,(.46 if j==0 else .3)*l,0,.1)
def clap(s,b,l,js=(1,3)):
    for j in js: s.hit(CL+'Clap_rr*.wav',b+j,.10*l,.12,.35); s.hit(CJ+'Cajon_hit3_mp_rr*.wav',b+j,.2*l,-.05,.15)
def pads(s,b,h,l,d=4.1,hi=False):
    for j,x in enumerate(h): s.n('vla',nm(x)+(12 if nm(x)<50 else 0),b,d,.35,.24*l,.25-.15*j)
    if hi:
        for x in h[1:]: s.n('vln',nm(x)+12,b,d,.35,.16*l,-.35)
def low(x): return nm(x)+(12 if nm(x)<29 else 0)
def swell(s,b,g=.1): s.hit(CY+'susCymb1_cresc_2s.wav',b-2/s.b,g,.2,.35)

def roll_out():     # piano pulse, 118 bpm, C major
    P=[('C2','E4 G4 C5'),('G1','D4 G4 B4'),('A1','E4 A4 C5'),('F1','F4 A4 C5')]
    def pulse(s,b,h,l,full):
        for j in range(8):
            a=j in(0,3,6)
            if not full and j in(1,5): continue
            for k,x in enumerate(h.split()): 
                if a or k!=1: s.n('piano',x,b+j*.5,.42,(.44 if a else .28)*l,.5,-.15+.12*k,.005)
    mot=[('G4',1.5),('C5',.5),('E5',2),('D5',3),(None,1),('E5',1.5),('D5',.5),('C5',2),('A4',3),(None,1)]
    ans=[('G4',1.5),('C5',.5),('E5',2),('G5',3),(None,1),('E5',1.5),('D5',.5),('C5',2),('C5',3),(None,1)]
    def intro(s):
        for i in range(6):
            lo,h=P[[0,3,0,3,2,1][i]]; pulse(s,i*4,h,.62+.07*i,i>=2)
            if i>=2: s.n('pizz',low(lo),i*4,2.5,.4+.04*i,.6,0)
            if i>=4: shake(s,i*4,.55); pads(s,i*4,h.split(),.5)
        swell(s,24,.09)
    def body(s):
        for i in range(32):
            lo,h=P[i%4];b=i*4;sec=i//8;l=[.9,1,.85,1][sec]; pulse(s,b,h,.95*l,True)
            for j,d,v in((0,1.3,.65),(1.5,.8,.45),(2.5,1.2,.55)): s.n('pizz',low(lo),b+j,d,v,.8*l,0)
            kick(s,b,.8*l); shake(s,b,.9*l)
            if sec!=2: clap(s,b,.9*l)
            pads(s,b,h.split(),.8*l,hi=sec in(1,3))
        for b,m in((0,mot),(16,mot),(32,mot),(48,ans),(96,mot),(112,ans)): line(s,'vibes',b,m,vel=.5,g=.62,pan=.1)
        for b in(64,80): line(s,'vlc',b,[('E4',4),('D4',4),('C4',4),('A3',4)],vel=.5,g=.6,pan=.2)
    return render(118,6,32,intro,body,1.8,.85,-20,21)
def tailwind():     # marimba and kalimba, 126 bpm, G major
    P=[('G1','G3 D4 G4 B4'),('E2','G3 B3 E4 B4'),('C2','G3 C4 E4 G4'),('D2','A3 D4 F#4 A4')]
    pat=[0,2,3,1,2,3,1,2]
    def pick(s,b,h,l,kal,full):
        h=h.split()
        for j in range(8):
            if not full and j in(2,5,7): continue
            s.n('mar',h[pat[j]],b+j*.5,.6,(.5 if j in(0,3,6) else .32)*l,.7,-.25+.06*pat[j],.004)
            if kal and j in(0,3,6): s.n('kal',nm(h[pat[j]])+12,b+j*.5,1.2,.42*l,.34,.35,.005)
    mot=[('D5',1),('E5',1),('G5',2),(None,1),('E5',1),('D5',2),('B4',1),('D5',1),('E5',2),('D5',4)]
    ans=[('D5',1),('E5',1),('G5',2),(None,1),('A5',1),('G5',2),('E5',1),('G5',1),('E5',2),('D5',4)]
    def intro(s):
        for i in range(7):
            lo,h=P[[0,0,2,2,0,1,3][i]]; pick(s,i*4,h,.7+.05*i,i>=2,i>=2)
            if i>=3: s.hit(FD+'HDrumL_Hit_v2_rr*.wav',i*4,.14+.02*i,0,.25)
            if i>=4: s.n('pizz',low(lo),i*4,3,.5,.65,0); shake(s,i*4,.6)
            if i>=5: pads(s,i*4,h.split()[:3],.5)
        swell(s,28,.09)
    def body(s):
        for i in range(32):
            lo,h=P[i%4];b=i*4;sec=i//8;l=[.9,1,.82,1][sec]; pick(s,b,h,l,sec!=2,True)
            for j,d,v in((0,1.4,.65),(1.5,.9,.45),(3,.9,.5)): s.n('pizz',low(lo),b+j,d,v,.8*l,0)
            s.hit(FD+'HDrumL_Hit_v2_rr*.wav',b,.24*l,0,.2); s.hit(FD+'HDrumL_Hit_v2_rr*.wav',b+2.5,.15*l,0,.2); shake(s,b,l)
            for j in(1,3): s.hit(FD+'HDrumS_Hit_v2_rr*.wav',b+j,.14*l,.15,.2)
            if sec!=0: pads(s,b,h.split()[:3],.8*l,hi=sec==3)
        for b,m,i in((16,mot,'fl'),(32,mot,'fl'),(48,ans,'fl'),(96,mot,'fl'),(112,ans,'fl')): line(s,i,b,m,vel=.5,g=.42,pan=.1); line(s,'vibes',b,m,vel=.4,g=.4,pan=-.1)
        for b in(64,80): line(s,'cl',b,[('B4',4),('G4',4),('E4',4),('F#4',4)],vel=.45,g=.45,pan=-.1)
    return render(126,7,32,intro,body,1.7,.85,-20,22)
def good_legs():    # plucked strings over a steady heartbeat, 112 bpm, D major
    P=[('D2','F#3 A3 D4'),('D2','G3 B3 D4'),('B1','F#3 B3 D4'),('G1','G3 B3 E4')]
    def pluck(s,b,h,l,full):
        h=h.split()
        for j in range(8):
            if not full and j%2: continue
            q=[0,2,1,2,0,2,1,2][j]; s.n('vapi',nm(h[q])+12,b+j*.5,.5,(.55 if j%4==0 else .38)*l,.62,.3-.2*q,.004); 
            if j in(0,3,6): s.n('harp',nm(h[q])+12,b+j*.5,1.5,.38*l,.42,-.3,.005)
    mot=[('A4',3),('B4',1),('D5',4),('F#5',3),('E5',1),('D5',4)]; ans=[('A4',3),('B4',1),('D5',4),('E5',2),('F#5',2),('D5',4)]
    def intro(s):
        for i in range(6):
            lo,h=P[[0,1,0,1,2,3][i]]; pluck(s,i*4,h,.75+.05*i,i>=2)
            for j in(0,2): s.hit(BD+'BDrumNew_hit_v3_rr*.wav',i*4+j,(.14+.03*i)*(1 if j==0 else .7),0,.2)
            if i>=4: s.n('pizz',low(lo),i*4,3,.5,.65,0); pads(s,i*4,h.split(),.6); shake(s,i*4,.5)
        swell(s,24,.1)
    def body(s):
        for i in range(32):
            lo,h=P[i%4];b=i*4;sec=i//8;l=[.9,1,.82,1][sec]; pluck(s,b,h,l,True)
            for j in range(4): s.hit(BD+'BDrumNew_hit_v3_rr*.wav',b+j,(.3 if j%2==0 else .2)*l,0,.15)
            for j in range(8): s.n('pizz',low(lo),b+j*.5,.45,(.55 if j%4==0 else .36),.5*l,0,.004)
            shake(s,b,.9*l); pads(s,b,h.split(),.85*l,hi=sec in(1,3))
            if sec in(1,3): clap(s,b,.7)
            if sec in(1,3): s.n('hn',h.split()[0],b,4,.35,.22,.15)
        for b,m in((0,mot),(16,ans),(32,mot),(48,ans),(96,mot),(112,ans)): line(s,'piano',b,m,vel=.46,g=.85,pan=.1); line(s,'chime',b,m,vel=.3,g=.12,pan=-.15)
    return render(112,6,32,intro,body,2.0,.9,-20,23)
if __name__=='__main__':
    import subprocess,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    J={};fig,ax=plt.subplots(3,1,figsize=(16,10))
    for a,f in zip(ax,['roll_out','tailwind','good_legs']):
        y,i=globals()[f](); sf.write(f'out/{f}.wav',y,SR); s,e=int(round(i['start']*SR)),int(round(i['end']*SR)); m=y.mean(1)
        d=np.abs(y[s:s+SR]-y[e:e+SR]).max(); lv=lambda p,q:round(20*np.log10(np.sqrt((m[int(p*SR):int(q*SR)]**2).mean()))); X=np.abs(np.fft.rfft(m))**2;fr=np.fft.rfftfreq(len(m),1/SR);T=X.sum();g=fr>60;pc=np.bincount(np.round(12*np.log2(fr[g]/440)+69).astype(int)%12,X[g],12)/X[g].sum()
        print(f,i,'len',round(len(y)/SR,1),loud(y),'loop mismatch',round(float(d),4),'every 4s',[lv(t,t+4) for t in range(0,72,4)],'bands',[round(10*np.log10(X[(fr>=p)&(fr<q)].sum()/T)) for p,q in((30,80),(80,200),(200,500),(500,1200),(1200,3000),(3000,7000),(7000,15000))],{n:round(v,2) for n,v in zip('C C# D D# E F F# G G# A A# B'.split(),pc) if v>.02})
        a.specgram(m+1e-9,NFFT=4096,Fs=SR,noverlap=2048,vmin=-150,vmax=-50,cmap='magma');a.set_ylim(0,8000);a.set_title(f); J[f]=i
    json.dump(J,open('out/m3.json','w')); plt.tight_layout();plt.savefig('spec4.png',dpi=55)
