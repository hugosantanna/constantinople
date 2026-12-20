"""Barrel vaults through the great piers.
The structural opening follows the existing district. Glass bands and
the arrangement above the cornice are conjectural.
"""
from transfer import Gltf,inject
from stonework import *

def central():
    # The material names used by the original glTF remain stable. Refer the
    # actual maps to the new PBR exports without changing the older textures.
    for slot in ('ArchBand','MosaicGold','Vault'):
        r=surfaces['Bay_'+slot]
        if slot=='Vault':
            for kind,source,out in [('colorMap','BaseColor','C'),('armMap','ORM','M'),('normalMap','Normal','N')]:
                key='Bay_VaultLight_'+out
                if not (TEXTURES/(key+'.png')).exists():
                    inject(key,SHARED/'Vault2'/('Vault2_'+source+'.png'),out=='N',out=='N')
                r[kind]=key
        else:
            other=surfaces['End_EndArchBand' if slot=='ArchBand' else 'End_EndGold']
            for name in ('colorMap','normalMap','armMap'):r[name]=other[name]

def pier_passages():
    cfg=json.loads((SHARED/'AislePierPassage.placement.json').read_text('utf-8-sig'))
    data=Gltf(SHARED/'AislePierPassage.glb')
    assert cfg['plan_m']['clear_width']==5.97 and cfg['triangles']==5164
    for sy in [-1,1]:
        T=np.array([[1.,0.,0.,11.2],[0.,0.,-sy,sy*25.855],[0.,1.,0.,0.],[0.,0.,0.,1.]])
        obj=Piece('PierPassage'+('ES' if sy>0 else 'EN'))
        count=0
        for name,prim,base in data.nodes(T):
            p,n,uv,tri,c=data.geom(prim,base)
            slot=data.material(prim['material'],'End_',two=True)
            assert slot in ('End_EndGold','End_EndArchBand')
            isface=name.startswith(('Passage_Faces','Passage_ArchBands'))
            if isface:
                # Move both skins clear of the structural infill at X=11.20
                # and 18.988. Preserve the opposite end where the barrel meets.
                p[:,0]+=np.where(p[:,0]<15.,-.023,.023)
            if name.startswith('Passage_ArchBands'):
                # The spandrel and band follow the same circle with
                # different chord lengths. Ease the outer lip over the
                # lining, doubling its projection at the long chords
                # near the spring. Preserve the entire 5.97 m reveal.
                outer=np.hypot(p[:,1]-sy*25.855,p[:,2]-7.72)>3.12
                lip=.004*(1.+np.clip((9.4-p[outer,2])/.52,0.,1.))
                p[outer,0]+=np.where(p[outer,0]<15.,-lip,lip)
            if slot=='End_EndArchBand':uv=np.clip(uv,.0006,.9994)
            obj.raw(slot,p,n,uv,tri,c,uv)
            count+=len(tri)
        assert count==5164
        obj.save()
        place(obj.name,yaw=180)
    surfaces['End_EndGold']['metres']=[5.9,5.9]
    central()
    inspection('PierVaults',[
        stop('Approach',5.45,25.855,0.,40.,0.,3.12),
        stop('Head',8.78,26.1,0.,58.,0.,2.2),
        stop('Intrados',13.981,25.765,-.015,77.,-16.,2.3),
        stop('Exit',16.878,25.855,-.015,35.,3.,2.3),
        stop('Reverse',23.721,25.845,-.006,44.,179.,2.8),
        stop('Corner',30.712,24.718,-.006,29.,-99.,2.4),
        stop('Return',32.168,20.97,-.006,42.,-99.,2.51),
        stop('Gallery',26.7,20.244,-.006,19.,-63.,2.72),
        stop('Mirror',-19.471,-25.92,-.006,65.,-6.,2.62),
        stop('West',-5.45,25.855,0.,32.,180.,2.7),
        stop('North',14.478,-25.855,-.015,61.,5.,2.7)])

def hall_skin():
    # The nine groins and eight intermediate arches are authored in one
    # shared church frame. Preserve the lower ornamental borders at their UV
    # edges and use the same glass as the two aisles.
    spec=json.loads((SHARED/'NarthexVaults.placement.json').read_text('utf-8-sig'))
    assert spec['triangles']==68992
    src=Gltf(SHARED/'NarthexVaults.glb')
    count=0
    T=np.array([[1.,0.,0.,0.],[0.,0.,1.,0.],[0.,1.,0.,0.],[0.,0.,0.,1.]])
    for key,part,basis in src.nodes(T):
        p,n,uv,f,c=src.geom(part,basis)
        assert key in ('Narthex_ArchBands','Narthex_ArchSpandrels','Narthex_Vaults')
        slot=src.material(part['material'],'End_',two=True)
        if slot!='End_EndGold':uv=np.clip(uv,.00056,.99944)
        mesh=Piece(key)
        mesh.raw(slot,p,n,uv,f,c,uv)
        mesh.save()
        count+=len(f)
    assert count==68992
    surfaces['End_EndGold']['metres']=[5.9,5.9]
    inspection('HallVaults',[
        stop('Imperial',-45.97,0.,-.013,42.,0.,3.2),
        stop('Under',-43.34,1.652,-.013,81.,-87.,2.5),
        stop('Borders',-43.13,3.46,-.013,54.,87.,2.5),
        stop('Arcade',-43.30,-18.06,-.013,31.,90.,2.6),
        stop('Opposite',-43.67,25.48,-.013,27.,-88.,2.8),
        stop('Entry',-43.14,18.19,-.013,28.,-90.,2.9,True,True)])
