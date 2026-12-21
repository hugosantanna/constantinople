"""Original editable sections, drawn as filled branches, pencil hatching and leaf masses."""
from Atlas import *
def tapered(b,pts,widths,col,edge=ink,sw=1,op=1):
    pts=np.array(pts);f=np.gradient(pts,axis=0);f/=np.linalg.norm(f,axis=1)[:,None]+1e-9
    n=np.stack([-f[:,1],f[:,0]],axis=1)*np.array(widths)[:,None]*.5
    b.poly(np.vstack([pts+n,(pts-n)[::-1]]),col,edge,sw,op)
def tree(b,x,y,k,t,full=False):
    rng=random.Random('section'+t['id']);R=rng.uniform
    kind=t['kind'];cp=kind=='stool';oaklike=kind=='oak'
    stem='#69543e' if oaklike else '#837968' if not cp else '#685734'
    edge='#352f29';light='#c6aa7d' if oaklike else '#b9b3a5'
    colours=['#3e6247','#557445','#788f51','#97a765','#b7b76f'] if oaklike else ['#3e6654','#4e785f','#6e9270','#8ea682','#bec68e']
    if cp:colours=['#677443','#768245','#91a457','#a8b069','#c0be79']
    h=t['h']*k;r=t['r']*k;db=t['db']*k;u=t['under']*k;hc=h-u
    # Low envelope kept at the specified clearance. The clumps interlock without mirror symmetry.
    cx=x;cy=y-u-hc*.505;rx=r*.93;ry=hc*.465
    def tuft(px,py,a,d,side,close=False):
        shape=cloud(px,py,a,d,rng,51 if full else 29,.24)
        b.poly(shape,colours[side],edge,.58 if full else .26,.84 if not close else .93)
        if not full and not close:return
        for j in range(14 if full else 5):
            phi=R(0,math.tau);r0=R(.64,1.1)
            xx=px+r0*math.cos(phi)*a;yy=py+r0*math.sin(phi)*d
            b.poly(cloud(xx,yy,a*R(.09,.26),d*R(.11,.28),rng,17,.25),colours[min(4,max(0,side+rng.choice([-1,0,1])))],op=R(.56,.88))
    # Deliberately broken outline under the high crown.
    n=16 if not cp else 11
    name='mass-'+str(len(b.data))
    # The crown is bounded by the nominal width but lobed, never trimmed to a box.
    edge_rng=random.Random('crown-shape'+t['id'])
    envelope=[]
    for j in range(153):
        a=math.tau*j/153;mag=.96+.018*math.sin(a*9)+.024*math.sin(a*15)+edge_rng.uniform(-.024,.024)
        envelope.append([mag*math.copysign(abs(math.cos(a))**.85,math.cos(a)),mag*math.copysign(abs(math.sin(a))**.90,math.sin(a))])
    envelope=np.array(envelope)
    envelope=(envelope-np.min(envelope,axis=0))/np.ptp(envelope,axis=0)
    envelope=envelope*np.array([2*r,hc])+[x-r,y-h]
    b.raw(f'<defs><clipPath id="{name}"><polygon points="{nums(envelope)}"/></clipPath></defs>')
    b.raw(f'<g clip-path="url(#{name})">')
    for j in range(n):
        a=j/n*math.tau
        dx=rx*math.cos(a)*R(.57,.80);dy=ry*math.sin(a)*R(.61,.75)
        tuft(cx+dx,cy+dy,rx*R(.24,.40),ry*R(.25,.40),1 if dy>0 else 2)
    tuft(cx,cy,rx*.68,ry*.69,0)
    b.stop()
    # Bole, branch unions and roots.
    top=R(-.32,.32)*db
    if not cp:
        axis=np.array([(x,y+2),(x+db*.01,y-h*.035),(x+db*R(-.18,.18),y-h*.145),(x+db*R(-.24,.24),y-h*.24),(x+top,y-u*.84),(x+top+.2*db,y-u-.12*hc)])
        widths=db*np.array([1.72,1.2,1,.9,.84,.57])
        tapered(b,axis,widths,stem,edge,1.55)
        for j in range(14 if full else 5):
            f=R(-.4,.42)
            b.line(axis+np.stack([f*widths,[0]*6],axis=1),light if j%2==0 else edge,R(.45,1.7),R(.25,.55))
        for side in [-1,1]:
            for j in range(3):
                d=R(.78,1.75)*db*side
                tapered(b,[(x+side*.29*db,y-db*.92),(x+side*.48*db,y-db*.35),(x+.75*d,y-3),(x+d,y+1)],[.24*db,.32*db,.14*db,.2],stem,edge,.7)
        if full:
            for j in range(68):
                px=x+db*R(-.31,.33);py=y-u*R(.11,.84)
                b.line([(px-1,py-1),(px+R(-2.3,2.3),py+R(3,9)),(px+R(-1.5,1.5),py+R(10,27))],light if j%3==1 else edge,R(.55,1.7),.54)
            if oaklike:
                px=x+db*.13;py=y-u*.48
                for a0 in [.12,.085,.047]:b.oval(px,py,db*a0,db*a0*1.6,edge if a0<.05 else 'none',light if a0>.11 else edge,1.5,.86,-16)
        if oaklike and t['id'] in ['O001','O088']:
            xx=x-db*.87;yy=y-u*.81
            tapered(b,[(x+db*.14,y-u*.59),(xx,yy)],[db*.36,db*.28],stem,edge,1.5)
            b.oval(xx,yy,db*.145,db*.065,light,edge,.9,.95,-41)
    else:
        b.oval(x,y-1,db*1.8,db*.52,stem,edge,.9)
    for j in range(10 if not cp else 8):
        f=(-1 if j%2 else 1)*R(.12,.98)
        start=np.array([x+(top if not cp else db*R(-.82,.82)),y-(u*R(.80,1.12) if not cp else 0)])
        dest=np.array([cx+rx*f,cy-ry*R(-.19,.72)])
        dest[1]+=ry*(abs(f)-.6)*.8
        dest[1]=max(y-h+ry*.38,dest[1])
        d=dest-start
        pts=[start,start+(.23*d)*(np.array([.65,1.34]) if cp else np.array([.90,1.4])),start+d*.55+[R(-.06,.06)*r,R(-.07,.07)*hc],start+.81*d+[R(-.06,.06)*r,R(-.045,.045)*hc],dest]
        diam=db*(R(.19,.37) if cp else R(.22,.44))
        tapered(b,pts,diam*np.array([1,.7,.46,.21,.03]),stem,edge,.72)
        for a0 in [-1,1]:
            start1=pts[rng.choice([1,2,3])]
            target=start1+np.array([a0*rx*R(.07,.22),-ry*R(.18,.69)])
            target[1]=max(y-h+.135*ry,target[1])
            mid=start1*.45+target*.55+np.array([r*R(-.05,.05),r*R(-.05,.05)])
            tapered(b,[start1,mid,target],diam*np.array([.39,.22,.04]),stem,edge,.52)
            if full:b.line([mid,mid+[r*R(-.15,.15),-ry*.29]],edge,1.2)
    b.raw(f'<g clip-path="url(#{name})">')
    for j in range(28 if not cp else 18):
        angle=R(0,math.tau);p=R(.23,.87);dx=rx*math.cos(angle)*p;dy=ry*math.sin(angle)*p
        if abs(dx)<.49*rx and dy>ry*.12:continue
        side=3 if dx<0 and dy<0 else 1 if dy>0 else 2
        tuft(cx+dx,cy+dy,rx*R(.12,.33),ry*R(.17,.36),min(4,side+rng.choice([0,0,1])),True)
    for j in range(660 if full else 94):
        a=R(0,math.tau);d=math.sqrt(R(.18,1.02))
        px=cx+rx*d*math.cos(a);py=cy+ry*d*math.sin(a)
        if abs(px-cx)<.48*rx and py>cy+ry*.02:continue
        scale=min(1,k/65)*(1 if not cp else .76)
        shade=rng.choice([colours[0],colours[2],colours[3],colours[4],'#e2d089'])
        if j%4==0:b.line([(px,py),(px+R(-.06,.06)*k,py-R(.04,.10)*k)],colours[0],1,.57)
        b.oval(px,py,R(1.7,5.5)*scale,R(.78,2.9)*scale,shade,op=R(.54,.98),angle=R(-80,80))
    b.stop()
def fronds(b,x,y,w,h,seed):
    r=random.Random(seed)
    for i in range(8):
        a=r.uniform(-w,w);g=h*r.uniform(.4,1.04)
        pts=[]
        for j in range(14):
            f=j/13.;px=x+a*f;py=y-g*f*(1.9-f)
            pts.append((px,py))
            if j>3:
                for z0 in [-1,1]:
                    reach=(1-f)*w*.29*z0
                    b.poly([(px,py),(px+reach,py-.09*g),(px+reach*.24,py+2)],r.choice([oak,oak2,grass,sea]))
        b.line(pts,oak,.95)
def horse_front(b,x,y,k):
    b.raw(f'<g transform="translate({x:.2f} {y:.2f}) scale({k/100:.3f})">')
    br='#82452e';hair='#352d26';sun='#a9603d';tunic='#9c3822';skin='#c48655'
    for sg in [-1,1]:
        b.raw(f'<g transform="scale({sg} 1)">')
        b.path('M18,-92 L27,-91 23,-61 20,-23 21,-10 25,-4 23,0 12,0 11,-9 12,-20 10,-58Z',hair,peat,1)
        b.stop()
    b.oval(0,-104,36,47,br,hair,1.8)
    b.path('M-30,-131 Q-50,-145 -40,-160 L-20,-173 18,-169 42,-156 38,-123 Q-6,-111 -30,-131Z',tunic,hair,1.3)
    for sg in [-1,1]:
        b.raw(f'<g transform="scale({sg} 1)">')
        b.path('M24,-150 Q41,-153 45,-131 L45,-100 52,-90 49,-85 37,-88 31,-111Z',hair,peat,1.25)
        b.path('M36,-114 L47,-107 46,-94 52,-90 50,-85 40,-86Z','#58412d',hair,1.2)
        b.path('M9,-114 Q34,-115 25,-79 L23,-53 20,-43 20,-17 23,-6 12,-5 11,-17 13,-45 11,-57Z',sun,hair,1.45)
        b.path('M12,-9 L22,-9 25,-1 11,-1Z',hair)
        b.stop()
    b.path('M-22,-142 L-25,-196 Q-19,-216 0,-215 Q22,-216 25,-194 L24,-143Z',tunic,hair,1.8)
    b.path('M-8,-212 L-7,-223 6,-224 9,-211 0,-199Z',skin)
    b.oval(0,-230,10.1,12.6,skin,hair,1.2)
    b.path('M-11,-216 Q-17,-244 -2,-245 Q15,-245 11,-217 L6,-233 Q-2,-239 -7,-231 Z',hair)
    b.path('M-11,-236 Q-9,-245 2,-245 L11,-238Z','#ac914d')
    b.path('M-7,-225 L0,-223 7,-225 Q2,-211 -7,-225Z',hair)
    b.line([(-15,-208),(3,-193),(10,-171)],'#cf8846',2.5)
    for sg in [-1,1]:
        b.raw(f'<g transform="scale({sg} 1)">')
        b.path('M14,-206 Q19,-214 28,-196 L30,-178 15,-162 10,-173 20,-187Z',sand,hair,1.5)
        b.oval(12,-166,4,6,skin,hair,.65)
        b.stop()
    b.path('M-22,-116 Q-33,-144 -17,-170 L-13,-187 -2,-196 11,-191 22,-166 24,-138 15,-106Z',br,hair,1.6)
    b.path('M-14,-186 L-16,-207 Q-6,-204 -5,-191 L5,-191 Q7,-205 15,-206 L13,-184Z',br,hair,1.5)
    b.path('M-14,-188 Q-5,-198 10,-190 Q22,-178 14,-164 L10,-145 -7,-145 -16,-166Z',sun,hair,1.3)
    b.path('M-4,-184 L4,-188 3,-170 -1,-148Z',sand)
    b.path('M-16,-185 Q-3,-193 9,-189 L3,-182 -5,-182 -9,-172Z',hair)
    b.oval(0,-145,11,8,hair)
    b.line([(-14,-178),(-9,-153),(9,-153),(15,-178)],hair,2.4)
    for sg in [-1,1]:
        b.circle(sg*12,-171,1.95,hair)
        b.circle(sg*6,-146,2,'#b99a74')
        b.path(f'M{sg*11},-150 Q{sg*43},-135 {sg*14},-168','none',hair,1.23)
    b.stop()
def horse_side(b,x,y,k):
    b.raw(f'<g transform="translate({x:.2f} {y:.2f}) scale({k/100:.3f})">')
    br='#81482b';dark='#392e26';light='#a45a39'
    b.path('M-65,-120 Q-95,-113 -96,-85 L-84,-57 -98,-12 -98,-5 -87,-4 -82,-9 -89,-12 -69,-57 -68,-85Z',dark)
    b.path('M39,-116 L64,-109 55,-58 43,-16 53,-8 51,-4 37,-4 34,-15 41,-68Z',dark)
    b.path('M-74,-139 C-46,-163 -35,-135 16,-142 L53,-149 Q84,-144 72,-100 Q70,-79 32,-80 L-16,-77 Q-49,-84 -63,-79 C-105,-82 -97,-128 -74,-139Z',br,dark,2)
    b.path('M-76,-134 Q-107,-138 -107,-103 Q-110,-53 -132,-49 Q-109,-43 -100,-67 Q-92,-103 -79,-105Z',dark)
    b.path('M31,-140 Q56,-187 84,-182 L106,-155 91,-150 Q68,-137 62,-102Z',br,dark,1.7)
    b.path('M10,-137 Q63,-210 93,-181 Q66,-182 53,-153 Q40,-139 10,-137Z',dark)
    b.path('M77,-174 L78,-192 88,-181 94,-195 97,-183 119,-158 129,-148 122,-138 106,-143 87,-154Z',light,dark,1.7)
    b.path('M118,-158 L130,-147 123,-137 111,-143Z',dark)
    b.circle(98,-167,2.3,dark)
    b.path('M-83,-120 Q-56,-130 -46,-104 Q-55,-71 -66,-64 L-56,-20 -46,-6 -45,-1 -59,-1 -63,-8 -80,-63 -71,-92Z',light,dark,1.6)
    b.path('M45,-113 Q67,-117 69,-96 L73,-61 70,-52 72,-13 83,-7 83,-1 69,-1 62,-10 59,-54 55,-63Z',light,dark,1.6)
    b.path('M-61,-9 L-47,-7 -44,-1 -59,-1 Z M66,-9 L81,-7 84,-1 69,-1Z',dark)
    b.path('M-45,-144 L24,-148 30,-117 -36,-114Z','#975131',dark,1.6)
    b.line([(-35,-116),(-29,-128),(21,-129),(22,-119)],sand,2)
    b.path('M-20,-152 L3,-159 26,-137 21,-105 33,-98 33,-94 13,-95 11,-106 12,-132 -24,-140Z',dark,peat,1.5)
    b.path('M-34,-146 Q-19,-175 -22,-200 Q-17,-214 -5,-213 L11,-203 8,-175 4,-158 21,-145Z',rust,dark,1.5)
    b.path('M-19,-207 Q-29,-187 -42,-156 L-32,-152 Q-4,-185 -19,-207Z','#733121')
    b.oval(-7,-229,10,13,'#b77f4c',dark,1.2)
    b.path('M-11,-208 L-13,-221 0,-223 1,-211Z','#c68e56')
    b.path('M-19,-218 Q-25,-248 -3,-244 L5,-234 -8,-234 -10,-217Z',dark)
    b.path('M-9,-204 Q-2,-210 4,-198 L14,-179 36,-176 32,-167 7,-170 -8,-190Z',sand,dark,1.3)
    b.circle(36,-172,4.2,'#b77f4c')
    b.path('M36,-173 Q71,-146 117,-147 M91,-181 L108,-147 M98,-151 L108,-156','none',dark,1.6)
    b.stop()
