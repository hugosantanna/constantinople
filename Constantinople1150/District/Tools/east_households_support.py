"""Footing for solid yard objects inherited from the city-scale study."""
from mason import Frame
import stonework as sw


def fittings(world):
    body = Frame(sw.Piece('FH_EastYardsBody','Proxy'))
    count = 0
    for k,x,y,z,yaw,sx,sy,sz,*_ in world['actors']:
        if not (k.startswith(('YardSet','AmbienceEast')) and 270.<y<659.
                and (235. if y<535. else 204. if y<573. else 145.)<x<391.):
            continue
        f = body.sub(x,y,z,yaw)
        def box(u,v,width,depth,h,base=-.469):
            f.box('Collision',u*sx,v*sy,base*sz,width*sx,depth*sy,(h-base)*sz)
        if k=='YardSetFig':
            box(-.188,.884,2.74,.412,.627)
            f.drum('Collision',0.,0.,-.151,.141*sx,2.345*sz,n=7)
        elif k=='YardSetCypress':
            box(0.,0.,2.127,1.119,.324)
            for u,v in ((-.671,-.115),(.738,.129)):
                f.drum('Collision',u*sx,v*sy,.241*sz,.13*sx,2.215*sz,n=7)
        elif k=='YardSetPaling':
            box(0.,-.034,3.493,.179,.963)
        elif k=='YardSetHerbs':
            box(0.,0.,4.325,.493,.769)
        elif k in ('YardSetArbour','YardSetTrellis'):
            canopy = k=='YardSetArbour'
            if not canopy:
                box(0.,0.,3.308,.34,.527)
                box(0.,.03,3.37,.102,1.776,.441)
            for u in (-1.533,1.533):
                for v in ((-.587,.587) if canopy else (0.,)):
                    box(u,v,.158,.158,2.476 if canopy else 1.86)
        elif k in ('YardSetSheets','YardSetDrying'):
            # The linen gives. Only the supporting posts block the visitor.
            for u in (-1.821,1.821):
                box(u,0.,.108,.113,2.328)
        elif k in ('YardSetShade','YardSetStall'):
            box(0.,.051,2.36,.672,.988)
            for u in (-1.117,1.117):
                box(u,-.312,.112,.106,2.644)
        elif k=='YardSetJars':
            for u,h in ((-.184,.768),(.358,.559)):
                f.drum('Collision',u*sx,0.,-.059*sz,.247*sx,h*sz,n=7)
        elif k=='YardSetProduce':
            box(-.087,0.,1.161,.52,.321,-.064)
        elif k=='AmbienceEast1':
            box(-.123,0.,2.094,1.167,.116,-.399)
            box(-.32,0.,1.543,.813,1.123,.139)
            for v in (-.257,.257):
                box(.852,v,.924,.083,.682,.547)
        elif k=='AmbienceEast0':
            for u in (-1.146,1.146):
                box(u,0.,.476,.848,.481,-.411)
                box(u,0.,.147,.176,2.873,.449)
        else:
            continue
        count += 1
    if count:
        body.mesh.save()
    return count
