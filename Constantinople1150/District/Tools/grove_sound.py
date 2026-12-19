"""Procedural effects for the public practice, cypress lane and burial vault."""
from pathlib import Path
import wave

import numpy as np
from scipy import signal

RATE=32000
ROOT=Path(__file__).resolve().parents[1]/'Art'/'Sound'


def make(name,duration,seed):
    rng=np.random.default_rng(seed)
    t=np.arange(round(RATE*duration))/RATE
    sound=np.zeros_like(t)

    def impulse(at,gain,tones,tail=.104,texture=3700.):
        offset=int(at*RATE)
        s=t[:max(1,min(len(t)-offset,int(tail*6*RATE)))]
        raw=rng.standard_normal(len(s))
        tap=signal.sosfilt(signal.butter(2,[87.,texture],'bandpass',fs=RATE,output='sos'),raw)
        value=tap*np.exp(-s/min(tail,.013))*.86
        for i,hz in enumerate(tones):
            value+=np.sin(hz*np.pi*2*s+rng.uniform(-.5,.5))*np.exp(-s*(1.+i*.233)/tail)/(1.+i*.7)
        sound[offset:offset+len(s)]+=gain*value*(1.-np.exp(-s/.00042))

    def air(lo,hi,scales,gain):
        # Filter circularly so no change in the noise floor marks a loop.
        f=np.fft.rfftfreq(len(t),1./RATE)
        noise=np.fft.rfft(rng.standard_normal(len(t)))
        field=np.fft.irfft(noise*np.exp(-np.square((f-(lo+hi)*.5)/(hi-lo)*1.48)),len(t))
        env=sum(np.cos(2*np.pi*step*t/duration+rng.uniform(0,6.283)) for step in scales)
        sound[:]+=gain*field/np.std(field)*(.56+.44*env/len(scales))

    if name=='GroveLatch':
        impulse(.009,.32,(187,111,652,1015),.044)
        impulse(.055,.98,(94,162,233,422),.112,2700.)
        impulse(.111,.53,(510,895,1909,1154),.073)
        impulse(.156,.25,(465,615,1913,1580),.087)
        impulse(.217,.136,(909,2107),.071)
    elif name=='GroveStaves':
        impulse(.01,.94,(389,742,1150,1340),.049,10200.)
        impulse(.014,.64,(321,653,1542),.077,8710.)
        impulse(.077,.16,(885,607,1250),.052)
    elif name=='GroveTread':
        impulse(.023,.54,(76,157,313),.093,2020.)
        impulse(.074,.27,(125,259,978),.054,1700.)
        for i in range(15):
            impulse(rng.uniform(.045,.34),.074,(rng.uniform(1071.,4090.),),.022,9718.)
    elif name=='LoopGroveVault':
        air(71,147,(2,3,6),.048)
        air(88,362,(1,5,9),.021)
        air(298,625,(1,3,12),.006)
        for a in (.837,2.109,5.922,6.153,8.712,11.44,14.037):
            s0=t[:int(RATE*.21)]
            pitch=rng.uniform(458.,1256.)
            droplet=np.sin(2.*np.pi*pitch*(s0+4.45*s0*s0))*np.exp(-s0/.024)*np.minimum(s0/.003,1.)
            j=int(a*RATE)
            sound[j:j+len(droplet)]+=droplet*rng.uniform(.14,.337)
            impulse(a,.083,(303.,1147.),.078,4910.)
        irt=t[:RATE*2]
        ir=signal.sosfilt(signal.butter(3,3601.,fs=RATE,output='sos'),rng.standard_normal(len(irt)))
        ir*=np.exp(-irt/.448)*(1.-np.exp(-irt/.029))
        response=signal.fftconvolve(sound,ir/np.linalg.norm(ir))
        sound+=.616*response[:len(t)]
        sound[:len(ir)-1]+=.616*response[len(t):]
    elif name=='LoopGroveWind':
        air(91,232,(1,3,4),.113)
        air(362,886,(1,2,7),.028)
        air(1155,3668,(2,3,4),.007)
        air(4202,12842,(3,5,11),.003)
        for k in range(89):
            where=rng.uniform(.1,duration-.61)
            impulse(where,.004,(rng.uniform(1857.,7906.),),.019,11040.)
    else:
        raise ValueError(name)
    sound-=sound.mean()
    sound*=.8/np.max(abs(sound))
    if name.startswith('Loop'):
        # Drop the seam to silence for a few samples.
        sound*=np.minimum(1.,np.minimum(t,duration-t)/.002)
    else:
        sound*=np.minimum(1.,(duration-t)/.042)
    assert np.isfinite(sound).all()
    with wave.open(str(ROOT/(name+'.wav')),'wb') as f:
        f.setparams((1,2,RATE,len(t),'NONE',''))
        f.writeframes(np.rint(sound*32767.).astype('<i2').tobytes())
    print(name,round(duration,3),'s,',round(10*np.log10(np.mean(sound**2)),2),'dBFS')


if __name__=='__main__':
    for i,(name,duration) in enumerate([('GroveLatch',.768),('GroveStaves',.577),
            ('GroveTread',.731),('LoopGroveVault',16.),('LoopGroveWind',14.)]):
        make(name,duration,1750+i)
