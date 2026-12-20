"""Offline sampler: CC0 sampled instruments (VCSL, VSCO 2 CE) -> music. No synthesis: every note is a recording."""
import glob,re,os,functools,numpy as np,soundfile as sf
from scipy.signal import fftconvolve,butter,sosfilt,resample_poly
SR=44100; V='src/vcsl/';S='src/vsco/'
N={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def nm(s):
    m=re.match(r'([A-G])([#b]?)(-?\d)$',s);return N[m[1]]+{'#':1,'b':-1,'':0}[m[2]]+12*(int(m[3])+1)
Z='Chordophones/Zithers/';I='Idiophones/Struck Idiophones/'
# name: dir, filter, octave offset, velocity regex, kind(p=percussive s=sustained), attack s, release s, reverb send
INS={
 'piano':(V+Z+'Grand Piano, Steinway B','NoSus_Close',0,r'_vl(\d)','p',0,.35,.22),
 'harp':(V+'Chordophones/Composite Chordophones/Concert Harp','',0,r'_(mf|f)\d?','p',0,1.2,.35),
 'vibes':(V+I+'Vibraphone','soft',12,r'_v(\d)','p',0,.9,.4),
 'mar':(V+I+'Marimba','',12,r'_(soft|med|loud)_','p',0,.5,.25),
 'kal':(V+'Idiophones/Plucked Idiophones/Kalimba, Kenya','',12,r'_vl(\d)','p',0,.5,.3),
 'glock':(V+I+'Glockenspiel','soft',12,r'_(soft)_','p',0,1.2,.4),
 'chime':(V+I+'Hand Chimes','',12,r'(sus)','p',0,1.5,.4),
 'vln':(S+'Strings/Violin Section/susVib','',12,r'_v(\d)','s',.22,.55,.4),
 'vla':(S+'Strings/Viola Section/susvib','',12,r'_v(\d)','s',.22,.55,.4),
 'vlc':(S+'Strings/Cello Section/susvib','',12,r'_v(\d)','s',.16,.5,.38),
 'cbs':(S+'Strings/Solo Contrabass/SusVib','',12,r'_v(\d)','s',.15,.5,.25),
 'pizz':(S+'Strings/Solo Contrabass/Pizz','',12,r'_v(\d)','p',0,.35,.15),
 'vapi':(S+'Strings/Viola Section/pizz','',12,r'_v(\d)','p',0,.3,.35),
 'vspi':(S+'Strings/Violin Section/Spic','',12,r'_v(\d)','p',0,.2,.35),
 'cspi':(S+'Strings/Cello Section/spic','',12,r'_v(\d)','p',0,.2,.3),
 'hn':(S+'Brass/F Horn/sus','',12,r'_v(\d)','s',.07,.45,.45),
 'tpt':(S+'Brass/Trumpet/susvib','',12,r'_v(\d)','s',.03,.3,.45),
 'fl':(S+'Woodwinds/Flute/susvib','',12,r'_v(\d)','s',.06,.3,.4),
 'cl':(S+'Woodwinds/Clarinet/susLong','',12,r'_v(\d)','s',.08,.3,.4),
}
@functools.lru_cache(None)
def zone(ins):
    d,flt,off,vre,*_=INS[ins]; z={}
    for f in sorted(glob.glob(d+'/**/*.wav',recursive=True)):
        b=os.path.basename(f); m=re.search(r'_([A-G]#?\d)_',b); v=re.search(vre,b)
        if not m or (flt and flt not in f): continue
        if 'G#6' in b and ins=='glock' : continue
        if ins=='glock' and 'C7' in b: continue
        if ins=='hn' and 'A2' in b: pass
        z.setdefault(nm(m[1])+off,{}).setdefault(v[1] if v else '1',[]).append(f)
    return z
@functools.lru_cache(2000)
def load(f):
    x,r=sf.read(f,dtype='float32',always_2d=True)
    if x.shape[1]==1: x=np.repeat(x,2,1)
    x=x[:,:2]
    if r!=SR: x=resample_poly(x,SR//300,r//300,axis=0).astype(np.float32)
    e=np.abs(x).max(1); on=int(np.argmax(e>.03*e.max())); x=x[max(0,on-60):]
    n=min(len(x),int(1.2*SR)); rms=np.sqrt((x[:n]**2).mean())+1e-6
    if 'cresc' in f: rms=max(np.sqrt((x[i:i+13000]**2).mean()) for i in range(0,max(1,len(x)-13000),6000))+1e-6
    return x*(.1/rms)
@functools.lru_cache(None)
def cents(f,k):
    # how far the recorded note sits from concert pitch (the kalimba is tuned by ear): corrected when played
    x=load(f).mean(1)[3000:47100]; n=1<<17; X=np.abs(np.fft.rfft(x*np.hanning(len(x)),n)); hz=SR/n; cs=np.arange(-60,61,3)
    def e(c):
        q=440*2**((k-69+c/100)/12); return sum(X[int(q*h/hz)-1:int(q*h/hz)+3].max()/h**.3 for h in(1,2,3) if q*h<9000)
    v=[e(c) for c in cs]; b=int(cs[int(np.argmax(v))]); return b if abs(b)<58 else 0
LV={'pp':0,'p':1,'soft':1,'mf':2,'med':2,'f':3,'loud':3}
rr={}
def grab(ins,midi,vel):
    z=zone(ins); k=min(z,key=lambda q:(abs(q-midi),q<midi)); ls=sorted(z[k],key=lambda s:LV.get(s,ord(s[0])))
    l=ls[min(len(ls)-1,int(vel*len(ls)))]; fs=z[k][l]; i=rr[ins]=rr.get(ins,0)+1
    f=fs[i%len(fs)]; return load(f),2**((midi-k-(cents(f,k)/100 if ins in('kal','pizz','vapi','harp') else 0))/12)
def pitched(x,ratio,n):
    p=np.arange(n)*ratio; p=p[p<len(x)-3]; i=p.astype(int); f=(p-i)[:,None].astype(np.float32); i=np.maximum(i,1)
    a,b,c,d=x[i-1],x[i],x[i+1],x[i+2]   # 4-point Hermite
    return ((.5*(d-a)+1.5*(b-c))*f+(a-2.5*b+2*c-.5*d))*f*f+.5*(c-a)*f+b
class Song:
    def __init__(s,bpm,beats,seed=1,tail=7):
        s.b=60/bpm; s.L=int(round(beats*s.b*SR)); s.T=int(tail*SR); s.dry=np.zeros((s.L+s.T,2),np.float32); s.wet=s.dry.copy(); s.r=np.random.default_rng(seed)
    def add(s,y,t,g,pan,send):
        i=int(t*SR); 
        if i<0: i+=s.L
        if i>=len(s.dry): return
        y=y[:len(s.dry)-i]; l,r=np.cos((pan+1)*np.pi/4)*1.414,np.sin((pan+1)*np.pi/4)*1.414
        y=y*np.array([l,r],np.float32)*g; s.dry[i:i+len(y)]+=y; s.wet[i:i+len(y)]+=y*send
    def n(s,ins,note,beat,dur,vel=.6,g=1,pan=0,hum=.007):
        midi=nm(note) if isinstance(note,str) else note; d,_,_,_,kind,att,rel,send=INS[ins]
        vel=float(np.clip(vel*(1+s.r.normal(0,.05)),.02,.999)); x,ra=grab(ins,midi,vel)
        ln=int((dur*s.b+rel*(3 if kind=='p' else 1.6))*SR); y=pitched(x,ra,ln).copy(); m=len(y)
        h=int(dur*s.b*SR); t=np.arange(m)
        if kind=='s':
            a=int(att*SR); y[:min(a,m)]*=np.sin(np.linspace(0,np.pi/2,a))[:min(a,m),None]**1.3
        if m>h: y[h:]*=np.exp(-(t[h:]-h)/(rel*SR*.45))[:,None]
        e=min(800,m); y[-e:]*=np.linspace(1,0,e)[:,None]
        s.add(y,beat*s.b+s.r.normal(0,hum)-(att*.45 if kind=='s' else 0),g*vel**1.35,pan,send)
    def hit(s,path,beat,g=1,pan=0,send=.2,ln=None,hum=.005):
        fs=sorted(glob.glob(path)); assert fs,path
        x=load(fs[s.r.integers(len(fs))]); x=x[:int(ln*SR)].copy() if ln else x.copy(); e=min(len(x),3000); x[-e:]*=np.linspace(1,0,e)[:,None]
        s.add(x,beat*s.b+s.r.normal(0,hum),g,pan,send)
    def mix(s,rev=2.6,wet=1.,loop=True,lufs=-18):
        n=int(rev*1.5*SR); r=np.random.default_rng(9); t=np.arange(n)/SR; ir=np.zeros((n+900,2))
        for lo,hi,k in((120,700,1.),(700,3000,.8),(3000,9000,.38)):   # a hall: the highs die first
            ir[900:]+=sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),r.normal(size=(n,2)),axis=0)*np.exp(-6.9*t/(rev*k))[:,None]*(1-np.exp(-t/.012))[:,None]
        ir/=np.sqrt((ir**2).sum(0)); w=np.stack([fftconvolve(s.wet[:,c],ir[:,c]) for c in(0,1)],1)[:len(s.wet)]
        y=s.dry+w*wet
        if loop: z=y[:s.L].copy(); z[:s.T]+=y[s.L:s.L+s.T]; y=z   # the last bar's ring carries over the first: a seamless loop
        yy=np.concatenate([y[-SR:],y]) if loop else y
        yy=sosfilt(butter(2,32,'high',fs=SR,output='sos'),yy,axis=0); y=yy[SR:] if loop else yy
        if len(yy)>30*SR: hi=sosfilt(butter(1,2600,'high',fs=SR,output='sos'),yy,axis=0); yy=yy+.45*hi; y=yy[SR:] if loop else yy   # presence
        return master(y,lufs)
def loud(y):
    import os, subprocess, tempfile; wav=os.path.join(tempfile.mkdtemp(),'l.wav'); sf.write(wav,y,SR,subtype='FLOAT')
    o=subprocess.run(['ffmpeg','-hide_banner','-i',wav,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS',o)[-1])
def limit(y,c=.84):
    from scipy.ndimage import minimum_filter1d,uniform_filter1d
    p=np.abs(y).max(1); g=np.minimum(1,c/np.maximum(p,1e-9)); w=int(.006*SR)
    return y*uniform_filter1d(minimum_filter1d(g,w*2+1,mode='wrap'),w,mode='wrap')[:,None]
def master(y,lufs):
    if lufs is not None:
        for _ in range(2): y=y*10**((lufs-loud(y)[0])/20)
    return limit(y).astype(np.float32)
