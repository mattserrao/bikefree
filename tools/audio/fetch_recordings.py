import sys,json,urllib.request,urllib.parse,os,time
UA={'User-Agent':'bikefree-sound-research/0.1 (personal project)'}
meta=json.load(open('raw/meta.json')) if os.path.exists('raw/meta.json') else {}
for i in sys.argv[1:]:
    if i in meta and os.path.exists(meta[i]['file']): continue
    try:
        m=json.load(urllib.request.urlopen(urllib.request.Request(f'https://archive.org/metadata/{i}',headers=UA),timeout=60))
        au=[f for f in m['files'] if f['name'].lower().endswith(('.wav','.flac','.mp3','.ogg','.aif','.aiff','.m4a'))]
        au.sort(key=lambda f:(f.get('source')!='original',-int(f.get('size',0))))
        f=au[0]; sz=int(f.get('size',0))
        if sz>90e6:
            small=[x for x in au if int(x.get('size',0))<90e6]; f=small[0] if small else f
        out=f'raw/{i}'+os.path.splitext(f['name'])[1]
        d=urllib.request.urlopen(urllib.request.Request(f'https://archive.org/download/{i}/'+urllib.parse.quote(f['name']),headers=UA),timeout=240).read()
        open(out,'wb').write(d)
        md=m['metadata']; meta[i]=dict(file=out,title=md.get('title'),creator=md.get('creator'),license=md.get('licenseurl'),desc=str(md.get('description',''))[:500])
        print(i,len(d)//1024,'KB',md.get('licenseurl'),'|',md.get('creator'))
        json.dump(meta,open('raw/meta.json','w'),indent=1,ensure_ascii=False)
    except Exception as e: print(i,'ERR',e)
    time.sleep(.7)
