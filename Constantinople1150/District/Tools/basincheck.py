"""Compare in-engine SeaDrop results across timesteps and graphics paths.

Pass one or more result.txt paths or their folders. The --matrix option
requires 24, 30 and 60 Hz packaged launches and a rendered water update.
Read the launch records written by PackagedTest.ps1, without using
directory labels as a substitute for the measured run configuration.
"""
from pathlib import Path
import argparse
import json
import re


def require(ok,message):
    if not ok:
        raise ValueError(message)


def recorded_splashes(folder,values):
    # Compare actual recorded samples with the two expected pitched
    # transients. A scheduled sound alone can still be attenuated to zero.
    import wave
    import numpy as np
    from scipy.signal import butter,correlate,sosfilt

    def read(path):
        with wave.open(str(path),'rb') as source:
            require(source.getsampwidth()==2,str(path))
            samples=np.frombuffer(source.readframes(source.getnframes()),dtype='<i2')
            mono=samples.reshape(-1,source.getnchannels()).mean(axis=1)
            return source.getframerate(),mono/32768.

    cue=Path(__file__).resolve().parents[1]/'Art'/'Sound'/'WaterEntry.wav'
    hz,src=read(cue)
    rate,room=read(folder/'Room.wav')
    require(hz>8000 and rate>=32000 and int(values['heardEntries'])==2,'missing water sound')
    require(np.max(abs(room))<.999,'mix clipped')
    band=butter(3,[250.,4400.],fs=rate,output='sos',btype='bandpass')
    length=int(.2*rate)
    for i in (1,2):
        time,pitch,distance=map(float,values[f'splash.{i}'].split(','))
        require(0<distance<=1547.,'out of range')
        start=int(rate*(time-.16))
        sound=sosfilt(band,room[start:start+length+int(rate*.39)])
        energy=np.cumsum(np.r_[0.,sound*sound])
        norm=np.sqrt(np.maximum(1.e-14,energy[length:]-energy[:-length]))
        scores=[]
        for ratio in np.linspace(pitch-.0004,pitch+.0004,7):
            x=sosfilt(band,np.interp(np.arange(length)*hz*ratio/rate,np.arange(len(src)),src))
            match=correlate(sound,x,'valid')/(np.linalg.norm(x)*norm)
            p=int(np.argmax(match))
            scores.append((float(match[p]),(start+p)/rate-time))
        strength,delay=max(scores)
        print(f'  splash {i} at {time:.3f} s, range {distance*.01:.2f} m, match {strength:.3f}, delay {delay*1000:.1f} ms')
        require(strength>.17 and abs(delay)<.15,'missing or delayed impact in the recorded mix')


def inspect(folder):
    if folder.is_file():
        folder=folder.parent
    path=folder/'result.txt'
    values=dict(s.split('=',1) for s in path.read_text('utf-8-sig').splitlines() if '=' in s)
    def check(ok,message):
        require(ok,f'{path} — {message}')
    def number(key):
        return float(values[key])
    check(folder.name in ('SeaFilm','SeaDrop'),'wrong inspection')
    check(values['passed']=='1',values['comment'])
    for key in ['grabs','throws','waterEntries','ripples']:
        check(number(key)==2,key)
    for key in ['smashes','sunken','clippedHeights','portraitGaps']:
        check(number(key)==0,key)
    check(number('waterSteps')>680 and number('pailWetSamples')>32,'incomplete run')
    check(number('wetCells')+number('solidCells')==398*298,'boundary cells')
    check(number('solidCells')>14000 and number('wetCells')>98000,'berth mask')
    check(number('spray')==number('landed') and number('spray')>80,'spray')
    check(.7<number('peakWaveCm')<24 and number('travelMetres')>1.1,'crest')
    check(.12<number('foam')<=1.,'aeration')
    check(abs(number('bedGapCm'))<=8. and 0<=number('claySpeedCmSec')<=6.,'grounding')
    check(1<number('pailHeaveCm')<85. and 8.<number('pailDriftCm')<400.,'adrift')
    check(1.<number('pailSpinDegSec')<360.,'bucket angular speed')
    hulls=[]
    for index in range(4):
        line=values['boat'+str(index)]
        fields=re.fullmatch(r'samples (\d+), heave ([\d.]+) cm, tilt ([\d.]+) deg, drift ([\d.]+) cm, eye error ([\d.]+) cm, peak speed ([\d.]+) cm/s, recoveries (\d+)',line)
        check(fields is not None,line)
        samples,heave,tilt,drift,line_error,speed,reset=map(float,fields.groups())
        check(samples>90 and reset==0 and .48<heave<75. and .02<tilt<18.,line)
        check(drift<74. and line_error<=.5 and 0.<speed<180.,line)
        hulls.append(heave)
    rendered=number('fieldUploads')>0
    if rendered:
        check(number('fieldUploads')>=100,'missing surface updates')
        check(number('height')>0 and number('width')>0,'missing viewport')
    if number('mixed') and 'heardEntries' in values:
        require((folder/'Room.wav').is_file(),'missing recorded mix')
        recorded_splashes(folder,values)
    launch=folder.parents[2]/(folder.name+'-launch.json')
    rate=None
    if launch.is_file():
        meta=json.loads(launch.read_text('utf-8-sig'))
        flags=meta['options']
        check(meta['exit']==0 and '-UseFixedTimeStep' in flags,'invalid launcher record')
        check(('-nullrhi' not in flags)==rendered,'renderer mismatch')
        rate=int(next(f.split('=')[1] for f in flags if f.startswith('-fps=')))
        active=int(values['boat0'].split()[1].rstrip(','))
        check(abs(number('waterSteps')-60.*active/rate)<8,
              'wave time diverged from the active boat')
    print(f'{folder.name:<8} {rate or "editor"!s:>6} {"GPU" if rendered else "CPU"}',
          'peak cm',values['peakWaveCm'],'spread m',values['travelMetres'],
          'returned',values['landed'],'boat heave cm',hulls,
          'bed gap cm',values['bedGapCm'])
    return rate,rendered,values,hulls


def run(paths,matrix=False):
    runs=[inspect(path) for path in paths]
    if matrix:
        require({24,30,60}<={r[0] for r in runs},'missing fixed steps')
        require(any(r[1] and r[0] for r in runs),'missing packaged GPU run')
        require(any(r[0] and r[2].get('heardEntries')=='2' for r in runs),'missing impact audio')
        for key in ['peakWaveCm','travelMetres','pailDriftCm']:
            results=[float(r[2][key]) for r in runs]
            require(max(results)<2.*min(results),f'{key} diverged {results}')
        for heights in zip(*(r[3] for r in runs)):
            require(max(heights)-min(heights)<6.,f'heave diverged {heights}')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paths',type=Path,nargs='+')
    parser.add_argument('--matrix',action='store_true')
    run(**vars(parser.parse_args()))
