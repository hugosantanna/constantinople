"""What the three inner walls of the Bakery on the Mese wear: one switch.

Packages 2a and later gave the left, the back and the right wall a lime wash with
soot, flour and grease in it. On 23 December 2026 the contributor asked for these three
walls to look as they did before the project, the surface only. WALLS says it:

  'plaster'  the plaster they had before the project (commit b06b90c). The red
             band at the foot, the covered brick below the windows, the niche and
             all that stands and hangs at the walls stay as they are;
  'wash'     the lime wash of mese_shell.walls, mese_room_upper and mese_room_wall.

The old plaster is the finish ShopPlaster: a picture of worn lime render that the
game also uses on house fronts (ChalkRender), in a tint of this bakery's own. No
other shop wears it inside. It is a look of the game, kept because the contributor
wants it, and no finding about a shop of 1150.

How the look is met. The old walls are still there, 6 mm behind the skin that
carries the wash. The plaster is laid as such a skin again, in the same plane,
because the niche, the shelf, the pegs, the lamps' spikes and the shutter were
all set against that plane. It shows the same picture in the same place as the
wall behind it. The old faces had corners only at their ends, hidden in floor and
ceiling, and the shade baked there (wearing.fit_floor) lay over the whole wall.
OLD holds those stored colours, read from a bake of b06b90c (its Bakehouse files
have the fingerprints of the original game). The skin repeats them, steps and all,
and carries the mark KEEP: the bake adds no shade of its own to it, because in a
finely cut skin that would be soft dark borders which the old walls never had.

The old plaster had no soot. But today the chimney is black, the daylight lamp
'back right' (mese_rig) stands 1.1 m before the wall at its right, and quite bare
the plaster shone white there, much brighter than in the pictures from before the
project. SMOKE is set so that it is as bright as it was then. The veil lies at
both sides of the chimney only; everywhere else the plaster is bare.

Draws from no generator of a piece. No collision. Shop-local metres.
"""
from mason import *
from finishes import clone
from mese_bakery import rgba,mixc,_s

WALLS='plaster'        # 'plaster' or 'wash'
SMOKE=.7               # today's soot on the plaster beside the chimney: 0 none, 1 as on the wash (see below)
FINISH='ShopPlaster';SOOTED='MeseSootPlaster';PIG=.3
KEEP=254               # alpha of a vertex that carries its shade already (wearing.fit_floor); all else it shades has 255
Z0,Z1=-.15,3.615       # foot and head of the old wall faces, inside floor and ceiling
# The faces of each wall: from, to (along the wall, in the order of the old code), then the stored value at the foot
# of "from", the foot of "to", the head of "to", the head of "from". Each was split from the first to the third.
OLD=dict(left=((-8.639,-6.084,65,65,115,65),(-4.137,-2.935,65,65,115,115),(-1.692,0.,130,65,86,115)),
         right=((0.,-8.639,65,65,65,87),),
         back=((5.4415,4.5945,65,136,114,65),(2.8015,-2.4345,117,132,114,115),(-4.4475,-5.4415,65,65,65,113)))
OVER=59                # the faces over the windows, one tone


def materials():
    """The plaster in the smoke, with three tenths of its pigment: vertex colour
    has 8 bits, and soot would use only the last of them."""
    clone(SOOTED,FINISH,[PIG*v for v in surfaces[FINISH]['color']])
def _face(f,u,z):
    """Stored value of an old face at a place, as its two triangles gave it."""
    u0,u1,a,b,c,d=f;s,t=(u-u0)/(u1-u0),(z-Z0)/(Z1-Z0)
    return a+(b-a)*s+(c-b)*t if s>=t else a+(d-a)*t+(c-d)*s
def stored(wall,u,z):
    """Stored vertex value of the old plaster, 0 to 255. Below a window, where the
    old wall was bare brick: from the tone of the one side to that of the other."""
    fs=OLD[wall]
    for f in fs:
        if min(f[:2])-1e-6<=u<=max(f[:2])+1e-6:return _face(f,u,z)
    for p,q in zip(fs,fs[1:]):
        if min(p[1],q[0])<=u<=max(p[1],q[0]):return mix(_face(p,p[1],z),_face(q,q[0],z),(u-p[1])/(q[0]-p[1]))
def tint(v,soot=0.,pigment=1.,alpha=255):
    """Vertex colour of the plaster from a stored value v, with soot on it."""
    if soot<=0.:return (int(v+.5),)*3+(alpha,)
    from mese_shell import SOOT,sooty
    f=(v/255.)**(1./2.2);return sooty(mixc((f,)*3,SOOT,min(1.,soot)),pigment)[:3]+(alpha,)
def smoke(x,z):
    """0 to 1 on the back wall: the smoke at both sides of the chimney as the wash
    has it, without the film under the ceiling and at the front."""
    if SMOKE<=0.:return 0.
    from mese_shell import HOOD_X,_g,_up,_any
    from mese_soot import beside
    streak=min(1.,.9+.1*sin(7.3*x+1.3*sin(3.*z)+.4)+.07*sin(17.9*x-1.1*z+2.)+.05*sin(31.*x+.8*sin(5.*z)))
    return SMOKE*_any(.75*_g(max(0.,abs(x-HOOD_X)-2.),.6+.8*max(0.,z-2.2))*_up(z,1.75,2.5)*streak,beside(x,z))
def over_band(walls):
    """For mese_room_wall.dado: its three walls (back, left, right), with the
    plaster's colour for the shoulder that runs down to the red band."""
    white=(lambda x,y,z:tint(stored('back',x,z)),lambda x,y,z:tint(stored('left',y,z)),lambda x,y,z:tint(stored('right',y,z)))
    return tuple((*w[:4],c) for w,c in zip(walls,white))
def lining(finish_,lime):
    """Finish and tone of the lamp niche's lining (mese_light.niche)."""
    return (finish_,lime) if WALLS=='wash' else (FINISH,((65./255.)**(1./2.2),)*3)


def walls(a):
    """Takes the place of mese_shell.walls: the same openings, the same plane, the
    same places below the front window where the brick shows."""
    from mese_shell import WALL_X,WALL_Y,FRONT,SKIN,LEFT_WINDOWS,BACK_WINDOWS,LEFT_SILLS,BACK_SILLS,cell,_niche_wall,_pieces,quad
    from mese_masonry import chips,chip_edges
    lo,hi=.933,3.176;niche=_niche_wall(lo,hi);dark=rgba(*(PIG,)*3)[0]
    sides=(('back',BACK_WINDOWS,BACK_SILLS,-WALL_X,WALL_X,lambda u,v:(u,WALL_Y+SKIN,v),(0.,1.,0.)),
           ('left',LEFT_WINDOWS,LEFT_SILLS,WALL_Y,FRONT,lambda u,v:(-WALL_X+SKIN,u,v),(1.,0.,0.)),
           ('right',(),(),WALL_Y,FRONT,lambda u,v:(WALL_X-SKIN,u,v),(-1.,0.,0.)))
    for wall,windows,sills,u0,u1,place,want in sides:
        def lay(poly,value):
            """In small faces; one that is dark at every corner takes the darker finish."""
            colour=lambda u,v,k=1.:tint(value(u,v),smoke(u,v) if wall=='back' else 0.,k,KEEP)
            for q in _pieces(poly,.12):
                k=PIG if wall=='back' and SMOKE>0. and all(colour(*p)[0]<=dark and smoke(*p)>0. for p in q) else 1.
                quad(a,SOOTED if k<1. else FINISH,[place(*p) for p in q],[colour(*p,k) for p in q],want)
        for f in OLD[wall]:                                       # the plain faces between the windows
            poly=cell(max(u0,min(f[:2])),lo,min(u1,max(f[:2])),hi)
            lay(poly.intersection(niche) if wall=='right' else poly,lambda u,v,f=f:_face(f,u,v))
        for (c,w,head),sill in zip(windows,sills):
            l,r=c-w*.5,c+w*.5;lay(cell(l,head,r,hi),lambda u,v:OVER)
            poly=cell(l,lo,r,sill-.1);gone=chips(c,w,lo+.056,sill-.146,'%.3f'%c)
            for g in gone:poly=poly.difference(g)
            chip_edges(a,gone,place,tuple(-.007*v for v in want),FINISH,rgba(.5,.5,.5));lay(poly,lambda u,v:stored(wall,u,v))
def strip(a):
    """Takes the place of mese_room_upper.strip: the plaster above the wall beam,
    in the smoke of the ceiling (bare, it shone between the joists like daylight)."""
    from mese_shell import WALL_X,WALL_Y,FRONT,DECK,SKIN,wall_soot,ceiling_soot,_pieces,_any,_wob,cell,quad
    from mese_soot import beside
    lo,hi=3.440,DECK-SKIN;dark=rgba(*(PIG,)*3)[0]
    def lay(wall,poly,place,want):
        def tone(u,v,k=1.):
            x,y,z=place(u,v);s=_any(wall_soot(x,y,z),.46+.10*_wob(2.*x,2.*y,z)+.45*ceiling_soot(x,y),beside(x,z) if wall=='back' else 0.)
            return tint(stored(wall,u,z),min(.97,s+.12*_s((z-3.47)/.06)),k)
        for q in _pieces(poly,.12):
            k=PIG if all(tone(*p)[0]<=dark for p in q) else 1.
            quad(a,SOOTED if k<1. else FINISH,[place(*p) for p in q],[tone(*p,k) for p in q],want)
    lay('back',cell(-WALL_X,lo,WALL_X,hi),lambda u,v:(u,WALL_Y+SKIN,v),(0.,1.,0.))
    for wall,s in (('left',-1),('right',1)):lay(wall,cell(WALL_Y,lo,FRONT,hi),lambda u,v,x=s*(WALL_X-SKIN):(x,u,v),(-s,0.,0.))
