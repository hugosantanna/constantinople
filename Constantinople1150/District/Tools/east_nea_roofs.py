"""Five independent pendentive transitions and windowed copper crowns."""
from math import cos,sin,tan,pi,tau,sqrt,degrees
from mason import Frame
import stonework as sw

from east_nea_order import A,B,C,NECK,SPRING,WALL,site,blocks,opening


def _pendentives(p,q,r,z):
    """The four square edges are circular arches. The upper circle is level."""
    def pt(a,t,d=0.):
        c,s=cos(a),sin(a)
        R=r*(1.+t*(1./max(abs(c),abs(s))-1.))
        return R*c,R*s,z+sqrt(max(0.,2.*r*r-R*R))+d
    def normal(v):
        k=-1./(sqrt(2.)*r)
        return (v[0]*k,v[1]*k,(v[2]-z)*k)
    for i in range(48):
        a,b=tau*i/48,tau*(i+1)/48
        for j in range(6):
            u,v=1.-(1.-j/6)**2,1.-(1.-(j+1)/6)**2
            for d in (0.,.263):
                vs=[pt(a,u,d),pt(a,v,d),pt(b,v,d),pt(b,u,d)]
                if d:
                    for k in (1,2):
                        p.face('VaultLead',[vs[0],vs[k],vs[k+1]],.912)
                else:
                    # Keep the diagonal of this non-planar quad on the
                    # same two corners on both sides of the shell.
                    vs=vs[:1]+vs[:0:-1]
                    p.face('GoldVault',vs,.891,normal=[normal(n) for n in vs])
        t=[pt(a,0,.20),pt(a,1,.20),pt(b,1,.20),pt(b,0,.20)]
        for k in (1,2):q.face('Collision',[t[0],t[k],t[k+1]])


def _bowl(p,q,r,z,h,n,whole=True):
    """A gold intrados and a separate sheeted roof over a masonry shell."""
    angle=tau if whole else pi
    start=0. if whole else -pi*.5
    pieces=n*3
    for raised in (False,True):
        radius=r+(.487 if raised else .0)
        height=h+(.279 if raised else .0)
        slices=9 if r>3. else 7
        def pt(a,t):
            return radius*cos(a)*cos(t),radius*sin(a)*cos(t),z+height*sin(t)
        def normal(a,t):
            inv=(1 if raised else -1)/sqrt((cos(t)/radius)**2+(sin(t)/height)**2)
            return inv*cos(a)*cos(t)/radius,inv*sin(a)*cos(t)/radius,inv*sin(t)/height
        for i in range(pieces):
            a=start+angle*i/pieces
            b=start+angle*(i+1)/pieces
            for j in range(slices):
                s,t=.5*pi*j/slices,.5*pi*(j+1)/slices
                indices=[(a,s),(b,s),(b,t)]
                if j!=slices-1:indices.append((a,t))
                if not raised:indices.reverse()
                points=[pt(*v) for v in indices]
                normals=[normal(*v) for v in indices]
                if raised:
                    c=(.811 if (i//3)%3 else .696)*(.796 if j==0 else .987)
                    p.face('Gilt' if whole else 'VaultLead',points,c,normal=normals)
                    if j==0:
                        surface=[pt(a,0.),(r*cos(a),r*sin(a),z),
                                 (r*cos(b),r*sin(b),z),pt(b,0.)]
                        p.face('PalatineBlock',surface,.809)
                else:
                    p.face('GoldVault',points,.904,normal=normals)
        if not raised:continue
        for i in range(n*2):
            a,b=start+angle*i/(n*2),start+angle*(i+1)/(n*2)
            for j in range(5):
                s,t=j*pi/10,(j+1)*pi/10
                q.face('Collision',[pt(a,s),pt(b,s),pt(b,t),pt(a,t)])
        for k in range(n if whole else n+1):
            a=start+angle*k/n
            for j in range(slices):
                s,t=j*.5*pi/slices,(j+1)*.5*pi/slices
                p.rod('Bronze' if whole else 'VaultLead',pt(a,s),pt(a,t),.044,
                      n=5,c=.781,end=.877)


def _drum(p,q,r,z,h,n):
    big=r>3.
    depth=.384
    step=tau/n
    radial=r+depth*.5
    width=(r+depth)*tan(pi/n)+.007
    light=.53 if big else .352
    head=1.517 if big else .973
    for i in range(n):
        a=step*(i+.5)
        yaw=degrees(a)+90
        f=p.sub(radial*cos(a),radial*sin(a),z,yaw)
        c=q.sub(radial*cos(a),radial*sin(a),z,yaw)
        for u,v in ((-width,-light),(light,width)):
            blocks(f,c,u,v,.012,h,depth)
        blocks(f,c,-light,light,.012,.399,depth)
        opening(f,c,0,0,.399,light,head,depth,h,window=True)
        # A separate half-column masks each facet return. Its real shadow
        # gives the ring of openings depth in the long view from the sea.
        v=(r+depth)/cos(pi/n)
        t=p.sub(v*cos(i*step),v*sin(i*step),z)
        t.drum('PalatineVein',0,0,.127,.128,h-.314,n=9,c=.875)
        t.drum('Verde',0,0,h-.32,.173,.191,n=9,c=.863,top=.181)
        f.arch('OldBrick',0,-.216,.399+head,light+.103,.191,.082,n=13,c=.809)
        f.box('PalatineVine',0,-.206,h-.388,width*1.921,.096,.36,c=.89,
              offset=(.5,(z+h-.028-15.)/.36))
    for h0,m in ((.061,'PalatineVein'),(h-.154,'PalatineBlock')):
        # The broad, perforated collar links the round opening to the
        # faceted wall. No horizontal disc crosses the nave.
        R=(r+depth)/cos(pi/n)+.118
        prof=[(h0-.053,r-.056),(h0-.052,R-.106),(h0+.053,R),
              (h0+.18,R-.04),(h0+.179,r-.051),(h0-.053,r-.056)]
        p.lathe(m,0,0,z,prof,n*4,c=.887,caps=False)
    p.lathe('BlueSmalt',0,0,z,[(.275,r-.071),(.055,r-.074)],n*4,
            c=.856,caps=False,span=360)
    for a in range(n):
        t=p.sub(a=a*360/n)
        t.rod('Gilt',(r-.058,0,z+.161),(r-.089,0,z+.161),.067,n=8,c=.84)


def _cross(p,q,r,z):
    k=r/3.82
    f=p.sub(z=z,k=k)
    c=q.sub(z=z,k=k)
    f.lathe('Bronze',0,0,0,[(-.129,.38),(.068,.296),(.137,.229),
            (.178,.174),(.335,.167),(.413,.081)],16,c=.802)
    f.drum('Gilt',0,0,.307,.072,1.38,n=10)
    f.box('Gilt',0,0,1.099,.111,1.01,.11,.016,c=.94)
    f.round('Gilt',0,0,1.671,.087,.156,n=10)
    for s in (-1,1):
        f.round('Gilt',0,.507*s,1.155,.085,.141,n=9)
    c.box('Collision',0,0,-.044,.173,.162,1.807)


def _crown(r,z,n,h,rise,label):
    art=Frame(sw.Piece('FH_EastNea'+label))
    proxy=Frame(sw.Piece(art.mesh.name+'Body','Proxy'))
    _pendentives(art,proxy,r,z)
    _drum(art,proxy,r,z+r,h,n)
    _bowl(art,proxy,r,z+r+h,rise,n)
    apex=z+r+h+rise
    _cross(art,proxy,r,apex+.245)
    if r>3.:
        art.ring('Gilt',0,0,apex-.224,1.411,.077,44,6)
    art.mesh.save(False)
    proxy.mesh.save(False)
    return art.mesh.name


def _barrel(p,q):
    # Barrel vaults share their springing curves with the edges of the
    # central pendentives. The outer half-circle is a recessed tympanum.
    end=WALL+.327
    for j in range(36):
        a,b=j*pi/36,(j+1)*pi/36
        for d,m in ((0.,'GoldVault'),(.263,'VaultLead')):
            def t(x,h):return (x,A*cos(h),SPRING+A*sin(h)+d)
            v=[t(A,a),t(A,b),t(end,b),t(end,a)]
            if d:
                p.face(m,v,.817)
                q.face('Collision',v)
                p.face('PalatineVein',[(end,A*cos(a),SPRING+A*sin(a)),
                        (end,A*cos(b),SPRING+A*sin(b)),t(end,b),t(end,a)][::-1],.865)
            else:
                p.face(m,v[::-1],.872,[(0.,A*a/.874),(0.,A*b/.874),
                                      ((A-end)/.874,A*b/.874),((A-end)/.874,A*a/.874)])
    for side in (-1.,1.):
        p.box('VaultLead',(end+A)*.5,side*(A+.042),SPRING-.014,
              end-A+.003,.091,.285,.009,c=.85)
    f=p.sub(WALL,0,SPRING,90)
    c=q.sub(WALL,0,SPRING,90)
    r=.411
    outline=[(1.955,-.022),(A,-.022)]
    outline.extend((A*cos(j*pi/36),A*sin(j*pi/36)) for j in range(37))
    outline.extend([(-A,-.022),(-1.955,-.022),(-1.955,2.539),(1.955,2.539)])
    f.profile('PalatineBond',outline,0,.64,c=.924)
    c.profile('Collision',outline,0,.64)
    prev=-1.955
    for x in (-1.213,0.,1.213):
        blocks(f,c,prev,x-r,-.022,2.539,.64)
        blocks(f,c,x-r,x+r,-.022,.317,.64)
        opening(f,c,x,0,.317,r,1.367,.64,2.539,window=True)
        prev=x+r
    blocks(f,c,prev,1.955,-.022,2.539,.64)
    f.arch('OldBrick',0,-.325,0,A-.177,.221,.18,n=32,c=.911)
    f.arch('PalatineVein',0,.321,0,A-.131,.235,.132,n=32,c=.943)
    for x in (A+.043,7.167):
        a=p.sub(x,0,0,90)
        a.arch('BlueSmalt',0,0,SPRING,A-.053,.236,.082,n=32,c=.836)
        a.arch('Gilt',0,0,SPRING,A-.063,.033,.031,n=32,c=.85)


def build():
    main=_crown(A,SPRING,12,3.136,3.449,'Dome')
    small=_crown(B,NECK,8,2.248,1.937,'Cupola')
    with site('Vaults') as (p,q):
        for x,y,key in [(0.,0.,main)]+[(i*C,j*C,small) for i in (-1,1) for j in (-1,1)]:
            p.instance(key,x,y)
            q.instance(key+'Body',x,y)
        p.instance('FH_EastNeaMajesty',0,0,SPRING+A+3.136+3.449-.238,k=1.391)
        for k in range(4):
            _barrel(p.sub(a=90*k),q.sub(a=90*k))
