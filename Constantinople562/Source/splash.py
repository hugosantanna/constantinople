"""Synthesize a seamless four-second curtain of water and resonating bubbles."""
from pathlib import Path
import numpy as np
from scipy.io import wavfile
out=Path(__file__).resolve().parent
rng=np.random.default_rng(562)
sr=48000;N=sr*4
f=np.fft.rfftfreq(N,1/sr)
def noise(low,high):
    band=np.minimum(1,(f/low)**2)*np.minimum(1,(high/np.maximum(1,f))**2.5)
    a=np.fft.irfft(np.fft.rfft(rng.normal(size=N))*band)
    return a/a.std()
def splash():
    a=.17*noise(160,680)+.145*noise(850,2050)+.093*noise(2500,6500)+.048*noise(5000,10000)
    a*=1+.06*noise(2,10)
    for i in range(3610):
        pitch=180*2**rng.uniform(.4,4.88)
        duration=rng.uniform(.002,.019)*(900/pitch)**.42
        t=np.arange(int(duration*sr*6))/sr
        env=np.exp(-t/duration)*(1-np.exp(-t*.9/.00047))
        p=t*pitch*(1+.039*t/duration)
        y=env*(np.sin(2*np.pi*p)+.1*np.sin(4*np.pi*p))
        a[(rng.integers(N)+np.arange(len(t)))%N]+=y*rng.uniform(.04,.43)
    for delay,gain in [(.027,.17),(.081,.092),(.145,.052)]:a+=gain*np.roll(a,int(sr*delay))
    return a
mono=splash();stereo=np.stack([.73*mono+.68*splash(),.73*mono+.68*splash()],axis=1)
for k,x in [('PhialeCascade',mono),('PhialeStereo',stereo)]:
    wavfile.write(out/(k+'.wav'),sr,(30000*np.tanh(x*.51)).astype('<i2'))
