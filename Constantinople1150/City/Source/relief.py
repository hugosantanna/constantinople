"""Broad relief from SRTM via Mapzen, manual period shore mask and local grading.
Meter-space coordinates use east and south, in metres about Hagia Sophia.
Rebuild with python City/Source/relief.py. No network needed.
"""
from geography import *
from PIL import Image,ImageDraw,ImageFont
from math import ceil

# The working plateau has a separate outer horizon mesh. Their shared boundary
# uses identical heights every 32 m. The central 8 m grid is triangulated NW–SE.
X0,Z0,L,STEP=-6144,-4672,8192,8
FAR_X,FAR_Z,FAR_L,FAR_STEP=-12288,-11840,20480,32
# Invented contour along the shore opposite. No modern bridges or seafront fills.
north_edge=[(-6670,-5530),(-5750,-5530),(-5080,-5220),(-4720,-5010),(-3960,-4290),(-3440,-3680)]
bank=[(-5910,-5940),(-5180,-5700),(-4620,-4950),(-3750,-4670),(-2845,-3950),
      (-2490,-3690),(-2350,-3330),(-2260,-3190),(-2060,-3000),(-1820,-2830),(-1550,-2650),(-1250,-2490),
      (-991,-2380),(-907,-2225),(-671,-2003),(-480,-1780),(-340,-1633),(-171,-1604),(64,-1613),(292,-1659),
      (521,-1781),(604,-1871),(723,-2070),(884,-2213),(1197,-2308),(1396,-2454),(1720,-2750),(1930,-2865),
      (2330,-3390),(2430,-3980),(2800,-4720),(2977,-5030),(3140,-5780),(3950,-7014),(4360,-7700),(4900,-8910),
      (5000,-9940),(3900,-10750),(3460,-11750),(3340,-14340)]
asia=[(2890,10200),(3330,5390),(3090,3600),(2750,3100),(2850,2300),(2530,1700),(2470,1140),
      (2280,693),(2250,458),(2260,211),(2550,-392),(2600,-1220),(2720,-1410),(3090,-1630),
      (3050,-2220),(3140,-2690),(3500,-3090),(4150,-3980),(4210,-4910),(5250,-6300),(5850,-8700),(6190,-10890),(6680,-14300)]
# Broad adjacent capes are silhouettes. Cut away modern port fill at Yenikapi.
europe=Polygon([(-15100,5450),(-10120,4220),(-7590,3350),(-5980,2690)]+quay_points+list(reversed(north_edge))+
               [(-7210,-6120),(-6630,-6430)]+bank+[(-15100,-14500)]).union(city.buffer(17,quad_segs=3))
asian=Polygon(asia+[(12000,-14300),(12000,10300)])
surface=shp.make_valid(europe.union(asian))
def unit(t):return np.clip(t,0.,1.)
def smooth(t):
    t=unit(t)
    return t*t*(3.-2.*t)
def mix(x,y,t):return x+t*(y-x)
def bounds(poly):
    if poly.geom_type=='Polygon':
        yield poly
    elif poly.geom_type.startswith('Multi') or poly.geom_type=='GeometryCollection':
        for geo in poly.geoms:yield from bounds(geo)
def drawmask(geom,x0,z0,step,shape):
    mask=np.zeros(shape,np.uint8)
    def pts(ring):return np.rint((np.array(ring.coords)-[x0,z0])/step).astype(np.int32)
    for p in bounds(geom):
        cv2.fillPoly(mask,[pts(p.exterior)],1)
        for hole in p.interiors: cv2.fillPoly(mask,[pts(hole)],0)
    return mask
def distmap(mask):
    return cv2.distanceTransform(mask,cv2.DIST_L2,5)
def read_grid():
    # Just retain a small window, including the horizon. Skadi tiles share edges.
    rows=[]
    for u in (41,40):
        cols=[]
        for v in (28,29):
            f=RESEARCH/f'N{u}E0{v}.hgt.gz'
            a=np.frombuffer(gzip.open(f).read(),'>i2').reshape(3601,3601)
            cols.append(a[(3100 if u==41 else 0):(3600 if u==41 else 500),
                          (2800 if v==28 else 0):(3600 if v==28 else 500)].copy())
        rows.append(np.hstack(cols))
    raw=np.vstack(rows).astype('f')
    # Exclude bathymetry and smooth high-return roof/tree clutter away.
    # This is a low-pass estimate, not a bare-earth or a historic survey.
    land=raw>=1
    vals=ndi.gaussian_filter(np.where(land,raw,0),(2.35,3.1))
    count=ndi.gaussian_filter(land.astype('f'),(2.35,3.1))
    return np.maximum(0,vals/np.maximum(.15,count)-6.0)
class Heights:
    def __init__(self,x0,z0,length,step,data):
        self.x0=x0;self.z0=z0;self.length=length;self.step=step
        self.n=int(length/step)+1
        self.h=data
    def interp(self,x,z):
        i=np.clip((np.asarray(x)-self.x0)/self.step,0,self.n-1.0001)
        j=np.clip((np.asarray(z)-self.z0)/self.step,0,self.n-1.0001)
        ix=i.astype('i');jz=j.astype('i')
        a=i-ix;b=j-jz
        nw=self.h[jz,ix];se=self.h[jz+1,ix+1]
        return nw+(se-nw)*np.minimum(a,b)+(self.h[jz,ix+1]-nw)*np.maximum(a-b,0)+(self.h[jz+1,ix]-nw)*np.maximum(b-a,0)
    def y(self,x,z):
        i=max(0,min(self.n-1.0001,(x-self.x0)/self.step))
        j=max(0,min(self.n-1.0001,(z-self.z0)/self.step))
        k=int(i);m=int(j);a=i-k;b=j-m
        h=self.h
        nw=float(h[m,k]);se=float(h[m+1,k+1])
        return nw+(se-nw)*min(a,b)+(float(h[m,k+1])-nw)*(a-b) if a>b else nw+(se-nw)*a+(float(h[m+1,k])-nw)*(b-a)
class Sculpt(Heights):
    def __init__(self,x0,z0,length,step,dem):
        super().__init__(x0,z0,length,step,None)
        self.mask=drawmask(surface,x0,z0,step,(self.n,self.n))
        self.fromsea=ndi.gaussian_filter((distmap(self.mask)-distmap(1-self.mask))*step,1.45)
        xs,zs=np.meshgrid(np.arange(self.n)*step+x0,np.arange(self.n)*step+z0)
        lon,lat=proj.transform(xs,-zs,direction='INVERSE')
        base=ndi.map_coordinates(dem,[(42.-lat)*3600.-3100,(lon-28.)*3600.-2800],order=1,mode='nearest')
        detail=0.
        rng=np.random.default_rng(540)
        for spacing,amp in [(500,1.75),(190,.65),(74,.22),(28,.09)]:
            n=int(length/spacing)
            detail=detail+amp*cv2.resize(rng.normal(size=(n,n)).astype('f'),base.shape,interpolation=cv2.INTER_CUBIC)
        h=np.maximum(base+detail,2.6)
        h=np.minimum(h,2.7+np.maximum(0,self.fromsea)*.27)
        h=mix(h,np.minimum(3.25+np.maximum(0,self.fromsea-44)*.09,h),1.-smooth((self.fromsea-40.)/135.))
        self.h=h.astype('f')
        self.move_land_to_sea()
    def move_land_to_sea(self):
        self.h=mix(self.h,np.maximum(-22.,self.fromsea*.18),1-smooth((self.fromsea+8.)/26.))
    def edit(self,geom,new,falloff=10):
        x,z,u,v=geom.bounds
        pad=falloff+self.step*2
        i=max(0,math.floor((x-pad-self.x0)/self.step));j=max(0,math.floor((z-pad-self.z0)/self.step))
        k=min(self.n,math.ceil((u+pad-self.x0)/self.step));l=min(self.n,math.ceil((v+pad-self.z0)/self.step))
        if i>=k or j>=l:return
        x0=self.x0+i*self.step;z0=self.z0+j*self.step
        m=drawmask(geom,x0,z0,self.step,(l-j,k-i))
        distance=distmap(1-m)*self.step
        weight=1-smooth(distance/max(.01,falloff))
        h=self.h[j:l,i:k]
        if callable(new):new=new(h,distance,i,j)
        h[:]=mix(h,new,weight)
    def flatten(self,x,z,w,d,a,value,falloff):
        self.edit(rect(x,z,w,d,a),value,falloff)
    def grade(self):
        self.edit(waterfront.buffer(16),3.3,64)
        # The incised Lycus floor follows a descending target profile.
        river=LineString(lycus)
        x=np.arange(self.n)*self.step+self.x0
        distance,indices=ndi.distance_transform_edt(1-drawmask(river.buffer(5),self.x0,self.z0,self.step,self.h.shape),return_indices=True)
        profile=np.interp(x[indices[1]],[-6500,-4900,-4270,-3510,-3100,-2680,-2290,-2140,-2010],
                         [48,38,31,24,19,14,8,2.2,.4])
        d=distance*self.step
        self.h=mix(self.h,np.minimum(self.h,profile+np.maximum(0,d-10)*.095),1-smooth(d/178.))
        self.h=mix(self.h,profile-.5,(1-smooth(d/28.))*(self.mask==1))
        # Monumental terraces. No claim of precision in historic ground levels.
        self.flatten(-35,-8,201,168,hs_axis,34.2,64)
        self.flatten(93,-154,104,67,30,36.5,55)
        self.flatten(*aug,125,84,hs_axis,33.8,26)
        self.flatten(*hip_c,388,118,hip_angle,32.2,24)
        self.flatten(*pos(*hip_c,hip_angle,192,0),60,105,hip_angle,26,42)
        self.flatten(*sophia,108,80,hs_axis,34.2,12)
        for name,x,z,a,k,s in sacred[2:]:
            w,d={'apostles':(125,103),'pantokrator':(75,78),'basilica':(60,38),'octagon':(50,38)}.get(k,(44,36))
            value=np.clip(self.y(x,z),6.5,65)
            self.flatten(x,z,w*s,d*s,a,float(value),min(36,w*.48))
        for name,x,z,w,d,a in forums:
            self.flatten(x,z,w,d,a,self.y(x,z),47)
        # Cistern rim and depressed interior. The perimeter masonry is a separate mesh.
        for name,x,z,w,d,a in reservoirs:
            rim=self.y(x,z)+1.0
            self.flatten(x,z,w+13,d+13,a,rim,33)
            self.flatten(x,z,w-10,d-10,a,rim-11,5)
        # Give the aqueduct a nearly level crown and leave the valley visible.
        self.edit(LineString(water_bridge).buffer(10),lambda h,d,i,j:np.minimum(h,57),18)
        # Ditch. The field side is to the left of the south to north control line.
        ditch=west.offset_curve(-54,quad_segs=4)
        self.edit(ditch.buffer(6),lambda h,d,i,j:np.maximum(h-5.2,.42),11)
        for i,(xx,zz) in gates.items():
            u,v=t[i];p,q=t[i+1]
            ang=math.degrees(atan2(q-v,p-u))
            self.flatten(*pos(xx,zz,ang,0,-31),12,92,ang,self.y(xx,zz),10)
        self.h=np.where(self.fromsea<=-8,np.minimum(self.h,-.45),self.h)
        self.h=self.h.astype('f')
def pack(arr):
    return np.round(arr*100).clip(-32760,32760).astype('<i2')
def load():
    return Heights(X0,Z0,L,STEP,np.load(BUILD/'relief.npy'))
def diagram(citygrid):
    g=citygrid
    h=g.h
    gradZ,gradX=np.gradient(h,STEP)
    shade=.95+np.clip(gradZ*.9+gradX*.64,-.45,.45)
    rgb=shade[...,None]*np.stack([112+h*1.42,125+h,82+h*.78],axis=-1)
    rgb[(h%10<.42)&(h>3)]*=.78
    rgb[h<=0]=[51,102,131]
    im=np.clip(rgb,0,255).astype('uint8')
    def polyline(pts,c,w=2):
        cv2.polylines(im,[np.int32((np.array(pts)-[X0,Z0])/STEP)],False,c,w,cv2.LINE_AA)
    for route in [landwall,blach,coast]:polyline(route,(68,47,32),2)
    for _,r in main_routes:polyline(r,(253,221,157),2)
    for name,x,z,w,d,a in reservoirs:polyline(rect(x,z,w,d,a).exterior.coords,(103,48,36),2)
    polyline(water_bridge,(230,237,240))
    polyline(lycus,(80,168,239),1)
    labels=[(n,x,z) for n,x,z,*_ in sacred[:6]]+[('Blachernae',-3250,-3100),('Golden Gate',*gates[9])]
    for n,x,z in labels:
        x=int((x-X0)/STEP);z=int((z-Z0)/STEP)
        cv2.circle(im,(x,z),4,(146,44,22),-1)
        cv2.putText(im,n,(x+5,z),cv2.FONT_HERSHEY_SIMPLEX,.435,(33,16,12),2,cv2.LINE_AA)
        cv2.putText(im,n,(x+5,z),cv2.FONT_HERSHEY_SIMPLEX,.435,(255,253,218),1,cv2.LINE_AA)
    Image.fromarray(im).save(QA/'relief.png')
def build():
    dem=read_grid()
    near=Sculpt(X0,Z0,L,STEP,dem)
    near.grade()
    far=Sculpt(FAR_X,FAR_Z,FAR_L,FAR_STEP,dem)
    assert (X0-FAR_X)%FAR_STEP==(Z0-FAR_Z)%FAR_STEP==0
    x0=(X0-FAR_X)//FAR_STEP;z0=(Z0-FAR_Z)//FAR_STEP
    n=L//FAR_STEP+1
    far.h[z0:z0+n,x0:x0+n]=near.h[::4,::4]
    for v in [near.h[0,:],near.h[-1,:],near.h[:,0],near.h[:,-1]]:
        v[:]=np.interp(np.arange(v.size),np.arange(0,v.size,4),v[::4])
    near.h=pack(near.h).astype('f')/100
    np.save(BUILD/'relief.npy',near.h)
    np.save(BUILD/'horizon.npy',pack(far.h).astype('f')/100)
    diagram(near)
    print('Land area',round(city.area*1e-6,3),'square km')
    print('Height range',near.h.min(),near.h.max())
    print('Cistern rims',[(name,round(near.y(*pos(x,z,a,w/2+4,0)),2)) for name,x,z,w,d,a in reservoirs])
    for name,x,z,*_ in sacred:
        print(name,round(near.y(x,z),1))
    log_sites()
if __name__=='__main__':build()
