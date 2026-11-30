# Extrae las fotos embebidas del index.html original a img/ en WebP
import re,base64,io,json,sys,os
from PIL import Image
src=sys.argv[1]; out=sys.argv[2]
s=open(src,encoding='utf-8').read()
def save(b64,path,maxw=1000):
    im=Image.open(io.BytesIO(base64.b64decode(b64))).convert('RGB')
    im.thumbnail((maxw,maxw*2))
    os.makedirs(os.path.dirname(path),exist_ok=True)
    im.save(path,'WEBP',quality=80,method=6); return im.size
SLUG={'unisex_mc':'remera-rio-unisex','mujer_mc':'remera-simon-mujer','tiras':'remera-venecia-unisex','nino':'remera-renata-nino','over':'remera-morelia-oversize','over-acid':'remera-morelia-acidwash','bcr':'buzo-aurora-unisex','bch':'buzo-felipe-unisex','conjunto':'conjunto-chaleco-bermuda','sudadera':'sudadera-sin-mangas','sudadera-acid':'sudadera-acid-wash'}
SPUN=['spun-manga-corta-unisex','spun-manga-larga-unisex','spun-manga-corta-mujer','spun-manga-larga-mujer','spun-ringer-unisex','spun-raglan-unisex','spun-manga-corta-nino','spun-manga-larga-nena','spun-manga-larga-nene']
man={}
arts=list(re.finditer(r'<article([^>]*)>(.*?)</article>',s,re.S))
k=0
for m in arts:
    idm=re.search(r'id="card-([^"]+)"',m.group(1))
    if idm: slug=SLUG[idm.group(1)]
    else: slug=SPUN[k]; k+=1
    body=m.group(2); photos=[];talles=None;colores=None;seen=set()
    for im in re.finditer(r'<img([^>]*?)src="data:image/\w+;base64,([^"]+)"([^>]*)>',body):
        attrs=im.group(1)+im.group(3); b=im.group(2); h=hash(b)
        pre=body[max(0,im.start()-200):im.start()]
        if 'data-idx="99"' in pre[-120:] or 'Tabla de talles' in attrs:
            if not talles: talles=save(b,f'{out}/img/productos/{slug}/talles.webp',1000) and f'img/productos/{slug}/talles.webp'
            continue
        if 'color-sheet' in pre[-200:] or 'Colores ' in attrs:
            if not colores: colores=save(b,f'{out}/img/productos/{slug}/colores.webp',1200) and f'img/productos/{slug}/colores.webp'
            continue
        if h in seen: continue
        seen.add(h); n=len(photos)+1
        save(b,f'{out}/img/productos/{slug}/{n:02d}.webp',900); photos.append(f'img/productos/{slug}/{n:02d}.webp')
    man[slug]=dict(photos=photos,talles=talles,colores=colores)
# opiniones
n=0;seen=set()
for im in re.finditer(r'<img([^>]*?)src="data:image/\w+;base64,([^"]+)"([^>]*)>',s):
    if 'Opini' not in im.group(1)+im.group(3): continue
    h=hash(im.group(2))
    if h in seen: continue
    seen.add(h); n+=1; save(im.group(2),f'{out}/img/opiniones/opinion-{n:02d}.webp',600)
man['_opiniones']=n
json.dump(man,open(f'{out}/_build/fotos.json','w'),ensure_ascii=False,indent=1)
for k2,v in man.items(): print(k2, v if isinstance(v,int) else (len(v['photos']),bool(v['talles']),bool(v['colores'])))
