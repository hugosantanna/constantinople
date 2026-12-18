"""Public monuments and palace courts. Reconstructed envelopes for aerial study.
Loggias, roofs, gilded bronze and gardens describe a possible 1150 appearance.
"""
from churches import *
@lru_cache(None)
def egg(n=8):
    m=Prototype('ellipsoid'+str(n))
    def pt(a,b):return (cos(a)*cos(b)*.5,.5+.5*sin(b),sin(a)*cos(b)*.5)
    for k in range(n):
        a=k*2*pi/n;b=(k+1)*2*pi/n
        for j in range(6):
            s=pi*j/6-pi/2;t=s+pi/6
            points=[pt(a,s),pt(a,t),pt(b,t),pt(b,s)]
            if j==0:points.pop()
            if j==5:points.pop(2)
            m.face(*points)
    return m.finish()
def horse(p,color=BRONZE,rider=False,level=1):
    # Stylised small-scale metalwork with individually posed legs and reins.
    def oval(x,y,z,w,h,d,c=color):p.put(egg(),x,y,z,w,h,d,c,'bronze',lod=level)
    def rod(a,b,w,c=color):p.beam(a,b,w,c,'bronze',level)
    oval(-.1,.85,0,1.71,.82,.59)
    oval(-.56,.81,0,.77,.86,.69)
    oval(.46,.87,0,.66,.85,.63)
    rod((.49,1.38,0),(.83,2.02,0),.32)
    oval(.74,1.39,0,.53,.68,.43)
    oval(.974,1.76,0,.67,.42,.37)
    oval(1.24,1.68,0,.29,.29,.35)
    for s in [-1,1]:
        rod((.8,2.06,.12*s),(.75,2.32,.15*s),.068)
        for j in (-1,1):
            x=.49 if j==1 else -.62
            z=.18*s
            ankle=(x+.16*s,.12,z)
            knee=(x-.08,.52,z)
            if j==1 and s<0:
                ankle=(x+.22,.42,z)
                knee=(x+.38,.71,z)
            elif j<0:knee=(x-.225,.54,z)
            rod((x,1.09,z),knee,.16)
            rod(knee,ankle,.098)
            oval(ankle[0]+.045,ankle[1]-.12,z,.22,.14,.15)
        rod((1.08,1.85,.19*s),(.16,1.76,.18*s),.033,GOLD)
    rod((-.81,1.51,0),(-1.12,.81,0),.135);rod((-1.12,.82,0),(-1.24,.37,0),.084)
    if rider:
        oval(-.093,1.48,0,.52,.71,.55)
        oval(-.07,2.17,0,.32,.36,.33)
        oval(-.10,2.39,0,.39,.23,.38)
        p.put(hip(.18),-.1,2.55,0,.44,.32,.19,GOLD,'bronze',lod=level)
        for s in [-1,1]:
            rod((-.08,1.54,.123*s),(.23,1.29,.337*s),.178)
            rod((.23,1.29,.337*s),(.12,.83,.373*s),.12)
        rod((.02,2.06,.24),(.55,2.14,.39),.132)
        rod((.55,2.14,.39),(.84,2.16,.43),.115)
        rod((.02,2.03,-.24),(.26,1.87,-.43),.143)
        oval(.36,1.87,-.43,.31,.32,.31,GOLD)
        cross(p,.36,2.165,-.43,.21,0,level+1)
def obelisk(p,tall=False):
    scale=1.17 if tall else 1
    for j in range(3):
        w=(6.54-j*.62)*scale
        p.box(0,j*.366,0,w,.39,w,CHALK,'marble')
    p.box(0,1.11,0,5.2,1.21,5.2,0xd9c5a6,'marble')
    p.box(0,2.32,0,4.71,.31,4.71,IVORY,'marble')
    if tall:
        p.box(0,2.59,0,4.12,.29,4.12,CHALK,'ashlar')
        p.put(taper4(.63),0,2.87,0,3.79,26.61,3.79,0xb99754,'bronze')
        p.put(taper4(.015),0,29.45,0,2.39,2.55,2.39,0xd7a253,'bronze')
        for i in range(14):
            w=3.87-i*.099
            p.box(0,2.94+i*1.88,0,w,.094,w,0x736443,'bronze',lod=2)
    else:
        p.box(0,2.65,0,3.92,2.51,3.92,0xe1ccb3,'marble')
        p.box(0,5.12,0,4.02,.25,4.02,CHALK,'marble')
        for s in [-1,1]:
            for z in [-1,1]:p.box(s*.953,5.37,z*.953,.53,.52,.53,0x836439,'bronze',lod=1)
        for j in range(4):
            q=p.sub(0,0,0,90*j)
            q.box(0,2.94,1.968,3.65,1.86,.064,0xada18e,'marble',lod=2)
            for k in range(7):
                q.put(arch(.4,5),(k-3)*.48,3.09,2.034,.28,1.02,.14,CHALK,'marble',lod=2)
                q.drum((k-3)*.48,4.1,2.037,.21,.19,IVORY,'marble',6,2)
        p.put(taper4(.69),0,5.87,0,2.53,17.42,2.53,0xb4745d,'porphyry')
        p.put(taper4(.01),0,23.27,0,1.746,2.18,1.746,0xad705b,'porphyry')
        for j in range(4):
            q=p.sub(0,0,0,90*j)
            for k in range(15):
                q.box(.0,6.41+k*1.068,1.257-k*.024,.37,.062,.079,0x905643,'porphyry',lod=2)
def snake(p):
    p.drum(0,0,0,2.82,.35,IVORY,'marble',16)
    for j in range(3):
        q=p.sub(0,.34,0,120*j)
        a=(.21,0,0)
        for i in range(35):
            t=(i+1)/35
            r=.25-.144*t
            b=(r*cos(13*pi*t),t*4.9,r*sin(13*pi*t))
            q.beam(a,b,.147,0x567465,'bronze',2);a=b
        q.beam(a,(.49,5.59,0),.145,BRONZE,'bronze',2)
        q.put(egg(6),.66,5.56,0,.49,.31,.22,BRONZE,'bronze',lod=2)
def hippodrome():
    group('Hippodrome')
    # Longitudinal +x to the southwest. The southeast stand is at negative z.
    p=Local(hip_c[0],32.62,hip_c[1],hip_angle)
    start=-204.;bend=151.;length=bend-start;ctr=(bend+start)/2
    p.deck(ctr,-.081,0,length,125.,0xb19a7b,'earth',depth=16.)
    p.drum(bend,-16,0,125,15.92,0xc7ab7c,'earth',64)
    p.deck(ctr,0,0,length,78.,0xd1af82,'earth',depth=.38)
    p.drum(bend,-.23,0,78,.231,0xd1af82,'earth',64)
    for s in [-1,1]:
        for k in [11,16,22,28,32]:
            p.box(ctr,.012,s*(k+span(-.4,.4)),length,.023,span(.11,.27),0xb49166,'earth',lod=2)
        p.box(ctr,.06,s*38.45,length,2.06,1.11,STONE,'marble')
        p.box(ctr,-7,s*60.45,length,21.61,7.23,0xc49b7a,'band')
        # 32 treads. Close views use individual limestone seats.
        p.put(SLOPE,ctr,0,s*48.77,20.4,14.3,length,CHALK,'ashlar',-90*s)
        for i in range(32):
            y=1.78+i*.397
            p.box(ctr,y-.7,s*(39+i*.63),length,.78,.652,tint(0xd8c192,span(.9,1.11)),'ashlar',lod=1)
        p.box(ctr,14.53,60.84*s,length,.36,6.84,STONE,'marble')
        # Keep some galleries repaired and some interrupted.
        for j in range(46):
            u=start+(j+.5)*length/46
            if s<0 and -32<u<16:continue
            q=p.sub(u,0,s*63.8,0 if s>0 else 180)
            q.put(archbay(.1,.52,10),0,-.45,0,length/46+.02,12.55,1.31,0xd4b893,'band',lod=1)
            q.put(arch(.29,8),0,.42,.18,4.96,9.74,.18,0x644636,'brick',lod=1)
            q.put(frame(.126,8),0,6.99,.74,6.59,3.59,.2,STONE,'ashlar',lod=1)
            q.box(0,11.96,0,7.812,2.11,1.64,0xd7b787,'brick',lod=1)
            q.box(0,14.21,0,7.83,.51,2.12,IVORY,'ashlar',lod=1)
            # A press of colonnades running along each rim.
            if j in (3,4,29) and s>0:continue
            for dx in [-1.936,1.936]:
                base_column(q,dx,14.78,-4.4,.32,4.45,1)
            q.box(0,18.95,-4.4,7.735,.56,.96,STONE,'marble',lod=1)
            q.box(0,14.73,-.31,7.78,4.72,.61,CHALK,'brick',lod=1)
            q.houseRoof(0,19.49,-2.42,7.84,1.55,6.34,0xa75c40,style=.49)
    # Sphendone. Each curving row has its own tangent and radius.
    count=44;step=180/count
    for k in range(count):
        a=-90+(k+.5)*step;q=p.sub(bend,0,0,a)
        def chord(r):return 2*r*math.tan(radians(step/2))+.058
        q.box(53.,-14.,0,22.15,14.26,chord(64),WALL,'band')
        q.box(39,-2.3,0,1.4,4.32,chord(40),STONE,'marble')
        q.put(SLOPE,48.67,-.2,0,20.2,14.4,chord(59),STONE,'pave',180)
        for i in range(16):
            r=39.25+i*1.26
            q.box(r,1.+.796*i,0,1.34,1.08,chord(r+1),0xd4c295,'ashlar',lod=1)
        q.box(60.39,-14.7,0,6.3,29.16,chord(63.5),0xbf876b,'band')
        q.put(arch(.197),63.6,-3.0,0,.70*chord(63.6),13.1,.18,0x946049,'brick',-90,1)
        q.put(frame(.16,8),63.73,7.46,0,.917*chord(63.72),2.93,.21,0xd2aa7a,'ashlar',-90,1)
        q.box(60.49,14.18,0,7.3,.65,chord(64.3),IVORY,'ashlar')
        base_column(q,59,14.81,0,.32,4.46,1)
        q.box(63.53,14.65,0,.88,4.92,chord(64),CHALK,'band',lod=1)
        q.box(59,19,0,1,.57,chord(60),CHALK,'ashlar',lod=1)
        q.houseRoof(61.38,19.48,0,chord(65),1.59,6.21,0xb4663f,90,style=.489)
    # Twelve starting boxes on a very shallow arc.
    for j in range(12):
        z=(j-5.5)*8.52
        q=p.sub(-204.4+z*z/1270,0,z,-90)
        q.box(0,-7.,-3.38,8.57,20.8,13.4,0xc49a73,'band')
        q.put(arch(.34,10),0,0,3.33,6.21,8.36,.22,0x5b4539,'oak')
        q.put(frame(.125),0,5.51,3.57,7.11,3.41,.69,CHALK,'ashlar',lod=1)
        for s in [-1,1]:q.box(3.28*s,0,3.49,.68,5.68,.72,STONE,'marble',lod=1)
        for jj in range(5):q.box((jj-2)*1.11,.1,3.52,.11,5.36,.16,0x97754d,'oak',lod=2)
        q.box(0,9.79,3.29,8.75,.23,1.,CHALK,'slab',lod=1)
        q.houseRoof(0,13.51,-3.3,9.1,2.27,14.46,ROOF,style=.46)
    p.box(-201,14.83,0,7.9,1.91,21.4,CHALK,'marble')
    for j in range(4):horse(p.sub(-200,16.74,(j-1.5)*2.7,0,1.37),0xb18b40)
    # Imperial box, loggia and passage to the palace. Scale conjectural.
    q=p.sub(-8.,0,-57.)
    q.box(0,-4,0,42.,18.68,18.49,0xc9906b,'band')
    q.box(0,9.8,11,39,1.9,5.71,IVORY,'marble')
    q.box(0,11.49,13.14,39,1.01,.79,0x91754a,'bronze',lod=1)
    for j in range(-3,4):
        base_column(q,j*5.8,11.71,11.24,.47,8.35,1,0x787865,'verde',2)
        if j!=3:q.put(spandrel(),j*5.8+2.9,20.05,11.24,5.82,2.94,1.55,IVORY,'marble')
    q.box(0,22.92,0,43,.43,24.5,IVORY,'marble')
    q.box(0,14.05,-3,42,8.96,12.75,0xd4a479,'band')
    q.houseRoof(0,23.27,0,44.,5.46,25.88,LEAD,surf='lead')
    for s in [-1,1]:
        q.box(s*14.53,8.08,13.56,3.74,4.16,.064,0x88343e,'cloth',lod=1)
        q.box(s*14.53,8.23,13.60,3.75,.16,.069,GOLD,'gilt',lod=2)
    # The spina and bronzes. Use the two anchors for orientation but honour the
    # published 72.5 m separation over rounded coordinate precision.
    p.box(0,.01,0,279,.86,6.26,CHALK,'marble')
    p.box(0,.77,0,277,.26,6.68,IVORY,'marble')
    obelisk(p.sub(12,1.03,0))
    obelisk(p.sub(84.5,1.03,0),True)
    snake(p.sub(49.1,1.03,0))
    for sign in [-1,1]:
        for k in [-1,0,1]:
            p.put(turn(12,.15,True),sign*(136.-abs(k)*2.95),1.02,k*1.84,1.6,4.8,1.6,WARM,'bronze',lod=1)
    for k in [-111,-83,-58,-32,111]:
        q=p.sub(k,1,0)
        base_column(q,0,0,0,.72,4.93,1,0x96564e,'porphyry')
        horse(q.sub(.2,4.96,0,0,1.47),BRONZE,level=2)
    for x in [-157,-83,72,126]:
        for s in (-1,1):
            p.box(x,8.23,s*46,2.99,.26,13.8,0xbf9b6f,'pave',lod=1)
def honours(p,kind):
    c=0x794555 if kind=='Constantine' else BRONZE if kind=='Justinian' else CHALK
    surf='porphyry' if kind=='Constantine' else 'bronze' if kind=='Justinian' else 'marble'
    n=7 if kind=='Constantine' else 9
    h={'Constantine':27.,'Theodosius':33.,'Justinian':28.6,'Arcadius':34.,'Marcian':8.4,'Goths':13.}[kind]
    r=1.47 if kind=='Constantine' else 1.08 if h<20 else 1.61
    for j in range(5):
        w=r*(7.-.55*j)
        p.box(0,j*.32,0,w,.34,w,STONE,'marble')
    p.box(0,1.6,0,r*3.52,3.98,r*3.52,IVORY,'marble')
    p.box(0,5.5,0,r*3.88,.57,r*3.88,CHALK,'marble')
    p.drum(0,6.02,0,r*2.8,.59,STONE,'marble')
    p.drum(0,6.57,0,2*r,h,c,surf,32)
    if h>18:
        for i in range(n):
            p.drum(0,6.58+h*i/n,0,2*r+.16,.32,tint(c,1.26),surf,24,1)
            p.drum(0,6.55+h*i/n,0,2*r+.21,.085,GOLD if kind=='Justinian' else STONE,'bronze',20,2)
    p.drum(0,6.53+h,0,r*2.3,.41,CHALK,'marble')
    p.put(turn(16,1.45),0,6.88+h,0,2.2*r,1.48,2.2*r,IVORY,'marble')
    p.box(0,h+8.23,0,r*3.25,.56,r*3.25,STONE,'marble')
    if kind=='Justinian':horse(p.sub(0,h+8.8,0,-hs_axis,2.41),0x67644a,True,0)
    elif kind=='Constantine':cross(p,0,h+8.78,0,5.5,0,0)
def arch_gate(p,l=18,height=13):
    q=p.sub(0,0,0,0,l/18)
    q.put(archbay(.237,.47,16),0,-.54,0,18,height+.54,6.54,IVORY,'marble')
    for s in (-1,1):
        q.put(frame(.14,14),0,height*.47-.28,s*3.38,10.8,height*.46,.64,CHALK,'ashlar')
        for k in (-1,1):
            base_column(q,7.2*k,0,s*3.57,.66,height-.8,1,0xa88b72,'marble')
    q.box(0,height-.32,0,19.1,.72,7.66,STONE,'ashlar')
    q.box(0,height+.4,0,17.62,2.06,6.49,CHALK,'marble')
    q.box(0,height+2.42,0,18.24,.41,6.85,IVORY,'ashlar')
def public_spaces():
    group('Augustaion')
    p=Local(aug[0],34.36,aug[1],hs_axis)
    p.deck(0,.01,0,121,85,0xddccac,'pave',depth=5.62)
    for s in [-1,1]:
        colonnade(p.sub(0,.02,s*39,180 if s>0 else 0),24,121,7.69,6.25,True,LEAD,LEAD,r=.34)
        for j in [-1,1]:
            colonnade(p.sub(57*s,.02,23*j,90*s),6,27,7.2,6.33,True,CHALK,LEAD,r=.31)
        arch_gate(p.sub(57*s,0,0,90*s),17.81,10.4)
        for j in range(5):
            base_column(p,37-j*18.5,0,s*29,.5,4,1,0x987a56,'marble')
            p.put(egg(),37-j*18.5,4,s*29,1.,2.54,1.,BRONZE,'bronze',lod=1)
    honours(p.sub(-28,.03,-7),'Justinian')
    q=base(*milion,hs_axis)
    q.deck(0,.1,0,21,21,CHALK,'marble',3.5)
    for j in range(4):
        a=q.sub(0,0,0,j*90)
        a.put(archbay(.123,.49,12),0,.08,5,11.73,9.75,1.64,CHALK,'ashlar')
    q.box(0,9.68,0,12.18,.42,12.18,STONE,'marble')
    q.put(dome(16,5),0,10.,0,11.76,4.5,11.76,LEAD,'lead')
    cross(q,0,14.44,0,1.86)
    group('Fora')
    for name,x,z,w,d,a in forums:
        q=base(x,z,a)
        if name=='Constantine':
            q.drum(0,-3.,0,119,3.19,0xd4be9e,'pave',64)
            q.drum(0,.17,0,94,.047,0xd5c7b4,'slab',64)
            for s in [-1,1]:
                arch_gate(q.sub(s*54,.17,0,s*90),18.8,13.)
            for k in range(64):
                theta=k*360/64
                if min(abs(theta-90),abs(theta-270))<12:continue
                b=q.sub(0,.17,0,theta)
                b.box(0,0,57.,5.92,9.46,.76,0xd7b98e,'band')
                b.houseRoof(0,9.42,53.87,6.21,1.82,9.45,ROOF,style=.495)
                b.put(spandrel(),0,6.81,49.32,5.32,2.74,1.11,IVORY,'marble',lod=1)
                base_column(b,2.44,0,49.44,.376,6.87,1,0xbfa67b,'marble')
                if k%4==0:tree(b,0,43,1.3,0,.29)
        else:
            q.deck(0,.19,0,w,d,0xd4bf9f,'pave',6.56)
            for s in [-1,1]:
                colonnade(q.sub(0,.19,s*(d/2-3.84),180 if s>0 else 0),max(5,round(w/5.33)),w,6.75,6.4,r=.29)
                for j in [-1,1]:
                    for k in (-.36,-.22):tree(q,s*w*.32,j*d*k,1.,0,.22)
            if name=='Theodosius':arch_gate(q.sub(w*.41,.2,0,90),26,10.)
        if name!='Bous':honours(q.sub(0,.24,0),name)
        else:fountain(q.sub(0,.21,0),0,0,1.32)
    group('Acropolis')
    honours(base(*site('Q2887370'),17),'Goths')
    # Earlier buildings or ground plans indicated by the original reserve polygons.
    for x,z,w,d,a in [(425,-580,166,174,-10),(302,-674,125,150,-9),(498,-340,157,238,12),(-2288,-715,76,94,23),(-1528,-931,110,129,13)]:
        b=base(x,z,a)
        for j in range(24):
            u,v=span(-w*.4,w*.4),span(-d*.4,d*.4)
            if (x==498 and v<0) or (x==425 and v>28):continue
            tree(b,u,v,span(1.1,3.1),choose((0,0,1,2)))
        for j in (-1,1):
            for u in range(-int(w/2)+11,int(w/2)-11,12):
                h=b.h(u,j*d*.39)
                b.box(u,h-.87,j*d*.39,12.2,3.24,1.26,WARM,'rubble',lod=1)
        if x in (425,302,-1528):minor(b.sub(0,0,0,20,1.1))
if __name__=='__main__':hippodrome();public_spaces();export()
