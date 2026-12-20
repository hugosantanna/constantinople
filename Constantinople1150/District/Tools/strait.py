"""An unbroken sea mesh, directional short waves and shoreline response.

Coarse water terminates at the old panorama limits. The walkable harbour
uses denser geometry and a second UV channel in the sea gate frame. The
wave displacement and optical model are built by water_material.py.
"""

from math import radians, cos, sin
import numpy as np
import cv2
from scipy.spatial import Delaunay
from finishes import TEXTURES, finish, noise, writeimage
from stonework import Piece
from shore_plan import SEA, shore, coast, MERCHANT, COASTER, SKIFFS, breadth

# Contact field covers U -48 to 48, V 0 to 96 with ~4.7 cm texels.
SPAN = 96.
CONTACT = 'Breakwater01'
GUSTS = 'WindLines01'
WAVES = 'Bosporus01_N'


def packed(a):
    return np.clip(a*255.+.5,0,255).astype('u1')


def spectrum(n,rng):
    """Tileable directional wave slopes in the tangent frame, 8 metre patch.

    Start with complex Gaussian noise in frequency space. Use a broad
    lobe around the strait axis and a weaker crosswind component. A low
    cutoff reserves the longer gravity waves for actual mesh motion.
    """
    f=np.fft.fftfreq(n)*n
    x,y=np.meshgrid(f,f)
    radius=np.hypot(x,y)
    theta=np.arctan2(y,x)
    energy=(.11+.86*np.cos(theta-1.079)**4+.26*np.cos(theta+.379)**8)
    response=np.exp(-(.084*np.maximum(radius,.001))**-2)
    response*=np.exp(-(radius/229.)**2)*np.sqrt(energy)
    waves=np.fft.fft2(rng.standard_normal((n,n),dtype='f'))*response/(1.+radius**2)
    slopes=np.stack([np.fft.ifft2(-1j*w*waves).real for w in (x,y)],axis=-1)
    slopes*=.078/slopes.std()
    normal=np.dstack([slopes,np.ones((n,n))])
    return packed(.5+.5*normal/np.linalg.norm(normal,axis=-1,keepdims=True))


def eddies(n,rng):
    """Torn foam, pocket bubbles and strands stretched by the current."""
    y,x=np.mgrid[:n,:n].astype('f')
    def draw(cells):
        return noise(n,cells,rng)
    def drift(density):
        return cv2.remap(draw(density),x+32.*curl,y-43.*swell,
                         cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    curl=draw(8)*.72+draw(32)*.23
    swell=draw(4)*.58+draw(16)*.38+draw(64)*.085
    large=drift(8)*.43+drift(16)*.31+drift(32)*.23
    small=drift(64)*.27+drift(128)*.16+drift(256)*.095+draw(512)*.064
    ridges=1.-np.clip(np.abs(small+large*.22)*3.7,0.,1.)
    froth=large+small+.18*swell
    return packed(np.stack([.49+froth*.34,.27+.51*ridges+.34*small,
                            .5+.273*large+.204*swell],axis=2))


def basin(piles,shoreline):
    # A small smooth mesh for each airborne bead. Runtime instances share
    # this geometry, with ballistic positions and changing lengths.
    from stonework import mesh_records
    from mason import Frame
    finish('Spindrift',0xc6e7e5,.087,0.,thin=True,opacity=.697,both=False)
    drop=Frame(Piece('JetDrop',nanite=False,df=False,cast=False))
    drop.round('Spindrift',0.,0.,-.01,.01,n=8,c=.94)
    drop.mesh.save(False)
    # Place a reflective boundary through every pile. Outlying skerries
    # belong to the visual contact mask, not the finite water basin.
    from shore_plan import GATE,YAW,WHARF
    blockers=Frame(Piece('WetPosts','Proxy'),*GATE,SEA,YAW)
    fixed=[(*coast(x,y),r) for x,y,r in piles]
    for u,v,r in fixed:
        blockers.drum('Collision',u,v,-3.194,r,WHARF-SEA+3.104,n=8)
    blockers.mesh.save()
    fixed.extend((u,v,r) for u,v,r in shoreline if abs(u)<40. and 22.<v<82.)
    for t in np.linspace(-.932,.932,19):
        fixed.append((MERCHANT[0]+t*MERCHANT[3]*.46,MERCHANT[1],.435*MERCHANT[4]*breadth(t)))
    mesh_records['TimberPier']['wetSupports']=[[round(float(c),5) for c in row] for row in fixed]


def contacts(piles,shoreline=()):
    """Distance to the actual pile centres and the three kinds of hull.
    No periodic copies in open water. Shaders clamp to the empty border.
    """
    basin(piles,shoreline)
    n=2048
    scale=n/SPAN
    def pixel(u,v):
        return round(n*.5+u*scale),round(v*scale)
    m=np.full((n,n),255,'u1')
    cv2.rectangle(m,pixel(-30.7,0.),pixel(32.8,29.57),0,-1)
    for x,y,r in piles:
        u,v=coast(x,y)
        cv2.circle(m,pixel(u,v),round(r*scale),0,-1)
    for u,v,r in shoreline:
        cv2.circle(m,pixel(u,v),round(r*scale),0,-1)
    for u,v,a,length,width in (MERCHANT,COASTER,*SKIFFS):
        angle=radians(a)
        outline=[]
        for s in (1,-1):
            for t in np.linspace(-s,s,57):
                x=.463*length*t
                y=.449*width*s*breadth(t)
                outline.append(pixel(u+x*cos(angle)-y*sin(angle),v+x*sin(angle)+y*cos(angle)))
        cv2.fillPoly(m,[np.array(outline,'i')],0)
    dist=cv2.distanceTransform(m,cv2.DIST_L2,5)/scale
    v,u=np.mgrid[:n,:n].astype('f')/scale
    u-=SPAN*.5
    e=np.clip(np.minimum(SPAN*.5-abs(u),np.minimum(v,SPAN-v))*.276,0.,1.)
    short=np.maximum(0.,1.-dist/1.48)
    lee=np.exp(-dist*.321)
    bed=np.clip((48.-v)/24.,0.,1.)*np.clip((45.-np.abs(u))*.144,0.,1.)
    writeimage(TEXTURES/(CONTACT+'.png'),packed(np.stack([short*e,lee*e,bed*e],axis=2)))


def mesh():
    # Emit one indexed triangulation across changes of sampling density.
    # A small deterministic dither avoids long runs of matching diagonals.
    from numpy.random import default_rng
    rng=default_rng(11637)
    patches=[]
    previous=0.
    for radius,step in ((36.,.24),(55.,.51),(87.,1.23),(168.,3.33),(356.,12.),(775.,37.)):
        n=round(radius/step)
        v,u=np.mgrid[-n:n+1,-n:n+1].astype('f')*(radius/n)
        use=np.maximum(abs(v),abs(u))>previous+.11*step if previous else np.ones_like(u,'?')
        u,v=u[use],v[use]
        x,y=shore(u+step*rng.uniform(-.042,.042,len(u)),
                  44.+v+step*rng.uniform(-.042,.042,len(v)))
        patches.append(np.stack([x,y],axis=1))
        previous=radius
    y,x=np.mgrid[-13632:13633:384.,287.:13728.:384.]
    u,v=coast(x,y)
    use=np.maximum(abs(u),abs(v-44.))>previous
    patches.append(np.stack([x[use],y[use]],axis=1))
    # Retain a straight western limit behind the coast.
    anchors=np.arange(-13632.,13633.,96.)
    patches.append(np.stack([np.full_like(anchors,287.),anchors],axis=1))
    xy=np.concatenate(patches)
    xy=np.unique(xy[xy[:,0]>=287.],axis=0)
    triangles=Delaunay(xy).simplices
    count=len(xy)
    u,v=coast(*xy.T)
    uv=np.column_stack([.5+u/SPAN,v/SPAN])
    fade=np.clip((92.-np.maximum(abs(u),abs(v-44.)))/54.,0.,1.)
    fade*=.463+.537*np.clip((v-20.)/47.,0.,1.)
    rgba=packed(np.column_stack([np.ones((count,3)),fade]))
    points=np.column_stack([xy,np.full(count,SEA)])
    normal=np.zeros_like(points)
    normal[:,2]=1.
    p=Piece('Propontis',cast=False,df=False,nanite=False)
    p.raw('Marmara',points,normal,xy/8.,triangles,rgba,uv)
    p.save()


def tide():
    rng=np.random.default_rng(115086)
    for name,generate in ((WAVES,spectrum),(GUSTS,eddies)):
        path=TEXTURES/(name+'.png')
        if not path.exists():writeimage(path,generate(1024,rng))
        rng=np.random.default_rng(115087)
    finish('Marmara',0x326d70,.117,0.,(8.,8.),normalMap=WAVES,
           waves=True,marine={'foam':GUSTS,'distance':CONTACT})
    mesh()
