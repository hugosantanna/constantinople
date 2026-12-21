"""Check area announcements, bilingual sheets and a captured AreaRun mix.

Run from District after Tools/places.py and Tools/market_sounds.py. Pass
the inspection folder containing result.txt to check a packaged run.
"""
from pathlib import Path
from sys import argv
from PIL import Image
import numpy as np
from scipy.io import wavfile
from scipy.signal import correlate, resample_poly
from places import SITES,AREAS

art=Path(__file__).resolve().parents[1]/'Art'


def source():
    rows=len(SITES)+len(AREAS)
    names=[s[0] for s in SITES]
    assert {'Watch','Palace','Galata','Gate','Senate'}.issubset(names)
    assert len(names)==len(set(names)) and len(AREAS)==10 and rows*120<=4096
    entries=(art.parent/'Source'/'Regia'/'GuideSites.inl').read_text('utf8').splitlines()
    assert sum(line.startswith('{') for line in entries)==len(SITES)
    assert AREAS[5:8]==[('Upper gardens','Jardins do alto'),
                        ('Road to Mangana','Caminho de Mangana'),
                        ('Mangana landing','Cais de Mangana')]
    assert AREAS[8:]==[('Mangana Grove','Bosque de Mangana'), ('The crypt','A cripta')]
    for lang in ['EN','PT']:
        with Image.open(art/'Guide'/('Read'+lang+'.png')) as cards:
            assert cards.size==(3072,444*((len(SITES)+2)//3))
            assert cards.height<=4096
            for i,name in enumerate(names):
                x,y=i%3*1024,i//3*444
                a=cards.crop((x,y,x+1024,y+444)).getchannel('A')
                l,t,r,b=a.getbbox()
                assert 0<l<r<1024 and 0<t<b<444,(lang,name,l,t,r,b)
        with Image.open(art/'Guide'/('Place'+lang+'.png')) as sheet:
            assert sheet.size==(1024,rows*120)
            for j in range(rows):
                a=sheet.crop((0,j*120,1024,(j+1)*120)).getchannel('A')
                l,t,r,b=a.getbbox()
                assert 0<l<r<1024 and 0<t<b<120,(lang,j,l,t,r,b)
    sr,pcm=wavfile.read(art/'Sound'/'Discovery.wav')
    assert sr==32000 and pcm.shape==(round(sr*2.91),2)
    a=pcm.astype('f')/32768
    assert .2<np.max(abs(a))<.82
    assert np.max(abs(a[-100:]))<.0001 and np.std(a[:sr])>.09
    assert .65<np.corrcoef(a.T)[0,1]<.999
    print(rows,'labels per language. Stereo discovery chime',round(len(a)/sr,2),'s')
    return sr,np.mean(a,axis=-1)


def run(path,cue):
    record=dict(s.split('=',1) for s in (path/'result.txt').read_text('utf-8-sig').splitlines() if '=' in s)
    assert record['passed']=='1' and int(record['stops'])==8
    assert int(record['areaTitles'])==2
    times=[float(record[f'area.{i}']) for i in (len(SITES)+7,len(SITES)+5)]
    assert 2.<times[0]<2.9 and 11.<times[1]-times[0]<17.,times
    assert float(record['landmark.ManganaLanding'])==times[0]
    assert float(record['landmark.UpperGardens'])==times[1]
    if int(record['mixed'])==0:
        assert int(record['placeChimes'])==0
        print('Silent check, titles at',times)
        return
    assert int(record['placeChimes'])==2
    sr,mix=wavfile.read(path/'Room.wav')
    assert sr==48000 and mix.shape[1]==2
    mix=np.mean(mix.astype('f'),axis=1)/32768.
    note=resample_poly(cue[1],sr,cue[0])
    expected=note[:sr]
    power=np.cumsum(np.r_[0.,mix.astype(float)**2])
    scale=np.sqrt(np.maximum(1e-8,power[len(expected):]-power[:-len(expected)]))
    raw=correlate(mix,expected,'valid')
    energy=np.dot(expected,expected)
    scores=raw/(scale*np.sqrt(energy))
    amplitudes=[]
    print('First visits only',times)
    for i,start in enumerate(times,1):
        tone=float(record[f'chime.{i}'])
        assert abs(start-tone)<.08,(start,tone)
        j=round(sr*(tone-.12))
        k=j+int(np.argmax(scores[j:j+round(sr*.3)]))
        print('Cue',i,'match',round(float(scores[k]),3),'offset ms',round((k/sr-tone)*1000,1))
        assert scores[k]>.25 and abs(k/sr-tone)<.135
        # Subtract the full ringing tail at the measured gain. A one-second
        # exclusion window can mistake the fifth for a third arrival, and
        # muting a longer window would miss overlapping retriggers.
        gain=raw[k]/energy
        amplitudes.append(gain)
        segment=mix[k:k+len(note)]
        segment-=gain*note[:len(segment)]
    assert min(amplitudes)>.05 and max(amplitudes)<1.35*min(amplitudes),amplitudes
    residual=correlate(mix,expected,'valid')/energy
    print('Strongest remaining chime match relative to quieter visit',
          round(float(residual.max()/min(amplitudes)),3))
    assert residual.max()<.4*min(amplitudes),'unexpected repeat in recorded mix'


if __name__=='__main__':
    chime=source()
    for directory in argv[1:]:
        run(Path(directory),chime)
