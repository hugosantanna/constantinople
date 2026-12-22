"""Typesetting sources for the walking guide and Bronze Yard. Fetch once.
The font families are provided under the SIL Open Font License v1.1.
Keep copyright and OFL notices with each unmodified original.
"""
from pathlib import Path
from hashlib import sha1,sha256
from urllib.parse import quote
import requests
root=Path(__file__).resolve().parent.parent/'Art'/'Reference'/'Fonts'
def fetch():
    for name,axes,regular,italic,license in [
        ('Commissioner','FLAR,VOLM,slnt,wght','9ea68baecf0aa88603fd9b8dc0c01fb2cd57fb69',None,'cddb71b922e4e4ff3e4409316272d526713a64c4'),
        ('CormorantGaramond','wght','d992a83ce525c330fad3a19087746bcb2dc038ee','0d914e7663b7a1429d06ec60a5c5bb026031a2ef','507d70f4565352dbfcf2dfc9b42eb092b57c0be8'),
        ('SourceSans3','wght','d259aa494fe7117141a2752a998a52c172bbd42b',None,'50ee76cf00fbfe42fb7c74a9b95c9508dec5bb8f'),
        ('SourceSerif4','opsz,wght','40bbb58cb58e893ad0470f0bb291e096c73d3554',None,'318074ec9d43c936a56ee1dae92999f4df073ce8')]:
        folder=root/name;folder.mkdir(exist_ok=True,parents=True)
        origin='https://raw.githubusercontent.com/google/fonts/main/ofl/'+name.lower()+'/'
        refs=[]
        suffix=f'[{axes}].ttf'
        for file,expected in [('OFL.txt',license),(name+suffix,regular),(name+'-Italic'+suffix,italic)]:
            if not expected:continue
            path=folder/file
            url=origin+quote(file)
            if path.is_file():buf=path.read_bytes()
            else:
                r=requests.get(url,timeout=25);r.raise_for_status()
                buf=r.content
            gitid=sha1(('blob '+str(len(buf))+'\0').encode()+buf).hexdigest()
            if gitid!=expected:raise ValueError('Unexpected version of '+file+' at '+url)
            if not path.exists():path.write_bytes(buf)
            refs.append(url+'\n'+sha256(buf).hexdigest()+'  '+file+'\n')
        (folder/'Source.txt').write_bytes('\n'.join(refs).encode('utf8'))
        print(name,(folder/'OFL.txt').read_text(encoding='utf8').splitlines()[0])
if __name__=='__main__':fetch()
