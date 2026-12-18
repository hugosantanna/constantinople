"""Townscape. Roof and wall meshes use lot-specific height and aspect ratios.
All ordinary buildings and species placements are illustrative. Yard widths vary
with density. The street-facing wall of each house is local +Z.
"""
from model import *
from shapely.strtree import STRtree
from shapely.geometry import MultiLineString
HOUSE_TYPES=['court','shop','store','timber']
SURFACES.extend(HOUSE_TYPES)
walltones=[0xecdbb9,0xe0c69c,0xc99870,0xc79564,0xdec397,0xd4bd9a,0xb58966,
           0xd6b188,0xcca886,0xe7d8b9,0xe9d1a7,0xa76442,0xb57e5c,0xc8b796]
tiletones=[0x9a482e,0x884530,0x994b35,0x924438,0xb85934,0xc06a45,0x9f5c43,0x8c452b,
           0xb77853,0xbc5f36,0xa34e32,0x9b5535,0x9a6853,0xae6744,0xa96242]
def houses():
    group('Houses')
    options=[hip(.40),hip(.23),hip(.06),hip(.14),hip(.32),hip(.46)]
    for x,z,w,d,a,h,seed,side in fabric['houses']:
        k=seed%10
        rim=ground(x,z)
        p=Local(x,rim,z,a+(180 if side>0 else 0))
        # Face-specific procedural material for architectural detail. Downhill sides
        # expose a taller foundation, set 2.5 m below the local reference height.
        surf='timber' if k==0 else 'shop' if k in (1,3,8) else 'store' if k==2 else 'court'
        color=walltones[(seed//7)%len(walltones)]
        tex=tiletones[(seed//43)%len(tiletones)]
        p.box(0,-2.5,0,w,h+2.5,d,color,surf)
        rise=round((.217+((seed>>6)%23)*.0045)*min(w,d),3)
        wide=w>=d
        span1,span2=(w,d) if wide else (d,w)
        roofHeading=0 if wide else 90
        detail=p.sub(0,0,0,roofHeading)
        style=(seed>>2)%len(options)
        detail.put(options[style],0,h,0,span1+.78,rise,span2+.78,tex,'clay')
        detail.box(0,h-.21,0,span1+.72,.215,span2+.72,0x785243,'oak',lod=1)
        ridge=[.8,.46,.12,.28,.64,.92][style]
        detail.box(0,h+rise-.1,0,span1*ridge+.38,.22,.29,tint(tex,.83),'clay',lod=2)
        if seed%11 in (2,6,7):
            detail.box(-span1*.27,h+rise*.18,span2*.21,.71,rise*.9,.64,0xaa8060,'brick',lod=1)
            detail.box(-span1*.27,h+rise*1.08,span2*.21,.90,.18,.86,tint(tex,.89),'clay',lod=2)
        if seed%5==1 and h>5.5:
            p.box(0,h-3.05,0,w+.19,.18,d+.19,0x805035,'oak',lod=2)
        if surf=='shop' and seed%2==0:
            width=w*min(.75,4.4/w)
            c=choose((0x964f32,0xe6d5aa,0xbb8753,0xb26141,0xb48247,0xb6a679))
            p.put(SLOPE,0,2.14,d*.5+.79,1.72,.71,width,c,'cloth',90,2)
            for s in [-1,1]:p.box((width*.49)*s,-.65,d*.5+1.55,.11,2.88,.11,0x76513c,'oak',lod=2)
        # Upper galleries at sporadic higher houses, with a pair of brackets.
        if surf=='timber' and h>6.1 and seed%3:
            p.box(0,h-3.01,d/2+.34,.64*w,.18,.96,CEDAR,'oak',lod=2)
            p.box(0,h-2.16,d/2+.82,.64*w,.14,.11,CEDAR,'oak',lod=2)
            for i in range(7):p.box((i-3)*w*.105,h-3,d/2+.82,.095,.86,.09,CEDAR,'oak',lod=3)
            for s in [-1,1]:p.beam((s*.23*w,h-3.8,d/2),(s*.23*w,h-3.04,d/2+.8),.16,CEDAR,'oak',3)
def vegetation():
    group('Trees')
    building=[rect(x,z,w+.82,d+.82,a) for x,z,w,d,a,*_ in fabric['houses']]
    near=STRtree(building)
    for x,z,r,hh,k in fabric['trees']:
        if x<-5200 or z<-3550 or x>700 or z>2220:
            detail=False
        else:detail=True
        if detail and len(near.query(Point(x,z),predicate='dwithin',distance=r*.59)):continue
        tree(Local(),x,z,r*hh,k,level=0,detail=detail)
    group('Vines')
    for x,z,u,v,h in fabric['rows']:
        for a,b,theta,l in walkline([(x,z),(u,v)],13):
            p=base(a,b,theta)
            diff=p.h(l*.5,0)-p.h(-l*.5,0)
            p.put(tilt(round(diff/(h+.35),1)),0,-.41-diff*.5,0,l+.09,h+.35,1.36,choose((0x5a6938,0x798337,0x676b36,0x4e5c29)),'leaf',lod=1)
    group('Small enclosures')
    for k,pts,ang in fabric['fields']:
        if rand()<.6:continue
        for a,b,theta,l in walkline(pts,14):
            if l<1.:continue
            p=base(a,b,theta)
            diff=p.h(l/2,0)-p.h(-l/2,0)
            p.put(tilt(round(diff/1.8,1)),0,-.82-diff*.5,0,l+.14,1.8,.58,0xbfa885,'rubble',lod=1)
if __name__=='__main__':
    houses();vegetation();export()
