"""Waterfront portrait. Fit the pinned CC0 cage in millimetres from the eyes."""
from pathlib import Path
import sys
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
from figure import Human, unitrow
from motion import ease
from street_faces import UPPER, LOWER

DISTRICT = TOOLS.parent
STUDY = DISTRICT / 'Checks' / 'Waterfront'
SOURCE = DISTRICT / 'Art' / 'Original' / 'Studies' / 'Waterfront'
# Positive x is screen left when viewed from +Y.
PUPILS = np.array([[31.15, 0., .88], [-31.15, 0., -.88]])
GLOBE = (17.5, 13.85, 13.65)


def blank():
    return Human('male', 36, 1.747, .145, .29, (.92, .055, .025), {
        'nose-curve-convex': .65, 'nose-hump-incr': .26, 'nose-scale-depth-incr': .25,
        'mouth-scale-horiz-incr': .25, 'mouth-lowerlip-volume-incr': .16,
        'chin-width-incr': .35, 'head-oval': .18})


def lids(v):
    # The rim is a closed 28-point loop. Register the caruncle, upper arc
    # and lower arc separately, and carry neighbouring loops along with it.
    for j, sign in enumerate((1, -1)):
        eye = PUPILS[j]
        up, lo = UPPER - 6596*j, LOWER - 6596*j
        ids = np.r_[up, lo[1:-1]]
        upper = np.array([-2.3,-1.7,-1.15,-.9,-.45,1.,2.93,4.05,4.35,3.86,2.82,1.6,.9,.48,.12])
        lower = np.array([-2.3,-2.5,-2.66,-2.78,-3.36,-4.15,-4.55,-4.38,-3.74,-2.72,-1.65,-1.2,-.81,-.32,.12])
        X = np.r_[[15.,15.28,15.94,16.71,17.92,20.94,25.35,30.,34.6,39.2,42.9,45.,45.72,46.23,46.62],
                  [16.,17.35,18.48,20.65,24.73,29.4,34.87,39.58,42.62,44.55,45.,45.84,46.19]]
        X += -.48+1.47*ease((X-32.)/13.)
        z = np.r_[upper * (1.-.075*j), lower[1:-1]]-1.28
        z -= (2.82+.52*j)*ease((X-33.)/14.)
        z -= .94*ease((20.-X)/4.)
        z += np.r_[-.62*np.ones(15),.52*np.ones(13)]*ease((X-17.)/7.)*ease((46.-X)/7.)
        z[len(up):] += .82*np.exp(-((X[len(up):]-40.)/4.7)**2)
        z[len(up):] += .61*np.exp(-((X[len(up):]-19.)/3.9)**2)-.66*np.exp(-((X[len(up):]-30.)/5.6)**2)
        # Droop toward the outer corner. Round the bottom lid under the iris.
        z-=.81*ease((X-36.)/9.)
        z[len(up):]-=.66*np.exp(-((X[len(up):]-34.)/5.9)**2)
        z[:len(up)]+=.33*np.exp(-((X[:len(up)]-28.)/8.5)**2)
        # Narrow the pale outer corners. The visible wet edge under each
        # iris rolls up a little as it reaches the lacrimal papilla.
        z[len(up):]+=.99*ease((abs(X[len(up):]-31.)-4.)/8.)
        z[:len(up)]-=.34*ease((abs(X[:len(up)]-30.)-3.)/9.)
        radius = np.maximum(0.,1.-((X-31.15)/GLOBE[0])**2-(z/GLOBE[2])**2)
        y = np.maximum(GLOBE[1]*np.sqrt(radius)+.31, 10.52-.26*(X-14.5))
        y += .44*ease((6.-np.hypot(X-31.15,z))/3.8)
        target = np.column_stack((X*sign, y, z+eye[2]))
        local = v-eye
        near = np.nonzero(np.linalg.norm(local/[36.,36.,33.],axis=1) < 1.)[0]
        dist, idx = cKDTree(v[ids]).query(v[near], k=5)
        w = 1./(dist**2+.07)
        d = (target-v[ids])[idx]
        delta = (d*w[:,:,None]).sum(1)/w.sum(1)[:,None]
        v[near] += delta * ease((20.-dist[:,0])/17.)[:,None]
        v[ids] = target


def anatomy():
    body = blank()
    origin = np.mean(body.eye, 0)
    base = (body.V-origin)*1000
    x,y,z = base.T
    # Broader cranium, longer philtrum, lower far brow and nasal cartilage.
    a = abs(x)
    falloff = ease((z+159.)/49.)*ease((140.-a)/38.)
    front = ease((y+70.)/60.)
    def spot(width, height, x0, z0):
        return np.exp(-((a-x0)/width)**2-((z-z0)/height)**2)*front
    out = base.copy()
    out[:,0] += falloff*(x*(.028+.056*spot(45.,52.,48.,-37.)+.16*spot(14.,13.,11.,-43.)
                              +.043*spot(14.,16.,17.,-69.))+.52*spot(26.,46.,0.,-38.))
    out[:,1] += falloff*(front*(.7+1.8*ease((z-3.)/12.))+
                        3.9*spot(11.,23.,0.,-38.)+3.4*spot(23.,22.,43.,-23.)+
                        1.9*spot(28.,8.,23.,15.)-1.6*spot(16.,6.,29.,-6.)+
                        1.34*spot(23.,19.,8.,-98.)-.82*spot(16.,9.,13.,-68.))
    out[:,2] += falloff*(front*(2.22-.48*spot(19.,6.,1.,-70.)-2.85*spot(12.,13.,2.,-41.))
                       +.032*x*spot(36.,35.,29.,4.)-4.8*ease((-y-45.)/27.)*ease((a-60.)/20.))
    # Reference profiles give one continuous convex bridge, rather than
    # a hump at the root. Sculpt along the centre and feather into the alae.
    ridge = np.array([-53.,-46.,-42.,-37.,-33.,-28.,-21.,-15.,-10.,-7.,-4.,0.,5.,12.,20.,35.])
    delta = [0.,-1.96,-1.4,-1.2,-.36,-1.2,-2.,-2.9,-2.,-.82,.46,1.,1.,-.6,-1.8,-1.8]
    out[:,1] += PchipInterpolator(ridge,delta)(np.clip(out[:,2],-53.,35.))*front*np.exp(-(x/9.3)**2)
    out[:,0] -= 3.7*spot(27.,31.,0.,-66.)+1.04*spot(16.,16.,0.,-36.)
    out[:,2] -= 2.26*spot(31.,32.,2.,-74.)+1.32*spot(16.,11.,3.,-46.)
    out[:,1] += 2.46*spot(19.,8.,0.,-76.) + 1.65*spot(15.,8.,0.,-68.)
    ear = ease((a-63.)/14.)*ease((-y-48.)/26.)*ease((z+86.)/19.)*ease((42.-z)/21.)
    out[:,2] += ear*(.143*(z+17.)-4.7)
    out[:,1] += 4.8*ear
    out[:,0] += np.sign(x)*(1.5-.9*ease((-z-24.)/22.))*ear
    out[:,0] += np.sign(x)*1.9*spot(16.,37.,50.,-32.)
    out[:,2] -= 1.65*spot(16.,5.,3.,-78.)
    lids(out)
    # The brow hood, the crease below it and the softer malar fold are
    # real differences in depth even in a flat untextured render.
    x,y,z = out.T
    t = (abs(x)-31.)/16.
    f = np.exp(-t**4)*ease((y-2.)/6.)
    uv = z-.028*x+4.1*t*t
    out[:,1] += f*(1.32*np.exp(-((uv-8.)/4.1)**2)-.56*np.exp(-((uv-5.)/1.7)**2)
                   +1.08*np.exp(-((uv+7.45)/2.55)**2)-.39*np.exp(-((uv+11.)/1.9)**2))
    out[:,1] += 1.21*front*np.exp(-(x/8.)**2-((z-1.8)/6.1)**2)
    out[:,1] -= (1.4*ease((z-8.)/14.)+9.4*ease((z-12.)/31.))*ease((y+48.)/44.)
    out[:,2] += 3.38*ease((y-32.)/15.)*np.exp(-((z+41.)/15.)**2-(x/17.)**2)
    out[:,1] += .89*ease((y-28.)/13.)*np.exp(-((z+45.)/6.2)**2-((abs(x)-7.)/5.)**2)
    # Support the lobes and pull the lateral edges in towards the skull.
    out[:,0] -= 3.1*np.sign(x)*ear*ease((-z-15.)/32.)
    out[:,1] += 1.5*ear*ease((-z-27.)/17.)
    out[:,2] += ear*(1.14+2.1*ease((z+26.)/26.))
    out[:,0] += 3.*np.sign(x)*ear*ease((-z-31.)/15.)
    out[:,1] += 1.4*ear*ease((-z-27.)/13.)
    out[:,1] += .86*f*np.exp(-((uv+9.)/3.4)**2)
    out[:,1] -= .72*f*np.exp(-((uv+14.)/1.94)**2)
    out[:,2] -= .93*ease((y-31.)/9.)*np.exp(-((z+42.)/11.)**2-(x/11.)**2)
    out[:,0] -= .78*np.tanh(x/8.)*front*np.exp(-((z+38.)/12.)**2-(x/20.)**2)
    # The head turns far enough in both profiles that the far eyebrow can
    # define the silhouette. Ease out the shelf at the superciliary arch.
    glabella=(.4+.6*ease((abs(x)-6.)/12.))*ease((y+4.)/14.)
    out[:,1] -= (3.81+.77*np.tanh(x/11.))*glabella*np.exp(-((z-16.8)/8.72)**2)
    out[:,1] += .82*np.exp(-((z-34.)/11.)**2)*front
    out[:,1] += 1.29*np.exp(-((z+7.)/8.)**2-(x/9.)**2)*front
    out[:,1] -= 1.46*np.exp(-((z+64.)/5.2)**2-((x+3.)/16.)**2)*ease((y-21.)/8.)
    # Raise the lower lip at the slit without closing its inner contour.
    xx = x+3.
    out[:,2] += .66*ease((y-25.)/4.)*ease((-z-71.54)/.73)*np.exp(-((z+72.)/2.35)**2-(xx/21.)**4)
    out[:,2] -= 1.22*np.exp(-((z+81.)/4.85)**2-(xx/16.)**4)*front
    out[:,2] += .56*np.exp(-((z+76.)/6.4)**2-(xx/20.)**4)*ease((y-25.)/5.)*ease((-z-72.)/1.6)
    out[:,2] -= .37*np.exp(-((z+69.)/3.8)**2-(xx/20.)**4)*ease((y-29.)/4.)
    # The outer cartilage turns away from the skull. Broaden and round
    # the fleshy lobe along its long axis without moving the concha.
    auricle=ease((abs(x)-66.)/11.)*ease((-y-43.)/15.)*ease((y+107.)/14.)*ease((11.-z)/7.)
    lobe=auricle*ease((-z-29.)/22.)
    out[:,0]+=np.sign(x)*auricle*(3.3-2.34*ease((-z-7.)/35.))
    out[:,1]+=lobe*(5.9*np.tanh((y+70.)/5.9)-1.15)
    out[:,2]-=lobe*(3.36+1.42*ease((abs(y+71.)-2.)/4.))
    # Round the lobe in front as well as from the side. Its underside
    # returns to the cheek instead of ending in a dangling tip.
    bottom=auricle*ease((-z-39.)/18.)
    medial=ease((84.-abs(x))/8.)
    out[:,0]+=np.sign(x)*bottom*(1.82-5.67*medial)
    out[:,2]+=bottom*(1.57-4.73*medial*ease((z+63.)/7.)+1.13*ease((abs(x)-82.)/2.))
    # A rounder tip and a low, nearly horizontal underside. The slit is
    # closed in repose. The Cupid's bow retains the asymmetry of the study.
    bulb=np.exp(-((x+1.8)/14.8)**2)*ease((y-32.)/12.)
    out[:,1]-=bulb*(1.03*np.exp(-((z+40.)/11.)**2)+
                    1.45*np.exp(-((z+28.)/8.7)**2)+
                    .88*ease((-z-41.)/7.))
    out[:,2]-=1.46*bulb*ease((-z-38.)/8.)
    out[:,1]-=.73*glabella*np.exp(-((z-16.)/8.9)**2)
    out[:,1]+=.69*glabella*np.exp(-((z-28.)/8.8)**2)
    out[:,2]+=.62*ease((y-27.)/3.)*ease((-z-71.35)/.42)*np.exp(-((z+73.)/4.)**2-(xx/24.)**4)
    # The frontal study exposes more helix on both sides. Blend the
    # additional width back into the tragus, rounding the lower third.
    out[:,0]+=np.sign(x)*auricle*ease((abs(x)-75.)/12.)*(3.33+2.1*ease((-z-12.)/29.))
    out[:,2]+=bottom*ease((abs(y+72.)-2.)/7.)*1.53
    # The bowl opens sideways. Roll the ridge between the helix and the
    # bowl forward, then tuck the fleshy underside towards the jaw.
    bowl=ease((abs(x)-70.)/10.)*ease((-y-50.)/12.)*ease((y+99.)/11.)
    dy=y+74.+.118*(z+29.)
    dz=z+29.
    arch=dy+6.25-.025*(dz-2.5)**2
    ridge=np.exp(-(arch/3.5)**2-((dz-1.)/15.)**4)
    anti=np.exp(-((dy-1.)/5.3)**2-((dz+8.2)/4.5)**2)
    recess=np.exp(-((dy-1.7)/6.)**2-((dz-1.3)/6.1)**2)
    out[:,0]+=np.sign(x)*bowl*(2.34*ridge+2.2*anti-.79*recess)
    out[:,1]+=bowl*(1.55*ridge-.68*recess+1.02*anti)
    curl=bowl*ease((-z-29.)/26.)
    out[:,0]-=np.sign(x)*curl*(2.42+3.04*ease((-z-47.)/12.))
    out[:,1]-=curl*.21*(y+73.)
    out[:,2]+=curl*(3.9*ease((abs(y+72.)-2.)/7.)-1.2)
    # The hood projects over the palpebral fold, especially towards
    # the temples. Leave the edge that contacts the globe in place.
    fold=uv-5.46
    out[:,1]+=f*ease((uv-2.9)/1.9)*(-1.38*np.exp(-(fold/1.53)**2)
                                +1.7*np.exp(-((fold-3.27)/2.35)**2))
    # Sloping underside of the chin into the throat. Keep the lower
    # boundary within the tunic and the back clear of the folded linen.
    throat=ease((-z-106.)/21.)*ease((z+194.)/51.)*ease((y+93.)/29.)
    out[:,1]+=throat*(14.8+3.04*np.exp(-((z+136.)/12.)**2))*ease((y+84.)/36.)
    out[:,0]+=x*.102*ease((-z-117.)/32.)*ease((z+193.)/31.)
    body.V = origin+out*.001
    body.eye = list(origin+PUPILS*.001)
    return body, origin


def chart(t):
    # Repack the five source islands to devote most of the atlas to visible skin.
    uv = t.copy()
    u,v = t.mean(1).T
    for mask, point, size, pivot in [
            ((u>.6)&(v>.14),[.641,.149],1.445,[.012,.408]),
            ((v>.72)&(u>.2)&(u<.6),[.21,.77],.99,[.012,.017]),
            (u<.2,[.01,.54],1.34,[.462,.017]),
            (v<.141,[.757,.011],1.23,[.69,.018])]:
        uv[mask] = (t[mask]-point)[:,:,[1,0]]*size+pivot
    assert uv.min()>=0 and uv.max()<=1
    # A longer neck adds polygons below the old shoulder seam. Reject a
    # misplaced chart before it can overwrite another body part on the atlas.
    centre=uv.mean(axis=1)
    boxes=[]
    for members in (centre[:,1]>.4,(centre[:,1]<.4)&(centre[:,0]<.4),
                    (centre[:,0]>.4)&(centre[:,0]<.65)&(centre[:,1]<.4),
                    (centre[:,0]>.65)&(centre[:,1]<.4)):
        tile=uv[members].reshape(-1,2)
        lo,hi=tile.min(0),tile.max(0)
        for a,b in boxes:
            if not (np.any(lo>b+.004) or np.any(hi<a-.004)):
                raise ValueError('UV chart overlap')
        boxes.append((lo,hi))
    return uv


def skin(body, origin):
    q = body.quads()
    means = (body.V[q].mean(1)-origin)*1000.
    x,y,z = means.T
    neck = (body.joint('neck_01')[2]-origin[2])*1000.
    keep = (z > neck-117.) & (abs(x) < np.where(z>neck+46., 118., 115.))
    ids, inverse = np.unique(q[keep], return_inverse=True)
    v = (body.V[ids]-origin)*1000.
    # Roll the open shoulder loops under the garment before fitting the
    # throat. The lateral cut can otherwise peek out above the facing.
    quads=inverse.reshape(-1,4).astype('i')
    edges=np.stack((quads,np.roll(quads,1,1)),axis=-1).reshape(-1,2)
    lines,count=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    ends=np.unique(lines[count==1])
    if np.any(v[ends,2]>-115.):
        raise ValueError('An opening in the face or skull needs inspection')
    fall=np.zeros(len(v))
    fall[ends]=1.
    for depth in (.57,.26,.08):
        mask=fall[quads].max(1)>0.
        near=np.unique(quads[mask])
        fall[near]=np.maximum(fall[near],depth)
    v[:,2]-=fall*ease((-v[:,2]-118.)/33.)*np.maximum(v[:,2]+235.,0.)
    assert v[ends,2].max() < -225.
    fold = ease((neck+13.-v[:,2])/65.)
    v[:,0] *= 1.-.225*fold
    v[:,1] += (-106.-v[:,1])*.13*fold
    # Fold the trapezius into the opening below the linen facing.
    t = np.hypot(v[:,0]/56.,(v[:,1]+105.)/59.)
    weight = ease((neck+51.-v[:,2])/45.)*ease((-v[:,1]-19.)/22.)
    scale = 1.-weight*(1.-1./np.maximum(1.,t))
    v[:,0] *= scale
    v[:,1] = -106.+(v[:,1]+106.)*scale
    throat=ease((-v[:,2]-122.)/48.)
    v[:,1]+=throat*ease((v[:,1]+100.)/51.)*9.6
    v[:,1]+=2.26*throat*np.exp(-((abs(v[:,0])-21.)/9.)**2)*ease((v[:,1]+89.)/21.)
    # Fit the throat inside the closed seam through the collar. Allow
    # extra room for the rotation of the head relative to the shoulders.
    throat=ease((-v[:,2]-63.)/52.)
    v[:,0]*=1.+.101*throat
    az=np.arctan2(v[:,0],v[:,1]+104.)
    facing=np.clip(np.cos(az),0.,1.)
    rim=-147.-53.*facing**2-6.*np.maximum(0.,-np.cos(az))
    trim=ease((rim+15.-v[:,2])/31.)
    radius=np.hypot(v[:,0]/60.,(v[:,1]+104.)/53.)
    factor=1.-trim*(1.-1./np.maximum(radius,1.))
    v[:,0]*=factor
    v[:,1]=(v[:,1]+104.)*factor-104.
    # The trapezius and the sternocleidomastoids broaden below the ear
    # towards the shoulder seam. Ease off under the facing during turns.
    qx,qy,qz=v.T
    broad=ease((-qz-77.)/67.)*ease((qz+192.)/46.)*ease((-qy-33.)/24.)
    v[:,0]+=qx*broad*(.188+.031*np.sin(az*3.72))
    v[:,1]-=7.8*broad*ease((-qy-114.)/29.)
    return dict(skin=origin+v*.001, quads=quads, ids=ids,
                uv=chart(body.uv[body.uvw[:,::-1][keep]]), origin=origin, eyes=body.eye)


def main():
    STUDY.mkdir(parents=True,exist_ok=True)
    body, origin = anatomy()
    data = skin(body,origin)
    print('Skin cage',len(data['skin']),'vertices,',len(data['quads']),'quads')
    np.savez(STUDY/'form.npz',**data)


if __name__ == '__main__':
    main()
