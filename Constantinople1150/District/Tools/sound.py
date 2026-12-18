"""Original impulses and synthetic room tails. No third-party samples."""
import wave
from pathlib import Path
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
root=Path(__file__).resolve().parents[1]/'Art'
rng=np.random.default_rng(1150)
sr=32000
def noise(t,lo,hi):
    v=sosfilt(butter(3,[lo,hi],fs=sr,btype='band',output='sos'),rng.normal(size=t.size))
    return v/v.std()
def save(name,v):
    with wave.open(str(root/(name+'.wav')),'wb') as f:
        f.setparams((2,2,sr,0,'NONE',''))
        f.writeframes((v.T*32767/np.max(abs(v))*.82).astype('<i2').tobytes())
def room():
    t=np.arange(sr*3)/sr
    h=(noise(t,90,3000)*np.exp(-3.45*t)+.75*noise(t,80,700)*np.exp(-2.4*t))*.006
    h[:660]=0
    for at in [0.034,0.06,0.105,0.134,0.187]:
        h[int(sr*at)+rng.integers(-30,30)]+=rng.uniform(.08,.19)*np.exp(-4*at)
    h[0]=1
    return h
ir=[room(),room()]
for i in range(4):
    t=np.arange(int(sr*.39))/sr
    x=np.zeros_like(t)
    for d,k in [(0,1),(.079+.022*rng.random(),.57)]:
        u=np.maximum(t-d,0)
        env=(1-np.exp(-u*1300))*np.exp(-u*36)
        x+=k*(noise(t,80,610)*.42+np.sin(u*6.283*(158+10*i+70*np.exp(-60*u)))*.58)*env
        x+=k*noise(t,1500,6000)*.19*env*np.exp(-u*44)
    x+=noise(t,650,3300)*.035*np.exp(-((t-.12)/.048)**2)
    save('Step'+str(i+1),np.asarray([fftconvolve(x,h) for h in ir]))
t=np.arange(sr*32)/sr
swell=np.sin(np.pi*t/32)**2
air=[]
for h in ir:
    v=(noise(t,64,215)*.4+noise(t,350,1100)*.08)*(.68+.18*np.sin(t*1.4))
    for f in [110,165,220,247,330]:
        v+=.155*np.sin(2*np.pi*f*t+.29*np.sin(2*t))*np.sin(t*rng.uniform(.3,.6))
    v=fftconvolve(v,h)[:len(t)]*swell
    air.append(v+np.roll(v,len(v)//2))
save('Air',np.array(air))
