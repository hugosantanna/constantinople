"""Small working purse and belt. Lengths are in metres in the rest pose."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import interp1d
from figure import unitrow
from footwear import discard


def girdle(suit,ring,weight):
    n=len(ring)
    d=unitrow((ring-[0.,.021,0.])*[1.,1.,0.])
    z=np.array([0.,0.,1.])
    shade=suit.leather*[1.14,1.36,1.48]
    # Radius / elevation / finish. Turn both edges in toward the tunic.
    path=np.array([[-10,-10,.47],[-6,-13,.59],[-2,-14,1.12],[-.4,-13.7,1.43],
                   [0,-12,1.05],[-.3,-10,.85],[0,-8,.97],[.1,0,1.],
                   [0,8,.94],[-.3,10,.88],[0,12,1.06],[-.5,13.7,1.39],
                   [-2,14,1.04],[-6,13,.55],[-10,10,.47]])
    r,h,t=path.T[:,:,None]
    a=np.arange(n)*2.*np.pi/n
    strip=ring+.001*(r[:,:,None]*d+h[:,:,None]*z)
    patina=t*(.97+.067*np.sin(a*9.+1.34)+.047*np.cos(a*23.))
    suit.sheet('Cobbler',strip,weight,patina[:,:,None]*shade,scale=.20,tag='girdle')
    # Taper the free end over the anchored end of the belt.
    cols=np.arange(-21,5)
    rows=np.arange(2,13)
    tail=strip[rows[:,None],cols].copy()
    taper=np.clip(1.-np.arange(len(cols))*.32,0.,1.)
    tail+=d[cols]*(.0026-.0009*taper)[:,None]
    tail[:,:,2]+=(ring[cols,2]-tail[:,:,2])*.46*taper
    suit.sheet('Cobbler',tail,weight[cols],patina[rows[:,None],cols,None]*shade*1.02,
               scale=.20,cyclic=False,tag='girdle')
    for row in [0,-1]:
        suit.tube('Cobbler',tail[row],weight[cols],.00073,shade*1.62,n=5,tag='girdle')
    # Punched holes just beyond the plain bronze tongue.
    for i in [-17,-13,-9,-5,6,10]:
        c=ring[i]+d[i]*(.0028 if i<0 else .00024)
        frame=np.column_stack([np.cross(d[i],z),d[i],z])
        suit.bead('Cobbler',c,weight[i],[.00205,.00063,.00195],shade*.21,
                  n=9,m=5,axis=frame,tag='punch')
    centre=ring[0]+[.001,.0054,.0005]
    metal=np.array([.426,.252,.122])
    a=np.linspace(0,np.pi*2.,49)
    def square(x):
        return np.sign(x)*abs(x)**.711
    rim=centre+np.column_stack([.021*square(np.cos(a)),.00091*np.sin(2*a),.016*square(np.sin(a))])
    bronze=metal*(.92+.141*np.cos(5*a)+.09*np.sin(3*a))[:,None]
    suit.tube('CopperThin',rim,weight[0],.0026+.0003*np.cos(2*a),bronze,9,tag='buckle')
    pin=centre+np.array([[-.021,0.,0.],[-.018,.003,0.],[.011,.002,-.0005],
                         [.019,.0027,-.0006],[.023,.002,-.0007]])
    suit.tube('CopperThin',pin,weight[0],[.0027,.0024,.0017,.00165,.0011],
              metal*1.07,8,tag='buckle')


def pouch(suit,ring,weight,cloth,j):
    # Local X is across the mouth, Y outward, Z up. Set the tangent
    # directly from the belt. The pouch falls over the fuller skirt.
    o=ring[j]
    right=unitrow((ring[j-1]-ring[j+1])*[1.,1.,0.])
    up=np.array([0.,0.,1.])
    outward=np.cross(up,right)
    w=weight[j]
    shade=suit.leather*np.array([1.29,1.41,1.56])
    worn=shade*np.array([1.8,2.14,2.24])
    wax=np.array([.46,.264,.12])
    local=(cloth.reshape(-1,3)-o)@np.stack((right,outward,up),axis=1)
    x,y,z=local.T
    near=(abs(x)<.057)&(z<-.021)&(z>-.162)
    tilt=np.clip(np.max((y[near]-.005)/(-z[near])),.18,.42)
    def place(x,y,z):
        x,y,z=map(np.asarray,(x,y,z))
        return o+right*x[...,None]+outward*(y-tilt*z)[...,None]+up*(z-.046*x)[...,None]
    def leather(path,r,c,tag='purse'):
        suit.tube('Cobbler',path,w,r,c,n=6,tag=tag)
    def sew(path,normal):
        length=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
        count=max(1,round(length[-1]/.005))
        q=np.linspace(0.,1.,5)
        arc=(np.arange(count)[:,None]+.144+q*.70)*length[-1]/count
        pts=np.stack([np.interp(arc,length,p) for p in path.T],axis=-1)
        for i,line in enumerate(pts):
            line+=normal*(.00113*np.sin(q*np.pi)-.00039)[:,None]
            suit.tube('Brocade',line,w,.00054,wax*(.83+.164*np.sin(i)),4,tag='bag seams')
    # Single leather keeper, continuous over the top and under the belt.
    x=np.linspace(-.0125,.0125,9)[None,::-1]
    yz=np.array([[.017,-.047],[.012,-.036],[.006,-.019],[.003,-.009],[.003,.012],
                 [.001,.016],[-.004,.017],[-.012,.013],[-.013,-.016],[-.004,-.046]])
    y,z=yz.T[:,:,None]
    strap=place(x,y+.0014*(1-(x/.0125)**2)+tilt*np.maximum(z,-.014),z)
    suit.sheet('Cobbler',strap,w,shade,cyclic=False,scale=.20,tag='keeper')
    for k in (0,-1):
        leather(strap[:,k],.00075,worn,'keeper')
    # A small bellows with a flat rear and rounded gussets.
    a=np.linspace(0.,2.*np.pi,65)[:-1][None,:]
    def curve(x):
        return np.sign(x)*abs(x)**.638
    u=-curve(np.sin(a))
    h=curve(np.cos(a))
    profile=np.array([[-.153,.0005,.0004],[-.152,.032,.012],[-.149,.045,.017],
                      [-.143,.052,.019],[-.133,.055,.020],[-.117,.056,.021],
                      [-.096,.055,.020],[-.070,.054,.019],[-.052,.054,.017],
                      [-.044,.051,.013],[-.041,.045,.008],[-.042,.034,.004]])
    z,r,t=profile.T[:,:,None]
    ripple=.0018*np.sin(6*a+49*z)+.0009*np.cos(12*a-21*z)
    body=place(r*u,.025+t*h+.0014*u+ripple*h,z+.0019*np.sin(3*a+1.))
    value=.867+.12*ripple/.002+.073*h+.08*np.sin(11*a+8*z)
    value[:3]*=.84
    value[6:]*=.68
    suit.sheet('Cobbler',body,w,value[:,:,None]*shade,scale=.20,tag='purse')
    for row in (0,-1):
        k0=np.arange(1,len(a[0])-1)
        faces=np.stack((0*k0,k0+1,k0),1)
        suit.emit('Cobbler',body[row],w,body[row,:,:2]/.20,faces,shade*.41,flip=row<0,tag='purse')
    for k in (13,-13):
        path=body[:,k]+outward*.0006
        leather(path,.00117,worn*.84)
        sew(path+outward*.00094,outward)
    # The flap rolls over the opening. The lower edge is saddle-stitched.
    u=np.linspace(1.,-1.,39)[None,:]
    edge=.033*(1.-np.sqrt(np.maximum(0.,1.-.977*u*u)))
    z=np.array([-.104,-.102,-.100,-.096,-.088,-.076,-.064,-.055,-.046,-.040,
                -.036,-.034,-.033,-.034,-.037,-.041,-.053])[:,None]
    f=np.clip((-z-.043)/.061,0.,1.)
    y=np.array([.050,.052,.052,.051,.050,.050,.049,.048,.047,.045,
                .039,.034,.025,.016,.012,.010,.009])[:,None]
    x=.054*u*(1.-.062*f**3)
    x[-5:]*=np.array([.981,.943,.889,.824,.71])[:,None]
    y=y-(.0058+.0008*f)*abs(u)**3+.0012*np.sin(6*u+19*z)+.0018*u
    flap=place(x,y,z+edge*f+.0013*np.sin(4*u+1.))
    hue=(.95+.102*np.cos(5*u)+.054*np.sin(8*u+71*z))
    hue[:2]*=1.17
    suit.sheet('Cobbler',flap,w,hue[:,:,None]*shade,cyclic=False,scale=.20,tag='purse')
    rim=np.vstack([flap[11:0:-1,0],flap[0],flap[1:12,-1]])
    leather(rim,.00145,worn*.95)
    seam=np.vstack([flap[10:2:-1,1],flap[2,1:-1],flap[3:11,-2]])
    sew(seam+outward*.00014,outward)
    # A small loop, stopper knot and two loose thong ends.
    def cord(x,y,z,r):
        leather(place(x,y,z),r,worn)
    a=np.linspace(0.,2*np.pi,19)
    cord(.0031*np.sin(a),.0529+.001*np.sin(a),-.086+.0052*np.cos(a),.00128)
    cord([-.002,0.,.002],[.052,.055,.054],[-.089,-.101,-.109],.00171)
    for i in range(3):
        cord(.0043*np.sin(a),.052+.0024*np.cos(a),-.104+i*.0019+.00065*np.cos(a),.00137)
    for g in (-1,1):
        cord(g*np.array([.001,.002,.004,.005,.007]),[.052,.053,.051,.05,.051],
             np.array([-.104,-.110,-.121,-.127,-.132])+g*.0018,[.00172,.00144,.00156,.00112,.0009])


def fit(suit):
    discard(suit,['girdle','buckle','purse'])
    _,v,w,*_=suit.buffers[suit.pieces['tunic'][0]]
    V=v.reshape(-1,209,3)[:,:-1]
    W=w.reshape(-1,209,w.shape[-1])[:,:-1]
    waist=suit.a.joint('pelvis')[2]+(.148+suit.cut.waist)*suit.k
    i=np.argmin(abs(V[:,:,2].mean(1)-waist))
    line=gaussian_filter1d(V[i],3.,axis=0,mode='wrap')
    normal=unitrow((line-[0.,.021,0.])*[1.,1.,0.])
    depth=((V[i-3:i+4]-line)*normal).sum(2).max(0)
    ring=line+normal*(.005+gaussian_filter1d(depth,2.,mode='wrap'))[:,None]
    girdle(suit,ring,W[i])
    j=-20
    start=len(suit.buffers)
    pouch(suit,ring,W[i],V[:i],j)
    # The bottom of the bag rides on the thigh, not on the spine. Bind
    # every layer (including the lacing) to the same vertical run of
    # weights as the skirt. Preserve the loop's grip at belt height.
    profile=interp1d(V[:i+1,:,2].mean(1),W[:i+1,j],axis=0,bounds_error=False,
                     fill_value=(W[0,j],W[i,j]))
    for k in range(start,len(suit.buffers)):
        mat,xyz,_,uv,f,col,n=suit.buffers[k]
        suit.buffers[k]=(mat,xyz,profile(xyz[:,2]),uv,f,col,n)
