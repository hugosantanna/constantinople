"""District-specific perspectives built from CC0 public recordings.
The nave uses original frequency-dependent stereo synthetic tails after
the decay range discussed in Icons of Sound (2017). No historical audio.
"""
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from scipy.ndimage import uniform_filter1d
from math import pi,sin,cos,gcd,exp
from sound_sources import DIR,sf,Path,json,hashlib
from functools import lru_cache
from stonework import writebytes,OUT,ART,ROOT
from io import BytesIO
SOUND=ART/'Sound'
SOUND.mkdir(exist_ok=True,parents=True)
sr=32000
mono=np.float32
def seed(key):return np.random.default_rng(int(hashlib.sha1(key.encode('utf8')).hexdigest()[:8],16))
def unit(v):return v/max(.00000001,np.max(abs(v)))
def normalize(v,db=-17):
    return v/max(.00000001,np.sqrt(np.mean(v*v)))*10.**(db/20.)
def times(duration):return np.arange(int(sr*duration))/sr
def band(x,lo,hi,order=3):
    return sosfilt(butter(order,[lo,hi],fs=sr,btype='band',output='sos'),x,axis=-1)
def colored(t,rng,lo,hi,order=3):return normalize(band(rng.normal(0.,1.,len(t)),lo,hi,order),0.)
def load(key,start=0,duration=None,both=False):
    path=DIR/(key+'.mp3')
    entry=json.loads((DIR/(key+'.json')).read_text('utf8'))
    if 'creativecommons.org/publicdomain/zero/' not in entry['license']:raise ValueError(key)
    assert hashlib.sha256(path.read_bytes()).hexdigest()==entry['sha256']
    with sf.SoundFile(path) as f:
        f.seek(round(start*f.samplerate))
        x=f.read(int(duration*f.samplerate) if duration else -1,always_2d=True,dtype='float32').T
        sample=f.samplerate
    if not both:x=x.mean(0)
    d=gcd(sr,sample)
    return resample_poly(x,sr//d,sample//d,axis=-1)
def fade(buf,n=.083,end=None):
    a=min(round(n*sr),buf.shape[-1]//2)
    b=min(round((n if end==None else end)*sr),buf.shape[-1]//2)
    buf[...,:a]*=np.sin(np.linspace(0,np.pi*.5,a))**2
    buf[...,-b:]*=np.sin(np.linspace(np.pi*.5,0,b))**2
    return buf
def repeat(x,length,blend=.617):
    # Wrap the end beyond the nominal loop time onto the beginning.
    n=round(length*sr);used=int(min(x.shape[-1]-n,round(blend*sr)))
    if used<128:raise ValueError((length,x.shape))
    y=x[...,:n].copy()
    mix=np.linspace(0.,pi/2,used)
    y[...,:used]=x[...,n:n+used]*np.cos(mix)+x[...,:used]*np.sin(mix)
    return y
def compress(x,amount=.53,span=.11):
    e=uniform_filter1d(np.mean(np.atleast_2d(x)**2,axis=0),int(sr*span))
    avg=np.mean(e)
    gain=((e+.27*avg)/avg)**(-.5*amount)
    return x*gain
def save(key,buf,level=None,loop=False):
    if not np.all(np.isfinite(buf)):raise ValueError(key)
    x=unit(buf)*.79 if level==None else np.tanh(normalize(buf,level)*1.03)
    x=np.clip(x,-.957,.957)
    mem=BytesIO();sf.write(mem,x.T,sr,subtype='PCM_16',format='WAV')
    writebytes(SOUND/(key+'.wav'),mem.getvalue())
    db=20*np.log10(np.sqrt(np.mean(x*x)))
    print(key,np.round(x.shape[-1]/sr,3),np.round(db,1),'dB FS',round(np.max(abs(x)),3),flush=True)
    if loop:
        step=np.max(abs(x[...,0]-x[...,-1]))
        if step>np.percentile(abs(np.diff(x)),99.999)*1.4:raise ValueError('boundary pop '+key)
def impulse(length,decays,gain,early,begin,key):
    # T60 exponential in each band, correlated early reflections, decorrelated
    # late sides. Approximation independent of a measured room impulse.
    result=[]
    t=times(length)
    for i in range(2):
        rng=seed(key+str(i))
        h=np.zeros_like(t)
        for lo,hi,decay,weight in decays:
            h+=colored(t,rng,lo,hi)*weight*np.exp(-t*6.90776/decay)
        h*=np.clip((t-begin)*24,0.,1.)**.82
        h=fade(h,n=.007,end=.3)
        h=h*gain/np.sqrt(np.sum(h*h))
        for at,volume in early:
            index=round((at+rng.uniform(-.0007,.0007))*sr)
            h[index]+=volume*rng.uniform(.78,1.13)
        h[0]=1.
        result.append(h)
    return np.asarray(result)
@lru_cache(maxsize=5)
def space(key):
    if key=='Vault':
        return impulse(8.7,[(90,218,9.,.34),(210,575,12.,.77),(539,1247,10.2,.88),(1240,2610,8.1,.732),
            (2640,4921,5.8,.427),(4920,8900,3.6,.198)],.216,
            [(.027,.041),(.061,.048),(.083,-.066),(.122,.092),(.153,.074),(.204,-.073),(.245,.077),(.301,.043)],.062,key)
    if key=='Stone':
        return impulse(1.78,[(119,631,1.46,.771),(600,2770,1.18,.851),(2650,6120,.87,.531)],.156,
            [(.015,.077),(.023,-.061),(.046,.047),(.058,.072),(.115,.048)],.013,key)
    if key=='Room':
        return impulse(.72,[(146,732,.673,.741),(688,2513,.47,.811),(2241,6512,.335,.331)],.101,
            [(.011,.083),(.017,-.13),(.032,.073),(.043,.061)],.007,key)
    return impulse(.53,[(158,640,.452,.81),(591,2414,.317,.852),(2377,7621,.271,.62)],.077,
        [(.012,.041),(.039,.073),(.071,-.052)],.021,key)
def roomed(x,room):
    return np.stack([fftconvolve(x,h) for h in space(room)])
def footfalls():
    data={}
    for key,at in [('Paving',[2.85,5.43,6.87,9.33,13.71,14.65,17.11,19.06]),
                   ('Marble',[1.56,2.15,3.31,3.93,4.5,5.09,5.7,6.35]),
                   ('Boards',[3.35,5.17,6.09,7.79,18.,20.85,21.78,25.34])]:
        v=load(key,0,max(at)+.58 if key!='Marble' else 7.)
        v=band(v,64.,9181.,2)
        pieces=[]
        for i,peak in enumerate(at):
            x=v[int(sr*(peak-.096)):int(sr*(peak+.341))].copy()
            # Remove the dead time leading to impact.
            env=np.abs(x)
            j=np.argmax(env>np.max(env)*.131)
            padding=round(.015*sr)
            if j>padding:x=x[j-padding:]
            t=np.arange(len(x))/sr
            x=fade(x,.011,.137)
            x=normalize(x,-20)
            x=np.tanh(x*1.25)
            pieces.append(unit(x))
        data[key]=pieces
    for i in range(8):
        # Retain the transients and surface sound of the CC0 recordings.
        # Remove the extra high-frequency noise layer on the outdoor pass.
        p=band(data['Paving'][i],93.,7540.,2)
        shoe=data['Marble'][(i+2)%8]
        b=data['Boards'][i]
        for name,sole,where in [('Road',p,'Street'),('Nave',shoe,'Vault'),
                                 ('StepStone',data['Marble'][i],'Stone'),('WoodStep',b,'Room')]:
            if name=='Road':
                # A single very faint outdoor reflection. Keep the natural
                # reverb captured with the shoe, avoid a doubled attack.
                x=np.stack([sole.copy(),sole.copy()])
                for k in (0,1):
                    offset=round((.029+.004*k)*sr)
                    x[k,offset:]+=sole[:-offset]*(.03-.011*k)
            else:x=roomed(sole,where)
            x[i%2]*=.938
            save(name+str(i),x)
    # Short monophonic steps for sparingly voiced passers-by.
    for i in range(4):
        save('OtherStep'+str(i),band(data['Paving'][i+3],95.,5033.))


def dry_wood(t,rng,pitch,body=1.):
    u=t*(1+.007*rng.normal())
    env=np.array([.031,.058,.077,.098,.041])
    modes=np.array([1.,1.711,2.58,3.93,5.673])
    v=sum(np.sin(2*pi*pitch*d*u+.02)*w*np.exp(-u/decay/body) for d,decay,w in zip(modes,env,(.31,.75,1.,.41,.28)))
    v+=.42*colored(t,rng,430,6730)*np.exp(-t/.014)
    return v*(1.-np.exp(-t*2127))
def rhythm(name,beats,width,pitch,decay,room='Street'):
    rng=seed(name)
    v=np.zeros(round(sr*width))
    t=times(.671)
    for start,amp in beats:
        at=round(start*sr)
        v[at:at+len(t)]+=amp*dry_wood(t,rng,pitch*rng.uniform(.92,1.06),decay)
    y=roomed(v,room).mean(0)
    save(name,fade(y,.01,.31))
def signals():
    rhythm('Timber',[(0.09,.9),(.422,.649),(.644,.417),(.974,.991),(1.742,.818),(2.033,.5),
        (2.314,.62),(2.712,.977),(3.371,.897),(4.174,1.)],5.1,121.7,1.464,'Stone')
    rhythm('Shuttle',[(.064,.39),(.132,.843),(.171,.449),(.538,.751),(.621,.361),
                      (1.241,.48),(1.329,.742),(1.677,.877),(1.784,.401),(1.83,.36)],2.71,246.,.621,'Room')
    rng=seed('mason')
    t=times(1.57)
    for key,pitch in [('Clink',1187.),('Chisel',802.)]:
        v=np.zeros(round(sr*4.11))
        for start,amp in [(.04,.713),(.186,.828),(.89,1.),(1.631,.841),(2.121,.729)]:
            at=round(start*sr);p=pitch*rng.uniform(.96,1.05)
            x=sum(np.sin(t*2*pi*p*d)*np.exp(-t*r)*w for d,r,w in [(1.,8,.85),(2.657,11,1.),(4.121,21,.56),(5.29,17,.222)])
            x+=colored(t,rng,550.,8000.)*np.exp(-148.*t)*2.
            x+=dry_wood(t,rng,245.,.714)*.42
            v[at:at+len(t)]+=amp*x*(1-np.exp(-t*2000.))
        save(key,fade(v,.016,.243))
def nest():
    # Original additive garden chirps with warped frequency and timing.
    for n in range(5):
        rng=seed('call'+str(n))
        x=np.zeros(round(sr*3.213));start=.078
        for j in range(rng.integers(3,7)):
            t=times(rng.uniform(.081,.203))
            at=round(sr*start)
            a=t/t[-1]
            tone=rng.uniform(2800.,4020.)*(1.29 if n==1 else .86 if n==4 else 1.)
            hz=tone*(1.+.237*np.sin(1.16*np.pi*(a-.17))-.174*a**4+.046*np.sin(23*a))+.011*tone*rng.normal(size=len(t))
            phase=np.cumsum(hz)*(2*pi/sr)
            v=np.sin(phase)+.18*np.sin(phase*2.02)+.077*colored(t,rng,3751.,7060.)
            v*=np.sin(pi*a)**1.36*rng.uniform(.386,.911)
            if at+len(v)>len(x):break
            x[at:at+len(v)]+=v
            start+=rng.uniform(.221,.366)+(.47 if j==1 else 0.)
        save('Call'+str(n),roomed(x,'Street').mean(0))
def beds():
    rng=seed('weather')
    for key,source,offset,dur,both,bottom,top,volume in [
        ('Court','Fountain',.277,12.223,False,141.,7200.,-18.8),
        ('Spout','Trickle',.131,8.921,False,223.,9031.,-18.7),
        ('Bosphorus','Sea',6.1,47.3,True,111.,3210.,-21.7),
        ('Islands','Gulls',7.66,39.61,False,580.,4230.,-23.1)]:
        x=load(source,offset,dur+1.,both)
        x=compress(band(x,bottom,top),.32)
        save('Loop'+key,repeat(x,dur),volume,True)
    # Keep the walla indistinct. Offset and pitch-shift independent sections
    # with a narrow passband to avoid foreground words in a modern language.
    x=load('Crowd',2.13,157.)
    m=[]
    for i in range(2):
        duration=33.117+3.51*i
        b=np.zeros(round(sr*duration))
        for k in range(6):
            u=band(np.roll(x,-round((k*21.132+i*14.271)*sr))[:sr*46],139.,1171.+k*71.,4)
            u=resample_poly(u,[92,103,98,112,89,113][k],100)
            b+=normalize(compress(repeat(u,duration,1.032),.574),-16.)
        m.append(b)
        save('LoopVoices'+str(i),b,-20.,True)
    for i,name in enumerate(['Breeze','Still','Evening']):
        duration=29.734+i*3.714;t=times(duration+1.2)
        shared=colored(t,rng,61.,231.)
        sides=[]
        for j in (0,1):
            high=colored(t,rng,1315.,7511.)
            gust=colored(t,rng,.041,.197,2)
            breeze=(.412*shared+colored(t,rng,96.,271.)*.314+colored(t,rng,351.,1077.)*.135+high*.058)
            air=breeze*(.704+.151*np.sin(.932*t+.34*j)+.172*np.clip(gust,-1.87,1.58))
            if i==1:
                air=.38*air+.39*colored(t,rng,65,176)+.15*colored(t,rng,250,460)
            if i==2:
                pulse=np.sin(116*t)
                chirr=np.sin(2*pi*4271.*t+.234*np.sin(t*61.))*np.maximum(pulse,0.)**2
                chirr*=np.maximum(np.sin(t*5.714)*np.sin(t*.93+.22*j),0.)
                air=.77*air+.054*chirr
            sides.append(repeat(air,duration))
        save('Loop'+name,np.stack(sides),-23.,True)
def measure():
    # Per-octave Schroeder falloff at -5 and -35 dB on the synthetic return.
    t=np.arange(space('Vault').shape[1])/sr
    with (OUT/'AcousticTest.txt').open('w',encoding='utf8') as report:
        for center in (125.,250.,500.,1000.,2000.,4000.):
            v=space('Vault').copy();v[:,0]=0.
            energy=band(v,center/np.sqrt(2),center*np.sqrt(2),4)**2
            curve=np.cumsum(np.mean(energy,0)[::-1])[::-1]
            db=10.*np.log10(curve/curve[0]+1.e-21)
            good=(db<-5.)&(db>-35.)
            T60=-60./np.polyfit(t[good],db[good],1)[0]
            print('Synthetic vault return',int(center),'Hz',round(T60,3),'s',file=report)
        for f in sorted(SOUND.glob('*.wav')):
            y,hz=sf.read(f,always_2d=True,dtype='float32')
            if not np.all(np.isfinite(y)) or np.abs(y).max()>.975:raise ValueError(f.stem)
            print(f.name,len(y)/hz,'seconds',y.shape[1],'channels',round(float(20.*np.log10(np.sqrt(np.mean(y*y)))),3),'dBFS',
                  round(float(np.max(abs(y))),5),'peak',file=report)
if __name__=='__main__':
    footfalls();signals();nest();beds();measure()
