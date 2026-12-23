"""Read the game geometry and check the surface, vertex coverage and UVs."""
from stonework import DATA,VERTEX
from pathlib import Path
import numpy as np
import json,sys,apse

def mesh(key,source,record):
    file=DATA/(key+'.regia')
    header,nv,nf,nm=np.fromfile(file,dtype='<i4',count=4)
    assert header==115023 and len(record['materials'])==nm
    points=np.fromfile(file,dtype=VERTEX,offset=16,count=nv)
    faces=np.fromfile(file,dtype='<i4',offset=16+nv*VERTEX.itemsize).reshape((-1,4))
    assert len(faces)==nf
    selected=faces[faces[:,3]==record['materials'].index(source),:3]
    return points[np.unique(selected)],points[selected]

def apse_measure(tri):
    """Invert the baked UVs at plate landmarks, including actual interpolation
    and opacity. Compare arc distances on the mesh with table on p.118.
    The tiny changes of longitude between measures are not extra height."""
    art=tri['detail'].astype('f8')*np.array([600.,900.])
    xy=tri['pos'].astype('f8')
    alpha=tri['rgba'][:,:,3]/255.
    def locate(x,y):
        delta=art-np.array([x,y])
        w=delta[:,:,[0]]*delta[:,[1,2,0],1:]-delta[:,:,[1]]*delta[:,[1,2,0],:1]
        w=w[:,:,[0]][:,[1,2,0],0]
        use=(abs(w.sum(1))>1.e-8)&((w>=-1.e-8).all(1)|(w<1.e-8).all(1))
        weights=w[use]
        assert len(weights),(x,y)
        weights/=weights.sum(1)[:,None]
        op=(alpha[use]*weights).sum(1)
        best=op.argmax()
        assert op[best]>.87,(x,y,op[best])
        q=weights[best]@xy[use][best]
        t=np.arctan2((q[2]-apse.BASE)/apse.H,(q[0]-apse.X)/apse.R)
        return q,apse.arc(t),apse.R*np.arcsin(q[1]/apse.R)
    def check(label,reading,length,tol=.006):
        assert abs(reading-length)<tol,(label,reading,length)
        print(label,'%.3f m'%reading)
    a,b=locate(294,22),locate(285.5,876)
    check('Halo to footstool',b[1]-a[1],4.89)
    c=a[0]-b[0]
    angle=np.degrees(np.arctan2(c[2],-c[0]))
    assert abs(angle-30.)<.06,angle
    print('Inclination %.2f deg'%angle)
    for label,u,v,size in [
        ('Hood to left foot',65,831,4.39),('Head',65,168,.53),
        ('Child excluding halo',254,621,1.99),('Head of child',254,318,.34)]:
        check(label,locate(294,v)[1]-locate(294,u)[1],size)
    for label,x,y,r,size in [
        ('Full breadth',285.5,493,258.5,3.18),('Nimbus',294,125,105,1.04),
        ('Child nimbus',294,279,55.5,.565),('Footrest front',249,846,198,2.34)]:
        check(label,locate(x+r,y)[2]-locate(x-r,y)[2],size)

def portrait_area(key,record,materials):
    """Check the actual material assignment, joins and projected features."""
    import donors
    import donor_glass as dg
    recipe=materials[dg.MATERIAL]
    assert [recipe[k] for k in ('colorMap','normalMap','armMap','mosaic')]==[
        'DonorGlass_C','DonorGlass_N','DonorGlass_M','Panel_Emperors_C']
    v,tri=mesh(key,dg.MATERIAL,record)
    assert (v['rgba'][:,3]==255).all()
    assert np.allclose(v['normal'],[0.,1.,0.])
    assert np.allclose(v['uv'],v['detail'],atol=.000002)
    assert (v['detail']>0).all() and (v['detail']<1).all()
    assert abs(v['pos'][:,1]-31.429).max()<.00002
    top=donors.BASE_V+donors.BASE/donors.HEIGHT_ART
    parts=dg.layout(donors.WIDTH_ART,donors.HEIGHT_ART,top)
    # Each author's eye line points towards the centre of the panel.
    # Count the area of each cut independently, including its neckline.
    total=0.
    for i,(shape,xy,uv) in enumerate(parts):
        cells=tri[(tri['detail'][:,:,0].mean(axis=1)>.5)==i]
        assert ((cells['detail'][:,:,0]>.5)==i).all()
        corners=cells['pos'].astype('f8')[:,:,[0,2]]+[43.2705,0.]
        delta=corners[:,1:]-corners[:,0:1]
        signed=np.linalg.det(delta)
        assert (signed>0).all() and abs(.5*sum(signed)-shape.area)<.00001
        # Invert the colour map at both pupils, cross, gem, lips and jaw.
        controls=([(485,408),(631,418),(545,112),(543,223),(544,581),(510,675)],
                  [(1141,436),(1282,417),(1237,120),(1237,228),(1244,583),(1276,667)])
        poses=[]
        for target in controls[i]:
            face=cells['detail'].astype('f8')*dg.STUDY_SIZE
            axes=face[:,1:]-face[:,0:1]
            weight=np.einsum('ij,ijk->ik',target-face[:,0],np.linalg.inv(axes))
            weights=np.column_stack([1.-weight.sum(axis=1),weight])
            inside=(weights>=-.000001).all(axis=1)
            assert inside.any(),(i,target)
            poses.append((corners[inside][0]*weights[inside][0,:,None]).sum(0))
        angle=np.degrees(np.arctan2(*(poses[1]-poses[0])[::-1]))
        assert abs(angle-(-19.6,24.1)[i])<1.,(i,angle)
        total+=.5*sum(signed)
        print(('Justinian','Constantine')[i],len(cells),'triangles, eye line %.2f degrees'%angle)
    return total

def audit(key,source,record,materials):
    mat='Panel_'+source
    recipe=materials[mat].copy()
    assert recipe.pop('mosaic')==mat+'_C'
    assert recipe==materials['GoldVault'],(key,recipe)
    v,tri=mesh(key,mat,record)
    x,y,z=v['pos'].astype('f8').T
    d={'ImperialWall':lambda:x+38.35+.5*1.781+.151,
       'SouthPorch':lambda:y-35.126+4.272-.575,
       # The bronze gate has a shallow cap. Keep these design dimensions
       # independent of the generator so a changed soffit fails the audit.
       # Court datum -0.298 + spring 10.677 + arch 5.431 + drum 2.246.
       'ChalkePiers':lambda:(np.sqrt(((x-47.8)**2+(y-138.07)**2)/5.431**2+((z-18.056)/2.731)**2)-1.)*5.431,
       'Chalke':lambda:y-138.07+12.071+.5*1.547,
       'Sanctuary':lambda:(np.sqrt(((x-apse.X)**2+y*y)/apse.R**2+((z-apse.BASE)/apse.H)**2)-1.)*apse.H,
       'Axial0':lambda:np.hypot(y,z-23.654)-(np.sqrt(15.762**2-13.958**2)-.074),
       'GreatDome':lambda:(np.sqrt((x*x+y*y)/16.037**2+((z-44.831)/10.709)**2)-1.)*16.037}
    if key=="Sanctuary":apse_measure(tri)
    if key=='ChalkePiers':
        # The panel must cover the full rise, down to the springing ring.
        assert abs(min(z)-18.056)<.000025 and abs(max(z)-20.787)<.000025
        # Looking straight up while walking from the church toward +Y,
        # the top of the image is toward -Y and the right side toward -X.
        u,vv=v['detail'].T
        live=(v['rgba'][:,3]>225)
        assert (y[live & (vv<.22)]<138.07).all()
        assert (x[live & (u>.76)]<47.8).all()
        for corner in [(.12,.84),(.88,.84),(.41,.11),(.61,.12)]:
            assert np.min(np.linalg.norm(v['detail'][live]-corner,axis=1))<.025,corner
    deviation=np.max(np.abs(d[key]()))*1000.
    if key=='Axial0':
        assert (min(y)>-.0001 if source=='Gabriel' else max(y)<.0001),(source,min(y),max(y))
        # The width is a linear distance down the barrel, the height
        # follows its soffit. Exclude the halo for the recorded height.
        art=v['detail'].astype('f8')
        live=(v['rgba'][:,3]>192)&(art[:,1]<.965)&(art[:,1]>.10)
        height=np.arctan2(z-23.654,abs(y))*(np.sqrt(15.762**2-13.958**2)-.074)
        for coord,value,limits,expected in [
            (0,x,(.084,.918),3.48),(1,height,(.079,.982),4.90)]:
            f=np.polyfit(art[live,coord],value[live],1)
            span=abs(np.diff(np.polyval(f,limits))[0])
            assert abs(span-expected)<.001,(source,span)
        print(source,'calibrated span 3.48 × 4.90 m, local Y range',round(min(y),3),round(max(y),3))
    tint=v['rgba'][:,3]
    blended=np.count_nonzero((tint>0)&(tint<255))
    assert min(tint)==0 and max(tint)==255 and blended>=120,(key,blended)
    ink=v['detail'][:,1]<0
    if key=='SouthPorch':
        # Incised capitals are a separate pigment in the same surface.
        # The -1 letters and -2 red border have their own constant UV1.
        import donors
        text=tri['detail'][:,:,1]==-1.
        rim=tri['detail'][:,:,1]==-2.
        for segment in (text,rim):
            assert np.all(segment==segment[:,:1]) and segment.any()
        assert np.array_equal(text|rim,tri['detail'][:,:,1]<0.)
        assert np.all(v['detail'][ink,0]==.5) and np.all(tint[ink]==255)
        assert abs(max(x)-min(x)-2.*donors.R)<.0001
        assert abs(max(z)-min(z)-donors.HEIGHT)<.0001
    else:assert not ink.any()
    assert (v['detail'][~ink]>0).all() and (v['detail'][~ink]<1).all()
    # Verify winding, near-unit normals, and a nonsingular physical UV
    # everywhere including the pole. The binary format uses reversed indices.
    l=np.linalg.norm(v['normal'],axis=1)
    assert max(abs(l-1))<1.e-5
    dx=tri['pos'][:,1:,:]-tri['pos'][:,:1,:]
    area=np.cross(dx[:,1],dx[:,0])
    norm=np.linalg.norm(area,axis=1)
    cosine=np.sum(area*tri['normal'][:,0],axis=1)/norm
    uv=tri['uv'].astype('f8')*materials[mat]['metres']
    deriv=uv[:,1:,:]-uv[:,:1,:]
    density=np.abs(np.linalg.det(deriv))/norm
    assert min(cosine)>.989 and min(density)>.975 and max(density)<1.68
    # Coincident corners share the same tile courses and normals everywhere.
    # At a pigment boundary, compare the mapping only on the same side.
    points=np.round(v['pos'].astype('f8')*1e4).astype('i4')
    _,first,indices=np.unique(points,axis=0,return_index=True,return_inverse=True)
    reference=v[first[indices.ravel()]]
    for channel in ('uv','normal'):
        assert np.allclose(v[channel],reference[channel],atol=1.e-4),(key,channel)
    if key=='SouthPorch':
        inside=donors.lunette(donors.R-donors.MARGIN,donors.BASE+donors.MARGIN).area
        expected=donors.lunette(donors.R,donors.BASE).area
        assert abs(.5*norm[rim[:,0]].sum()-(expected-inside))<.0001
        assert abs(.5*norm.sum()+portrait_area(key,record,materials)-expected)<.0002
        assert abs(.5*norm[text[:,0]].sum()-donors.titles().area)<.0001
        # The four green ground bands deliberately differ in RGB.
        pair=np.column_stack((points,ink,v['detail'][:,1]==-2.))
        _,first,indices=np.unique(pair,axis=0,return_index=True,return_inverse=True)
        reference=v[first[indices.ravel()]]
        assert np.array_equal(tint,reference['rgba'][:,3])
        assert np.allclose(v['detail'],reference['detail'],atol=1.e-4)
    else:
        for channel in ('rgba','detail'):
            assert np.allclose(v[channel],reference[channel],atol=1.e-4),(key,channel)
    assert deviation<.025,(key,deviation)
    print(f'{key}  {source}  {len(tri)} faces  {blended} blended corners  {deviation:.5f} mm max vertex error  UV area {min(density):.3f}-{max(density):.3f}')

def run(path):
    d=json.loads(path.read_text('utf8'))
    materials=d.get('materials') or d['surfaces']
    for key,source in [('ImperialWall','RoyalLunette'),('SouthPorch','Vestibule'),('Chalke','Chalkites'),('ChalkePiers','Triumph'),('Sanctuary','Apse'),('GreatDome','Pantokrator'),('Axial0','Gabriel'),('Axial0','Michael')]:
        audit(key,source,d['meshes'][key],materials)

if __name__=='__main__':
    run(Path(sys.argv[1]) if len(sys.argv)>1 else DATA/'world.json')
