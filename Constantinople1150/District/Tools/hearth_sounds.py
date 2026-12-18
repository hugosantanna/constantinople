"""Original dry sounds for the animated bakery. All signals synthesized.
Use a continuous ember bed and four close-range, individually timed cues.
"""
from acoustics import *
def hearth():
    rng=seed('breadfire')
    t=times(18.)
    hiss=colored(t,rng,193,1603)*.051+colored(t,rng,1900,6781)*.012
    hiss+=colored(t,rng,55,308)*.114
    hiss*=.75+.125*np.sin(2.118*t+.7*np.sin(3.04*t))+.173*np.cos(3.18*t)
    for i in range(485):
        u=times(rng.uniform(.026,.144))
        d=rng.uniform(.0011,.019)
        v=colored(u,rng,511,9701,2)*.493+np.sin(u*2*pi*rng.uniform(477,3671)*(1+.061*np.exp(-441*u)))
        env=(1.-np.exp(-u*5230.))*np.exp(-u/d)
        at=int(rng.uniform(0,len(hiss)-len(v)))
        hiss[at:at+len(v)]+=v*env*rng.uniform(.09,.66)*(1.47 if i%17==0 else .619)
    save('LoopOven',repeat(hiss,17.),-22.,True)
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
    measure()
