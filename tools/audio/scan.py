import onnxruntime as ort,numpy as np,csv,glob,json,sys,os
from scipy.io import wavfile
from scipy.signal import resample_poly
s=ort.InferenceSession('yam/y.onnx');inp=s.get_inputs()[0];print(inp.name,inp.shape,[o.shape for o in s.get_outputs()])
names=[r['display_name'] for r in csv.DictReader(open('yam/map.csv'))]
meta=json.load(open('raw/meta.json'));res={}
files=sys.argv[1:] or sorted(glob.glob('wav/*.wav'))
for f in files:
    b=os.path.basename(f)[:-4]
    r,x=wavfile.read(f);x=x.astype(np.float32)/32768;m=x.mean(1)
    y=resample_poly(m,160,441).astype(np.float32); y=y/(np.abs(y).max()+1e-6)*.8
    sc=None
    for o in s.run(None,{inp.name:y}): 
        if o.ndim==2 and o.shape[1]==521: sc=o
    n=len(m)//r; e=20*np.log10(np.sqrt((m[:n*r].reshape(n,r)**2).mean(1))+1e-6)
    S=np.abs(np.fft.rfft(m[:(len(m)//4096)*4096].reshape(-1,4096)*np.hanning(4096),axis=1)).mean(0);S=20*np.log10(S+1e-9);hz=np.arange(len(S))*r/4096
    top=S[(hz>300)&(hz<3000)].mean();bw=hz[np.where(S>top-45)[0].max()]
    lr=np.corrcoef(x[::7,0],x[::7,1])[0,1] if x[:,1].std()>0 and x[:,0].std()>0 else 1
    clip=(np.abs(x)>.998).mean()*1e5; low=10*np.log10((10**(S[(hz>10)&(hz<90)]/10)).sum()/(10**(S[(hz>200)&(hz<8000)]/10)).sum())
    mean=sc.mean(0);t=mean.argsort()[::-1][:8]
    res[b]=dict(sc=sc)
    np.save(f'yam/{b}.npy',sc)
    print(f"{b} {n}s med{np.median(e):.0f} p5-95 {np.percentile(e,5):.0f}..{np.percentile(e,95):.0f} bw{bw/1000:.0f}k LRcorr{lr:.2f} clip{clip:.1f} rumble{low:.0f} | {meta[b]['title'].split(' - ',1)[-1][:38]} | "+', '.join(f'{names[i]} {mean[i]:.2f}' for i in t))
