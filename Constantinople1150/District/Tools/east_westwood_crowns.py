"""Broad leaf clusters for the worked palace gardens and the sea terraces.

The original cutout leaf meshes render well in reach but reduce to almost
nothing in the terrace overview. Keep fine twigs and leaves near the player
and put a sparse second layer inside each crown, on the existing branches.
Only the explicitly decorated builds receive the treatment.
"""
from contextlib import contextmanager
from math import degrees, pi, sin
import stonework as sw
from mason import Frame, circle, blend
from east_grove_botany import _figleaf, _spray


# Attachment points measured in the local frame of FigBark and ShadeBark.
# Preserve the swept and off-centre profiles of the stock trees.
FIG=(
    (-.01,1.30,2.31),(-.66,-.38,2.40),(1.52,2.15,2.97),(.76,-.13,2.02),
    (-1.45,2.12,2.13),(1.65,1.05,2.44),(-.29,.37,1.90),(-.60,.31,2.50),
    (.13,-.54,2.43),(1.25,1.85,2.09),(-.48,2.16,2.19),(.98,.99,1.80),
    (.56,1.76,2.35),(-.90,1.40,1.98),(.76,.93,2.44),(-.13,1.49,1.84),(.78,2.32,2.71))
SHADE=(
    (.55,.49,4.10),(-.16,2.53,3.17),(.29,-.83,1.99),(.87,1.32,2.97),
    (1.07,-.62,3.36),(.78,1.62,3.97),(-.68,.31,2.99),(-.40,1.20,3.49),
    (.20,-.48,3.48),(.81,-.10,2.76),(-.13,0.,3.97),(.62,.56,2.99),
    (.82,-1.02,2.50),(.41,1.79,3.27),(.10,2.18,3.84),(-.08,.93,4.11),(-.43,-.01,3.63))
# GroveOakCrook is bare by design in the wild district. Use the elbows in
# grove_trees._oak to dress just its cultivated palace occurrences.
OAK=(
    (-3.41,-.98,5.29),(3.55,-.57,5.59),(1.36,3.27,5.22),(-.14,-2.94,6.39),
    (-2.81,2.45,6.92),(-2.21,-.72,8.04),(1.37,1.58,8.42),(1.81,-1.27,9.02),
    (-.15,.72,9.61),(-2.11,-.56,3.81),(2.27,-.39,4.41),(.83,1.72,3.96),
    (.47,-1.21,5.08),(-1.55,1.44,6.12),(-.41,-.31,6.74),(.04,-.87,8.33))

STOCK={
    'FigLeaves':('Fig',FIG,(206,244,137)),
    'ShadeLeaves':('Shade',SHADE,(221,240,197)),
    'GroveOakCrook':('Oak',OAK,(228,237,143))
}


def _crown(key):
    kind,spots,hue=STOCK[key]
    name='FH_Westwood'+kind+'Spray'
    if name in sw.mesh_records:return name
    p=Frame(sw.Piece(name,df=False,nanite=False))
    rng=p.rng
    oak=kind=='Oak'
    for j,(x,y,z) in enumerate(spots):
        head=(x,y,z)
        for i in range(7 if oak else 1):
            a=j*1.711+i*2.4001
            hub=head
            if oak and i:
                hub=circle(x,y,rng.uniform(.41,1.19),a,z+rng.uniform(.22,1.068))
                elbow=blend(head,hub,.555)
                p.rod('GroveOakBark',head,(elbow[0],elbow[1],elbow[2]-.081),.034,.79,n=5,end=.656)
                p.rod('GroveOakBark',(elbow[0],elbow[1],elbow[2]-.081),hub,.023,.81,n=4,end=.261)
            for k in range(8 if oak else 12):
                d=a+k*2.399961
                reach=rng.uniform(.529,1.08) if oak else rng.uniform(.285,.58)
                rise=.114+.431*sin(2.808*k+a)+.18*(k%3)
                if not oak:rise*=.53
                end=circle(*hub[:2],reach,d,hub[2]+rise)
                width=reach*rng.uniform(1.12,1.81)
                _spray(p,'GroveSpray',hub,end,d+.5*pi,width,(i+k+j)%4,hue)
                if k%2:
                    _spray(p,'GroveSpray',hub,end,d+.38,width*.812,(i+k+1)%4,hue)
                elif kind=='Fig':
                    # Folded lobes still read as a living crown when the
                    # atlas resolves to only a pixel or two per shoot.
                    _figleaf(p.sub(*hub,a=degrees(d)),rng.uniform(-.29,.67),
                             reach*.734,(167,189,106))
                else:
                    _spray(p,'GroveHerbage',hub,end,d+.82,width*.683,1,hue,7)
    p.mesh.save(False)
    return name


@contextmanager
def crowns():
    """Attach at the same transform and range as each supporting trunk.

    The district instance format has a far cutoff only. Keep the interior
    sprays at all distances, reducing the large stock leaf meshes to the
    close view. Mesh records, bark and other uses in the city are untouched.
    """
    first=len(sw.chunks)
    yield
    for row in sw.chunks[first:]:
        key=row[0]
        if key not in STOCK:continue
        sw.chunks.append([_crown(key),*row[1:]])
        if key.endswith('Leaves'):
            row[8]=min(row[8],64.)
