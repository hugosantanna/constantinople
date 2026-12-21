"""Two coats of paint on existing faces of the bakery's stable.

One atlas stores both artist paintings at native scale (one pixel per mm).
UV0 follows the original wood or lime, UV1 follows the drawing. No decal
plane, second wall, change to the collision or alteration of the source art.
"""
import stonework as sw

SIZE=2048
MAP='FH_TackPaint_C'
BOARD='FH_BreadDonkey'
WALL='FH_HalteredDonkey'
ART=sw.ART/'Original'/'Studies'/'Stables'
MARKS=(
    ('07-HalteredDonkey-Wall.png',349,4,1350,1200),
    ('06b-BreadDonkey-Paint.png',108,1437,1831,611),
)


def register(world):
    from PIL import Image
    import numpy as np
    from transfer import writeimage
    sheet=np.zeros((SIZE,SIZE,4),dtype='u1')
    for name,x,y,w,h in MARKS:
        with Image.open(ART/name) as art:
            if art.size!=(w,h) or art.mode!='RGBA':
                raise ValueError('Recheck paint registration for '+name)
            sheet[y:y+h,x:x+w]=np.asarray(art)
    assert not sheet[:,(0,-1),3].any() and not sheet[(0,-1),:,3].any()
    # The plaster's bottom bevel ends at 1.36 m. Leave just over four
    # centimetres of unpainted field before the ochre on the sign.
    assert not sheet[1204:1480,:,3].any()
    writeimage(sw.TEXTURES/(MAP+'.png'),sheet)
    for field,under in ((BOARD,'OakBlue'),(WALL,'FG_Wash')):
        base=world['materials'][under]
        record=dict(base,stableInk=MAP)
        if field==BOARD:
            record.pop('patina',None)
            record.pop('growth',None)
            # Panel_C already contributes a brown pigment. Keep the original
            # blue paint while exposing some grain across rubbed edges.
            record['color']=[.29,.84,1.04]
        world['materials'][field]=sw.surfaces[field]=record


def board(p,blue):
    p.box(blue,0.,0.,-.283,1.831,.097,.611,.017,.891,grain=1,omit=(7,))
    left,right=-.9155+.017,.9155-.017
    lo,hi=-.283+.017,.328-.017
    corners=((left,lo),(left,hi),(right,hi),(right,lo))
    pts=[(x,.0485,z) for x,z in corners]
    uv=[(z/1.8,x/2.3) for x,z in corners]
    ink=[((108+1000*(x+.9155))/SIZE,(1437+1000*(.328-z))/SIZE) for x,z in corners]
    p.face(BOARD,pts,c=.891,uv=uv,detail=ink)


def wall(p):
    # The positive X return faces out along the last bend. In this subframe
    # -Y points out and +X points towards the front doors.
    extent=6.65/2-.015
    lo,hi=1.345+.015,3.87-.015
    pts=[(x,-.142,z) for x,z in ((-extent,lo),(extent,lo),(extent,hi),(-extent,hi))]
    # The unpainted faces use stonework.flatproject in monastery coordinates.
    uv=[(p.pt(x,y,z)[1]/3.6,-z/3.6) for x,y,z in pts]
    ink=[((349+1000*(x-2.08+.675))/SIZE,(4+1000*(2.8-z))/SIZE) for x,y,z in pts]
    p.face(WALL,pts,c=.754,uv=uv,detail=ink)
