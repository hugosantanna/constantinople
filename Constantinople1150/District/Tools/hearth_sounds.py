"""Dry sounds for the animated bakery. The oven's fire is one CC0 recording,
"FIRE - 2" by SamuelGremaud, with no other sound mixed in. The four
close-range, individually timed cues are original synthesis.
"""
from acoustics import *
from scipy.ndimage import convolve1d,maximum_filter1d
from scipy.signal import sosfiltfilt
def crust():
    # Short brittle pulses with a soft tear between them, close to the ear.
    rng=seed('breadcrust')
    t=times(.81)
    x=np.zeros_like(t)
    for at in (.044,.077,.29):
        x+=.071*colored(t,rng,206,1237)*np.exp(-((t-at)/.055)**2)
        for _ in range(31):
            u=t-(at+rng.uniform(0.,.073))
            attack=np.maximum(0.,u)
            x+=colored(t,rng,1046,7381,2)*np.exp(-attack*rng.uniform(113.,516.))*(u>0.)*rng.uniform(.026,.264)
    save('Crust',fade(x,.018,.164))
def oven():
    # One recording and nothing else, approved by ear. The steps use no random
    # numbers and have to end on the samples that SourceFiles.json records.
    # load() changes the rate first and in single precision, which gives other
    # last bits. Read the file here instead.
    path=DIR/'Crackle.mp3'
    entry=json.loads((DIR/'Crackle.json').read_text('utf8'))
    if 'creativecommons.org/publicdomain/zero/' not in entry['license']:raise ValueError('Crackle')
    assert hashlib.sha256(path.read_bytes()).hexdigest()==entry['sha256']
    x,rate=sf.read(path,always_2d=True,dtype='float32')
    assert rate==48000 and x.shape[1]==2
    # The game places the oven as a single point. Average the two channels and
    # remove the offset below 30 Hz.
    x=x.T.mean(0).astype(np.float64)
    x=sosfiltfilt(butter(2,30.,fs=rate,btype='highpass',output='sos'),x)
    # The recording fades in until 4 s and out from 29.5 s. Take the steady
    # fire from 6.8 to 27.9 s and run its last two seconds into the first two.
    x=resample_poly(x,2,3)[round(6.8*sr):round(27.9*sr)]
    x=unit(repeat(x,19.1,2.))*.95
    # Take out the rumble below 75 Hz, which would boom, then turn the fire up
    # to the loudness of the synthesized one it replaces, -20.9 LUFS. A second
    # from the other end on either side keeps the loop point continuous.
    x=np.concatenate([x[-sr:],x,x[:sr]])
    low=sosfiltfilt(butter(2,75.,fs=sr,btype='lowpass',output='sos'),x)
    x=(x-low+low*10.**(-40./20.))*10.**(18.53/20.)
    # Turn down only the pops that would pass the ceiling of .95, each one as a
    # whole, from 10 ms before its peak to 45 ms after it.
    a=round(.01*sr);b=round(.045*sr);b+=(a+b)%2
    peak=maximum_filter1d(np.abs(x),a+b+1,origin=(b-a)//2)
    gain=np.minimum(1.,.95/np.maximum(peak,1.e-9))
    bell=np.hanning(2*a+3)[1:-1]
    x=(x*convolve1d(gain,bell/bell.sum(),mode='nearest'))[sr:-sr]
    assert np.max(np.abs(x))<=.95*1.0005
    return np.clip(x,-.95,.95)
def exact(key,x):
    # save() would scale the loop again and round off its peaks. Write these
    # samples as they are, in the same format and with the same seam check.
    if abs(x[0]-x[-1])>np.percentile(abs(np.diff(x)),99.999)*1.4:raise ValueError('boundary pop '+key)
    mem=BytesIO();sf.write(mem,np.round(x*32767.).astype('<i2'),sr,subtype='PCM_16',format='WAV')
    writebytes(SOUND/(key+'.wav'),mem.getvalue())
    db=20*np.log10(np.sqrt(np.mean(x*x)))
    print(key,np.round(len(x)/sr,3),np.round(db,1),'dB FS',round(np.max(abs(x)),3),flush=True)
def hearth():
    exact('LoopOven',oven())
    # A synthesized fire used to draw from this generator first. Step over its
    # 3109323 draws, so that every cue below keeps its own bytes.
    rng=seed('breadfire')
    rng.bit_generator.advance(3109323)
    for i in range(2):
        t=times(.663)
        slap=(colored(t,rng,100,531)*.291+np.sin(2*pi*t*(106.+73.*np.exp(-32*t))))*np.exp(-31*t)
        brushing=colored(t,rng,130,1041)*np.exp(-((t-.167)/.107)**2)
        x=.17*dry_wood(t,rng,154.+i*23,.93)+slap+.064*brushing
        for j in range(7):
            x+=.027*colored(t,rng,421,2812)*np.exp(-((t-rng.uniform(.119,.302))/.019)**2)
        save('Knead'+str(i),fade(roomed(fade(x,.001),'Room').mean(0),.0009,.069))
    for i in range(2):
        t=times(.661)
        envelope=np.maximum(.0,np.sin(t*pi/.556))**1.3
        scrub=colored(t,rng,310,2921)*.116+colored(t,rng,1825,5282)*.051
        scrub*=1.+.23*np.cos((92.45-.21*i)*t)+.19*np.sin((147.+.31*i)*t)
        x=scrub*envelope+.271*dry_wood(t,rng,186.+31*i,.84)
        x+=.11*np.roll(dry_wood(t,rng,222.,.671),int(.432*sr))
        save('Peel'+str(i),fade(roomed(fade(x,.001),'Room').mean(0),.001,.053))
    t=times(.53)
    x=sum(amp*np.sin(2*pi*f*t)*np.exp(-t*l) for f,amp,l in [(2074.,.74,27),(3841.,.52,36),(5276.,.26,44),(5944.,.48,48),(9014.,.22,67)])
    x+=colored(t,rng,2600.,9500.)*.81*np.exp(-t*361.)
    save('SmallChange',fade(roomed(fade(x,.0007),'Room').mean(0),.0003,.056))
if __name__=='__main__':
    hearth()
    crust()
    measure()
