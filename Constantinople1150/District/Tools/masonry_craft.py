"""Original periodic brick, limestone and mortar relief for Regia.

Course centres, face dimensions and displacements are in metres. Each
bond fills the UV repeat of the existing mesh. See Docs/HistoricMasonry.md
for the scope of the measured examples and the imagined finishes.
"""
from typing import NamedTuple

import numpy as np

from house_craft import fade, finish, mix, rgb, shade, seedfor
from regional_plaster import _field


class Bed(NamedTuple):
    pitch: float
    thickness: float
    columns: int
    joint: float
    stone: bool = False


class Bond(NamedTuple):
    metres: float
    pixels: int
    beds: tuple
    clay: tuple
    mortar: tuple
    rock: tuple = (163,157,145)


# Nominal setting-out lines. Every realisation adds small displacements
# at the head joints and to the free surfaces of the bed joints.
BONDS = {
    'Sophia': Bond(4.52,2048, (Bed(4.52/44,.048,11,.031),)*44,
                   (171,106,84), (188,160,143)),
    'Facing': Bond(4.184,2048, (Bed(4.184/41,.048,11,.018),)*41,
                   (161,91,75), (178,150,135)),
    'Drum': Bond(4.52,1024, (Bed(4.52/43,.0508,9,.0196),)*43,
                 (182,116,90), (189,158,140)),
    'Atrium': Bond(4.52,2048, (Bed(4.52/45,.048,11,.034),)*45,
                   (159,98,80), (191,165,148)),
    'Precinct': Bond(4.52,2048, (Bed(4.52/60,.025,17,.016),)*60,
                     (163,92,68), (191,176,156)),
    'Enclosure': Bond(4.52,2048, ((Bed(.098,.046,12,.021),)*5+
                                (Bed(.354,.309,8,.042,True),)*5)*2,
                      (155,96,77), (177,156,140), (165,163,153)),
    'Palace': Bond(4.184,1024, (Bed(4.184/42,.045,12,.026),)*42,
                   (147,85,72), (180,156,143)),
    'Oven': Bond(4.52,2048, (Bed(4.52/52,.044,14,.023),)*52,
                 (149,91,70), (168,149,132)),
    'Vault': Bond(2.88,2048, ((Bed(.084,.038,9,.024),)*3+
                             (Bed(.297,.261,6,.026,True),)*4)*2,
                  (129,85,74), (145,137,117), (151,146,126)),
}


def _courses(key, u, v, rng):
    """Close each bed exactly. Stagger, joint widths, firing and depth vary
    per unit, with stronger variations in the two reused-stone bonds.
    """
    bond=BONDS[key]
    edges=np.cumsum([0.]+[b.pitch for b in bond.beds],dtype='f')
    edges[-1]=bond.metres
    row=np.searchsorted(edges,v,side='right')-1
    bed=v-edges[row]
    # A narrow band per course keeps the working buffers small at 2k.
    fields=[np.empty_like(v) for _ in range(8)]
    for j,b in enumerate(bond.beds):
        count=b.columns
        s=row==j
        length=bond.metres/count
        offset=((j%2)*.5+rng.normal(0,.108)+.26)*length
        t=np.remainder(u[s]+offset,bond.metres)
        if key=='Drum':
            # Long faces and headers reported near the base of the dome.
            widths=rng.permutation([.6858]*5+[.2286]*4)+b.joint
        else:
            widths=length*rng.uniform(.64 if b.stone else .95,1.36 if b.stone else 1.05,count)
        widths*=bond.metres/sum(widths)
        boundaries=np.cumsum([0.,*widths],dtype='f')
        i=np.searchsorted(boundaries[1:-1],t,side='right')
        width=widths.astype('f')[i]
        x=t-boundaries[i]-.5*width
        def dev():
            return np.clip(rng.standard_normal(count,dtype='f'),-2.,2.)[i]
        slope=(.021 if b.stone else .010)*dev()
        y=bed[s]-.5*b.pitch-slope*x-(.005 if b.stone else .00175)*dev()
        h=.5*b.thickness*(1.+.043*dev())
        left=rng.uniform(.7,1.3,count).astype('f')*.5*b.joint
        head=np.minimum(.5*width+x-left[i],.5*width-x-left[(i+1)%count])
        joint=h-abs(y)
        radius=(.026 if b.stone else .007)*(.96+.249*dev())
        # Round only the corner, leaving the broad face available for the
        # mason's marks. Preserve the actual brick and joint heights.
        corner=np.hypot(np.maximum(radius-head,0),np.maximum(radius-joint,0))
        dist=np.where(np.minimum(head,joint)>radius,
                      np.minimum(head,joint),radius-corner)
        values=(dist,x,y,h,b.stone,dev(),dev(),dev())
        for f,a in zip(fields,values):
            f[s]=a
    return fields


def _mortar(bond, g, sand, grit, clay, void, joint):
    """Crushed brick grog, lime flecks, gravel and shallow open pores."""
    pebble=fade((g(296)+.39*grit-1.32)*3.)
    crumb=fade((g(479)-.48*sand-1.33)*3.2)
    lime=fade((sand+.48*grit-1.44)*3.)
    screed=fade((g(19,214)-1.21)*1.14)*g(32,353)
    texture=6.2*g(35,96)+4.6*g(88)+6.4*grit+8.5*sand+3.2*screed
    colour=shade(rgb(bond.mortar),texture)
    colour=mix(colour,shade(rgb((155,149,135)),texture*1.37),pebble*.69)
    colour=mix(colour,clay,crumb*.81)
    colour=mix(colour,shade(rgb((234,225,203)),texture*.31),lime*.92)
    depth=.00046*grit+.00036*sand+.00069*pebble+.00061*crumb+.00028*lime
    depth+=.00018*screed+.00058*g(81,166)-.0016*void
    # Slight crown from the trowel. Recess at the hard edge of the brick.
    undercut=fade(1.-abs(joint+.002)/.009)
    depth-=.00186*undercut
    return colour,depth,undercut


def _brick(bond,x,y,h,fire,tilt,face,g,sand,grit,void):
    # Mottled iron red through buff and smoky purple. Firing varies between
    # units and across the edge of individual bricks, especially at breaks.
    heat=.62*fire+.54*g(22,38)+.15*g(76,103)
    base=rgb(bond.clay)+rgb((20.,11.,5.))*heat[...,None]
    base+=rgb((2.,13.,15.))*face[...,None]
    dragged=g(71,662)
    # One or two shallow, irregular streaks in a small part of the batch.
    finger=y-.017*np.sin(9.*x+fire*2.7)-.004*tilt
    score=fade(.5+(.0028-abs(finger))/.003)*fade((tilt-.81)*1.9)
    score+=fade(.5+(.0021-abs(finger-.009))/.003)*fade((tilt-1.16)*1.9)
    score*=fade(.9+g(46,115)*.41)
    chaff=fade(.5+(dragged-.88*sand-1.82)*2.1)
    grain=2.94*dragged+5.8*g(94,306)+4.5*grit+6.8*sand
    colour=shade(base,grain+14.*chaff-8.*score)
    depth=.00016*dragged+.00019*grit+.00022*sand+.00018*chaff
    depth+=.00028*g(48,199)-.00121*score-.00171*void
    depth+=.00088*face+.0028*tilt*x-.00042*(y/h).clip(-1.,1.)**2
    return colour,depth


def _stone(bond,x,y,fire,tilt,face,g,sand,grit,void):
    """Stone beds show mineral inclusions and interrupted tool strikes."""
    chisel=(x*.65+y+tilt*.19*x+.002*g(91))/.014
    cuts=fade(.5+(.139-abs(chisel-np.rint(chisel)))*5.)
    cuts*=fade((g(46,85)-.35)*1.7)*fade(g(26)+.76)
    seam=fade(1.-abs(g(16,44)+.072*g(113))/.12)*fade(g(19)+.33)
    # Small shell fragments and harder inclusions on the split faces.
    fossils=fade((g(242)+sand*.41-1.41)*2.2)
    q=6.*g(28,89)+3.41*grit+5.32*sand+5.53*g(154)
    q+=16.*fire+14.*fossils+17.*seam-6.*cuts
    colour=shade(rgb(bond.rock),q)+rgb((6.,1.,-6.))*face[...,None]
    depth=.0014*face+.0044*tilt*x+.00104*g(56)+.00052*g(92,241)
    depth+=.00034*grit+.00029*sand+.00034*fossils-.0014*cuts-.0021*void
    return colour,depth


def make(key,n):
    """Generate C (sRGB), N (DirectX), M (AO, roughness, metal) and repeat."""
    bond=BONDS[key]
    m=bond.metres
    rng=np.random.default_rng(seedfor('first-hill-masonry-'+key))
    u,v,g=_field(rng,n)
    # Uneven setting lines with independent slow undulations along each bed.
    p=u*m+.0043*g(18,11)+.0014*g(92)+.00061*g(343)
    q=v*m+.0032*g(6,7)+.0024*g(19,46)+.00082*g(75,154)+.00051*g(431)
    dist,x,y,h,stone,fire,tilt,face=_courses(
        key,p,np.minimum(np.remainder(q,m),m-1.e-6),rng)
    del p,q
    grit=g(648)
    sand=rng.standard_normal((n,n),dtype='f')
    void=fade((.49*grit-.94*sand+.27*g(179)-1.8)*2.9)
    lost=fade((g(53,87)+.35*grit+.34*g(208)-1.19)*1.52)
    # Free lime smears across a chipped arris. Alternating stone and clay
    # surfaces get their own bevel radii and depth of bedding.
    damage=lost*(.0065+.009*stone)+.0024*g(112)+.0011*grit+.00055*sand
    d=dist-damage*(.68+.39*stone)
    face_mask=fade(.5+d/.0038)
    shoulder=fade(.35+d/(.010+.012*stone))
    colour,depth=_brick(bond,x,y,h,fire,tilt,face,g,sand,grit,void)
    if any(b.stone for b in bond.beds):
        rock,rdepth=_stone(bond,x,y,fire,tilt,face,g,sand,grit,void)
        colour=mix(colour,rock,stone)
        depth+=(rdepth-depth)*stone
        del rock,rdepth
    mortar,md,undercut=_mortar(bond,g,sand,grit,colour,void,d)
    if key=='Precinct':
        # A recessed row is usually hidden. Show only isolated breaks in
        # the lime between the regularly exposed, 25 mm thick courses.
        breach=fade((g(31,67)+.21*g(151)-1.77)*2.5)
        inner=fade((.0125-abs(abs(y)-.03767))/.0027+.5)*breach
        inner*=fade(.5+(abs(x)-.008)/.0027)
        mortar=mix(mortar,shade(colour,-24.+grit*3.),inner)
        md-=.005*breach*(1.-face_mask)
    if key=='Oven':
        # The same slot continues to the frontage. Reserve local soot for
        # geometry in the firebox and use darker fired inclusions here.
        scorched=fade((g(13,26)+.32*grit+fire*.37-.83)*1.72)
        colour=mix(colour,shade(rgb((91,67,60)),8.*grit+4.*sand),.74*scorched)
        depth-=.00082*scorched*(.84+void)
    # Blend the mortar lip into the top of a true relief field. No dark
    # strip is painted in for the shadow. The viewer supplies the lighting.
    body=shoulder*(.0056+.0047*stone+depth)+(1.-shoulder)*md
    colour=mix(mortar,colour,face_mask)
    del mortar,depth,md
    cavity=11.*undercut+void*29.+lost*5.+(1.-shoulder)*(9.+stone*4.)
    rough=.877-face_mask*(.095+.029*stone)+.021*grit+.024*face_mask*fire
    rough+=.036*void+.018*sand
    if key=='Atrium':
        # Fragments of a rubbed lime finish, feathered into the joints.
        lime=.73*g(6)+.43*g(17)+.29*g(46)+.21*g(174)+.16*grit
        cover=fade(.57+lime*2.1)
        worn=fade(.86+lime*.87)
        white=shade(rgb((207,196,175)),4.2*g(31)+4.5*grit+5.2*sand)
        colour=mix(colour,white,.43*worn+.51*cover)
        body+=cover*(.0079-.84*body+.00063*grit+.00029*sand)
        rough+=(.851-rough)*cover
        cavity*=1.-.78*cover
    # Slow atmospheric variation can cross the joints. Fine vertical damp
    # tracks pool in the porous mortar, strongest underground.
    runoff=.48*g(16,6)+.46*g(43,8)+.21*g(205,25)
    saline=fade((runoff+.32*g(68)+.19*grit-.64)*1.74)
    fog=4.5*g(5)+3.4*g(13,16)+2.1*g(74,32)
    colour=shade(colour,fog-11.*saline-23.*void)
    bloom=saline*fade((g(84,141)+.58*grit-.08)*1.82)
    colour=mix(colour,rgb((218,211,187)),(.11+.16*(1.-face_mask))*bloom)
    rough-=.035*saline
    if key=='Vault':
        seep=fade(.49+g(8,4)*.46+g(43,8)*.16+grit*.07-.21*shoulder)
        crust=fade((.29-abs(seep-.54))/.23)*fade(.32+.57*grit+.26*g(127))
        colour=mix(colour,colour*rgb((.62,.71,.73)),seep)
        colour=mix(colour,rgb((207,199,163)),crust*.43)
        rough-=.314*seep
        body+=.0011*crust
    return finish(colour,body,rough,cavity,(m,m))
