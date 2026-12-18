"""The released historic lighting kit in the walking build.
A single material and texture instance is reused for each finish in all GLBs.
Thin glass goes into its own translucent component. Floor wax is excluded.
"""
from transfer import *
from mason import Frame
DATAFILE=SHARED/'Lighting'/'LightingKit.report.json'
catalog=json.loads(DATAFILE.read_text(encoding='utf8'))
AXES=np.array([[1.,0.,0.,0.],[0.,0.,1.,0.],[0.,1.,0.,0.],[0.,0.,0.,1.]])
def simple_fixture(key,far=False):
    if 'Fit_'+key in mesh_records:return
    model=Gltf(DATAFILE.parent/catalog[key]['lod1' if far else 'lod0']['file'])
    geom=Piece('Fit_'+key,cast=not key.startswith('Chain_'),df=False)
    glass=Piece('Glazing_'+key,cast=False,df=False,nanite=False)
    for obj,raw,T in model.nodes(AXES):
        if obj.endswith('WaxFloor'):continue
        i=raw['material']
        m=model.doc['materials'][i]['name']
        target=geom
        if m=='Flame':
            mat=finish('Fit_Flame',0xdb872e,.42,glow=[13.,5.16,1.35],both=True)
        elif m=='Glass':
            target=glass
            mat=finish('Fit_SodaGlass',0x97b6a8,.162,.021,both=True,thin=True,opacity=.312)
        else:mat=model.material(i,'Fit_',two=m in ('LampFill','Wax','Soot'))
        xyz,n,uv,t,c=model.geom(raw,T)
        target.raw(mat,xyz,n,uv,t,c)
    geom.save(False)
    if glass.vertices:glass.save(False)
def fixtures():
    for item in ['Polykandelon_Disc','Polykandelon_Cross','Lamp_SilverDish','Lamp_GlassSingle','Candelabrum_Standing','Chain_Medium_1m','Chain_Large_1m','Chain_Rod_1m','Suspension_Roundel','Hook_Large']:
        simple_fixture(item,item.startswith('Chain_'))
def hang(p,x,y,ceiling,base=3.09,what='Lamp_SilverDish',power=1.,size=1.,a=0.,chain=True):
    item=catalog[what]
    anchor=base-item['lowest_m']*size
    large=what.startswith('Polykandelon')
    q=p.sub(x,y,anchor,a)
    q.instance('Fit_'+what,k=size,limit=92. if large else 58.)
    if 'Glazing_'+what in mesh_records:q.instance('Glazing_'+what,k=size,limit=45. if large else 26.)
    if power:
        xx,yy,zz,_=item['lights'][0]
        strength=88 if large else 18 if 'Silver' in what else 12
        lamp(q.pt(xx*size,-yy*size,zz*size),'Oil',strength*power,706 if large else 388,2130)
    if not chain:return
    gap=ceiling-anchor
    if gap<.02:return
    chainname='Chain_Large_1m' if large else 'Chain_Medium_1m'
    count=max(1,round(min(gap,6.)))
    run=min(gap,6.003)
    d=run/count
    for j in range(count):
        q.instance('Fit_'+chainname,0,0,(j+1)*d,j*90.,(1.,1.,d),limit=65. if large else 42.)
    if gap>run:q.rod('Iron',(0,0,run-.04),(0,0,gap+.012),.012 if large else .008,n=6)
    if large:
        q.instance('Fit_Suspension_Roundel',0,0,.768,90.,limit=53.)
        q.instance('Fit_Hook_Large',0,0,gap,limit=43.)
def standard(p,proxy,x,y,z=0,a=0,power=1.):
    p.instance('Fit_Candelabrum_Standing',x,y,z,a,limit=47.)
    if proxy:proxy.drum('Collision',x,y,z-.044,.184,1.48,n=8)
    if power:lamp(p.pt(x,y,z+1.688),'Oil',12*power,337,2010)
