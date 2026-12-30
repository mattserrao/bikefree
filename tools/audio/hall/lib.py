import numpy as np,hashlib,os,subprocess,soundfile as sf,pyworld as pw
from scipy.signal import butter,sosfiltfilt,sosfilt,fftconvolve,resample_poly
SR=48000; rng=np.random.default_rng(7)
_k=None
def tts(text,voice,speed=1.,lang=None):
  global _k
  h='cache/'+hashlib.md5(f'{text}|{voice}|{speed}|{lang}'.encode()).hexdigest()+'.wav'
  if not os.path.exists(h):
    if _k is None:
      from kokoro_onnx import Kokoro; _k=Kokoro('kokoro.onnx','voices.bin')
    a,sr=_k.create(text,voice=voice,speed=speed,lang=lang or ('en-gb' if voice[0]=='b' else 'en-us')); sf.write(h,a,sr,subtype='FLOAT')
  return sf.read(h)[0]
def trim(a,th=.03,sr=24000,pad=.01):
  e=np.convolve(np.abs(a),np.ones(240)/240,'same'); i=np.where(e>th*e.max())[0]; p=int(pad*sr); return a[max(0,i[0]-p):i[-1]+p]
_w={}
def world(a,key=None):
  if key in _w: return _w[key]
  a=a.astype(np.float64); f,t=pw.harvest(a,24000,f0_floor=60,f0_ceil=600); r=(f,pw.cheaptrick(a,f,t,24000),pw.d4c(a,f,t,24000))
  if key: _w[key]=r
  return r
def filt(x,lo=None,hi=None,o=2):
  if lo: x=sosfilt(butter(o,lo,'high',fs=SR,output='sos'),x,axis=0)
  if hi: x=sosfilt(butter(o,hi,'low',fs=SR,output='sos'),x,axis=0)
  return x
def peakeq(x,f,g,q=.8):
  from scipy.signal import lfilter
  A=10**(g/40);w=2*np.pi*f/SR;al=np.sin(w)/2/q;c=np.cos(w);b=[1+al*A,-2*c,1-al*A];a=[1+al/A,-2*c,1-al/A]
  return lfilter(np.array(b)/a[0],np.array(a)/a[0],x,axis=0)
def raw(f,a=0,b=None):
  c=['ffmpeg','-v','error','-ss',str(a)]+(['-t',str(b-a)] if b else [])+['-i','src/raw/'+f,'-ac','2','-ar','48000','-f','f32le','-']
  return np.frombuffer(subprocess.run(c,capture_output=True).stdout,np.float32).reshape(-1,2).astype(np.float64)
def rms(x): return np.sqrt((x**2).mean())
def lev(x,db): return x*10**(db/20)/rms(x)
def st(x): return x if x.ndim==2 else np.stack([x,x],1)
def add(buf,x,t,g=1,pan=0):
  i=int(t*SR); x=st(x)*g*np.array([np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)])*1.41
  if i<0: x=x[-i:]; i=0
  n=min(len(x),len(buf)-i); 
  if n>0: buf[i:i+n]+=x[:n]
def fade(x,i,o):
  x=x.copy(); n=int(i*SR); m=int(o*SR)
  if n: x[:n]*=(np.sin(np.linspace(0,np.pi/2,n))**2)[:,None] if x.ndim>1 else np.sin(np.linspace(0,np.pi/2,n))**2
  if m: x[-m:]*=(np.cos(np.linspace(0,np.pi/2,m))**2)[:,None] if x.ndim>1 else np.cos(np.linspace(0,np.pi/2,m))**2
  return x
def ir(rt=2.2,pre=.018,hi=5500,seed=1):
  r=np.random.default_rng(seed); n=int(rt*SR); t=np.arange(n)/SR; x=r.normal(size=(n,2))*np.exp(-6.9*t/rt)[:,None]
  y=filt(x,150,hi,1); d=filt(x,150,1800,1)*np.exp(-0*t)[:,None]; k=np.clip(t/.5,0,1)[:,None]; y=y*(1-k)+d*k
  y=np.vstack([np.zeros((int(pre*SR),2)),y]); return y/np.sqrt((y**2).sum(0))
IR=ir()
def verb(x,w=.35):
  x=st(x); y=np.stack([fftconvolve(x[:,c],IR[:,c]) for c in (0,1)],1); y[:len(x)]*=w; y[len(x):]*=w; y[:len(x)]+=x; return y
def limit(x,pk=.89,look=.004):
  from scipy.ndimage import minimum_filter1d,uniform_filter1d
  m=np.abs(st(x)).max(1); g=np.minimum(1,pk/np.maximum(m,1e-9)); n=int(look*SR)*2+1; g=uniform_filter1d(minimum_filter1d(g,n),n); return x*(g[:,None] if x.ndim>1 else g)
def out(name,x,db=None,br=96):
  if db is not None: x=lev(x,db)
  x=limit(x); ch=1 if x.ndim==1 else 2; os.makedirs(os.path.dirname('web/a/'+name) or '.',exist_ok=True)
  p=subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar','48000','-ac',str(ch),'-i','-','-c:a','libmp3lame','-b:a',f'{br}k',f'web/a/{name}.mp3'],input=x.astype(np.float32).tobytes()); assert p.returncode==0
  print(name,round(len(x)/SR,1),'s',round(20*np.log10(rms(x)),1),'dB')
def up(a): return resample_poly(a,2,1)
