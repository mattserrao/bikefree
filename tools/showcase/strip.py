# A route in the engine at a glance: python3 tools/showcase/strip.py <route> 12 [from to | m,m,m,...] -> strips/K_<route>.jpg in the temp folder (metres written on each view)
import subprocess,sys,json,os,tempfile
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));T=os.path.join(tempfile.gettempdir(),'strips');os.makedirs(T,exist_ok=True)
from PIL import Image,ImageDraw
i,n=sys.argv[1],int(sys.argv[2]);x=[q for q in json.load(open(ROOT+'/routes/parks/index.json')) if q['id']==i][0];L=x['km']*1000
if len(sys.argv)>3 and ',' in sys.argv[3]: P=[int(float(q)) for q in sys.argv[3].split(',')]
else:
    a=float(sys.argv[3]) if len(sys.argv)>3 else 40;b=float(sys.argv[4]) if len(sys.argv)>4 else L-60
    P=[int(a+(b-a)*k/(n-1)) for k in range(n)]
r=subprocess.run(['node','tools/showcase/rshoot.mjs',i,*[f'{T}/k_{i}_{k}.jpg:s={p}' for k,p in enumerate(P)],'--size','640x360'],cwd=ROOT,capture_output=True,text=True,timeout=3000)
print('\n'.join(l[:400] for l in r.stdout.split('\n') if 'rror' in l or '[page]' in l)[:1500])
c=3 if len(P)>8 else 2;W=1980//c if c==3 else 800;W=560 if c==3 else 800;H=W*9//16;o=Image.new('RGB',(W*c,H*((len(P)+c-1)//c)))
for k,p in enumerate(P):
    try:im=Image.open(f'{T}/k_{i}_{k}.jpg').resize((W,H),Image.LANCZOS)
    except Exception as e:print(p,e);continue
    o.paste(im,(W*(k%c),H*(k//c)));ImageDraw.Draw(o).text((W*(k%c)+6,H*(k//c)+4),str(p),fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0))
o.save(f'{T}/K_{i}.jpg',quality=88)
