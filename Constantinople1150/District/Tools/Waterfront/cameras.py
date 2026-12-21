"""Perspective registration of the five PNGs. Pixel space starts at top left."""
import json
import numpy as np
from scipy.optimize import least_squares
from form import STUDY, anatomy, PUPILS

SIZE = 1086,1448
# Each row is measured separately. Invisible landmarks are omitted.
FRONT = [(387,600),(719,609),(476,625),(300,625),(635,628),(808,638),
         (568,828),(575,893),(459,835),(681,835),(440,988),(700,992),
         (574,991),(575,1050),(369,743),(110,612),(170,903),(1000,612),(950,905)]
RIGHT = [(667,597),(936,605),(730,617),(570,615),(881,617),(962,637),
         (935,810),(900,861),(745,815),None,(720,966),(922,965),
         (875,963),(865,1020),(641,731),(150,582),(255,898),None,None]
LEFT = [(183,596),(473,603),(261,615),(143,610),(410,619),(582,632),
        (225,812),(262,872),None,(406,815),(210,962),(460,979),
        (302,970),(300,1029),(176,728),None,None,(955,592),(890,918)]
PROFILE_R = [(850,615),None,None,(762,625),None,None,(1063,803),(1005,855),
             (885,815),None,(900,967),None,(955,955),(965,1006),(833,738),
             (290,570),(375,900),None,None]
PROFILE_L = [None,(253,632),None,None,None,(330,640),(36,815),(95,870),
             None,(220,820),None,(220,967),(127,962),(122,1008),None,
             None,None,(775,607),(705,925)]
PHOTOS = dict(Front=FRONT,ThreeQuarterRight=RIGHT,ThreeQuarterLeft=LEFT,
              ProfileRight=PROFILE_R,ProfileLeft=PROFILE_L)
# Horizontal intersections of the visible forehead and nasal silhouettes.
SCAN_Y = [340,400,450,490,580,600,650,710,750,800,830]
EDGES = dict(ProfileRight=[881,908,936,954,948,955,989,1028,1048,1063,1053],
             ProfileLeft=[197,179,162,145,158,155,122,87,63,38,36])


def silhouette(segments,pars,sign):
    a,b=project(segments.reshape(-1,3),pars).reshape(-1,2,2).transpose(1,2,0)
    out=[]
    for level in SCAN_Y:
        ids=np.where((a[1]-level)*(b[1]-level)<0)[0]
        t=(level-a[1,ids])/(b[1,ids]-a[1,ids])
        x=a[0,ids]+t*(b[0,ids]-a[0,ids])
        out.append(sign*np.max(sign*x,initial=-2000.))
    return np.array(out)


def basis(yaw,pitch):
    a,b=np.radians([yaw,pitch])
    right=np.array([-np.cos(a),np.sin(a),0.])
    axis=np.array([np.sin(a)*np.cos(b),np.cos(a)*np.cos(b),np.sin(b)])
    return np.array([right,np.cross(axis,right),axis])


def project(p,params):
    a,b,d,scale,u,v=params
    x,y,z=(p @ basis(a,b).T).T
    return np.stack([u+scale*x/(1.-z/d),v-scale*y/(1.-z/d)],axis=1)


def marks(v):
    return np.vstack([PUPILS+[0.,13.6,0.],v[[13360,13377,6764,6781,294,317,
                     7099,337,7176,416]],(v[474]+v[523])*.5,v[496],
                     [34.2,11.35,-25.9],v[[12012,12027,5413,5428]]])


def solve(v):
    pts=marks(v)
    configs={}
    a,_=anatomy()
    q=a.quads()
    face=v[q].mean(1)
    q=q[(face[:,1]>-39.)&(face[:,2]>-91.)]
    segments=np.stack([v[q],v[np.roll(q,1,axis=1)]],2).reshape(-1,2,3)
    for (name,ref),yaw in zip(PHOTOS.items(),[0,35,-29,79,-79]):
        xy=np.array([p if p else (0,0) for p in ref])
        wt=np.array([2,2,1.4,1.2,1.4,1.2,1.45,1.,.92,.92,.8,.8,1.5,.7,1.7,.38,.5,.38,.5])
        wt[xy[:,0]==0]=0
        def residual(pars):
            a,b,d,s,u,h=pars
            p=project(pts,pars)
            prior=[(a-yaw)*(7. if name=='Front' else 1.25),b*1.6,(d-1180)/56.,(s-5.15)*12.]
            edge=[]
            if name in EDGES:
                edge=(silhouette(segments,pars,np.sign(yaw))-EDGES[name])*.94
            return np.r_[((xy-p)*wt[:,None]).ravel(),prior,edge]
        guess=[yaw,0.,1180.,5.15,550+3.8*yaw,604]
        p=least_squares(residual,guess,loss='soft_l1',f_scale=10.,
                        bounds=([yaw-17.,-11.,500.,4.4,-200,490],[yaw+17.,11.,2500.,5.7,1200,745])).x
        configs[name]=p.tolist()
        err=np.linalg.norm(project(pts,p)-xy,axis=1)
        print(name,p.round(2),'median px',round(np.median(err[wt>0]),1))
        if name in EDGES:
            print('profile error',np.rint(silhouette(segments,p,np.sign(yaw))-EDGES[name]).astype(int))
    return configs


if __name__=='__main__':
    a,o=anatomy()
    (STUDY/'views.json').write_text(json.dumps(solve((a.V-o)*1000),indent=2),'utf8')
