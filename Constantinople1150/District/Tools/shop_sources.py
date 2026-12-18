"""CC0 references for incised serving vessels, The Metropolitan Museum of Art."""
from cloth_sources import download,Path,sha256,json
import time,requests
DB=Path(__file__).resolve().parents[1]/'Art'/'Reference'/'Vessels'
DB.mkdir(exist_ok=True)
def collect():
    out=[]
    for n in (466117,465951,466278):
        key=str(n)
        url='https://collectionapi.metmuseum.org/public/collection/v1/objects/'+key
        rec=json.loads(download(url,DB/(key+'.json')))
        if not rec['isPublicDomain'] or not rec['primaryImage']:raise ValueError(rec['title'])
        images=[]
        for i,src in enumerate([rec['primaryImage'],*rec['additionalImages']][:3]):
            file=key+'_'+str(i)+'.jpg'
            try:data=download(src,DB/file)
            except requests.RequestException:
                if i:continue
                src=rec['primaryImageSmall'];data=download(src,DB/file)
            assert data.startswith(b'\xff\xd8')
            images.append(dict(url=src,image=file,sha256=sha256(data).hexdigest()))
        print(key,rec['title'],rec['dimensions'],len(images),flush=True)
        out.append(dict(images=images,number=rec['accessionNumber'],record=rec['objectURL'],name=rec['title'],date=rec['objectDate'],credit=rec['creditLine'],license='CC0',rights='https://www.metmuseum.org/about-the-met/policies-and-documents/open-access'))
    (DB/'manifest.txt').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf-8')
if __name__=='__main__':collect()
