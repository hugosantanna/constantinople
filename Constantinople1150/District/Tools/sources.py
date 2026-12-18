"""Local Poly Haven asset selection. The model never connects to the network.
Poly Haven materials, CC0, https://polyhaven.com/license
Metadata via https://api.polyhaven.com with a project-specific user agent.
"""
from pathlib import Path
import requests, hashlib, json, sys, time, threading
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
ROOT=Path(__file__).resolve().parent.parent
HERE=ROOT/'Art'/'PublicDomain'
NOTES=ROOT/'Notes'
USERAGENT='HagiaSophia-District/1.0 (local educational historical art project, Windows)'
headers={'User-Agent':USERAGENT}
def load(url,local,md5=None):
    if local.exists():
        if not md5 or hashlib.md5(local.read_bytes()).hexdigest()==md5:return local
    err='no download'
    for i in range(3):
        try:
            r=requests.get(url,headers=headers,timeout=50)
            r.raise_for_status()
            if md5 and hashlib.md5(r.content).hexdigest()!=md5:raise ValueError('MD5 mismatch for '+url)
            local.parent.mkdir(parents=True,exist_ok=True)
            tmp=local.with_suffix(local.suffix+'.part')
            tmp.write_bytes(r.content)
            tmp.replace(local);return local
        except Exception as e:err=str(e);time.sleep(1+i)
    raise IOError(err)
def meta(name):
    for kind in ('textures','models'):
        f=load('https://api.polyhaven.com/assets?type='+kind,NOTES/('polyhaven-'+kind+'.json'))
        a=json.loads(f.read_text(encoding='utf8'))
        if name in a:
            m=a[name]
            return {'source':'https://polyhaven.com/a/'+name,'license':'CC0 1.0','licenseURL':'https://polyhaven.com/license',
             'authors':m['authors'],'dimensionsMM':m.get('dimensions'),'asset':name,'type':kind}
    raise ValueError(name)
def saveinfo(name):
    sub=HERE/name
    sub.mkdir(exist_ok=True)
    info=meta(name)
    (sub/'source.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf8')
    return json.loads(load('https://api.polyhaven.com/files/'+name,sub/'files.json').read_text(encoding='utf8'))
def fetch(token):
    name,_,size=token.partition(':');size=size or '2k'
    data=saveinfo(name)
    dest=HERE/name
    if 'fbx' in data or ('Alpha' in data and 'gltf' in data) or meta(name)['type']=='models':
        model=data['gltf'][size]['gltf']
        for file,t in model.get('include',{}).items():
            path=(dest/file).resolve();assert path.is_relative_to(dest.resolve())
            load(t['url'],path,t['md5'])
        load(model['url'],dest/(name+'.gltf'),model['md5'])
        controls=data.get('Alpha',data.get('opacity',data.get('leaves_alpha',{})))
        if size in controls:
            item=controls[size]
            image=item.get('png',item.get('jpg'))
            if image:load(image['url'],dest/('alpha.'+image['url'].split('.')[-1]),image['md5'])
    else:
        for kind in ['Diffuse','nor_dx','arm','Displacement']:
            if kind not in data:continue
            f=data[kind].get(size,data[kind].get('1k'))
            if not f:continue
            tag='jpg' if 'jpg' in f else 'png' if 'png' in f else None
            if not tag:continue
            piece=f[tag]
            load(piece['url'],dest/(name+'_'+kind+'_'+size+'.'+tag),piece['md5'])
    print(name,'ready',flush=True)
def preview(name):
    return load('https://cdn.polyhaven.com/asset_img/thumbs/'+name+'.png?width=160&height=160',ROOT/'Checks'/'Selection'/(name+'.png'))
def select(names,slug):
    cols=7
    out=Image.new('RGB',(cols*168,184*((len(names)+cols-1)//cols)),(236,232,220))
    draw=ImageDraw.Draw(out)
    with ThreadPoolExecutor(4) as pool:
        for i,f in enumerate(pool.map(preview,names)):
            im=Image.open(f);im.thumbnail((160,160))
            x=i%cols*168;y=i//cols*184
            out.paste(im,(x+4,y+2),im.getchannel('A') if 'A' in im.getbands() else None)
            draw.text((x+6,y+166),names[i],fill='#251809',font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',11))
    out.save(ROOT/'Checks'/(slug+'.jpg'),quality=93)
if __name__=='__main__':
    if sys.argv[1]=='look':select(sys.argv[3:],sys.argv[2])
    else:
        with ThreadPoolExecutor(3) as ex:list(ex.map(fetch,sys.argv[1:]))
