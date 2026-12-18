"""Read only the approved CC0 skin finishes used for visible heads and hands."""
from human_sources import *
import io,zipfile
class Section(io.RawIOBase):
    def __init__(self,name):
        self.path='https://files.makehumancommunity.org/asset_packs/'+name+'/'+name+'_cc0.zip'
        self.at=0
        self.http=requests.Session()
        reply=self.http.get(self.path,headers={'Range':'bytes=-64'},timeout=30)
        assert reply.status_code==206
        self.size=int(reply.headers['Content-Range'].split('/')[-1])
        self.base=max(0,self.size-1048576);self.cache=self.range(self.base,self.size)
    def range(self,p,q):
        data=self.http.get(self.path,headers={'Range':'bytes=%d-%d'%(p,q-1)},timeout=53)
        assert data.status_code==206 and len(data.content)==q-p
        return data.content
    def tell(self):return self.at
    def seek(self,k,how=0):
        self.at=(0 if not how else self.at if how==1 else self.size)+k
        return self.at
    def seekable(self):return True
    def read(self,size=-1):
        p=self.at
        q=self.at=min(self.size,p+size) if size>=0 else self.size
        if p>=q:return b''
        if p>=self.base:return self.cache[p-self.base:q-self.base]
        return self.range(p,q)
if __name__=='__main__':
    for file in sys.argv[1:]:
        s=Section(file)
        with zipfile.ZipFile(s) as z:
            names=[f.filename for f in z.infolist() if 'skins/' in f.filename and f.filename.lower().endswith(('.png','.jpg'))]
            print(file,len(names))
            print(' '.join(a.split('/')[-1] for a in names[:42]))

def acquire():
    # Only head, ear, neck and visible hands from the adult system styles
    # go into the project. Never retain a body map in the content tree.
    from figure import Human
    from transfer import writeimage
    import cv2
    cv2.setNumThreads(1)
    choice=['young_lightskinned_male_diffuse','young_lightskinned_female_diffuse','middleage_lightskinned_male_diffuse','middleage_lightskinned_female_diffuse','old_lightskinned_male_diffuse','old_lightskinned_female_diffuse','young_darkskinned_male_diffuse','middleage_darkskinned_female_diffuse']
    record=HERE/'Portraits.json'
    saved=json.loads(record.read_text('utf8')) if record.exists() else {}
    a=Human()
    uv=a.uv[a.uvw].copy();uv[:,:,1]=1-uv[:,:,1]
    W=a.W[:,[i for i,k in enumerate(a.names) if any(part in k for part in ['head','neck','hand','middle','ring','pinky','thumb','index'])]].sum(1)
    keep=W[a.groups['body']].max(1)>.015
    S=2048
    matte=np.zeros((S,S),'u1')
    for face in np.rint(uv[keep]*S).astype('i'):cv2.fillConvexPoly(matte,face,255)
    mask=cv2.dilate(matte,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(19,19)))>0
    s=Section('makehuman_system_assets')
    with zipfile.ZipFile(s) as z:
        for i,k in enumerate(choice):
            source=next(x.filename for x in z.infolist() if x.filename.endswith('/'+k+'.png'))
            name='Portrait'+str(i)
            png=TEXTURES/(name+'_C.png')
            if name in saved and png.exists() and digest(png.read_bytes())==saved[name]['derived']:continue
            raw=z.read(source)
            if name in saved:assert saved[name]['source']==digest(raw)
            img=cv2.imdecode(np.frombuffer(raw,dtype='u1'),cv2.IMREAD_COLOR)
            sq=cv2.resize(img,(S,S),interpolation=cv2.INTER_AREA)
            sq[~mask]=np.median(sq[mask],axis=0)
            writeimage(png,cv2.cvtColor(sq,cv2.COLOR_BGR2RGB))
            saved[name]=dict(url=s.path,part=source,source=digest(raw),derived=digest(png.read_bytes()),license='CC0',licensePage='https://static.makehumancommunity.org/assets/assetpacks.html')
            emit(record,saved)
            print(name,source,img.shape,flush=True)
if __name__=='__main__' and not sys.argv[1:]:acquire()
