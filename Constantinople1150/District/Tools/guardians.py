"""The throne guardians, stationary gilded hollow-work interpretations.

The plinths and the extent of each figure come from embassy.guardian.
Neither the form of the face nor the survival of the automata into 1150
is known. See Docs/FirstHillRelief.md.
"""
from math import tau,pi,sin,cos,sqrt
from functools import lru_cache

import numpy as np
import stonework as sw
from mason import Frame
from campaign_mesh import load
from mesh_record import matches_piece
from metal_stock import PREFIX

GOLD=PREFIX+'Gilded'
MANE=PREFIX+'Mane'
UMBRA=PREFIX+'Burnished'
BRIGHT=PREFIX+'Vermeil'
ONYX='Black'
HOST='CourtOfAudience'
SHELL='FH_AudienceHall'
PAIRS=('FH_GuardianNorth','FH_GuardianSouth')
CENTRES=((93.795,214.509,.797,84.),(93.795,218.691,.797,96.))


def unit(v):
    return v/np.maximum(1e-11,np.linalg.norm(v,axis=-1,keepdims=True))


@lru_cache(maxsize=None)
def links(rows,n):
    a=((n+1)*np.arange(rows-1)[:,None]+np.arange(n)[None,:]).reshape(-1)
    return np.vstack((np.column_stack((a,a+n+1,a+n+2)),np.column_stack((a,a+n+2,a+1))))


def skin(f,m,grid,light=1.,period=1.):
    """Sweep a seam-welded profile. Match both tangent derivatives across
    the UV seam. UV1 follows the metric length of the swept section.
    """
    rows,n=grid.shape[:2]
    du=np.roll(grid,-1,axis=1)-np.roll(grid,1,axis=1)
    dv=np.gradient(grid,axis=0)
    normal=unit(np.cross(dv,du))
    colour=np.ones((rows,n))
    colour*=light
    step=np.linalg.norm(np.diff(grid,axis=0),axis=2).mean(axis=1)
    v=np.concatenate(([0.],np.cumsum(step)))
    scale=max(.044,np.linalg.norm(du,axis=2).mean()*n*.5)
    u,t=np.meshgrid(np.linspace(0.,scale,n+1),v)
    uv=np.stack((u,t),axis=-1).reshape(-1,2)
    local=np.array([[f.c,f.s,0],[-f.s,f.c,0],[0,0,f.k]])
    def stream(a):return np.concatenate([a,a[:,:1]],axis=1)
    pos=stream(grid).reshape(-1,3)@local+(f.x,f.y,f.z)
    normals=stream(normal).reshape(-1,3)@(local/f.k)
    rgb=np.broadcast_to(np.clip(stream(colour).reshape(-1,1)*255+.5,20,255),(len(pos),3))
    f.mesh.raw(m,pos,normals,uv*period/sw.matfactors(m),links(rows,n),
               colors=np.column_stack((rgb,np.full(len(pos),255))),detail=uv)


def oval(p,m,at,sizes,n=20,light=.94,tilt=0.,sculpt=None):
    t=np.arange(n)*tau/n
    a=np.linspace(-pi*.49994,pi*.49994,n//2+1)[:,None]
    x=np.cos(a)*np.cos(t)
    z=np.cos(a)*np.sin(t)
    y=np.sin(a)+np.zeros_like(x)
    crown=z*.064+.921
    if sculpt:
        x,y,z,crown=sculpt(x,y,z)
    z=z+y*tilt
    v=np.stack([x,y,z],axis=-1)*sizes+at
    skin(p,m,v,crown*light)


def sweep(p,m,points,n=10,sections=13,aspect=1.,light=1.,flute=0.,normal=(0.,1.,0.)):
    """Tapered Bezier casting with a parallel transported section.
    The fourth coordinate is local radius. No cylinders or repeated endcaps.
    """
    a=np.asarray(points,'d')
    t=np.linspace(0.,1.,sections)[:,None,None]
    while a.shape[-2]>1:
        a=a[...,1:,:]*t+a[...,:-1,:]*(1.-t)
    centre=a[:,0,:3]
    r=a[:,0,3:4]
    tangent=unit(np.gradient(centre,axis=0))
    # Transport the short axis along the spine. A discontinuous frame
    # produces a visible kink in long locks on either side of the muzzle.
    axis=np.array(normal,'d')
    if abs(np.dot(tangent[0],axis))>.96:axis=np.eye(3)[np.argmin(abs(tangent[0]))]
    small=[]
    for direction in tangent:
        axis=unit(axis-np.dot(axis,direction)*direction)
        small.append(axis)
    small=np.array(small)
    broad=np.cross(tangent,small)
    theta=np.arange(n)*tau/n
    seq=np.linspace(0.,1.,sections)[:,None]
    rib=(.55+.45*np.cos(theta*5+seq*2.23))
    band=r*(1.-flute*rib)
    section=np.cos(theta)[None,:,None]*broad[:,None,:]
    section+=np.sin(theta)[None,:,None]*small[:,None,:]*aspect
    grid=centre[:,None,:]+section*band[:,:,None]
    skin(p,m,grid,light*(1.-flute*1.48*rib)*(.91+.09*np.sin(pi*seq)),period=1.4)


def trunk(p,hand):
    # Haunches tucked behind the shoulders. The upper half of the chest
    # merges into the mantle, and a sinuous tail follows the outer hip.
    oval(p,GOLD,(0.,-.269,.391),(.337,.743,.385),34,.96,.079)
    oval(p,MANE,(0.,.287,.667),(.369,.442,.526),28,.911,.13)
    for s in (-1,1):
        oval(p,GOLD,(s*.245,-.638,.355),(.207,.303,.339),26,.98,.103)
        oval(p,GOLD,(s*.312,-.424,.159),(.128,.331,.123),20,.914,-.166)
        oval(p,GOLD,(s*.331,-.106,.084),(.124,.179,.077),18,.868)
        for j in range(3):
            sweep(p,MANE,[(s*(.301+.021*j),-.746,.614-.06*j,.002),
                  (.463*s,-.639,.494,.014),(.41*s,-.47,.394-j*.055,.001)],n=8,sections=9)
        sweep(p,GOLD,[(s*.25,.249,.622,.159),(s*.334,.235,.231,.187),
              (s*.323,.274,.031,.152),(s*.307,.547,.087,.123),
              (s*.291,.869,.11,.093),(s*.289,.962,.101,.086)],22,21)
        oval(p,GOLD,(s*.29,.922,.103),(.174,.181,.101),22)
        for j in range(4):
            u=j-1.5
            x=s*(.29+.079*u)
            y=1.038-.023*(abs(u)-.5)
            oval(p,BRIGHT,(x,y,.083),(.052,.108,.082),18,.955,-.1)
            sweep(p,'Ivory',[(x,y+.074,.082,.018),(x,y+.136,.062,.019),
                              (x,y+.143,.023,.001)],9,8,.82,.83)
    sweep(p,GOLD,[(0.,-.732,.452,.046),(.105*hand,-1.38,.427,.056),
                   (.619*hand,-1.112,.034,.045),(.46*hand,-.41,.076,.027)],14,26)
    for j in (-1,0,1):
        sweep(p,MANE,[(.46*hand,-.42,.073,.024),
                      ((.44+.07*j)*hand,-.285,.143,.066),
                      ((.436+.041*j)*hand,-.177,.05,.003)],12,12,.81,.91,.12)


def mantle(p,hand):
    """Two ranks of flame-shaped locks drawn back from the face.
    The outer row droops toward the chest below the jaw.
    """
    oval(p,MANE,(0,.324,.956),(.452,.391,.561),34,.85,.135)
    for row,count in enumerate((23,19)):
        for j in range(count):
            phase=tau*(j+.43*row)/count
            sway=.113*sin(phase*7+.7*hand)+.044*cos(phase*5)
            t=phase+.024*sin(phase*9)
            r=.384+.028*row
            depth=.531-.196*row
            def point(a,k,y,z,tip):
                return (k*sin(a),y,1.066+(k+.064)*cos(a)+z,tip)
            cascade=max(.0,-cos(t))
            bend=.235*sin(t)*(-1 if row else 1)+.068*sin(2*t)+sway*.57
            radius=.096+.027*row+.018*sin(t*7)
            m=MANE if row else (BRIGHT if j%4 else GOLD)
            sweep(p,m,[point(t,.23,depth+.046,.004,.033),
                       point(t-.42*bend,.315,depth+.199,.014,radius*.97),
                       point(t-bend*.21,r+.063,depth+.183,.018,radius*1.32),
                       point(t+bend*.69,r+.161+sway*.47,depth+.054,
                             -.048-cascade*.152,radius*1.213),
                       point(t+bend*1.43,r+.165,depth-.026,
                             -.086-cascade*.198,.082),
                       point(t+bend*1.21,r+.192,depth+.067,
                             -.099-cascade*.221,.054),
                       point(t+bend*.817,r+.106,depth+.097,
                             -.102-cascade*.172,.0025)],
                       22,21,.84,.952+.047*cos(phase*8),.357)
    # Smaller carved ridges comb into the large locks at the cheek.
    for s in (-1,1):
        for j in range(7):
            a=.901+.226*j
            def at(t,d,y,h,r):return (d*sin(a+t)*s,y,1.067+(d+.047)*cos(a+t)+h,r)
            sweep(p,MANE if j%3==1 else GOLD,[at(0,.249,.592,0,.015),
                    at(-.164,.34,.769,.031,.082),at(-.044,.437,.803,.0,.052),
                    at(.282,.474,.697,-.062,.039),at(.19,.37,.714,-.094,.001)],
                  17,18,.706,.951,.209)
    for j in range(-5,6):
        x=j*.055
        m=GOLD if j%2==0 else MANE
        sweep(p,m,[(x,.601,.969,.054),(x*1.25,.841,.752,.104),
               (x*1.38-.043,.871,.579,.064),(x*1.42+.065,.911,.448,.048),
               (x*1.31+.007,.794,.316+.054*abs(j),.002)],
              16,16,.82,.955,.219)


def skull(x,y,z):
    # Depress the sockets, draw up a continuous bridge over the muzzle,
    # and carry the cheek planes back under the cranium.
    d=abs(x)
    def bump(u,v,w,h):
        return np.exp(-((d-u)/w)**2-((z-v)/h)**2)
    socket=bump(.397,.203,.226,.159)
    brow=bump(.419,.32+.24*d,.29,.114)
    cheek=bump(.61,-.048,.244,.265)
    bridge=bump(0.,-.148,.286,.416)
    front=np.clip(1.53*y,0.,1.)
    y=y+front*(brow*.125-socket*.177+bridge*.412+cheek*.141)
    x=x*(.966+front*(.141*cheek-.28*np.maximum(-z,0.)))
    return x,y,z,.908+.084*z-.313*socket*front


def eye(p,s):
    # The iris is set in a small oval cavity, under the gold ridge. Its
    # material is dark glass rather than a white marble eyeball.
    x=.134*s
    q=p.sub(x,.851,1.172,a=-23*s)
    oval(q,UMBRA,(0.,-.004,0.),(.078,.036,.042),28,.795)
    oval(q,BRIGHT,(0.,.013,0.),(.051,.034,.025),26,.776)
    oval(q,UMBRA,(-s*.005,.036,.001),(.023,.012,.021),22,.99)
    oval(q,ONYX,(-s*.006,.044,.002),(.0115,.009,.017),20,.92)
    for d in (-1,1):
        sweep(q,GOLD if d==1 else BRIGHT,
              [(-.063*s,.024,-.007,.006),(-.029*s,.045,d*.034-.006,.013),
               (.021*s,.049,d*.032,.018),(.073*s,0.,.014,.004)],11,13)
    # An incised outer corner continues below the eye into the cheek.
    sweep(q,UMBRA,[(-s*.049,.018,-.008,.009),(-s*.083,.009,-.048,.005),
                    (-s*.067,.032,-.101,.003)],9,9)
    sweep(p,GOLD,[(s*.022,.899,1.211,.022),(s*.09,.954,1.183,.048),
                  (s*.167,.876,1.264,.063),(s*.245,.718,1.281,.006)],15,17,.9,1.,.091)
    for j in range(2):
        sweep(p,MANE,[(s*(.027+j*.049),.898-j*.014,1.221+j*.012,.008),
                    (s*(.043+j*.061),.877,1.335,.021),
                    (s*(.108+j*.092),.693,1.398-j*.048,.002)],9,11)
        sweep(p,GOLD,[(s*.18,.83,1.131-j*.028,.009),(s*.259,.788,1.128-j*.032,.021),
                       (s*.315,.616,1.121-j*.096,.002)],11,13,.75,.99,.092)


def muzzle(p):
    # The dark opening lies between the cheeks, behind small ivory fangs.
    oval(p,GOLD,(0.,.715,.876),(.229,.201,.202),38,.849,-.084)
    oval(p,MANE,(0.,.835,.812),(.196,.174,.134),28,.89,-.03)
    oval(p,UMBRA,(0.,.889,.871),(.158,.121,.105),36,.364,.05)
    # A continuous hinge runs behind each corner of the open mouth.
    oval(p,GOLD,(0.,.774,.794),(.204,.203,.127),36,.847,-.21)
    for s in (-1,1):
        oval(p,MANE,(s*.141,.818,.846),(.069,.136,.123),28,.898,-.26)
        sweep(p,GOLD,[(s*.192,.775,.966,.052),(s*.172,.875,.757,.086),
                       (s*.095,.984,.762,.039)],16,16)
    oval(p,GOLD,(0.,.892,.753),(.159,.147,.087),36,.931,.092)
    oval(p,UMBRA,(0.,.944,.811),(.143,.103,.025),32,.762,-.11)
    oval(p,'RedMarble',(0.,.95,.829),(.063,.077,.014),22,.387,-.19)
    for s in (-1,1):
        oval(p,GOLD,(s*.089,.924,.956),(.133,.139,.101),40,1.,-.166)
        sweep(p,UMBRA,[(0.,1.048,.931,.009),(s*.055,1.086,.843,.017),
                         (s*.132,1.03,.876,.017),(s*.184,.925,.914,.009)],10,13)
        for j in range(3):
            for i in range(4-j):
                delta=i*.033+j*.01
                x=.059+delta
                z=.964-.024*j+.005*sin(2*i)
                # Locate dimples on the actual projecting cheek.
                d=(x-.089)/.133
                a=(z-.956)/.101
                b=(.166*a+sqrt(max(0.,1.02756*(1.-d*d)-a*a)))/1.02756
                y=.924+.139*b+.002
                oval(p,UMBRA,(s*x,y,z),(.005,.003,.004),12,.8)
        # Taper the tips back toward the lower jaw.
        sweep(p,'Ivory',[(s*.113,.984,.947,.021),(s*.111,1.012,.901,.024),
                          (s*.108,1.006,.854,.013),(s*.091,1.007,.817,.0018)],14,15,.9,.893)
        for j in range(3):
            oval(p,'Ivory',(s*(.015+.027*j),1.019,.879),(.014,.013,.017),16,.714)
    # Broad flattened leather, incised nostrils and a divided upper lip.
    def leather(x,y,z):
        return x*(1.+.393*z),y,z-.14*(1.-x*x),.864+.095*z
    oval(p,UMBRA,(0.,1.067,1.022),(.109,.067,.061),38,1.,.092,leather)
    for s in (-1,1):
        f=p.sub(s*.061,1.12,1.034,-18*s)
        oval(f,ONYX,(0.,-.001,-.001),(.023,.012,.011),18,.89)
        sweep(f,UMBRA,[(-.011*s,.006,-.017,.003),(-.031*s,.013,.009,.007),
                        (.021*s,.009,.021,.006),(.029*s,.004,-.001,.002)],10,9)
    sweep(p,UMBRA,[(0.,1.093,1.015,.009),(0.,1.056,.974,.012),
                   (0.,1.038,.891,.006)],10,13)


def head(p):
    oval(p,GOLD,(0.,.568,1.096),(.337,.367,.366),70,1.,0.,skull)
    for s in (-1,1):
        eye(p,s)
        # Rounded ears folded back above the swept locks.
        f=p.sub(s*.274,.702,1.366,a=-34*s)
        oval(f,GOLD,(0.,0.,0.),(.106,.078,.118),26,.944,.151)
        oval(f,UMBRA,(0.,.046,.013),(.065,.033,.086),24,.91,.2)
        sweep(f,BRIGHT,[(-s*.067,.04,.008,.013),(-s*.067,.05,.126,.014),
                    (s*.077,.033,.112,.016),(s*.07,.04,.002,.009)],11,14)
    muzzle(p)


def lion(f,s):
    trunk(f,s)
    mantle(f,s)
    head(f.sub(a=-2.1*s))


def remaining(v,f,materials):
    """Identify the old figures by their physical sockets. Material labels
    alone cannot separate the yellow linen curtains from the original mane.
    The plinth and all room geometry stay byte-identical at each corner.
    """
    keep=np.ones(len(f),bool)
    pos=v['pos'][f[:,0]]
    for x,y,z,_ in CENTRES:
        local=pos-(x,y,z)
        seat=(abs(local[:,0])<1.264)&(abs(local[:,1])<.659)&(
            local[:,2]>-.1151)&(local[:,2]<1.637)
        # Original stepping blocks, below the paws. Preserve the yellow
        # marble course but remove the small Giallo iris above the base.
        owned=seat&~((f[:,3]==materials.index('Porphyry'))|
                ((f[:,3]==materials.index('Giallo'))&(local[:,2]<.021)))
        names={materials[i] for i in np.unique(f[owned,3])}
        assert names=={'Giallo','Gilt','DullGold','UmberBronze','Black','Bone','RedSmalt'},names
        assert owned.sum()==24964,owned.sum()
        keep&=~owned
    return f[keep]


def hall(world,source=None):
    """Replace only the two sculptures, retaining the existing navigation."""
    source=source or sw.ART/'Scene'
    meta=world['meshes'][HOST]
    src=source/(HOST+'.regia')
    attrs={k:v for k,v in meta.items() if k!='hash'}
    assert matches_piece(HOST,attrs,src.read_bytes(),meta['hash'])
    assert not meta['collision'] and not meta['proxy']
    v,f=load(src)
    rest=remaining(v,f,meta['materials'])
    # Drop unused vertices and any slot used only by the excised figures.
    ids,local=np.unique(rest[:,:3].ravel(),return_inverse=True)
    ids2,slots=np.unique(rest[:,3],return_inverse=True)
    m=sw.Piece(SHELL,cast=meta['cast'],df=meta['df'],nanite=meta['nanite'])
    for i in ids2:m.slot(meta['materials'][i])
    m.batches.append((v[ids],np.column_stack([local.reshape(-1,3),slots]).astype('<i4')))
    m.vertices=len(ids)
    m.save(False)
    targets=[a for a in world['actors'] if a[0]==HOST]
    assert len(targets)==1 and targets[0][1:8]==[0.,0.,0.,0.,1.,1.,1.]
    targets[0][0]=SHELL
    del world['meshes'][HOST]
    for name,at,side in zip(PAIRS,CENTRES,(-1,1)):
        piece=sw.Piece(name,df=False)
        lion(Frame(piece),side)
        piece.save(at=at[:3],yaw=at[3])
    return dict(hallTriangles=len(rest),figures=len(PAIRS),
                triangles=[sw.mesh_records[k]['triangles'] for k in PAIRS])
