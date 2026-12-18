"""CC0 textile references from the Cleveland Museum of Art."""
from pathlib import Path
from hashlib import sha256
import requests, json,sys
DB=Path(__file__).resolve().parents[1]/'Art'/'Reference'/'Silk'
DB.mkdir(exist_ok=True)
def download(url,p):
    if p.exists():return p.read_bytes()
    r=requests.get(url,timeout=53);r.raise_for_status()
    p.write_bytes(r.content)
    return r.content
def cloth():
    out=[]
    for key in ('1974.99','1950.2','1977.17'):
        url='https://openaccess-api.clevelandart.org/api/artworks/'+key
        info=json.loads(download(url,DB/(key+'.json')))['data']
        assert info['share_license_status']=='CC0'
        rec=info['images']['print']
        dest=DB/(key+'.jpg')
        data=download(rec['url'],dest)
        assert data.startswith(b'\xff\xd8')
        print(key,rec['width'],rec['height'],info['measurements'])
        out.append(dict(source=rec['url'],image=dest.name,record='https://www.clevelandart.org/art/'+key,name=info['title'],date=info['creation_date'],credit=info['creditline'],license='CC0',sha256=sha256(data).hexdigest()))
    (DB/'manifest.txt').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf-8')
if __name__=='__main__':cloth()
