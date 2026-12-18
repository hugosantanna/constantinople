"""Exposed spolia along the Mese. Several hands, one load line.
D/E repairs, fluting, dowels, rain tracks and the division of the bays.
Structure and clearance follow the existing portico survey in avenue.py.
"""
from wearing import columns,streetFrame,clone,noise,norm,writeimage,smooth
from mason import *
from arcades import acanthus,capital

def exposed():
    for key,stone,tint in [
        ('StoaCap','MarbleCut',[.88,.812,.701]),
        ('StoaFoot','Limestone',[.78,.746,.691]),
        ('StoaBase','Battered',[.693,.675,.652]),
        ('StoaVeins','Pavonazzetto',[.763,.693,.625]),
        ('StoaDark','Verde',[.741,.727,.653]),
        ('StoaGrey','Proconnesian',[.701,.663,.602]),
        ('DoorStone','SlabGrey',[.768,.713,.648])]:
        clone(key,stone,tint,rough=1.47 if stone in ('Proconnesian','Pavonazzetto','Verde') else 1.07,
              weathered=True,fine=True)
    # Dressed grey marble with graphite bands, tiny feldspar inclusions
    # and rain etching. A second cut has a denser, granular matrix.
    n=1536
    y,x=np.mgrid[0:n,0:n].astype('f')/n
    for i,name in enumerate(('Striated','SaltGrey')):
        rng=np.random.default_rng(seedfor(name))
        def grain(step):return noise(n,step,rng)
        slow=grain(4)*.716+.323*grain(8)+.266*grain(16)
        skin=grain(192)*.457+.338*grain(384)+.343*grain(768)+.292*rng.standard_normal((n,n),dtype='f')
        marble=grain(48)*.26+grain(96)*.27+.247*skin
        hair=grain(24)*.225+grain(96)*.13+.079*skin
        ribbon=np.sin(tau*(x*2-y*3)+1.56*slow+.217*hair)
        pyrite=np.clip(1.-np.abs(ribbon-.053)*16,0.,1.)**2
        dark=np.clip(-.23+np.sin(tau*(x+y)+1.24*slow+.78*marble),0.,1.)
        pits=smooth((-skin-.68-hair*.53)*1.7)
        hue=[189.,182.,169.] if i==0 else [157.,151.,141.]
        z=7.33*slow+17.61*marble+skin*(8+23*i)-pits*23
        z+=(-23.*dark-36.*pyrite-9*ribbon)*(1.-.813*i)
        colour=np.stack([hue[0]+z+skin*6.4,hue[1]+z,hue[2]+z-5.7*slow],-1)
        writeimage(TEXTURES/(name+'_C.png'),colour)
        writeimage(TEXTURES/(name+'_N.png'),norm((.19+.185*i)*skin-.476*pits+marble*.184-pyrite*.13,.269))
        writeimage(TEXTURES/(name+'_M.png'),255.*np.stack([.993-.3*pits,.523+skin*.093+slow*.063+pits*.235+.082*i,pits*0.],-1))
        finish(name,0xffffff,1.,1.,(1.86,1.86),colorMap=name+'_C',normalMap=name+'_N',armMap=name+'_M',fine=True,weathered=True)

def shaft(p,stone,z0,length,r,idx,flutes=False):
    rng=p.rng
    seed=idx*.786
    offset=rng.uniform(.03,.94)
    falls=[(rng.random()*tau,rng.uniform(.042,.145),rng.uniform(.39,1.92)) for i in range(9)]
    num=108 if flutes else 56
    ts=[(i/29.)**1.14 for i in range(30)]
    us,vs=matfactors(stone)
    stain=rng.uniform(.761,.959)
    def ring(t):
        row=[]
        z=t*length
        rf=r*(1.-.122*t+.042*sin(t*pi))
        for j in range(num+1):
            a=j*tau/num
            c,s=cos(a),sin(a)
            uneven=.0031*sin(9.*a+seed+t*3.)+.0014*cos(22.*a-.16+seed)
            groove=.021*smooth(t/.048)*smooth((1.-t)/.045) if flutes else 0.
            valley=.5+.5*cos(18*a)
            roll=rf*(1+uneven)-groove*valley
            tangent=groove*9.*sin(18.*a)/rf
            tear=sum(.273*exp(-((sin(.5*(a-angle)+.021*sin(9*t+seed))/w)**2+z/height)) for angle,w,height in falls)
            colour=stain*(.967-.396*exp(-z*3.7)-.241*exp(-(length-z)*7.1))
            colour*=max(.347,1.-tear-.298*valley*groove/.021)
            tone=shade(colour,.036+.134*exp(-z*2.7))
            pos=(roll*c,roll*s,z0+z)
            n=unit((c+s*tangent,s-c*tangent,(.122-.042*pi*cos(t*pi))*r/length))
            uv=(j*tau*r/num/us+offset,(seed-z)/vs)
            row.append((pos,n,uv,tone,(j*tau*r/num*2.35,-z*2.35)))
        return row
    prev=ring(0.)
    for t in ts[1:]:
        layer=ring(t)
        for j in range(num):
            pos,n,uv,c,det=zip(prev[j],prev[j+1],layer[j+1],layer[j])
            p.face(stone,pos,c,uv,n,det)
        prev=layer

def iron_collar(p,z,r,high):
    p.drum('DullIron',0,0,z,r+.009,high,n=32,c=.683,b=.003)
    for i in range(9):
        u=p.sub(a=i*40)
        u.rod('DullIron',(0,r+.006,z+high*.5),(0,r+.021,z+high*.5),.0137,c=.886,n=6,end=.67)
    for i in [-1,1]:
        p.box('DullIron',.017*i,r-.006,z-.007,.019,.066,high+.014,.004,c=.79)
    p.rod('Bronze',(-.042,r+.036,z+high*.5),(.042,r+.036,z+high*.5),.011,n=8,c=.89)

def make_support(key,r,h,stone,idx):
    p=Frame(Piece(key))
    # The visible outline stays inside the existing foot and impost.
    w=r*3.205
    thin=idx%3==1
    b=r*(.627 if thin else .742)
    p.box('StoaBase',0,0,-.069,w,w,b+.037,.027,c=.67,chip=1.839,offset=True)
    p.box('StoaFoot',0,0,b-.055,w-.029,w-.029,.071,.013,c=.785,chip=1.46,offset=True)
    if thin:
        prof=[(0,1.401),(.053,1.477),(.113,1.49),(.231,1.346),(.288,1.159),(.407,1.025),(.489,1.051),(.567,1.179),(.659,1.174),(.706,1.024)]
    else:
        prof=[(0,1.331),(.076,1.431),(.156,1.462),(.241,1.44),(.342,1.235),(.427,1.244),(.454,1.131),(.533,1.06),(.621,1.096),(.655,1.148),(.68,1.129),(.735,1.203),(.827,1.221),(.902,1.)]
    for i,((z,R),(y,r1)) in enumerate(zip(prof,prof[1:])):
        p.lathe('StoaFoot',0,0,b,[(z*r,R*r),(y*r,r1*r)],40,c=.523 if i in (0,3,5,6) else .791,
                warp=.004,caps=False,phase=.37*idx)
    sh=b+prof[-1][0]*r-.006
    end=h-r*(2.116 if idx%4==1 else 2.167)
    flutes=idx==2
    shaft(p,stone,sh,end-sh,r,idx,flutes)
    p.lathe('StoaCap',0,0,sh-.023,[(0,r*1.067),(.047,r*1.05),(.062,r*1.007)],36,c=.835)
    if idx in [1,3,6]:
        iron_collar(p,sh+.092,r,.071)
        if idx==3:iron_collar(p,sh+.482,r,.048)
    elif idx in [4,5]:
        p.ring('Bronze',0,0,sh+.081,r*1.018,.013,36,7,c=.787)
    base=end+r*.219
    p.lathe('StoaCap',0,0,end-.017,[(0,.907*r),(.031,.97*r),(.056,1.03*r),(.071,.972*r),(.118,.937*r)],36,c=.81)
    if idx%3==0:
        capital(p.sub(z=base),r*.92,h-base,'StoaCap',deep=idx==0)
    else:
        # Two orders of foliage, or a compact uncarved impost in a repair.
        head=p.sub(z=base)
        extent=h-base
        head.lathe('StoaCap',0,0,0,[(0,.942*r),(.058*extent,1.091*r),(.147*extent,1.046*r),(.43*extent,1.079*r),(.68*extent,1.323*r),(.79*extent,1.461*r)],36,c=.716)
        if idx%3==2:acanthus(head,r*1.055,extent*.894,2,13,'StoaCap',.118*extent)
        else:
            for j in range(15):
                u=head.sub(a=24*j)
                u.rod('StoaCap',(0,1.047*r,.191*extent),(0,1.386*r,.721*extent),.026,n=7,c=.891,end=1.531)
        for i in range(3):
            head.box('StoaFoot' if i==1 else 'StoaCap',0,0,extent*(.737+.083*i),r*(2.58+.242*i),r*(2.58+.242*i),extent*.107,
                     .012,c=.886-.12*(i==1),chip=1.079)
    p.mesh.save(False)

def reuse():
    exposed()
    repertory=['Striated','StoaGrey','Striated','SaltGrey','StoaDark','StoaVeins','Striated']
    runs=[p for p in chunks if p[0] in ('CivicPale','CivicGreen','ExchangeVeins','ExchangePale')]
    counts=[0,0]
    frame=streetFrame(None)
    replacements=set()
    for x,y,r,outlet in columns():
        target=frame.pt(x,y,.012)
        slot=min(runs,key=lambda q:dist(q[1:4],target))
        assert dist(slot[1:4],target)<.0001 and id(slot) not in replacements
        replacements.add(id(slot))
        low=int(slot[0].startswith('Exchange'))
        ix=counts[low]
        counts[low]+=1
        idx=(4 if slot[0]=='CivicGreen' else 5 if slot[0]=='ExchangeVeins'
             else [2,1,3,0,6,1,0,3,0,1][ix%10])
        if outlet and idx==0:idx=6
        name='StoaSupport'+str(low)+str(idx)
        if name not in mesh_records:
            make_support(name,.291 if low else .331,4.103 if low else 5.473,repertory[idx],idx)
        slot[0]=name
    print('Re-set supports',counts,flush=True)
