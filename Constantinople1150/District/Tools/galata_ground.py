"""The north bank opposite Constantinople.

Only the Galata end of the old generalised shoreline is reshaped. For the
interpretation of its headland see Docs/Galata.md. Sample the original
relief directly, without flattening this whole bank to the church floor.
"""
import numpy as np
from stonework import Piece, angled, surfaces
from panorama import BUILD,SEA
from shore_plan import coast
from strait import SPAN
from galata_site import FORT,HILL,HILL_LEVEL,BYZANTINE,BEARING,BANK,SUMMIT

def soften(t):
    t=np.clip(t,0.,1.)
    return t*t*(3.-2.*t)

def lattice(xs,ys):
    x,y=np.meshgrid(xs,ys)
    i=np.arange(x.size).reshape(x.shape)[:-1,:-1].ravel()
    w=len(xs)
    f=np.vstack([i[:,None]+np.array([0,1,w]),i[:,None]+np.array([w,1,w+1])])
    return x,y,f

def inlet():
    # Meet the existing Propontis at its straight 287 m edge. UV0 drives
    # their wave normals. UV1 and a zero contact weight keep the pier's
    # foam field local to Mangana, including at the shared edge.
    x,y,f=lattice(np.r_[-6144:-4480:256.,-4480:-1920:96.,-1920:-832:16.,
                         -832:-64:64.,-64:287:96.,287.],
                  np.r_[-6144:-1920:96.,-1920:-768:16.,-768:97:96.])
    xy=np.column_stack([x.ravel(),y.ravel()])
    u,v=coast(*xy.T)
    n=len(u)
    rgba=np.full((n,4),255,'u1')
    rgba[:,3]=0
    p=Piece('GoldenHorn',cast=False,df=False,nanite=False)
    p.raw('Marmara',np.column_stack([xy,np.full(n,SEA)]),
          np.tile([0.,0.,1.],(n,1)),xy/8.,f,rgba,np.column_stack([.5+u/SPAN,v/SPAN]))
    p.save()

def terrain():
    grid=np.load(BUILD/'relief.npy')
    c,s=angled(33.5)
    ca,sa=angled(BEARING)
    def elevation(x,y):
        x,y=np.broadcast_arrays(x,y)
        a=x*c-y*s
        b=x*s+y*c
        i=np.clip((a+6144.)/8.,0.,grid.shape[1]-1.0001)
        j=np.clip((b+4672.)/8.,0.,grid.shape[0]-1.0001)
        l=i.astype('i');k=j.astype('i')
        t=i-l;w=j-k
        src=(grid[k,l]*(1-t)+grid[k,l+1]*t)*(1-w)+(grid[k+1,l]*(1-t)+grid[k+1,l+1]*t)*w
        e=a-BYZANTINE[0]
        south=b-BYZANTINE[1]
        # A crescent turning west towards the Horn and northeast towards
        # the strait, with a short filled quay under the fort itself.
        edge=np.interp(e,[-1580,-1250,-1070,-965,-887,-719,-578,-428,-337,
                          -241,-118,-67,-31,0,42,114,240,395,561,746,911,1180],
                      [-814,-506,-281,-175,-87,-24,-17,-1,15,27,21,14,6,0,
                       -13,-53,-108,-211,-381,-617,-756,-951])
        edge+=1.61*np.sin(e*.084)+3.61*np.sin(e*.023)+.781*np.sin(e*.183)
        inland=edge-south
        rise=np.interp(inland,[-251,-117,-47,-15,0,7,32,81,155,248,383,516,810,1280],
                        [-21,-17,-8,-2.4,0,1.297,2.935,5.81,11.8,21.3,36.7,49.6,61.,69.])
        rise+=(1.72*np.sin(.029*e-.006*south)+1.04*np.sin(.041*south+.015*e)
                +.308*np.sin(.086*south)*np.sin(.148*e))*soften(inland/125.)
        mask=soften((inland+203.)/101.)*soften((1280.-inland)/773.)*soften((1422.-abs(e))/549.)
        z=src+(rise-src)*mask
        r=np.hypot(x-HILL[0],y-HILL[1])
        z+=(HILL_LEVEL-z)*soften((76.-r)/56.)
        u=(x-FORT[0])*ca+(y-FORT[1])*sa
        v=(y-FORT[1])*ca-(x-FORT[0])*sa
        d=np.maximum(abs(u)-20.,v-25.)
        apron=np.interp(v,[-141.,-67.,-47.,-26.,-17.,-9.,18.,28.,44.],
                          [9.2,4.73,1.784,.904,.66,.06,-.961,-1.83,-2.91])
        apron-=np.maximum(abs(u)-19.,0.)*.049
        mask=soften((34.-d)/29.)*soften((v+113.)/51.)
        z+=mask*(apron-z)
        # Keep working water on both sides of the wharf, including the
        # three floats in front of the dark service arch.
        z-=np.maximum(0.,z+.91)*soften((v-19.)/8.)*soften((41.-abs(u))/16.)*soften((106.-v)/44.)
        g=z+SEA
        return g-soften((x+150.)/200.)*np.maximum(0.,g+.388)
    return elevation

def roads(u,v):
    """Distance in plan from the main tracks, including the tower apron.
    Colour the survey vertices so that roads cannot float above a slope.
    """
    axis=np.interp(v,[-748,-582,-476,-398,-366,-274,-221,-148,-83,-37],
                   [105,54,68,SUMMIT[0],58,14,-12,-4,14,-6])
    climb=np.maximum.reduce([abs(u-axis),-736.-v,v+31.])
    shore=np.interp(u,[-460,-239,-128,-4,63,157,262,407,627],
                    [-414,-232,-149,-77,-28,-35,6,56,57])
    quay=np.maximum.reduce([abs(v-shore),-464.-u,u-617.])
    hill=np.interp(u,[-405,-232,-118,-45,47,108,184,347],
                     [-538,-484,-452,-404,-399,-389,-370,-329])
    crossing=np.maximum.reduce([abs(v-hill),-405.-u,u-347.])
    court=np.hypot(u-SUMMIT[0],v-SUMMIT[1])-14.1
    return np.minimum(np.minimum(climb,quay),np.minimum(crossing,court))

def slopes(elevation):
    # Match the panorama's westernmost line. Only the new side is
    # subdivided more closely where the small fishing settlement stands.
    ys=np.r_[-5778:-1474:52.,-1468:-440:12.,-438:-301:6.]
    xs=np.r_[-4918:-2470:46.,-2470:-1810:13.,-1810:-1590:5.,-1590:-1230:2.,-1230:-1020:2.,
             -1020:-472:8.,-472:70:14.,72.]
    from panorama import altitude_sampler
    seam=altitude_sampler()(np.full_like(ys,72.),ys)
    yy=np.unique(np.r_[ys,-1820:-1510:5.,-1510:-1310:2.,-1310:-1020:2.,-1020:-630:6.])
    x,y,f=lattice(xs,yy)
    z=elevation(x,y)
    z[:,-1]=np.interp(yy,ys,seam)
    dy,dx=np.gradient(z,yy,xs)
    n=np.column_stack([-dx.ravel(),-dy.ravel(),np.ones(z.size)])
    n/=np.linalg.norm(n,axis=1)[:,None]
    v=np.column_stack([x.ravel(),y.ravel(),z.ravel()])
    h=v[:,2]-SEA
    f=f[h[f].max(axis=1)>-1.7]
    rng=np.random.default_rng(21860)
    # Ochre patches bleed onto the path up to the summit. Distant
    # pasture has a quieter range than trees in the middle distance.
    alpha=soften((h-1.)/6.)
    wet=soften((h+.24)/1.41)
    moss=.138*np.sin(v[:,0]*.083)*np.cos(v[:,1]*.053)
    ca,sa=angled(BANK)
    u=(v[:,0]-FORT[0])*ca+(v[:,1]-FORT[1])*sa
    q=(v[:,1]-FORT[1])*ca-(v[:,0]-FORT[0])*sa
    richness=np.sin(.057*u+.021*q)*np.sin(.026*q-.009*u)
    richness+=.52*np.cos(u*.133+q*.087)+.29*np.sin(q*.27)
    richness+=.19*np.sin(u*.493-q*.664)+.137*np.cos(q*1.003)
    patches=soften(richness*.58+.38)
    meadow=np.array([.157,.424,.263])+patches[:,None]*np.array([.403,.249,.041])
    sand=np.array([.941,.737,.549])+richness[:,None]*.072
    tint=sand+(meadow-sand)*alpha[:,None]
    tracks=1.-soften((roads(u,q)-.488+richness*.424)/4.41)
    tint+=(np.array([.977,.618,.487])-tint)*tracks[:,None]
    # Break up the tideline with scattered bare stone.
    tint*=1.-(.234*np.exp(-((h-.24)/1.8)**2))[:,None]
    tint*=(rng.uniform(.775,1.114,len(v))+moss)[:,None]*(.61+.39*wet[:,None])
    rgba=np.column_stack([np.clip(tint*255,0,255),np.full(len(v),255)]).astype('u1')
    p=Piece('Sykai',df=False,cast=False)
    # Give the closer ground a granular surface. Keep the crest beyond
    # the houses in the panorama material.
    near=(np.abs(u)<902.)&(q>-1021.)&(q<251.)
    far=~np.all(near[f],axis=1)
    p.raw('Upland',v,n,v[:,:2]/4.127,f[far],rgba)
    surfaces['SykaiMeadow']=dict(surfaces['Dust'],color=[.472,1.137,1.182])
    p.raw('SykaiMeadow',v,n,v[:,:2]/4.63,f[~far],rgba)
    p.save()
