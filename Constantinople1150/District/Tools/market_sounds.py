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


def sounds():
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

if __name__=='__main__':sounds()
