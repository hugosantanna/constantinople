"""Rights-checked CC0 public preview audio from Freesound.
Record page, media, credit and hash. No accounts or audio APIs.
"""
import requests,hashlib,soundfile as sf,json,re,html
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
DIR=Path(__file__).resolve().parents[1]/'Art'/'Reference'/'Sound'
PAGES={
    'Crowd':('SamuelGremaud',545756),
    'Paving':('Rvgerxini',462179),
    'Marble':('ragamuffin',118985),
    'Boards':('nicotep',804599),
    'Fountain':('jhumbucker',193784),
    'Trickle':('Nox_Sound',676173),
    'Sea':('suukadi',410323),
    'Gulls':('felix.blume',167129),
    'Crackle':('SamuelGremaud',459392)}
def retrieve(name):
    author,code=PAGES[name]
    url=f'https://freesound.org/people/{author}/sounds/{code}/'
    media=DIR/(name+'.mp3')
    record=DIR/(name+'.json')
    try:
        if not record.exists() or not media.exists():
            response=requests.get(url,timeout=20);response.raise_for_status()
            doc=response.text
            license=re.search('https?://creativecommons.org/publicdomain/zero/1.0/',doc)
            if not license:raise ValueError('No CC0 record')
            title=html.unescape(re.search(r'<title>(.*?)</title>',doc,re.S)[1].strip())
            src=re.search(r'https://cdn\.freesound\.org/previews/\d+/'+str(code)+r'_\d+-hq\.mp3',doc)[0]
            buf=requests.get(src,timeout=45);buf.raise_for_status()
            media.write_bytes(buf.content)
            data=sf.info(media)
            entry=dict(title=title,author=author,page=url,id=code,license=license[0],source=src,sha256=hashlib.sha256(buf.content).hexdigest(),
                       channels=data.channels,frames=data.frames,sr=data.samplerate)
            record.write_text(json.dumps(entry,indent=1,ensure_ascii=False),encoding='utf8')
        entry=json.loads(record.read_text(encoding='utf8'))
        if entry['sha256']!=hashlib.sha256(media.read_bytes()).hexdigest():raise ValueError('Audio hash mismatch')
        print(name,round(entry['frames']/entry['sr'],2),'s',entry['title'],flush=True)
        return name,entry
    except Exception as exc:
        print('Unavailable',name,exc,flush=True)
        return name,None
if __name__=='__main__':
    DIR.mkdir(exist_ok=True,parents=True)
    with ThreadPoolExecutor(2) as pool:records=dict(pool.map(retrieve,PAGES))
    (DIR/'manifest.txt').write_text('\n'.join(r['title']+'\n'+r['page']+'\n'+r['license']+'\n' for r in records.values() if r),encoding='utf8')
