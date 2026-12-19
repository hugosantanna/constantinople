"""Workaday supports for courts, tradesmen's porches and lean-tos.
Ordinary local joinery and mixed spolia by analogy (C/D). Heights in m.
One actor and one matching walking proxy per support, including at returns.
"""
from mason import *

H=3.556

def pad(a,w,h,i,cap=False):
    a.box('Bedrock' if i%3==0 else 'Limestone',0,0,-.109,w,w*.984,h+.089,
          .031,c=shade(.562+.037*(i%3),.044),chip=1.68,offset=True)
    a.box('Limestone' if cap else 'BlueGrey',.004,-.006,h-.042,w-.037,w-.025,.066,
          .015,c=.628,chip=1.51,offset=True)

def timber(a,i):
    # The shaft narrows in the upper third. End grain, straps and joint pegs
    # key the bolster to the king post. Fine splits follow the grain.
    w=(.284,.316,.272,.309)[i%4]
    h=(.29,.329,.406,.314)[i%4]
    pad(a,w+.214,h,i)
    m=['Wood','Cedar','Wood','Char'][i%4]
    top=H-.267
    tone=.69+.046*(i%4)
    a.box(m,0,0,h-.005,w,w*.977,top-h+.093,.014,c=shade(tone,.025),chip=1.34,grain=3,offset=True)
    for n in range(4):
        f=a.sub(a=90*n)
        y=w*(.5 if n%2 else .4885)
        for j in range(2):
            x=a.rng.uniform(-.29,.27)*w
            z=h+.035+1.971*j+a.rng.uniform(0,.231)
            b=a.rng.uniform(.003,.01)
            pts=[(x-b,y+.0011,z),(x,y+.0011,z-.061),(x+b*.51,y+.0011,z+.181),
                 (x+.007,y+.0011,z+.342),(x+.006,y+.0011,z+.436)]
            f.face('Char',pts,.312)
        if i%2 or n%2==0:
            u=h+.251 if n%2==0 else h+.064
            f.rod('DullIron',(0,y-.014,u),(0,y+.011,u),.017,c=.583,n=7)
    for z in ([h+.042,H-.502] if i%3==1 else [H-.459] if i%3 else [h+.096]):
        a.box('DullIron',0,0,z,w+.015,w*.978+.015,.049,.006,c=.591)
        for s in [-1,1]:a.rod('Iron',(s*.071,w*.488,z+.021),(s*.071,w*.489+.017,z+.021),.012,.67,7)
    a.box('Wood',0,0,top,.944,.349,.199,.011,c=.739,chip=1.29,grain=1,offset=True)
    a.box('Cedar',0,0,H-.092,1.066,.386,.095,.012,c=.698,chip=1.14,grain=1,offset=True)
    for s in [-1,1]:
        a.rod('Wood',(s*.261,-.188,top+.079),(s*.261,.188,top+.079),.022,.819,10)
        a.beam(m,(s*.047,0,top-.449),(s*.426,0,top+.033),.122,.164,c=tone*.89)
        a.rod('DullIron',(s*.062,-w*.52,top-.391),(s*.062,w*.52,top-.391),.017,.711,7)

def brick(a,i):
    w=.486+.024*(i%2)
    pad(a,w+.133,.298,2+i,True)
    top=H-.283
    # Mortar is recessed 12 mm. Alternate the headers, with beds and uneven firing.
    a.box('Mortar',0,0,.289,w-.022,w-.022,top-.289,.009,c=shade(.611,.049))
    n=31;step=(top-.305)/n
    for j in range(n):
        f=a.sub(z=.305+j*step,a=90*(j%2))
        for u in [-1,1]:
            bb=a.rng.uniform(-.004,.004)
            tint=a.rng.uniform(.691,.923)
            f.box('FiredPatch' if (j-u)%13==0 else 'ArchBrick',0,u*(w*.25+bb),.002,w+bb,.5*w-.011,
                  step-a.rng.uniform(.022,.03),.007,c=shade(tint,.046),chip=1.44,grain=1,offset=True)
    a.box('Limestone',0,0,top-.009,w+.038,w+.043,.128,.015,c=.776,chip=1.411,offset=True)
    a.box('Bedrock' if i%2==0 else 'Cream',0,0,H-.177,.719,.681,.181,.017,c=.799,offset=True,chip=1.731)

def shoulder(a,m,z,h,b,t,c=.78):
    # Four battered trapezoids, laid flush under the impost.
    for j in range(4):
        p=a.sub(a=90*j)
        p.face(m,[(-b,-b,z),(b,-b,z),(t,-t,z+h),(-t,-t,z+h)],c)
    a.face(m,[(-b,-b,z),(-b,b,z),(b,b,z),(b,-b,z)],c)
    a.face(m,[(-t,-t,z+h),(t,-t,z+h),(t,t,z+h),(-t,t,z+h)],c)

def drum(a,i):
    pad(a,.621,.262,i,True)
    end=H-.386
    a.drum('Limestone',0,0,.272,.293,.116,n=16,c=.67,top=.248,b=.012)
    n=5+i%3
    marks=[.368]+[.368+(end-.368)*j/n+a.rng.uniform(-.075,.075) for j in range(1,n)]+[end]
    for j,(z0,z1) in enumerate(zip(marks,marks[1:])):
        r=.232-.017*j/n+a.rng.uniform(-.004,.005)
        a.drum('Mortar',0,0,z0-.014,r-.006,.039,n=17,c=.469)
        a.lathe('Limestone' if j!=2 else 'Bedrock',0,0,z0,[(0,r-.01),(.016,r),
                (z1-z0-.023,r-.003),(z1-z0-.009,r-.019)],20,c=shade(a.rng.uniform(.584,.823),.061),
                phase=.192*i+.33*j,warp=.023,smooth=False)
    a.drum('Bedrock',0,0,end-.024,.231,.091,n=20,c=.687,b=.012)
    shoulder(a,'Limestone',end+.051,.174,.222,.307,.632)
    a.box('Limestone',0,0,H-.169,.654,.661,.173,.017,c=.699,chip=1.544,offset=True)

def salvage(a,i):
    from portico import shaft
    # A short, second-hand drum. Re-fit to a different foundation block,
    # neck and slab, with a retained iron repair on two of the shafts.
    pad(a,.644,.219,4+i,True)
    fill=[.308,.572,.203,.477][i%4]
    stone=['Proconnesian','SaltGrey','Pavonazzetto','Limestone'][i%4]
    r=.223+i*.009
    a.box('Bedrock',-.016,0,.229,.536,.542,fill,.026,c=.588,chip=1.701,offset=True)
    z=.206+fill
    a.drum('Limestone',.007,.003,z,r*1.233,.108,n=21,c=.681,top=1.072*r,b=.012)
    head=H-[.346,.49,.417,.381][i%4]
    shaft(a,stone,z+.086,head-z-.086,r,7+i,i==1)
    if i in [0,2]:
        a.drum('DullIron',0,0,z+.302,r*1.042,.071,n=28,c=.639,b=.009)
        a.box('DullIron',-.009,r-.009,z+.313,.084,.041,.044,.005,c=.734)
        a.rod('Iron',(0,r,z+.329),(0,r+.039,z+.329),.015,.631,9)
    a.drum('Limestone',0,0,head-.024,r*.982,.131,n=23,c=.697,b=.008)
    a.lathe('BlueGrey' if i==1 else 'Limestone',0,0,head+.072,
            [(0,r*.972),(.043,r*1.175),(.081,r*1.141),(H-.228-head,r*1.296)],22,
            c=.804,warp=.013,phase=.39*i)
    a.box('Bedrock' if i==2 else 'Limestone',.017,-.01,H-.167,.718,.627,.173,.019,c=.832,chip=1.461,offset=True)

def use(p,q,x,y,z,code,scale=1.):
    family,idx=code[:-1],int(code[-1])
    key='Yard'+code
    if key not in mesh_records:
        a=Frame(Piece(key))
        dict(Post=timber,Brick=brick,Drum=drum,Salvage=salvage)[family](a,idx)
        a.mesh.save(False)
    p.instance(key,x,y,z,k=scale)
    if q is None:return
    b=q.sub(x,y,z,k=scale)
    w=dict(Post=[.284,.316,.272,.309][idx%4],Brick=.486+.024*(idx%2),Drum=.462,Salvage=.446+.018*idx)[family]
    if family in ('Drum','Salvage'):b.drum('Collision',0,0,0,w*.499,H,n=12,smooth=False)
    else:b.box('Collision',0,0,0,w,w,H)
    d=dict(Post=w+.205,Brick=w+.122,Drum=.611,Salvage=.627)[family]
    h=dict(Post=[.29,.329,.406,.314][idx%4],Brick=.31,Drum=.33,Salvage=.396)[family]
    b.box('Collision',0,0,-.099,d,d,h+.099)
