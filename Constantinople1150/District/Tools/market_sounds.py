"""Modal impacts, fibres, dull thuds and pottery cracks for loose market
goods. Original mono synthesis at the district mix rate. The game controls
pitch, level and distance separately per impact.
"""
from acoustics import seed, times, colored, save, sr, np, pi


def strike(t, rng, modes, noise, decay):
    y=sum(a*np.sin(t*(2*pi*hz)*rng.uniform(.983,1.017))*np.exp(-t/tau)
          for hz,a,tau in modes)
    y+=colored(t,rng,noise[0],noise[1])*noise[2]*np.exp(-t/decay)
    return y*(1-np.exp(-t*8700.))


def discovery():
    """Original title cue. A soft bronze strike leaves a suspended fifth."""
    rng=seed('Gate and water / discovery 01')
    t=times(2.91)
    direct=np.zeros_like(t)
    # A low hum and unequal, slowly beating upper partials. Delay the
    # lighter answer so the soft mallet is distinct from the tail.
    for start,base,gain in ((.015,196.,1.),(.328,293.665,.481)):
        u=np.maximum(t-start,0.)
        voice=np.zeros_like(t)
        for ratio,a,decay,attack in [
                (.5,.31,.534,.031),(1.,1.,.745,.012),(1.0039,.412,.519,.024),
                (2.,.493,.557,.018),(2.018,.133,.422,.024),
                (2.995,.242,.396,.012),(4.117,.104,.203,.007),
                (5.431,.048,.18,.005),(7.78,.035,.134,.008)]:
            tone=2*pi*base*ratio*(u+.000062*(1.-np.exp(-18.*u)))
            voice+=a*np.sin(tone+rng.uniform(-.14,.14))*(1.-np.exp(-u/attack))*np.exp(-u/decay)
        voice+=colored(t,rng,450.,3570.)*.072*(1.-np.exp(-u*720.))*np.exp(-u/.032)
        direct+=gain*voice
    # A broad tail sits behind the strike without touching the world mix.
    result=[]
    for side in range(2):
        wet=np.zeros_like(t)
        for delay,gain in [(.037,.181),(.068,.119),(.113,.104),(.176,.075),(.276,.041)]:
            k=round((delay+.003*side+rng.uniform(-.004,.004))*sr)
            wet[k:]+=gain*direct[:-k]
        air=colored(t,rng,161.,1590.)*.021*np.exp(-((t-.419)/.344)**2)*(1.-np.exp(-t/.115))
        result.append((direct+wet+air)*np.clip((2.909-t)/.481,0.,1.)**2)
    save('Discovery',np.asarray(result),level=-19.4)


def sounds():
    discovery()
    recipes={
        'wood':(.38,[(136,.98,.040),(287,.43,.048),(432,.59,.031),(959,.25,.019)],(310,4250,.39),.017),
        'clay':(.41,[(456,.57,.037),(884,1,.059),(1571,.33,.046),(2266,.31,.037),(3919,.18,.024)],(420,7840,.36),.012),
        'metal':(.98,[(619,.69,.055),(1287,.63,.14),(2359,.54,.175),(3572,.38,.089),(5591,.16,.09)],(533,10851,.41),.021),
        'wicker':(.35,[(207,.98,.028),(512,.27,.017)],(300,4571,.52),.034),
        'cloth':(.39,[(74,1.,.062),(136,.45,.037)],(86,2010,.27),.053),
        'food':(.29,[(96,.97,.033),(162,.52,.026),(382,.16,.014)],(105,1930,.22),.024),
    }
    for name,(duration,modes,noise,decay) in recipes.items():
        rng=seed('wares_'+name)
        t=times(duration)
        y=strike(t,rng,modes,noise,decay)
        if name in ('wicker','cloth'):
            for _ in range(7 if name=='wicker' else 3):
                delay=rng.uniform(.007,.092)
                y+=colored(t,rng,650,6300 if name=='wicker' else 2250)*rng.uniform(.034,.134)*np.exp(-((t-delay)/.014)**2)
        save('Tap_'+name,y)
    rng=seed('ceramic rim burst')
    y=np.zeros_like(times(1.11))
    for i in range(27):
        pitch=rng.uniform(930.,3310.) if i else 413.
        delay=0. if not i else .023+(.661*rng.random()**1.56)
        dur=.31
        u=times(dur)
        bell=[(pitch,.69,.046),(pitch*1.802,.41,.032),(pitch*2.994,.26,.027)]
        tap=strike(u,rng,bell,(630,9910,.47),.029 if not i else .008)
        start=round(delay*sr)
        y[start:start+len(tap)]+=tap*(.65 if i else 1.1)*np.exp(-3.3*delay)
    save('ClayBreak',y)
    # The initial slap, cavitation and smaller drops have distinct
    # envelopes. Chaos controls the level and where the sound is heard.
    rng=seed('Mangana water impact')
    t=times(1.41)
    swell=colored(t,rng,91,751)*np.exp(-t*7.77)
    crown=colored(t,rng,1014,9741)*(.646*np.exp(-t*28.)+.34*np.exp(-((t-.118)/.128)**2))
    ripple=.395*colored(t,rng,653,4338)*np.exp(-((t-.314)/.174)**2)
    y=(swell+crown+ripple)*(1.-np.exp(-t*675.))
    for i in range(76):
        u=times(.176)
        delay=rng.uniform(.03,.28)+rng.random()**3*.847
        pitch=rng.uniform(265.,2187.)
        chirp=2*pi*pitch*(u+1.12*u*u)
        pop=np.sin(chirp)*np.exp(-u*rng.uniform(47.,208.))*(1.-np.exp(-u*3841.))
        index=round(delay*sr)
        y[index:index+len(pop)]+=.46*pop*np.exp(-2.3*delay)
    save('WaterEntry',y)

if __name__=='__main__':sounds()
