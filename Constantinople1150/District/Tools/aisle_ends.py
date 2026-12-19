"""Aisle-end compartments, on the measured district column grid.
The decoration repeats the released aisle bay by analogy (C/D).
The corner return over the exedra is an interpretive fit (D).
"""
from transfer import Gltf
from mason import *
from stonework import *

def place_ends():
    path=SHARED/'AisleEndVault.placement.json'
    spec=json.loads(path.read_text('utf-8-sig'))
    assert tuple(spec['anchor']['local'])==(-20.192,-20.822,0.)
    assert spec['triangles']==19504
    source=Gltf(SHARED/'AisleEndVault.glb')
    # Cast each handedness once. A 180 degree rotation places its opposite.
    # Gltf.geom reverses winding whenever the basis needs a reflection.
    for sy in [1,-1]:
        transform=np.array([[1.,0.,0.,20.192],[0.,0.,-sy,sy*20.822],
                            [0.,1.,0.,0.],[0.,0.,0.,1.]])
        mesh=Piece('Aisle_End'+('South' if sy==1 else 'North'))
        count=0
        for name,item,basis in source.nodes(transform):
            P,N,UV,F,C=source.geom(item,basis)
            mat=source.material(item['material'],'End_',two=True)
            assert mat in ('End_VaultEnd','End_EndGold','End_EndArchBand'),mat
            # Keep the exposed lip out of the opposite texture edge.
            if mat!='End_EndGold':UV=np.clip(UV,.00052,.99948)
            mesh.raw(mat,P,N,UV,F,C,UV)
            count+=len(F)
        assert count==spec['triangles']
        mesh.save()
        place(mesh.name,yaw=180)
    inspection('PorticoVault',[
        stop('FromPhoto',31.23,29.28,-.006,39.,-107.,3.18),
        stop('Arch',30.4,26.7,-.006,45.,-106.,2.4),
        stop('East',27.028,25.841,-.006,86.,0.,2.1),
        stop('Nave',25.05,21.26,-.006,48.,-62.,2.5),
        stop('Return',33.43,19.42,-.006,47.,-87.,2.4),
        stop('Soffit',34.9,12.52,-.006,41.,108.,2.5),
        stop('Window',26.6,23.8,-.006,29.,92.,2.8),
        stop('Opposite',-28.,-26.,-.006,52.,70.,2.7),
        stop('Counter',-141.62,128.72,-.451,-3.,73.,3.4),
        stop('Sun',-172.867,130.034,-.46,0.,-14.,3.4)])
    inspection('CloakLight',[
        stop('FromPhoto',31.23,29.28,-.006,36.,-107.,3.47),
        stop('Return',27.,25.8,-.006,16.,-105.,3.1),
        stop('Apse',8.,0.,.144,18.,0.,3.1),
        stop('AtNight',8.,0.,.144,18.,0.,3.3,True,True),
        stop('Market',-172.867,130.034,-.46,0.,-14.,3.9)])

GOLD='End_EndGold'
BAND='End_EndArchBand'
def lining(p,x0,x1,y0,y1,high,lo,sy,sx,n=32):
    # A continuous curved barrel, with the springing carried up by a
    # lunette on each side. Do not drop a square vault corner into the
    # open span of the porphyry arcade at the turn.
    for i in range(n):
        def strip(t):
            x=x0+(x1-x0)*t
            return x,high-(high-lo)*cos(pi*t)**2
        x,a=strip(i/n)
        y,b=strip((i+1)/n)
        coords=[(x*sx,y0*sy,a),(x*sx,y1*sy,a),(y*sx,y1*sy,b),(y*sx,y0*sy,b)]
        if sx*sy<0:coords.reverse()
        p.face(GOLD,coords,uv=[(u/5.9,v/5.9) for u,v,_ in coords])
def return_arch(p,sx,sy):
    # A 0.96 m deep band turns across the aisle. Rather than dropping the
    # adjacent vault down to a point, close its spring with a continuous cove.
    a=p.sub(34.119*sx,15.937*sy)
    spring=7.72
    height=4.032
    r=3.759
    top=12.61
    a.spandrel(GOLD,0.,0.,spring,r+.012,.91,top,n=64,rise=height+.023)
    for s in [-1,1]:
        a.box(GOLD,s*4.161,0.,spring,.823,.919,top-spring+.006)
        a.box('MarbleCut',s*4.106,0.,spring-.239,.947,1.019,.309,.023)
    for i in range(64):
        t=i*pi/64;u=(i+1)*pi/64
        def pt(theta,d,outer=0.):
            return ((r+outer)*cos(theta),d,spring+(height+outer)*sin(theta))
        # Central row of medallions on the intrados, returned onto each face.
        us=[(i/64),(i+1)/64]
        a.face(BAND,[pt(t,-.48),pt(u,-.48),pt(u,.48),pt(t,.48)],
               uv=[(us[0],.18),(us[1],.18),(us[1],.82),(us[0],.82)])
        for side in [-1,1]:
            b=.48*side
            q=[pt(t,b),pt(u,b),pt(u,b,.27),pt(t,b,.27)]
            v0,v1=(.18,0.) if side<0 else (.82,1.)
            uv=[(us[0],v0),(us[1],v0),(us[1],v1),(us[0],v1)]
            if side<0:q.reverse();uv.reverse()
            a.face(BAND,q,uv=uv)
    # The returned arch is well behind the third porphyry column at Y=17.
    # Carry it on a spur attached to the end pier instead of a thin vertical plane.
    a.box('Proconnesian',-sx*4.134,-sy*.934,7.263,.881,2.572,.457,.019,c=.92)
    a.box(GOLD,-sx*4.134,-sy*1.119,7.709,.864,2.86,4.902)
    lining(p,29.578,38.28,10.765,15.482,12.577,11.943,sy,sx)
    lining(p,29.578,38.28,16.389,20.354,12.577,11.943,sy,sx)
    # Between the angled red arcades and the first band the surviving
    # clearance above the arch is narrow. Span it above the arch crown.
    for xa,xb in [(18.931,20.76),(20.76,29.578)]:
        lining(p,xa,xb,17.413,20.354,12.577,12.442,sy,sx)
