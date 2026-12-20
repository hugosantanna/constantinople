"""Measured opening and cladding checks for Hagia Sophia.

Run this after world.py. With --campaign, use the First Hill placements
and the same uncropped sanctuary assets. This checks the geometry sent
to the importer, including the automatic removal of coplanar triangles.
It is not a reconstruction of the state of any light in a given year.
"""
import argparse
import json
from collections import Counter
from functools import lru_cache
from math import cos, pi, radians, sin, tan

import numpy as np

import apse
import pierlight
import sight
import sophia_trim
import stonework as sw


def field(width,straight,rise,margin=.143,pitch=.025):
    """A rectangle plus a head. Ignore the bearing of the stone frame."""
    r=width*.5-margin
    h=rise-margin
    z,x=np.mgrid[margin:straight+h:pitch,-r:r:pitch]
    keep=(x/r)**2+(np.maximum(0.,z-straight)/h)**2<1.
    return x[keep,None],z[keep,None]


class Survey:
    def __init__(self,world,folder,bounds=((-57.,-38.,2.),(51.,38.,61.))):
        self.folder=folder
        self.scene=sight.Probe(manifest=world,folder=folder,bounds=bounds)
        self.report=Counter()
        self.errors=[]

    def clear(self,label,pts,direction,depth):
        d,i=self.scene.cast(pts,direction)
        self.report[label]+=len(d)
        bad=d<depth
        if bad.any():
            j=np.argmin(d)
            self.errors.append((label,int(bad.sum()),self.scene.names[i[j]],
                                (pts[j]+np.broadcast_to(direction,pts.shape)[j]*d[j]).round(4).tolist()))

    def weather(self,label,pts,direction,surfaces,depth,*,required=False):
        """Reject exposed surfaces or require a finish, including back faces."""
        s=self.scene
        hit=s.engine.run(np.ascontiguousarray(pts,'f'),
                         np.broadcast_to(direction,pts.shape).astype('f',order='C'),output=True)
        self.report[label]+=len(pts)
        groups=s.names[hit['geomID']]
        for name in np.unique(groups):
            ids=np.flatnonzero(groups==name)
            if name=='Sky':
                self.errors.append((label,len(ids),'gap',pts[ids[0]].round(3).tolist()))
                continue
            slots=materials(name,self.folder if name.startswith('FH_') else sw.DATA)[hit['primID'][ids]]
            ink=np.array(s.world['meshes'][name]['materials'])[slots]
            near=hit['tfar'][ids]<depth
            found=np.isin(ink,surfaces)&near
            bad=ids[~found if required else found]
            if len(bad):
                j=bad[0]
                point=pts[j]+hit['tfar'][j]*np.broadcast_to(direction,pts.shape)[j]
                self.errors.append((label,len(bad),name,point.round(4).tolist()))
        return hit


@lru_cache(maxsize=24)
def materials(key,folder=sw.DATA):
    return sight.read_mesh(key,folder)[1][:,3].copy()


def glazing(world,key):
    # Non-shadowing lights are exported as independent triangle fans.
    # Derive their width, plane and azimuth from the file, in metres.
    v,f=sight.read_mesh(key)
    n=23 if key=='ConchLights' else 27
    for name,x,y,z,yaw,sx,sy,sz,*_ in world['actors']:
        if name!=key:continue
        assert sx==sy==sz==1.,key
        a=radians(yaw)
        m=np.array([[cos(a),sin(a),0.],[-sin(a),cos(a),0.],[0.,0.,1.]])
        for fan in f.reshape(-1,n,4):
            tri=v[fan[:,:3]]
            assert np.allclose(tri['pos'][:,0],tri['pos'][0,0]),name
            pts=tri['pos'][:,1]@m+[x,y,z]
            out=-tri['normal'][0,1]@m
            across=np.cross(out,[0.,0.,1.])
            span=pts@across
            origin=out*(pts[0]@out)+across*.5*(span.min()+span.max())+[0.,0.,pts[:,2].min()]
            yield origin,out,across,np.ptp(span),np.ptp(pts[:,2])


def high(test):
    counts=Counter()
    for key in ('ConchLights','DrumLattices','Lattices'):
        for base,d,u,w,h in glazing(test.scene.world,key):
            if key=='Lattices':name='Tympanum'
            elif key=='DrumLattices':name='Drum'
            elif base[2]>30.:name='Axial'
            elif base[0]>38.:name='Apse'
            else:name='Corner'
            counts[name]+=1
            x,z=field(w,h-.5*w,.5*w)
            pts=base+x*u+z*np.array([0.,0.,1.])
            # Stand clear of the horizontal bars. For the apse follow
            # the raking reveal, whose head is lower on the side of the nave.
            test.clear(name,pts+.24*d,d,2.13 if name=='Tympanum' else 1.87)
            inward=-d
            if name=='Apse':
                # The screen is .422 m above the opening in the mosaic.
                # Trace each point towards the same height on the curved
                # mouth, rather than running into the back of the head.
                radial=(base-[apse.X,0.,apse.BASE])@d
                mouth=np.sqrt(apse.R**2*(1-((z+apse.REVEAL[0])/apse.H)**2)-x*x)
                inward=inward-[0.,0.,apse.GRILLE_RISE]/(radial-mouth)
            test.clear(name,pts+.24*inward,inward,1.48)
            if name=='Corner':
                # Look toward the sky over the outer apron. A more distant
                # gallery roof can legitimately enter a horizontal view.
                test.clear('Up over the apron',pts+.24*d,d+[0.,0.,tan(pi/18)],4.)
    assert counts=={'Axial':10,'Apse':5,'Corner':20,'Drum':40,'Tympanum':24},counts


def drum_joint(test):
    """A thin annulus seen from the nave. UE culls back faces, while
    Embree returns both sides. Skip back-facing sheets of lead before
    accepting the first opaque surface in front of the sky.
    """
    s=test.scene
    az,elev=np.mgrid[-180.:180.:.05,69.37:69.8:.004].reshape(2,-1)
    a,h=np.radians(az),np.radians(elev)
    v=np.column_stack((np.cos(a)*np.cos(h),np.sin(a)*np.cos(h),np.sin(h)))
    eye=np.broadcast_to([0.,0.,1.62],v.shape)
    label='Drum crown joint'
    test.report[label]+=len(v)
    remaining=np.full(len(v),48.)
    for _ in range(8):
        d,_,n=s.cast(eye,v,normal=True)
        miss=d>remaining
        if miss.any():
            j=np.argmax(miss)
            test.errors.append((label,int(miss.sum()),'gap',v[j].round(6).tolist()))
            return
        # The mesh is stored in Unreal winding, opposite to the normal
        # used by Embree. Follow only the remaining back faces.
        back=(v*n).sum(axis=1)<0
        # The collar between the top of the grilles and the curved cap
        # must roll into the wall. A downward-facing shelf at this height
        # casts a dark wedge even when the shell passes the sky check.
        height=eye[:,2]+v[:,2]*d
        shelf=(~back)&(height>44.5)&(height<44.831)&(
            np.hypot(n[:,0],n[:,1])<.001*np.abs(n[:,2]))
        if shelf.any():
            j=np.argmax(shelf)
            point=eye[j]+v[j]*d[j]
            test.errors.append((label,int(shelf.sum()),'shelf',point.round(5).tolist()))
            return
        if not back.any():return
        v=v[back]
        step=d[back]+.000035
        eye=eye[back]+v*step[:,None]
        remaining=remaining[back]-step
    raise AssertionError((label,'unresolved back faces',len(v)))


def drum_lining(test):
    # Check both shoulders above every light from the inside. Behind the
    # rib and the marble, bare brick must not show through the gold.
    a,x,z=np.mgrid[0:40:1,.787:1.125:.023,43.91:44.694:.018].reshape(3,-1)
    a=(a+.5)*2*pi/40
    u=np.column_stack((np.cos(a),np.sin(a),np.zeros_like(a)))
    d=np.column_stack((-np.sin(a),np.cos(a),np.zeros_like(a)))
    s=test.scene
    for side in (-1,1):
        pts=u*x[:,None]*side+13.*d+z[:,None]*[0.,0.,1.]
        hit=s.engine.run(np.ascontiguousarray(pts,'f'),np.ascontiguousarray(d,'f'),output=True)
        test.report['Drum shoulders']+=len(pts)
        names=s.names[hit['geomID']]
        assert np.all(names=='GreatDome'),Counter(names)
        slots=materials('GreatDome')[hit['primID']]
        ink=np.array(s.world['meshes']['GreatDome']['materials'])[slots]
        assert np.all(ink=='GoldVault'),('shoulders',side,Counter(ink))


def soffits(test):
    # The exposed 575 mm marble soffit in the imported bay and in its
    # mirror should be the only lining here, with brick set back.
    x,y,t=np.meshgrid([-8.5,-7.1,-5.7,-.7,.7,5.7,7.1,8.5],
                      [35.572,35.622,35.670,35.712],np.arange(.157,3.,.031))
    rays=np.stack((np.cos(t),np.zeros_like(t),np.sin(t)),-1).reshape(-1,3)
    for side in (-1,1):
        pts=np.stack((x,side*y,np.full_like(x,6.12)),-1).reshape(-1,3)
        d,i=test.scene.cast(pts,rays)
        test.report['Marble soffit']+=len(pts)
        names=test.scene.names[i]
        good=np.char.startswith(names,'Aisle_WindowWall')|np.char.startswith(names,'Continuation')
        assert np.all(good&(d>.568)&(d<.577)),('soffits',side,Counter(test.scene.names[i]))


def lower(test):
    # Independent model coordinates also catch a missing or displaced light.
    def opening(label,p,dx,dy,w,h,rise):
        x,z=field(w,h,rise,.25,.032)
        d=np.array([dx,dy,0.])
        pts=p+x*np.array([dy,-dx,0.])+z*np.array([0.,0.,1.])
        for side in (-1,1):
            # Keep a daylight court beyond the east windows. It is
            # possible to clear the grille itself yet still face a wall.
            depth=3.71 if dx==1 and side==1 else .694
            test.clear(label,pts+.364*d*side,d*side,depth)
        # Across the frame plane at least some rays meet the grille and
        # some pass through its cells. Painting a hole over a wall fails.
        depth,_=test.scene.cast(pts-.364*d,d)
        fraction=(depth<.728).mean()
        assert .08<fraction<.89,(label,p,fraction)
    axes=(-27.18,-20.874,-14.203,-7.166,0.,7.166,14.203,20.874,27.18)
    edges=[-31.09]+[(x+y)*.5 for x,y in zip(axes,axes[1:])]+[31.09]
    for a,y,b in zip(edges,axes,edges[1:]):
        end=abs(y)>27.
        opening('West screen',[-48.19,y,9.714],-1,0,b-a-1.923-(.37 if end else 0.),
                10.578-9.714,1.534 if end else 1.678)
    for side in (-1,1):
        y0=side*(19.331+32.448)*.5
        for j in range(-2,3):
            opening('East aisle',[38.562,y0+j*1.926,2.576],1,0,1.657,3.166,.873)
        opening('East high',[38.562,y0,8.078],1,0,9.63,9.784-8.078,2.396)
        opening('East gallery',[38.562,y0,13.978],1,0,13.117*.718,19.225-13.978,3.141)
        for wing in (-1,1):
            opening('Side gallery',[wing*6.861,side*35.312,13.978],0,side,
                    8.722*.718,19.225-13.978,3.141)
            # Above the balustrade, right through the pier to the gallery.
            tower=('E' if wing>0 else 'W')+('S' if side>0 else 'N')
            if tower in pierlight.INFILL:continue
            x,z=field(2.02,17.67-15.18,1.01,.16,.016)
            pts=[wing*14.75,side*15.20,15.18]+x*[1.,0.,0.]+z*[0.,0.,1.]
            test.clear('Pier passage',pts,np.array([0.,side,0.]),8.03)


def grille_seats(test):
    """The open ends of the marble bars must lie inside the arch."""
    def check(centre,normal,r,h,cols,rows):
        # Sample both corners at the outer face. The horizontal bars
        # taper from 82 to 54 mm and the uprights from 84 to 56 mm.
        grid=[]
        for x in np.linspace(-r,r,cols+1)[1:-1]:
            z=h*np.sqrt(1-(x/r)**2)
            for edge in (-.039,.039):
                grid.extend((x+edge,z+dz) for dz in np.arange(-.01,.141,.003))
        for z in np.linspace(0,h,rows+1)[1:-1]:
            x=r*np.sqrt(1-(z/h)**2)
            for edge in (-.038,.038):
                for side in (-1,1):
                    grid.extend((side*(x+dx),z+edge) for dx in np.arange(-.01,.141,.003))
        # Follow the stone all the way around the opening. The line
        # near its outer edge also tests the seat against the brick.
        theta,offset=np.mgrid[.008:pi-.008:256j,.002:.147:12j]
        grid.extend(zip(((r+offset)*np.cos(theta)).ravel(),
                        ((h+offset)*np.sin(theta)).ravel()))
        d=np.asarray(normal,float)
        x,z=np.array(grid).T
        pts=centre+np.outer(x,[d[1],-d[0],0.])+np.outer(z,[0.,0.,1.])
        for side in (-1,1):
            dist,_=test.scene.cast(pts+side*.31*d,-side*d)
            test.report['Grille ends']+=len(pts)
            misses=dist>.62
            if np.any(misses):
                test.errors.append(('Grille ends',int(misses.sum()),pts[misses][0].round(4).tolist()))

    # The great west lunette and all six high triplets of the east
    # and side galleries. These are exported centres in district metres.
    check([-38.142,0.,24.303],[-1,0,0],7.126,6.387,48,22)
    for side in (-1,1):
        check([38.601,side*25.8895,19.225],[1,0,0],4.517503,2.97,30,10)
        for wing in (-1,1):
            check([wing*6.861,side*35.351,19.225],[0,side,0],2.939698,2.97,21,10)


def turret_slits(test):
    # Six blind recesses, including the two formerly buried in the
    # lunette shoulders. Check the frame and the dark backing separately.
    x,z=np.mgrid[-.346:.35:.031,-.15:1.018:.031].reshape(2,-1,1)
    for side in (-1,1):
        for j in (-1,0,1):
            theta=0. if j==side else radians(180+j*77.)
            d=np.array([cos(theta),sin(theta),0.])
            base=[-36.705,9.603*side,29.382+.318*((j+1+side)%3)]
            pts=base+1.91*d+x*[-d[1],d[0],0.]+z*[0.,0.,1.]
            test.clear('Turret slit',pts,d,1.73)
            middle=(np.abs(x)<.12)&(z>.091)&(z<.512)
            dist,i=test.scene.cast(pts[middle[:,0]],-d)
            assert np.all((dist>.21)&(dist<.31)),('turret',side,j,dist.min(),dist.max())
            assert np.all(test.scene.names[i]=='UpperWesternWindows')


def roof_drains(test):
    """Cover the stone tails but leave the lined spout open past the eave."""
    # The western roof laps over two outlets. Check the four corner
    # assemblies independently as well as the visible face of the full roof.
    corners={'CrownEN','CrownES','CrownWN','CrownWS'}
    roof=sight.Probe(manifest=test.scene.world,filter=lambda name,meta:name in corners)
    # Avoid the folded edge between the buried heel and the free outlet.
    u,y=np.meshgrid(np.linspace(-.018,.018,5),
                    np.r_[np.linspace(-.24,-.03,9),np.linspace(.22,.77,9)])
    u,y=u.ravel(),y.ravel()
    down=np.tile(np.array([0.,0.,-1.],'f'),(len(y),1))
    for sx,ew in ((1,'E'),(-1,'W')):
        for sy,ns in ((1,'S'),(-1,'N')):
            crown='Crown'+ew+ns
            for x,k in ((19.619,.911),(33.752,1.),(38.244,.829)):
                for offset in (-.171,0.,.171):
                    pts=np.column_stack((sx*x+k*(offset+u),sy*(36.19+k*y),np.full_like(u,26.)))
                    stone=(y>0)&(offset!=0.)
                    for scene in (roof,test.scene):
                        hit=scene.engine.run(pts.astype('f'),down,output=True)
                        test.report['Drain rails']+=len(y)
                        names=scene.names[hit['geomID']]
                        ok=names==crown
                        if ew=='W' and x>38.:
                            ok|=(names=='UpperWesternWindows')&(y<0)
                        for name in np.unique(names[ok]):
                            ids=np.flatnonzero(ok&(names==name))
                            slots=scene.world['meshes'][name]['materials']
                            seen=np.asarray(slots)[materials(name)[hit['primID'][ids]]]
                            ok[ids]=seen==np.where(stone[ids],'Bedrock','Lead')
                        if not np.all(ok):
                            test.errors.append((crown,'drain',int((~ok).sum()),pts[~ok][0].round(4).tolist()))


def apse_return(test):
    # The semicircle below the lettering must hide the separate headings
    # and backing of the five outer wall facets.
    brick=('OldBrick','PaleBrick','RedBrick','Lead','Bedrock')
    a,z=np.mgrid[-89.85:89.95:.3,23.116:23.302:.006].reshape(2,-1)
    a=np.radians(a)
    d=np.column_stack((np.cos(a),np.sin(a),np.zeros_like(a)))
    pts=np.column_stack((np.full_like(a,apse.X),np.zeros_like(a),z))
    test.weather('Apse lining',pts,d,brick+('Proconnesian',),7.5)
    u,z=np.mgrid[6.433:7.193:.002,23.083:23.864:.012].reshape(2,-1)
    # Follow the narrow black stone line across each step and the lower
    # impost, where a sliver of disconnected moulding survived before.
    line=[(6.075,22.575),(6.585,22.575),(6.585,22.837),(7.1,22.837)]
    cuts=[np.linspace(a,b,92) for a,b in zip(line,line[1:])]
    y,h=np.concatenate(cuts+[np.linspace((6.11,22.251),(7.10,22.251),161)]).T
    for side in (-1,1):
        pts=np.column_stack((np.full_like(u,35.5),side*u,z))
        test.weather('Inscription returns',pts,np.array([1.,0.,0.]),brick,4.5)
        pts=np.column_stack((np.full_like(y,35.5),side*y,h))
        test.weather('Apse fillets',pts,np.array([1.,0.,0.]),('Black',),1.50,required=True)


def tympanum_return(test):
    # Across both ends of both window banks, from the gold arch to the
    # face of the tympanum. The two projecting stone sills cross the trim.
    y,z=np.mgrid[16.638:16.913:.007,23.464:34.732:.026].reshape(2,-1)
    for side in (-1,1):
        for end in (-1,1):
            pts=np.column_stack((np.full_like(y,end*10.98),side*y,z))
            test.weather('Tympanum returns',pts,np.array([end,0.,0.]),
                         ('PaleBrick','OldBrick','RedBrick'),.21)


def exterior(test):
    lining=('GoldVault','End_EndGold','RedSmalt','BlueSmalt','Smalt')
    def face(lo,hi,z0,z1,x,y,dx,dy):
        u,z=np.mgrid[lo:hi:.019,z0:z1:.013].reshape(2,-1)
        return np.column_stack((x+u*dy,y-u*dx,z)),np.array([dx,dy,0.])
    def check(label,*args,depth=9.):
        test.weather(label,*face(*args),lining,depth)
    for side in (-1,1):
        for wing in (-1,1):
            check('Gallery eaves',-6.11,6.11,23.071,23.419,wing*27.,side*38.,0.,-side)
        check('Aisle eaves',-3.31,3.31,22.998,23.439,45.,side*15.997,-1.,0.)
        check('Bishops field',-10.8,10.8,26.692,26.771,0.,side*21.,0.,-side)
        check('East corner',-.037,.037,7.63,22.98,37.972,side*39.,0.,-side,depth=3.21)
    # Crown and two haunches of the western lunette.
    check('West crown',-1.16,1.16,31.453,31.889,-41.,0.,1.,0.)
    for side in (-1,1):
        check('West haunch',-.051,.051,27.162,27.217,-41.,side*6.257,1.,0.,depth=4.)


def porch_screen(test,base):
    """Four marble grids below the loft, the side arches and the barrel."""
    into=np.array([0.,1.,0.])
    for sign in (-1,1):
        for left,right,cols in ((.078,1.152,5),(1.602,2.296,4)):
            # Keep the samples off the bars and close to the outer columns.
            width=(right-left)/cols
            height=1.831/8
            def centres(n,pitch):
                return (np.arange(n)[:,None]*pitch+np.linspace(.046,pitch-.046,7)).ravel()
            x,z=np.meshgrid(left+centres(cols,width),3.05+centres(8,height))
            pts=base+np.column_stack((sign*x.ravel(),np.full(x.size,-11.86),z.ravel()))
            test.clear('Screen cells',pts,into,2.1)
            test.clear('Screen cells',pts+2.1*into,-into,2.1)
            # A missing grid passes the empty-space test. Trace each bar.
            rails=np.arange(1,8)*height
            uprights=np.arange(1,cols)*width
            x=np.r_[uprights,np.full(len(rails),.5*width)]
            z=np.r_[np.full(len(uprights),.5*height),rails]
            pts=base+np.column_stack((sign*(left+x),np.full(len(x),-9.99),3.05+z))
            test.weather('Screen bars',pts,-into,['MarbleCut'],.35,required=True)

        # Test the intrados and all 21 front stones of each side opening.
        x,z=np.mgrid[-1.199:1.2:.018,0:1.106:.018]
        inside=(x/1.215)**2+(z/1.109)**2<1.
        pts=base+np.column_stack((sign*5.258+x[inside],np.full(inside.sum(),-11.81),3.693+z[inside]))
        test.clear('Screen side arches',pts,into,2.22)
        j,t,r=np.mgrid[0:21,-.32:.33:.16,.045:.214:.04].reshape(3,-1)
        a=(j+.5+t)*pi/21
        pts=base+np.column_stack((sign*5.258+(1.279+r)*np.cos(a),
                                  np.full(len(a),-11.78),3.693+(1.166+r)*np.sin(a)))
        for accent,material in ((True,'Giallo'),(False,'MarbleCut')):
            test.weather('Screen arch faces',pts[((j-10)%4==0)==accent],into,
                         [material],.547,required=True)
        # The brick shoulders must extend behind the two flanking piers.
        for edge in (-1,1):
            x,z=np.mgrid[1.293:1.327:.002,5.044:5.119:.004].reshape(2,-1)
            pts=base+np.column_stack((sign*5.258+edge*x,np.full_like(z,-11.77),z))
            test.weather('Screen bearings',pts,into,['OldBrick'],1.,required=True)

    # The ceiling beneath the inaccessible loft must be continuous.
    x,y=np.mgrid[-7.3:7.3:.036,.51:2.49:.029].reshape(2,-1)
    pts=base+np.column_stack((x,y-10.592,np.full_like(x,4.686)))
    d,ids=test.scene.cast(pts,(0.,0.,1.))
    valid=np.isin(test.scene.names[ids],['PorchesOfOctagon','Fit_Chain_Medium_1m'])
    bad=(d>1.08)|(~valid)
    test.report['Porch vault']+=len(d)
    if bad.any():
        j=np.flatnonzero(bad)[0]
        test.errors.append(('Porch vault',int(bad.sum()),test.scene.names[ids[j]],pts[j].round(3).tolist()))


def gallery_daylight(test,world):
    """Check that daylight reaches the medallion and stops below the lead."""
    x,y=np.mgrid[-1.:1.:.03,-1.:1.:.03]
    disk=x*x+y*y<.85**2
    aim=np.column_stack((x[disk],y[disk],np.full(disk.sum(),3.549)))
    aim/=np.linalg.norm(aim,axis=1)[:,None]
    for sx in (-1,1):
        for sy in (-1,1):
            name='OuterBay'+('East' if sx>0 else 'West')+('South' if sy>0 else 'North')
            centre=np.array([sx*27.028,sy*25.841,19.4])
            fills=[p for p in world['lights'] if p[3]=='SkyFill' and np.linalg.norm(centre-p[:3])<.01]
            if len(fills)!=1:
                test.errors.append((name,'daylight count',len(fills)))
                continue
            x0,y0,z0,_,power,radius,temp=fills[0]
            reach=radius/100.
            if z0+reach>=23.518 or not (0<power<=60):
                test.errors.append((name,'daylight exceeds the vault allowance'))
            d,ids=test.scene.cast([x0,y0,z0],aim)
            bad=(test.scene.names[ids]!=name)|(d<3.48)|(d>=reach)
            if bad.any():test.errors.append((name,'vault occlusion',int(bad.sum())))
            test.report['Gallery daylight']+=len(d)


def check_seats(house,world):
    """Probe the actual top slab around the six baptistery benches."""
    def local(actor):
        x,y=actor[1:3]
        return actor[0]=='BenchMarble' and -40.<x<-19. and 39.<y<61.

    seats=[a for a in world['actors'] if local(a)]
    if len(seats)!=6:house.errors.append(('baptistery benches',len(seats)))
    stone=sight.Probe(manifest=world,folder=house.folder,
                      filter=lambda name,desc:name=='BenchMarble')
    body=sight.Probe(False,manifest=world,folder=house.folder,
                     filter=lambda name,desc:name in ('SouthOctagonCollision','PorchesOfOctagonCollision'))
    for _,x,y,z,yaw,*_ in seats:
        a=np.radians(yaw)
        u=np.array([np.cos(a),np.sin(a),0.])
        v=np.array([-np.sin(a),np.cos(a),0.])
        seat=np.array([x,y,z+.455])
        for n,t,half,span in ((v,u,.319,1.02),(u,v,1.0775,.26)):
            for normal in [n,-n]:
                # Behind the north seats the sill is only 42 mm away.
                start=seat+(half+.018)*normal+np.linspace(-span,span,101)[:,None]*t
                d,_=stone.cast(start,-normal)
                h,_=body.cast(start,-normal)
                house.report['Seat edges']+=len(d)
                if np.any((d>.025)|(h>d+.003)|(d-h>.012)):
                    house.errors.append(('seat edge',x,y,normal.round(2).tolist()))


def check_facing(house,world):
    """Walkable height around the square shell and the projecting apse."""
    def shell(visual,key):
        return sight.Probe(visual,manifest=world,folder=house.folder,
                           filter=lambda name,desc:name==key)

    display=shell(True,'SouthOctagon')
    gates=shell(True,'MetalworkSideOfFont')
    body=shell(False,'SouthOctagonCollision')
    core=np.array([-29.182,50.803,-.009])
    x,z=np.mgrid[-7.606:7.61:.008,.214:2.151:.009].reshape(2,-1)
    for side,(nx,ny) in [('North',(0,-1)),('South',(0,1)),('East',(1,0)),('West',(-1,0))]:
        n=np.array([nx,ny,0.])
        across=np.array([ny,-nx,0.])
        pts=core+10.07*n+x[:,None]*across+z[:,None]*[0.,0.,1.]
        facade,_=display.cast(pts,-n)
        wall,_=body.cast(pts,-n)
        # Compare only the near wall. Each open door is a separate mesh.
        hit=facade<2.704
        if side in ('North','West'):hit&=np.abs(x)>1.165
        count=int(hit.sum())
        if count<340000:house.errors.append(('missing facade',side,count))
        house.report['Font wall contact']+=count
        # A ledge protects the entire height under it. Compare a vertical
        # column with the most projecting trim in that column, including
        # three samples (24 mm) either side to allow for its bevels. The open
        # door leaves project past the jambs, so check that lane separately.
        height=len(np.arange(.214,2.151,.009))
        depth=facade
        if side in ('North','West'):
            # An open leaf or handle can legitimately project past the
            # wall plane. Include its silhouette in the stand-off test.
            metal,_=gates.cast(pts,-n)
            depth=np.minimum(facade,metal)
        column=depth.reshape(-1,height).min(axis=1)
        padded=np.pad(column,3,mode='edge')
        envelope=np.minimum.reduce([padded[i:i+len(column)] for i in range(7)])
        # The simplified profile of the raised handle allows a further
        # 8 mm at its rounded corner. Retain the 12 mm limit on stone.
        bronze=(depth<facade).reshape(-1,height).any(axis=1)
        tolerance=np.repeat(np.where(bronze,.020,.012),height)
        excess=(np.repeat(envelope,height)-wall)>tolerance
        if side in ('North','West'):excess&=np.abs(x)>1.477
        bad=hit&((wall-depth>.003)|excess)
        if bad.any():
            j=np.flatnonzero(bad)[0]
            house.errors.append(('exposed trim or excess collision',side,
                                 int(bad.sum()),(pts[j]-facade[j]*n).round(4).tolist()))
        if side in ('North','West'):
            lane=(np.abs(x)<.987)&(z<1.92)
            house.report['Font doorway']+=int(lane.sum())
            if np.any(wall[lane]<4.17):house.errors.append(('door clearance',side))

    # Cast from the clear walking ring toward the walls and back at
    # the font. Check the bronze separately so the open panels cannot
    # mask an uncovered jamb. Ignore sky beyond the two portals.
    angle=np.radians(np.arange(0.,360.,.2))
    radial=np.column_stack((np.cos(angle),np.sin(angle),np.zeros_like(angle)))
    for label,scene,radius,base,top,step,minimum in [
            ('Room lining',display,2.46,.218,1.974,.021,135000),
            ('Open bronze',gates,2.46,.218,1.974,.021,4400),
            ('Font rim',shell(True,'MarbleFont'),-1.63,.18,1.391,.016,136000)]:
        heights=np.arange(base,top,step)
        start=core+abs(radius)*radial+heights[:,None,None]*[0.,0.,1.]
        vec=radial*np.sign(radius)
        d,_=scene.cast(start,vec)
        h,_=body.cast(start,vec)
        hit=d<7.4
        count=int(hit.sum())
        house.report[label]+=count
        if count<minimum:house.errors.append((label,'missing samples',count))
        bad=hit&(h>d+.003)
        if bad.any():
            i,j=np.argwhere(bad)[0]
            house.errors.append((label,'exposed',int(bad.sum()),
                                 (start[i,j]+d[i,j]*vec[j]).round(4).tolist()))

    # The four north porch piers have a wider base and a projecting
    # chalk belt. Compare their profiles on every approach.
    masonry=shell(True,'PorchesOfOctagon')
    piers=shell(False,'PorchesOfOctagonCollision')
    # Start just outside each pier so the neighbouring colonnette
    # cannot intercept the probe in the narrow space between bases.
    rim=radial/np.maximum(abs(radial[:,0])/.637,abs(radial[:,1])/.760)[:,None]
    for dx in (-7.076,-3.44,3.44,7.076):
        for height in (.244,.692,1.206):
            start=core+[dx,-10.592-.048,height]+rim
            d,_=masonry.cast(start,-radial)
            h,_=piers.cast(start,-radial)
            house.report['Porch bases']+=len(h)
            bad=(d>.242)|(h>d+.003)|(d-h>.021)
            if bad.any():
                house.errors.append(('pier base',dx,height,int(bad.sum())))

    # The former RearView position put the capsule centre 2 mm outside
    # the limestone. A forced start can bypass the normal movement sweep.
    stops=json.loads((sw.TESTS/'Returns.json').read_bytes())['stops']
    rear,=[s for s in stops if s[0]=='RearView']
    eye=np.array(rear[1:4])+[0.,0.,1.44]
    angle=np.radians(np.arange(360))
    v=np.column_stack((np.cos(angle),np.sin(angle),np.zeros_like(angle)))
    for scene in (display,body):
        d,_=scene.cast(eye,v)
        house.report['RearView clearance']+=len(d)
        if not .32<d.min()<.60:house.errors.append(('rear test position',float(d.min())))


def bed_joints(radius,rise):
    """Radial mortar at the true breaks between adjacent voussoirs."""
    for light in (-1,0,1):
        for j in range(1,15):
            angle=j*pi/15
            shared=(1 if j<8 else -1)*light<1
            for t in np.linspace(.018,.224,9):
                x=(radius+.026+t)*cos(angle)
                z=(rise+.033+t)*sin(angle)
                if shared and (abs(x)>radius-.014 or z<.370):
                    continue
                yield light*radius*2+x,z

        # Between the curved frame and the first edge of the facing.
        for j in range(1,16):
            angle=j*pi/16
            x=(radius+.011)*cos(angle)
            z=(rise+.011)*sin(angle)
            if abs(x)<radius-.020 and (light*x>0 or z>.27):
                yield light*radius*2+x,z
    # The two arches split above each shared springer on the capital.
    for x in (-radius,radius):
        for z in np.linspace(.37,.52,9):
            yield x,z


def baptistery(house,world):
    """Trace the southwest octagon and the upper porch as one assembly."""
    # This outbuilding is beyond the church probe's southern limit.
    test=Survey(world,house.folder,bounds=((-41.,39.,2.3),(-17.,62.,10.)))
    base=np.array([-29.182,50.803,-.009])
    up=np.array([0.,0.,1.])

    @lru_cache(maxsize=2)
    def face_colours(carrier):
        v,f=sight.read_mesh(carrier)
        return v['rgba'][:,:3].copy(),f[:,:3].copy()

    def triple(label,axis,offset,start,end,width,sill,rise,carrier,screen):
        normal=np.array([*axis,0.])
        side=np.array([normal[1],-normal[0],0.])
        point=base+side*offset+start*normal
        step=width/3
        # Three middle cells of each light. Leave space beside the capitals.
        straight=7.718-sill
        rows=round((straight+rise)/.229)
        spacing=(straight+rise)/rows
        x,z,i,j,b=np.meshgrid(np.linspace(-.036,.036,5),np.linspace(-.033,.033,5),
                              np.arange(-1,2),np.arange(-1,2),np.arange(rows))
        u=i*step+j*step/5+x
        v=(b+.5)*spacing+z
        inside=((j*step/5)/(.5*step-.133))**2+(np.maximum(0.,v-straight)/(rise-.15))**2<1.
        pts=point+u[inside,None]*side+(sill+v[inside,None])*up
        test.clear(label,pts,normal,end-start)
        test.clear(label,pts+(end-start)*normal,-normal,end-start)
        # Missing windows must also fail. Check two uprights in every light.
        offsets=step*(np.arange(-1.,2.)[:,None]+np.array([-.1,.1])).reshape(-1,1)
        bars=point+offsets*side+(sill+.5*spacing)*up
        distance,ids=test.scene.cast(bars,normal)
        bad=(np.abs(distance+start-screen)>.06)|(test.scene.names[ids]!=carrier)
        test.report['Font uprights']+=len(distance)
        if bad.any():test.errors.append((label,'missing or buried uprights',int(bad.sum())))

        # Each pair of adjacent lights shares the two springing stones
        # above the capital. Probe either side of the joint and its axis.
        face=7.602 if carrier=='SouthOctagon' else 11.091
        radius=.5*step
        edge=base+normal*(face+.23)+up*7.718+side*offset
        # The red wedges use the unjointed mineral texture and a
        # fired-clay vertex tint. A wall tile prints mortar across a block.
        probes={'Cream':[],'Mortar':[]}
        feet=[]
        for light in (-1,0,1):
            for j in range(15):
                angle=(j+.5)*pi/15
                sign=1 if j<7 else -1
                index=min(j,14-j)
                shared=sign*light<1
                x=(radius+.148)*cos(angle)
                z=(rise+.155)*sin(angle)
                if shared and index<2:
                    if sign<0:continue
                    x,z=radius,(.086,.195)[index]
                elif shared and index==2:
                    # The first separate blocks taper to a mortar joint.
                    x=sign*(radius-.033)
                    z=(rise+.033+x/cos(angle)-radius-.026)*sin(angle)
                centre=edge+side*(light*step+x)+up*z
                if shared and index<2:feet.append(centre)
                probes['Cream' if j in (1,7,13) else 'Mortar'].append(centre)
        for material,points in probes.items():
            # An isolated hit on the wall used to hide an entire red wedge.
            # Allow at least 4 mm of relief above the local wall plane.
            samples=np.array(points)[:,None,:]+np.array([0.*up,side,-side,up,-up])*.011
            hit=test.weather('Font arch blocks',samples.reshape(-1,3),-normal,
                             [material],.226,required=True)
            if material=='Mortar':
                if np.any(test.scene.names[hit['geomID']]!=carrier):
                    test.errors.append((label,'missing clay face'))
                    continue
                colours,triangles=face_colours(carrier)
                rgb=colours[triangles[hit['primID']]].astype(float)
                red,green,blue=rgb.reshape(-1,3).T
                if np.any((red<110)|(red<2*green)|(blue>=green)):
                    test.errors.append((label,'lost fired clay tint'))
        points=np.array(feet)[:,None,:]+np.outer([-.011,0.,.011],side)
        distance,_=test.scene.cast(points,-normal)
        test.report['Joined springers']+=distance.size
        if np.ptp(distance,axis=1).max()>.0001:
            test.errors.append((label,'split springer above shared capital'))

        # Inspect the recessed seams as well as the faces. A wall atlas
        # behind a head prints horizontal courses through the radial joints.
        porch=carrier=='PorchesOfOctagon'
        x,z=np.array(list(bed_joints(radius,rise))).T
        points=edge+np.outer(x,side)+np.outer(z,up)
        allowed=['Mortar','Proconnesian'] if porch else ['Mortar']
        hit=test.weather('Font arch mortar',points,-normal,allowed,.229,required=True)
        if np.all(test.scene.names[hit['geomID']]==carrier):
            ids=hit['primID']
            slots=materials(carrier)[ids]
            bed=np.array(world['meshes'][carrier]['materials'])[slots]=='Mortar'
            # The white inner trim remains proud of the porch bed.
            local=x-step*np.clip(np.rint(x/step),-1,1)
            trim=porch & ((local/(radius+.050))**2+(z/(rise+.062))**2<1.)
            if np.any(bed==trim):
                test.errors.append((label,'mortar or inner trim',int((bed==trim).sum())))
            if np.any(bed):
                depth=.23-hit['tfar'][bed]
                if np.any(abs(depth-(.024 if porch else .003))>.0005):
                    test.errors.append((label,'misplaced mortar bed'))
                colours,triangles=face_colours(carrier)
                red,green,blue=colours[triangles[ids[bed]]].astype(float).reshape(-1,3).T
                if np.any((green<.65*red)|(blue<.52*red)):
                    test.errors.append((label,'clay tint in mortar'))
        else:
            test.errors.append((label,'wrong arch mesh'))

    for label,axis,sill in (('South',(0,1),6.274),('West',(-1,0),6.866),
                            ('North',(0,-1),6.274),('East',(1,0),6.866)):
        # On the north, continue through the second screen to the courtyard.
        triple('Font '+label,axis,0.,5.98,11.37 if label=='North' else 10.98,
               3.478,sill,.579,'SouthOctagon',7.387)
    for j in (-1,0,1):
        triple('Porch screen',(0,-1),j*4.432,8.23,11.37,
               3.182 if j else 3.478,6.274,.53 if j else .579,'PorchesOfOctagon',10.916)
    # The hip of the attached porch must terminate inside the east wall.
    y,z=np.mgrid[42.535:43.055:.005,7.31:7.695:.005].reshape(2,-1)
    pts=np.column_stack((np.full_like(y,-23.182),y,z))
    d,ids=test.scene.cast(pts,(1.,0.,0.))
    bad=(d<.79)|(d>.99)|(test.scene.names[ids]!='PorchesOfOctagon')
    test.report['Porch end wall']+=len(pts)
    if bad.any():test.errors.append(('Porch end wall',int(bad.sum()),'exposed roof or missing brick'))
    # Both ornamental pairs on the west return sit clear of the lead.
    for sign in (-1,1):
        y,z=np.mgrid[3.432:5.41:.016,6.642:6.69:.006].reshape(2,-1)
        test.clear('West flashing',base+np.column_stack((-np.full_like(y,8.55),sign*y,z)),
                   (1.,0.,0.),.875)
    porch_screen(test,base)
    house.report.update(test.report)
    house.errors.extend(test.errors)


def main():
    options=argparse.ArgumentParser(description=__doc__)
    options.add_argument('--campaign',action='store_true')
    args=options.parse_args()
    folder=sw.OUT/'Campaign'/'Scene' if args.campaign else sw.DATA
    world=json.loads((folder/'world.json').read_bytes())
    # Both maps resolve existing church meshes from Art/Scene.
    sophia_trim.check(world)
    sophia_trim.conch_bearings(world,glazing(world,'ConchLights'))
    test=Survey(world,folder)
    high(test)
    drum_joint(test)
    drum_lining(test)
    soffits(test)
    lower(test)
    grille_seats(test)
    turret_slits(test)
    roof_drains(test)
    apse_return(test)
    tympanum_return(test)
    exterior(test)
    baptistery(test,world)
    check_facing(test,world)
    check_seats(test,world)
    gallery_daylight(test,world)
    for key,count in test.report.items():print(f'{key:22s} {count:8,d} rays')
    assert not test.errors,test.errors
    print(f'{sum(test.report.values()):,d} clear checks on the exported church.')


if __name__=='__main__':main()
