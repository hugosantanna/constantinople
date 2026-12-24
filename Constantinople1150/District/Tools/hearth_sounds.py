"""Dry sounds for the animated bakery. The oven's fire is one CC0 recording,
"FIRE - 2" by SamuelGremaud, with no other sound mixed in. Two quieter loops
stand beside it: the street as it comes in through the portico, and loaves
cooling on the rack. The kneading is one CC0 recording as well, "Kneading
Bread" by PrincessGrace, laid on the baker's hands. The other close-range,
individually timed cues are original synthesis.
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
def dough(at,length,low):
    # A stretch of the one recording, without what sways below `low`. The
    # filter is steep, so that it takes nothing of the thump's own depth. A
    # little more is read on either side for it.
    x=load('Dough',at-.1,length+.2).astype(np.float64)
    x=sosfiltfilt(butter(4,low,fs=sr,btype='highpass',output='sos'),x)
    a=round(.1*sr)
    return x[a:a+round(length*sr)]
def stroke(beat,when,at,length,db,low=40.,rise=.002,fall=.04):
    # Lay it on the beat, `when` ms after the game starts the file.
    a=round(when/1000.*sr)
    x=fade(dough(at,length,low),rise,fall)*10.**(db/20.)
    beat[a:a+len(x)]+=x
def kneading():
    # Somebody kneading bread dough: "Kneading Bread" by PrincessGrace, chosen
    # by ear, and nothing else. No echo, no random numbers. The chosen stretch
    # is second 35.9 to 41.2: a landing with a push in it, and later a deep
    # thump. Knead0, the baker's right hand, is built on the one, Knead1, his
    # left, on the other. In his loop the heel of the hand lands as the file
    # starts and drives the lump out until 0.41 s. From 0.5 s the lump is
    # drawn back and turned, fastest at 0.76 s, and at 0.85 to 0.93 s the hand
    # lies down flat on it. Strokes from other seconds of the recording fill
    # in where the hands move and the chosen ones are silent. Each keeps its
    # own speed and shape. Only the levels are set: in the recording the thump
    # stands far above the soft strokes, and the fire would cover those.
    for i in range(2):
        x=np.zeros(round(1.25*sr))
        if i==0:
            # The landing with the push in it, exactly as it was chosen.
            stroke(x,0,36.2135,.425,40.5,rise=.0008,fall=.03)
            # Two soft rubs, for the draw back and for the turn.
            stroke(x,480,34.765,.225,34.5,250.,.1,.1)
            stroke(x,640,6.27,.215,34.,90.,.07,.07)
            # Two soft touches that end the chosen beat, 0.12 s later than
            # there: on the turn, and on the hand that lies down.
            stroke(x,731,36.830,.095,40.5,rise=.02)
            stroke(x,851,36.950,.12,37.5,rise=.03,fall=.06)
        else:
            # The deep thump, and with it a little of a brighter thud. Then
            # the push: the short strong rub of the chosen stretch, led on by
            # a longer one.
            stroke(x,0,38.470,.25,26.5,rise=.0015,fall=.1)
            stroke(x,4,27.2275,.12,39.5,rise=.0008,fall=.05)
            stroke(x,0,40.598,.17,34.,rise=.01,fall=.05)
            stroke(x,75,26.705,.35,33.,rise=.07,fall=.1)
            # Two soft rubs again. The touch with a rub in it follows the
            # thump after 0.9 s in the chosen stretch too.
            stroke(x,480,27.68,.285,34.5,250.,.1,.12)
            stroke(x,665,20.092,.19,36.,90.,.05,.07)
            stroke(x,865,39.335,.185,36.,rise=.05,fall=.08)
        exact('Knead'+str(i),x)
def hearth():
    exact('LoopOven',oven())
    # A synthesized fire and two synthesized kneading sounds used to draw from
    # this generator first. Step over their 3109323 and 433864 draws, so that
    # every cue below keeps its own bytes.
    rng=seed('breadfire')
    rng.bit_generator.advance(3109323+433864)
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
def around(x,work):
    # Work on a loop with a second of its other end on either side, so that
    # filters and gains run on through the loop point.
    return work(np.concatenate([x[-sr:],x,x[:sr]]))[sr:-sr]
def tamed(x,limit,share,before,after):
    # Turn down what rises above the limit, each event as a whole, from just
    # before its peak until it has died away. A share of 1 holds it there.
    a=round(before*sr);b=round(after*sr);b+=(a+b)%2
    peak=maximum_filter1d(np.abs(x),a+b+1,origin=(b-a)//2)
    gain=np.minimum(1.,limit/np.maximum(peak,1.e-12))**share
    bell=np.hanning(2*a+3)[1:-1]
    return x*convolve1d(gain,bell/bell.sum(),mode='nearest')
def passband(x,lo,hi):
    x=sosfiltfilt(butter(2,lo,fs=sr,btype='highpass',output='sos'),x)
    return sosfiltfilt(butter(2,hi,fs=sr,btype='lowpass',output='sos'),x)
def loaves():
    # Loaves crackle while they cool. One recording and nothing else, "Bread
    # Crackling Cooling Fresh from Oven" by Erbsland-Music. The fan of the
    # oven behind it hums below 1.2 kHz, the ticks lie above.
    x=load('Loaves').astype(np.float64)
    x=sosfiltfilt(butter(4,1200.,fs=sr,btype='highpass',output='sos'),x)
    x=repeat(x[round(12.*sr):round(55.6*sr)],42.,1.5)
    def quiet(x):
        # Sink the recorder's hiss between the ticks by 12 dB. Keep the small
        # ticks and bring the few loud ones nearer to them, so that none of
        # them gives the loop away.
        level=np.sqrt(uniform_filter1d(x*x,round(.004*sr)))
        hiss=np.median(level)
        door=maximum_filter1d(np.clip((level/(2.2*hiss))**1.5,.25,1.),round(.006*sr))
        x=x*uniform_filter1d(door,round(.004*sr))
        return tamed(x,hiss*10.**(38./20.),.6,.003,.012)
    return unit(around(x,quiet))*.95
def portico():
    # The Mese as it sounds from inside the shop: many voices far off, soles
    # on stone, a horse that goes by. The random numbers are its own.
    rng=seed('portico')
    length=62.
    def lay(track,at,x):
        # What runs over the loop's end goes on at its beginning.
        np.add.at(track,(round(at*sr)+np.arange(len(x)))%len(track),x)
    # Two calm stretches of "Souk ambience far away with slight wind and
    # donkey" by felix.blume. A telephone, a horn and the braying lie outside
    # them. Lay them over each other in two orders and at two speeds, so that
    # no word of a modern language can be followed.
    parts=[load('Souk',start,width).astype(np.float64) for start,width in ((209.5,52.5),(291.,34.))]
    turn=np.linspace(0.,pi/2,round(2.5*sr));k=len(turn)
    voices=0.
    for first,second,speed,weight in ((0,1,105,1.),(1,0,94,.8)):
        a,b=parts[first],parts[second]
        x=np.concatenate([a[:-k],a[-k:]*np.cos(turn)+b[:k]*np.sin(turn),b[k:]])
        voices=voices+weight*normalize(repeat(resample_poly(x,100,speed),length,2.5),0.)
    voices=normalize(around(voices,lambda x:passband(x,240.,2200.)),0.)
    # A few hard clicks near the microphone.
    voices=around(voices,lambda x:tamed(x,4.4,1.,.004,.016))
    # Soles from the paving that the visitor's own steps are cut from.
    paving=load('Paving',0,19.7).astype(np.float64)
    soles=[]
    for at in (2.85,5.43,6.87,9.33,13.71,14.65,17.11,19.06):
        soles.append(unit(fade(paving[round((at-.02)*sr):round((at+.33)*sr)].copy(),.008,.12)))
    walkers=np.zeros(round(length*sr))
    for j in range(12):
        at=(j+rng.uniform(0.,.9))*length/12
        beat,pitch,far=rng.uniform(.5,.62),rng.uniform(.84,1.1),rng.uniform(.35,1.)
        count,first=int(rng.integers(11,18)),int(rng.integers(0,8))
        near=rng.uniform(.35,.65)*count
        for i in range(count):
            at+=beat*rng.uniform(.95,1.05)
            x=resample_poly(soles[(first+3*i)%8],100,round(100*pitch*rng.uniform(.96,1.04)))
            lay(walkers,at,x*far*10.**(-1.1*((i-near)/count*2.)**2)*rng.uniform(.8,1.)*(1. if i%2 else .85))
    # A horse goes by on cobblestone, "R14-26-Horse on Cobblestone" from the
    # Red Library of film sounds. Spoken slates stand before and after it.
    horse=np.zeros(round(length*sr))
    lay(horse,35.,fade(load('Hooves',2.6,15.4).astype(np.float64),.4,.8))
    x=voices
    # The same short echo of the street that the visitor's steps have.
    walkers=roomed(np.concatenate([walkers[-sr:],walkers]),'Street').mean(0)[sr:sr+len(walkers)]
    for track,weight in ((walkers,22.),(horse,17.)):
        x=x+weight*around(track,lambda v:passband(v,150.,2600.))
    x=normalize(x,-21.)
    return around(x,lambda v:tamed(v,.95,1.,.01,.05))
if __name__=='__main__':
    hearth()
    kneading()
    crust()
    exact('LoopPortico',portico())
    exact('LoopLoaves',loaves())
    measure()
