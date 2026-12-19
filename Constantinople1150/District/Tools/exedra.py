"""Porphyry exedras. Use the nave workshop's carvings and soffits, laid out
on radial joints around the corner. The radius and rise are working fits,
not measured dimensions. See Docs/HISTORICAL_SOURCES.md, build 88.
"""
from marble import *
from transfer import Gltf

EX=23.776
EY=12.823
ER=6.256
PHI0=142.
PHI1=-15.
SKIN=.746
COPING=12.516
def ex_pos(sx,sy,f,z=0.,r=ER):
    a=radians(mix(PHI0,PHI1,f))
    return ((EX+r*cos(a))*sx,(EY+r*sin(a))*sy,z)

def porphyry_and_carving():
    # Take the middle three openings between four column axes in the
    # district's NaveArcade master. There is one disc over each column,
    # no seam through a disc and no separate overlapping blocking wall.
    model=Gltf(SHARED/'NaveArcade.glb')
    tr=np.array([[-1.,0.,0.,0.],[0.,0.,-1.,GAUGE],[0.,1.,0.,0.],[0.,0.,0.,1.]])
    prop=Frame(Piece('ExedraRed'))
    # Shorter porphyry columns have a raised marble pedestal. The nave
    # and the exedra share the spring level. Estimate the western survey
    # section as 7.14 m of shaft, 0.97 at the foot and 1.25 m of capital.
    prop.box('Proconnesian',0,0,-.022,1.723,1.723,.237,.026,c=.93,offset=True)
    prop.box('MarbleCut',0,0,.186,1.639,1.639,.087,.018,c=.964)
    prop.box('Proconnesian',0,0,.262,1.51,1.51,.346,.021,c=.966,offset=True)
    prop.box('MarbleCut',0,0,.594,1.616,1.616,.112,.018,c=.916)
    prop.box('Proconnesian',0,0,.691,1.695,1.695,.101,.016,c=.915)
    source=[]
    for name,prim,T in model.nodes(tr):
        if not (name.startswith(('Column_E1_','Wall_')) or name=='Cornice'):continue
        mat='Naos_'+model.doc['materials'][prim['material']]['name']
        assert mat in surfaces,mat
        P,N,U,F,C=model.geom(prim,T)
        if name.startswith('Column_E1_'):
            # Suppress the original shaft's modeled lean for the new
            # setting and keep the hand-cut variation of the taper.
            z=P[:,2]
            def remap(h):
                return np.interp(h,[-.02,1.064,1.31,9.31,10.51],[.768,1.89,2.112,9.254,10.51])
            b=np.clip((z-1.064)/8.246,0.,1.)
            P[:,0]-=2.327+.023*b
            P[:,1]-=17.317+.033*b
            scale=.879
            if mat in ('Naos_Capital','Naos_Volute'):scale=.852
            P[:,:2]*=scale
            # The reference capital's 1.25 m height includes its abacus.
            dz=(remap(z+.0001)-remap(z-.0001))/.0002
            P[:,2]=remap(z)
            N[:,:2]/=scale
            N[:,2]/=np.maximum(dz,.02)
            N/=np.maximum(np.linalg.norm(N,axis=1)[:,None],1.e-9)
            if mat=='Naos_Shafts':
                mat='Porphyry'
                # Atlas uses a single 1/4 strip per monolith.
                t=(U[:,0]-U[:,0].min())/np.ptp(U[:,0])
                U=np.stack((.219+t,-P[:,2]/2.73),axis=-1)
            d={'Naos_MarbleWhite':(13.,18.),'Naos_Capital':(11.,11.)}.get(mat,(1.,1.))
            if mat=='Naos_Volute':
                # A few smooth corners on the tiny scrolls catch a reversed
                # normal. Give those triangles their own face normals.
                ns=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
                hard=np.min(np.einsum('fvk,fk->fv',N[F],ns),axis=1)<0.
                flip=np.einsum('fk,fk->f',N[F].sum(axis=1),ns)<0.
                ns[flip]*=-1.
                F=F.copy()
                F[flip]=F[flip,::-1]
                ids=F[hard].flatten()
                normal=ns[hard]/np.maximum(1.e-10,np.linalg.norm(ns[hard],axis=1)[:,None])
                if ids.size:
                    prop.mesh.raw(mat,P[ids],np.repeat(normal,3,axis=0),U[ids],
                                  np.arange(len(ids)).reshape(-1,3),C[ids])
                F=F[~hard]
            prop.mesh.raw(mat,P,N,U,F,C,U*np.asarray(d))
            continue
        if name=='Wall_GalleryFloor':continue
        # Clip in the workshop frame. The two vertical edges will close
        # into the springing piers. Keep the authored UVs on both faces.
        for flip in [1.,-1.]:
            if flip<0:P[:,0]*=-1.
            P,N,U,F,C=clip_left((P,N,U,F,C),7.05)
            if flip<0:P[:,0]*=-1.
        source.append((name,mat,P,N,U,F,C))
    prop.mesh.save(False)
    assert len(source)==6
    return source

def exedra_skin(p,sx,sy,source):
    # Preserve true radial depth. The inner and outer arches are different
    # lengths but the rays at the two springers are the same.
    omega=radians(PHI0-PHI1)/14.1
    for name,mat,P,N,U,F,C in source:
        x,y,z=P.T
        t=radians((PHI0+PHI1)*.5)+omega*x
        a,b=np.cos(t),np.sin(t)
        r=ER+(y-GAUGE)*(SKIN/.85)
        out=np.stack((sx*(EX+r*a),sy*(EY+r*b),z),axis=1)
        u=N[:,0]/(r*omega)
        v=N[:,1]*(.85/SKIN)
        norm=np.stack((sx*(-b*u+a*v),sy*(a*u+b*v),N[:,2]),axis=1)
        norm/=np.maximum(np.linalg.norm(norm,axis=1)[:,None],1.e-9)
        detail=U*np.asarray((49.,9.) if mat=='Naos_Spandrel' else (1.,1.))
        p.mesh.raw(mat,out,norm,U,F,C,detail,clockwise=(sx*sy>0))

    # The floor of the gallery and the two steps of the aisle-side
    # moulding have the same centre as the wall. The cove springs above
    # the last step. Nothing projects into the neighbouring gold arch.
    a=p.sub(sx*EX,sy*EY)
    start=(PHI1 if sx*sy>0 else -PHI0)+(180 if sx<0 else 0)
    def moulding(m,profile):
        a.lathe(m,0,0,0,[(z,ER+r) for z,r in profile],108,
                smooth=False,caps=False,a=start,span=PHI0-PHI1)
    moulding('Proconnesian',[(13.25,-SKIN),(13.25,SKIN),(13.4,SKIN),(13.4,-SKIN)])
    moulding('Giallo',[(12.372,.72),(12.372,.767),(12.393,.791),(12.421,.791),(12.434,.751)])
    moulding('MarbleCut',[(12.415,.742),(12.415,.776),(12.446,.817),(12.49,.817),(COPING,.782),(COPING+.016,.721)])

def exedra_return(p,sx,sy):
    # Short cove from the circular archivolt to the straight aisle frame.
    # End_EndArchBand occupies y=20.342..21.302. The outer edge of the
    # radial trim stops before y=20.0, including the ridged moulding.
    # No flat rectangle on the nave side of the porphyry arcade.
    def pt(t,r=ER+.843,z=12.577):
        return ex_pos(sx,sy,t,z,r)
    rim=[]
    for i in range(109):
        t=i/108.
        rim.append(pt(t))
        if not i:continue
        u=(i-1)/108.
        for r0,r1,h0,h1 in [(.765,.816,COPING+.002,12.539),(.816,.843,12.539,12.577)]:
            xyz=[pt(u,ER+r0,h0),pt(t,ER+r0,h0),pt(t,ER+r1,h1),pt(u,ER+r1,h1)]
            if sx*sy>0:xyz.reverse()
            p.face('End_EndGold',xyz,uv=[(x/5.9,y/5.9) for x,y,z in xyz])
    # Downward gold lining, matched to the imported arch and the wall
    # faces. Leave the solid roof deck above this lining as the closure.
    rim+=[(sx*x,sy*y,12.577) for x,y in [(38.315,10.733),(38.315,20.342),(18.921,20.342)]]
    # Triangulation in plan makes the curved boundary concave.
    loop=tuple((x,y) for x,y,z in rim)
    if signedsweep(loop)<0:rim.reverse();loop=tuple(reversed(loop))
    for tri in triangulate(loop):
        xyz=[rim[k] for k in tri[::-1]]
        p.face('End_EndGold',xyz,uv=[(x/5.9,y/5.9) for x,y,z in xyz])
