"""Architecture of the principal church. Build the lower plan in the local
frame of the aisle study. All tables use metres and the nave floor datum.
"""
from narthex import *
GALLERY=13.40
GAUGE=17.35
PIER=11.2
AXIS_P=15.707
APSE_W=38.833
OUTER=35.85
EAVE=23.56
INNER_W=WEST+.5*WALL_IN
RADIUS=15.71
SPRING=23.654
CORNICE=40.84
DOME_Z=55.54
def paired(p,q):
    p.mesh.save()
    if q is not None:q.mesh.save()
def point_pair(key,*location,mode='Art',df=True):
    p=Frame(Piece(key,mode,df=df),*location)
    q=p.sub(mesh=Piece(key+'Collision','Proxy'))
    return p,q
def skirt(p,length,z=GALLERY):
    """Tiered marble gallery ledge and brackets."""
    for i,(dh,depth,material) in enumerate([(.153,.074,'Black'),(.095,.128,'Giallo'),(.187,.241,'MarbleCut'),(.331,.368,'Proconnesian'),(.083,.501,'Black'),(.114,.627,'Chalk')]):
        p.box(material,0,.5*depth,z-.94+sum([.153,.095,.187,.331,.083,.114][:i]),length+.013,depth+.17,dh+.013,.013,c=.938)
    count=max(1,round(length/.437))
    for j in range(count):
        x=length*((j+.5)/count-.5)
        p.box('MarbleCut',x,.341,z-.764,.213,.326,.344,.042,c=.911)
        p.rod('Giallo',(x,.461,z-.592),(x,.522,z-.592),.067,n=8)

def clip_left(geom,cut):
    """Clip at an assembly joint, interpolating attributes at each new edge.
    Return a triangle soup strictly left of cut in chamber coordinates.
    """
    p,n,uv,f,c=geom
    a=np.concatenate((p,n,uv,c.astype(float)),1)[f]
    hi=a[:,:,0].max(axis=1);lo=a[:,:,0].min(axis=1)
    whole=a[(hi<=cut+.00002)&(lo<cut)].reshape(-1,12)
    new=[]
    for poly in a[(hi>cut+.00002)&(lo<cut-.00002)]:
        result=[]
        for i,v in enumerate(poly):
            u=poly[i-1]
            if (u[0]>cut)!=(v[0]>cut):
                t=(cut-u[0])/(v[0]-u[0])
                result.append(u+t*(v-u))
            if v[0]<=cut:result.append(v)
        for i in range(2,len(result)):new+=[result[0],result[i-1],result[i]]
    if new:whole=np.concatenate((whole,np.asarray(new)))
    return whole[:,:3],whole[:,3:6],whole[:,6:8],np.arange(len(whole),dtype=np.int32).reshape(-1,3),np.clip(whole[:,8:12],0,255).astype('u1')
def central_extension():
    # Released west bay includes a full barrel and spare floor to x=4.25.
    # Mirror only the opposite compartment shells, not capitals or lettering.
    from transfer import Gltf
    transform=np.array([[-1,0,0,-2.35],[0,0,-1,20.75],[0,1,0,0],[0,0,0,1]],dtype=float)
    m=Gltf(SHARED/'SouthAisleBay.glb')
    ext=Piece('Continuation');details={'Floor':(58.,58.),'Wall':(51.5,51.5)}
    for name,raw,T in m.nodes(transform):
        if name in ('Vault','Vault_Strips'):limit=1.
        elif name in ('Arch_Bands','Arch_Spandrels'):limit=-2.83
        elif name.startswith('Wall_') or name=='Floor':limit=-4.25
        else:continue
        p,n,uv,f,c=clip_left(m.geom(raw,T),limit)
        if not len(f):continue
        p[:,0]*=-1;n[:,0]*=-1
        mat=m.material(raw['material'],'Bay_',details,two=True)
        scale=details.get(mat.removeprefix('Bay_'),(1.,1.))
        ext.raw(mat,p,n,uv,f[:,::-1],c,uv*np.asarray(scale))
    ext.save()
    # A second use of the imported assembly across the nave, rotated.
    for key in list(mesh_records):
        if key.startswith('Aisle_') or key=='Continuation':place(key,yaw=180)
    lamp((7.02,-25.85,3.72),'Oil',71,584,2130)
    lamp((6.13,-26.,8.168),'SkyFill',181,1120,5200)
    a,b=point_pair('StoneAisles')
    for i in [0,180]:
        p=a.sub(a=i);q=b.sub(a=i)
        q.box('Collision',7.712,35.256,0.,6.994,1.136,9.449)
        q.slab('Collision',10.82,26.607,0.,13.212,18.625,.289)
        for sign in [-1,1]:
            p.box('GoldVault',sign*14.397,25.876,12.404,6.461,6.398,.436)
            p.box('GoldVault',sign*7.,25.95,12.607,8.76,18.319,.396)
        hang(p,7.021,25.85,12.692,3.267,'Polykandelon_Disc',1.)
        lamp(p.pt(6.119,26.,8.212),'SkyFill',197.,1116,4920)
        for x in (-7.1,0,7.1):
            w=8.2 if x else 6.
            n=3 if x else 2
            starts=[x+(i-.5*(n-1))*1.4 for i in range(n)]
            # Original wall planes are the front-facing lining and reveal. A
            # masonry back completes their thickness and the outer elevation.
            fw=w*.5
            # Bed the first window course (z=4.861) 3 mm into the backing.
            # A gap here exposes the tower linings at each end of the aisle.
            p.box('OldBrick',x,35.347,-.529,w+.006,.982,5.393,c=.932)
            p.box('Blocks',x,35.79,-.676,w+.011,.234,1.368,.02,c=.86)
            out=p.sub(x,35.841)
            shell.ashlar(out,w,0,-.474,5,.476,.194)
            shell.fabric(out,w,.002,2.093,4.541,round(x*4+p.a),.573)
            shell.ledge(out,w,0,4.581,.353,.248,'Bedrock')
            l=x-fw
            for u in starts:
                # The imported marble lining already forms the soffit at
                # r=.575. Leave it proud of the brick backing on both sides.
                p.spandrel('RedBrick',u,35.316,6.12,.587,1.031,7.838,n=16)
                shell.ringwork(p,u,35.849,6.12,.574,.574,.183,.251,'OldBrick',True)
                if u-.575>l:p.box('OldBrick',.5*(l+u-.575),35.342,4.861,u-.575-l,.966,2.956)
                l=u+.575
            p.box('OldBrick',.5*(l+x+fw),35.342,4.861,x+fw-l,.966,2.956)
            p.box('Limestone',x,35.318,7.756,w,1.131,.304,.019,c=.906)
            r=1.1 if x else .8
            p.box('RedBrick',x,35.287,7.979,w,1.076,.519)
            for s in (-1,1):
                width=fw-r
                p.box('OldBrick',x+s*(r+.5*width),35.281,8.472,width+.013,1.09,4.343)
            p.spandrel('RedBrick',x,35.297,9.478 if x else 9.782,r,1.05,12.826)
            shell.ringwork(p,x,35.84,9.478 if x else 9.782,r,r,.188,.278,'PaleBrick')
            p.box('MarbleCut',x,35.822,8.305,2*r+.473,.422,.16,.012,c=.93)
            if x:
                shell.ringwork(p,x,35.843,9.306,2.965,2.844,.154,.421,'RedBrick')
            for s in (-1,1):
                shell.fabric(out.sub(s*(fw-.922)),1.464,.002,8.157,12.337,round(x*53)+s,.639)
        p.box('GoldVault',0,26.37,12.612,22.413,18.69,.529)
        p.box('RedBrick',0,26.374,13.005,22.422,18.861,.351)
        p.box('Chalk',0,26.363,13.324,22.446,18.939,.075)
    paired(a,b)
def main_piers():
    """Four nave-side towers and the four outer stair masses. Clear passages
    across the flanks. The additional western mass is kept free of the bay."""
    import pierlight
    for sx,sy in product((-1,1),repeat=2):
        key='Tower_'+('E' if sx==1 else 'W')+('S' if sy==1 else 'N')
        p,q=point_pair(key)
        for j,(x0,x1,y0,y1) in enumerate([(11.20,18.988,15.557,22.87),(11.2,18.98,28.84,35.837)]):
            cx=(x0+x1)*.5*sx;cy=(y0+y1)*.5*sy
            w=x1-x0;d=y1-y0
            a=p.sub(cx,cy);b=q.sub(cx,cy)
            height=23.628 if j==0 else 23.602
            if j==0:pierlight.body(a,w,d,height,sx)
            else:a.box('PaleBrick',0,0,-.721,w,d,height+.721)
            if j==0:
                # Above springing recess the tower behind the gold tympanum.
                # Continuing the rectangular footing cuts the pendentive.
                a.box('PaleBrick',0,.862*sy,23.595,w,d-1.724,11.691)
            b.box('Collision',0,0,-.27,w+.089,d+.094,13.82)
            for i in range(4):
                length=w if i%2==0 else d
                h=d*.5 if i%2==0 else w*.5
                face=a.sub(a=90*i).sub(y=h)
                inside=(i==0 and sy==-1 or i==2 and sy==1) and j==0
                outer=(i==0 and sy==1 or i==2 and sy==-1) and j==1
                if outer:
                    shell.stair_front(face,w,sx,sy)
                    continue
                if j==1 and i%2:
                    # Stop the side linings inside the outer masonry. Shift
                    # half the cut towards the aisle to keep its end fixed.
                    cut=.12
                    face=face.sub(-sy*face.s*cut*.5)
                    length-=cut
                revet(face,length,8.34,'Pavonazzetto','Giallo',seed=i+sx)
                bands(face,length,7.759,0,.469,.931)
                if inside:
                    a1=face.sub(0,.02)
                    for k in range(4):panel(a1,-.375*length+k*length*.25,.041,8.126,length*.25,4.426,'Giallo','Black','RedMarble' if k%2==0 else 'Verde')
                    skirt(face,length)
                    # Return the cornice around the corner to meet the
                    # gallery fascia without a raw slab end on the nave.
                    turn=sx*sy
                    edge=face.sub(turn*(length*.5+.005),-.552,0,-90*turn)
                    skirt(edge,1.131)
                    pierlight.mouth(face,length,d,sx,sy,True)
                    bands(face,length,22.011,.03,.461,1.48)
                else:
                    # The shaped face of the new passage takes over at the
                    # cornice. Keep an opaque backing and hide it behind
                    # the glass. Beyond the mosaic edges return the lining.
                    if i%2:
                        face.box('End_EndGold',0,-.016,7.995,length+.024,.052,4.917)
                    else:
                        face.box('End_EndGold',0,.017,7.995,length+.024,.094,4.712)
                    face.box('MarbleCut',0,.012,12.649,length+.036,.128,.748,.008)
                    if not j and not i%2:pierlight.mouth(face,length,d,sx,sy,False)
                    else:face.box('GoldVault',0,.022,13.319,length+.022,.098,9.916)
                    bands(face,length,13.323,0,.279,.977)
                if j==0 and not inside:
                    g=face.sub(.872*sy*(1 if i==1 else -1)) if i%2 else face
                    shell.fabric(g,length-(1.745 if i%2 else 0.),.004,25.716,34.454,i+round(sx*27+sy*4),.476)
            shell.abutment(a,w,d,sx,sy,j==1)
        # The covered passages through the pier groups sit on the same axis
        # as the aisle vaults. Construct both gallery and ground intrados.
        a=p.sub(15.094*sx,25.855*sy,0,90)
        # Infill in the depth of the wall. Its underside is higher than
        # the barrel and both faces stop behind the mosaic skin.
        a.spandrel('End_EndGold',0.,0.,7.733,3.038,7.776,13.236,n=54,rise=3.049)
        # At the small gallery passage the underside of the transverse
        # vault springs below the arch in the pier. Stop its inner return
        # inside the gold facing, just above that opening. Keep the full
        # barrel profile at both ends of the aisle.
        z,top,rise,r=17.695,23.241,3.341,3.088
        half=1.862
        seat=acos((25.855-22.92)/r)
        assert z+rise*sin(seat)>pierlight.SPRING+pierlight.R
        angles=[j*pi/28 for j in range(29)]
        angles=[seat]+angles[3:] if sy<0 else angles[:-3]+[pi-seat]
        curve=[(r*cos(t),z+rise*sin(t)) for t in angles]
        a.profile('GoldVault',curve+[(curve[-1][0],top),(curve[0][0],top)],
                  0,2*half,ends=False)
        for s in [-1,1]:
            a.spandrel('GoldVault',0,s*(3.975+half)*.5,z,r,3.975-half,top,n=28,rise=rise)
            a.arch('BlueSmalt',0,s*3.584,z,2.909,.334,.273,n=27,rise=rise-.155)
            a.arch('RedSmalt',0,s*3.356,z,2.973,.147,.09,n=23,rise=rise-.091)
        hang(a,0,0,10.988,3.249,'Lamp_SilverDish',1.1)
        a.slab('MarbleCut',0,0,13.407,6.179,7.945,.301)
        a.box('Lead',0,0,23.152,6.443,8.171,.224,.037)
        shell.ridge_walk(p.sub(15.094*sx,25.84*sy,0,0 if sy>0 else 180))
        a=p.sub(15.094*sx,25.846*sy)
        p.slab('Proconnesian',a.x,a.y,-.017,7.961,6.233,.271,.014,c=.88,offset=True)
        q.slab('Collision',a.x,a.y,-.015,7.962,6.263,.297)
        paired(p,q)

def nave_arcades():
    # Claude note 9. Fit the floor to the exact line where the two exports
    # meet at 17.35 m from the nave axis to avoid a two-metre overlap.
    from transfer import Gltf,detail_layers
    source=json.loads((SHARED/'NaveArcade.placement.json').read_text(encoding='utf8'))
    assert source['anchor']['local_xyz']==[0.,-GAUGE,0.]
    assert source['azimuth_of_local_plus_x_deg_clockwise_from_true_north']==303.5
    ignore=set(source['context_objects_to_drop_on_integration']+source['placeholder_objects'])
    trans=np.array([[-1.,0.,0.,0.],[0.,0.,-1.,GAUGE],[0.,1.,0.,0.],[0.,0.,0.,1.]])
    detail_layers()
    details={'Shafts':(31.5,27.2),'Floor':(68.,37.),'MarbleWhite':(13.,18.),'Capital':(11.,11.),'Spandrel':(49.,9.)}
    batches={};audit={}
    for suffix in ('','.collision'):
        proxy=bool(suffix)
        model=Gltf(SHARED/('NaveArcade'+suffix+'.glb'))
        for name,prim,T in model.nodes(trans):
            if name in ignore or name.startswith('Context_'):continue
            p,n,uv,f,c=model.geom(prim,T)
            if name=='Floor' or name=='UCX_NaveArcade_Floor':
                swap=lambda v:v[:,[1,0,2]]
                p,n,uv,f,c=clip_left((swap(p),swap(n),uv,f,c),GAUGE)
                p,n=swap(p),swap(n)
            if proxy:
                key='Walk';mat='Collision'
            else:
                raw=model.doc['materials'][prim['material']]['name']
                if name.startswith('Column_'):key='_'.join(name.split('_')[:2])
                elif name.startswith('Lamp_'):key='Glass' if raw=='LampGlass' else 'Lamps'
                elif name.startswith('Wall_'):key='Arches'
                else:key=name
                mat=model.material(prim['material'],'Naos_',details,two=True)
                if raw=='LampGlass':
                    surfaces[mat].update(thin=True,opacity=.37)
                if raw=='LampFlame':
                    loc=.5*(p.max(0)+p.min(0))
                    for i in (-1,1):lamp((i*loc[0],i*loc[1],loc[2]+.11),'Oil',17.,411,2100)
            key='Naos_'+key
            if key not in batches:batches[key]=Piece(key,'Proxy' if proxy else 'Art',cast=key!='Naos_Glass',df=key not in ('Naos_Lamps','Naos_Glass'),nanite=key!='Naos_Glass')
            scale=details.get(mat.removeprefix('Naos_'),(1.,1.))
            batches[key].raw(mat,p,n,uv,f,c,uv*np.asarray(scale))
            audit[name]=[np.round(p.min(0),4).tolist(),np.round(p.max(0),4).tolist(),mat,len(f)]
        del model
    for key,p in batches.items():
        p.save();place(key,yaw=180)
    emit(OUT/'ArcadeImport.json',audit)
    print('Arcade, visible groups',sum(1 for k in audit if 'UCX_' not in k),'collision helpers',sum(1 for k in audit if 'UCX_' in k))
def opus_panel(p,x,y,z,w,mat='Pavonazzetto',rim='Verde'):
    p.slab('Proconnesian',x,y,z-.019,w,w,.115,.009,c=.911)
    p.slab('Black',x,y,z-.016,w-.083,w-.083,.074,.003)
    p.slab(rim,x,y,z-.012,w-.186,w-.186,.071,.005)
    for j in range(4):
        a=p.sub(x,y,z-.01,j*90)
        a.floorpoly('Giallo',[(.074,w*.45),(w*.45,w*.45),(w*.45,.074)],.005,.036)
        a.floorpoly('Black',[(.143,w*.434),(w*.434,w*.434),(w*.434,.13)],.009,.039)
        a.drum(mat,.322*w,.322*w,-.004,.102*w,.021,n=21)
        a.ring('Giallo',.322*w,.322*w,.013,.109*w,.011,n=23)
        for i in range(6):
            b=a.sub(a=15*i)
            b.floorpoly('Giallo' if i%2 else 'RedMarble',[(.346*w,0),(.412*w,.025*w),(.404*w,.067*w)],.011,.028)
    p.drum('Chalk',x,y,z-.009,.359*w,.012,n=32)
    for r,m,d in [(.328,'Black',.011),(.317,'Giallo',.014),(.303,mat,.018)]:p.drum(m,x,y,z-.007,r*w,d,n=36)
def omphalion(p):
    # Ring of discs in square sockets and multiple sizes of tessellae in the
    # spandrels, in the south-east part of the nave. Not a tessera survey.
    p.slab('Black',0,0,.007,5.493,5.553,.11,.017,c=.942)
    for i in range(4):
        a=p.sub(a=90*i)
        for k,(r,m) in enumerate([(2.66,'Chalk'),(2.592,'Verde'),(2.505,'Giallo')]):
            a.slab(m,0,r,.009+.001*k,2*r+.112,.096,.083,.005,c=.92)
        for j in range(13):
            a1=a.sub((j-6)*.365,2.344,.011)
            a1.floorpoly('Giallo' if j%2 else 'Proconnesian',[(-.167,.09),(.164,.09),(0,-.135)],.005,.033)
            a1.floorpoly('Verde' if j%2 else 'Porphyry',[(-.125,-.047),(-.011,.065),(.12,-.043)],.007,.037)
        for j in range(6):
            a1=a.sub(-1.849+.636*j,1.971,.018)
            a1.drum('Giallo',0,0,-.017,.258,.032,n=24)
            a1.drum(['Verde','Porphyry','Chalk','RedMarble','Proconnesian','Pavonazzetto'][(i+j)%6],0,0,-.013,.222,.031,n=24)
        a2=a.sub(1.339,1.396,.018)
        a2.drum('Chalk',0,0,-.033,.462,.052,n=24)
        a2.drum('Verde',0,0,-.029,.427,.055,n=24)
        a2.drum('Giallo' if i%2 else 'RedMarble',0,0,-.027,.369,.056,n=24)
    for j,(r,m) in enumerate([(1.607,'Verde'),(1.579,'Giallo'),(1.517,'Black'),(1.386,'Chalk'),(1.322,'Black'),(1.253,'Proconnesian')]):
        p.drum(m,0,0,-.017,r,.044+j*.002,n=64)
    for i in range(64):
        a=p.sub(a=360*i/64)
        a.floorpoly('Giallo' if i%2 else 'RedMarble',[(1.412,0),(1.505,-.069),(1.505,.068)],.036,.046)
def floor_field(p,x0,x1,y0,y1,z=-.011,dx=1.42,dy=3.46):
    n=max(1,round((x1-x0)/dx));m=max(1,round((y1-y0)/dy))
    sx=(x1-x0)/n;sy=(y1-y0)/m
    p.slab('Mortar',.5*(x0+x1),.5*(y0+y1),z-.032,x1-x0+.01,y1-y0+.01,.246)
    for i in range(n):
        for j in range(m):
            r=p.sub(x0+sx*(i+.5),y0+sy*(j+.5),z,90)
            color=shade(p.rng.uniform(.726,.951),p.rng.uniform(.02,.077))
            a='MarbleCut' if p.rng.random()<.083 else 'Proconnesian'
            r.slab(a,0,0,p.rng.uniform(-.003,.003),sy-.01,sx-.008,.114,.011,c=color,offset=True,chip=1.311)
        if i%7==0:p.mesh.flush()
def nave_floor():
    p,q=point_pair('GreatPavement')
    q.slab('Collision',0.,0.,-.003,76.07,34.829,.302)
    # Keep a narrow underlap at matching cuts. Dressed rectangular slabs.
    floor_field(p,-12.807,12.807,-11.353,11.353)
    floor_field(p,-37.948,-12.798,-17.432,17.432)
    floor_field(p,12.798,38.282,-17.432,17.432)
    for i,x in enumerate([-26.392,-12.626,1.723,15.541]):
        half=16.309
        a=p.sub(x,0)
        for m,w,h in [('Black',.622,.009),('Giallo',.593,.013),('Verde',.551,.021)]:
            for j in range(8):
                a.slab(m,0,half*((j+.5)*.25-1),h,w,half*.25-.006,.076,.004,offset=True)
    for x in [-18.31,21.31]:
        for s in [-1,1]:
            opus_panel(p,x,10.313*s,.026,1.931,'RedMarble')
    omphalion(p.sub(9.831,8.284,.023))
    for s in [-1,1]:
        p.slab('Black',0,11.308*s,.007,25.681,.128,.047,.003)
        p.slab('Proconnesian',0,11.182*s,.009,25.674,.146,.073,.004)
    paired(p,q)
def aisle_inspection():
    steps=[]
    # Through all five openings in both directions around a fixed nave axis.
    for side in [1,-1]:
        for k,xx in enumerate([-9.14,-4.687,0.,4.697,9.138]):
            x=side*xx
            enter=1 if k%2==0 else -1
            y0,y1=(13.372,23.81) if enter>0 else (23.81,13.372)
            if k==0 and side<0:
                steps.extend([stop('_Return',9.138,13.37,0,0,-90,.01,False),
                    stop('_South',.316,6.683,0,0,-90,.01,False),
                    stop('_Centre',.316,0,0,0,-90,.02,False),
                    stop('_North',.316,-6.683,0,0,-90,.01,False)])
            steps.append(stop('_From'+str(side)+str(k),x,y0*side,0.,6,side*enter*90,.021,len(steps)==0))
            steps.append(stop(('South' if side==1 else 'North')+str(k+1),x,y1*side,0.,22,-90*side*enter+.8,1.137,False))
    inspection('Arcades',steps)
    inspection('NaveStart',[
        stop('FromNave',6.,13.15,0,17,144.812,1.69),
        stop('FromAisle',.6,18.95,0,13.85,-57.591,1.31),
        stop('Facing',.261,8.341,0,25,88.3,1.31),
        stop('Greens',-5.608,16.03,0,21,9,1.41),
        stop('Base',-5.491,16.641,0,-29,13,1.211),
        stop('Fillet',-3.544,17.011,0,3,13,1.12),
        stop('High',-5.15,14.,0,67,51,1.357),
        stop('Join',-1.074,18.855,0,68,52,1.37),
        stop('Return',-7.607,28.581,0,9,-41,1.63),
        stop('OtherSide',-6.,-13.15,0,16.61,-35.2,1.6),
        stop('Centred',0,0,0,18,87,1.49)])
def lower_plan():
    nave_arcades();nave_floor();central_extension();main_piers();aisle_inspection()
