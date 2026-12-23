"""Wild ivy spilling over a disused wall, not a crop on a timber rack.

A shared three-dimensional woody structure carries dense folded leaves,
darker in the interior and pale on fresh tips. The root of each blade stays
fixed. Alpha weights on the free lobes follow Regia's existing vine wind.
"""
from math import sin, cos, tau

import numpy as np

from first_hill_garden_art import PREFIX, stem
from mason import Frame, blend
import stonework as sw

# Hanging lengths at unequal intervals. Narrow bare cracks leave the wall
# visible. The outer and inner groups deliberately finish at different levels.
TRAILS = (
    ((-2.14,1.08),(-1.8,1.58),(-1.49,2.25),(-1.21,3.69),(-1.,3.2),
     (-.78,2.38),(-.53,2.96),(-.17,1.29),(.12,1.94),(.39,.78),
     (.84,.58),(1.36,1.45),(1.57,1.06),(1.92,.82),(2.19,.48)),
    ((-2.17,2.03),(-1.92,2.47),(-1.58,3.38),(-1.3,2.74),(-1.08,1.26),
     (-.74,.86),(-.47,.4),(.02,.59),(.42,.32),(.74,1.87),
     (1.,2.43),(1.22,3.65),(1.53,3.09),(1.78,2.34),(2.12,2.51)),
    ((-2.18,.43),(-1.83,.27),(-1.34,1.05),(-1.03,.62),(-.71,1.03),
     (-.45,1.7),(-.26,2.29),(.14,1.88),(.32,3.05),(.55,2.88),
     (.83,3.69),(1.17,3.49),(1.37,2.38),(1.64,3.28),(1.94,1.96),(2.18,.81)),
)


def leaves(f, blades):
    """One indexed fan per five-lobed leaf, with a pale centre rib."""
    # Fold, value and wind response at each point in leaf coordinates.
    ring=np.asarray([
        (0.,.23,.11,1.21,6), (0.,0.,0.,.56,0),
        (.16,-.1,.024,.76,4),(.38,-.09,.04,.85,10),(.52,-.2,-.02,.97,13),
        (.46,.07,-.011,.92,11),(.266,.181,.038,.73,7),
        (.486,.233,.021,.89,15),(.547,.552,-.044,1.06,23),
        (.27,.504,.019,.96,18),(.177,.395,.081,.92,13),
        (.19,.664,.04,1.,24),(.079,.836,.034,1.09,28),
        (0.,1.,.074,1.13,32)],dtype='f')
    ring=np.concatenate((ring,ring[-2:1:-1]*[-1,1,1,1,1]))
    u,v,fold,tone,flex=ring.T
    roots,roll,pitch,bank,size,value=zip(*blades)
    c,s=np.cos(roll),np.sin(roll)
    a,b=np.cos(pitch),np.sin(pitch)
    span=np.column_stack((c,c*0,s))
    forward=np.column_stack((s*a,b,-c*a))
    face=np.cross(span,forward)
    across=span*np.cos(bank)[:,None]+face*np.sin(bank)[:,None]
    normal=np.cross(across,forward)
    def offset(x,y,z):
        return (x[None,:,None]*across[:,None,:]+y[None,:,None]*forward[:,None,:]
                +z[None,:,None]*normal[:,None,:])
    xyz=np.array(roots)[:,None,:]+np.array(size)[:,None,None]*offset(u,v,fold)
    normals=offset(u*.84,(v-.26)*-.56,np.ones_like(u))
    normals/=np.linalg.norm(normals,axis=-1,keepdims=True)
    rgb=np.array(value)[:,None,:]*tone[None,:,None]
    rgba=np.concatenate((rgb,np.broadcast_to(flex,rgb.shape[:2])[:,:,None]),axis=2)
    uv=np.broadcast_to(ring[:,:2],xyz.shape[:2]+(2,))
    n=len(ring)
    fan=np.asarray([(0,j,1+j%(n-1)) for j in range(1,n)])
    index=fan[None,:,:]+n*np.arange(len(blades))[:,None,None]
    f.mesh.raw('ManganaVine',xyz.reshape(-1,3),normals.reshape(-1,3),uv.reshape(-1,2),
               index.reshape(-1,3),np.clip(rgba.reshape(-1,4),0,255))


def runners(p,variant):
    r=p.rng
    blades=[]
    def blade(root,turn,size,tone,crest=False):
        if crest:
            pitch=r.uniform(1.19,2.82)
        else:
            pitch=r.uniform(-.19,.9)
        bank=r.uniform(-.799,.799)
        light=r.uniform(.64,1.1)*tone
        base=r.choice(((66,117,154),(85,131,151),(71,135,144),(120,144,159)))
        if crest or size<.093:
            base=(153,167,133)
        if r.random()<.013:
            base=(191,94,74)
        blades.append((root,turn,pitch,bank,size,[light*x for x in base]))

    def sprig(pt,lean,depth,size,density):
        x,y,z=pt
        last=pt
        for i in range(density):
            k=(i+1)/density
            x0=x+lean*k
            y0=y+depth*k
            u=x0+r.uniform(-.027,.027)
            v=y0+r.uniform(-.019,.019)
            h=z+k*(.079-.154*k)+r.uniform(-.042,.042)
            here=(max(-2.429,min(2.429,u)),min(.307,v),h)
            p.rod('Stem',last,here,.0039,n=3,end=.76)
            turn=(-1 if i%2 else 1)*r.uniform(.129,1.16)+lean
            blade(here,turn,r.uniform(.67,1.1)*size,.869+.31*k)
            if i==0 or density<=2:
                blade(here,-turn-.27,r.uniform(.79,1.04)*size,.642)
            last=here

    spine=[]
    for i in range(43):
        x=-2.289+i*.109
        y=-.103+.046*sin(x*5.71)
        z=.044+.032*cos(x*4.)
        spine.append((x,y,z))
        for s in (-1.,1.):
            blade(spine[-1],s*r.uniform(.44,1.94),r.uniform(.118,.206),1.,True)
    stem(p,spine,.034,'Bark',.9,7)
    # Rootlets wriggle down the back of the coping at intervals, including
    # both ends. Keep the main runner visible over irregular cap courses.
    for i in (1,6,13,17,24,31,37,41):
        x,y,z=spine[i]
        stem(p,[spine[i], (x+.055*cos(i),-.137,.003),
                (x+.083*sin(i),-.174,-.107)],.016,'Bark',.77,5)
    for i,(at,length) in enumerate(TRAILS[variant]):
        line=[spine[round((at+2.289)/.109)], (at,-.013,.076),
              (at+.021,.079,.056), (at,.124,-.054)]
        phase=r.uniform(0.,tau)
        curl=r.uniform(.039,.15)
        count=round(length/.126)
        for j in range(count):
            t=(j+1.)/count
            x=at+curl*(sin(phase+t*length*3.17)-sin(phase))+.079*sin(t*7.2)
            y=.123+.049*sin(phase+t*8.23)+.039*sin(t*10.3)+t*.021
            line.append((max(-2.32,min(2.32,x)),y,-length*t))
        stem(p,line,r.uniform(.011,.021),'Stem',.88,n=5)
        for j,pt in enumerate(line[1:]):
            tip=(j+1)/len(line)
            scale=r.uniform(.133,.221)*(1.-.41*tip**4)
            blade(pt,r.uniform(-1.,1.),scale,.678)
            lean=(-1 if (j+i)%2 else 1)*r.uniform(.087,.258)
            if tip<.73 or r.random()<.71:
                sprig(pt,lean,r.uniform(.057,.158),scale,r.randint(2,4))
            if j==1 or (j>=5 and j%8==i%5 and tip<.73):
                # Separate woody forks peek through the clumps.
                x,y,z=pt
                k=r.uniform(-.3,.3)
                end=max(-2.353,min(2.353,x+k))
                fork=[pt,((x+end)*.5,y+.04,z-.128),(end,y+.052,z-.324),
                      (end+.031,y+.092,z-r.uniform(.419,.714))]
                stem(p,fork,.008,'Stem',.76,n=4)
                for point in fork[1:]:
                    sprig(point,-.37*lean,.078,scale*.77,2)
    leaves(p,blades)


def mass(variant):
    if variant not in range(len(TRAILS)):
        raise ValueError(variant)
    key=PREFIX+'Cascade'+str(variant)
    if key not in sw.mesh_records:
        p=Frame(sw.Piece(key,df=False,nanite=False))
        runners(p,variant)
        p.mesh.save(False)
    return key
