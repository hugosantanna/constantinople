"""Deterministic occupancy for street houses and their oil lamps.

An inhabited plot may have a roster or a closed door. Vacancies never
allocate residents, tasks, movable stores or night light. Some can be
entered. The same resident key controls the choice across geometry bakes.
"""
from collections import Counter,defaultdict
from math import cos,sin,pi
from households import address,read_rules,seed
from mason import Frame,Piece,finish,lamp


def occupation(row,rules):
    if row.get('household'):return 'household'
    k=address(row)
    spec=rules.get('background',{}).get(row['section'])
    override=rules['plots'].get(k,{}).get('occupation')
    if override is not None:
        if override not in ('occupied','vacant','vacant-open'):
            raise ValueError(('unknown occupation',k,override))
        return override
    if spec:
        if not 0<=spec['vacant']<=100 or not 0<=spec['unlatched']<=100:
            raise ValueError(('invalid vacancy percentage',row['section']))
        if seed(rules['seed'],k,'vacancy')%100<spec['vacant']:
            if not row['stage'] and (row.get('door') or {}).get('face')==0 and seed(k,'unlatched')%100<spec['unlatched']:
                return 'vacant-open'
            return 'vacant'
        return 'occupied'
    # Existing plots keep their authored preference for a lit chamber.
    if row.get('light'):return 'occupied'
    return 'occupied' if seed(k,'tenant')%100<(79 if row['stage'] else 83) else 'vacant'


def allocate(rows):
    rules=read_rules()
    for row in rows:
        state=row['occupation']=occupation(row,rules)
        if state=='vacant-open':
            if row['stage'] or not row.get('door') or row['door']['face']!=0:
                raise ValueError(('cannot open unsurveyed vacant house',address(row)))
            front=['lime','oak','brick','stone'][seed(address(row),'trim')%4]
            row['emptyRoom']=dict(front=front)
    print('Residential plots',dict(Counter(r['occupation'] for r in rows)))


def vacant_room(row,p,q,w,d,h):
    # A walkable floor with empty shelf nails and old fittings. Nothing
    # sits across the doorway. The daylight fill comes from the opening.
    from courtyard import DATUM
    p.slab('Flags',0,-d*.5,DATUM,w-.442,d-.409,.178,.018,c=.798,chip=.793)
    x=row['door']['x']
    s=-1 if x>0 else 1
    for j in range(4):
        u=w*((j+.5)/4.-.5)
        p.box('Wood',u,-d*.5,h-.198,.133,d-.264,.169,.011,c=.691,grain=2)
    p.box('Cedar',s*w*.23,-d+.582,1.371,w*.331,.356,.089,.007,c=.783,grain=1)
    for j in [-1,1]:
        u=s*w*.23+j*w*.124
        p.beam('Wood',(u,-d+.323,1.091),(u,-d+.691,1.394),.068,.081,c=.721)
        p.rod('Iron',(u,-d+.359,1.863),(u,-d+.507,1.898),.013,n=7)
    u=s*(w*.5-.813)
    for j in range(3):
        p.box('OldDoor',u,-d*.592,DATUM+.073*j,.196,2.851,.068,.006,c=.747,grain=2,offset=True)
    q.box('Collision',u,-d*.592,-.017,.207,2.852,.304)
    p.box('Wood',-s*(w*.5-.429),-d*.511,.867,.127,d-.659,.128,.007,c=.725)
    lamp(p.pt(x,-1.427,2.243),'HouseSky',89,394,4960)


def visits(rows):
    from stonework import inspection,stop
    steps=[]
    for row in rows:
        if row.get('occupation')!='vacant-open':continue
        p=Frame(None,*row['origin'])
        for j,y in enumerate((1.78,-1.45,-row['depth']*.51,-1.45,1.78)):
            x=row['door']['x']
            steps.append(stop('Vacant'+row['name'][-3:]+str(j),*p.pt(x,y,-.019 if y>0 else .071),
                              -6.,p.a+(-90 if j<2 else 90),.39,j==0))
    if steps:inspection('WalkVacant',steps)


def screen(p,w,h,tone):
    # Pleated linen inside the existing bars. The reverse side is open
    # so someone looking out of the room still sees the street. Thin
    # folds in the same plane group share material instances across town.
    n=max(6,round(w/.108))
    def edge(i,z):
        return (w*(i/n-.5),-.517+.021*cos(i*2.171),z)
    for i in range(n):
        shade=max(0,min(4,tone+(i%3==1)-(i%4==0)))
        p.face('HearthLinen'+str(shade),[edge(i,.008),edge(i,h-.014),edge(i+1,h-.014),edge(i+1,.008)])


def sconce():
    # The wick remains separate. The bracket and little bronze dish are
    # instanced together across the street and do not need a tick.
    f=Frame(Piece('DoorBracket',df=False))
    f.box('Cedar',0,.053,.117,.112,.127,.479,.009,grain=3,c=.724)
    f.beam('Iron',(0,.034,.499),(0,.543,.499),.031,.044,c=.73)
    f.beam('Iron',(0,.058,.237),(0,.357,.481),.022,.031,c=.75)
    for dz in (.173,.441):
        f.rod('Iron',(0,.004,dz),(0,.135,dz),.024,n=8)
    a=f.sub(0,.48,0.)
    a.lathe('Bronze',0,0,0.,[(.011,.021),(.043,.076),(.066,.119),(.097,.137),
            (.108,.129),(.093,.11),(.043,.053)],21,c=.839)
    a.drum('Char',0,0,.078,.108,.016,n=19)
    a.rod('Char',(0,0,.081),(0,0,.144),.011,n=7)
    for i in range(3):
        t=i*2*pi/3.
        a.rod('Iron',(.115*cos(t),.115*sin(t),.094),(0,0,.493),.005,n=6)
    f.mesh.save(False)


def lights(rows):
    from plots import facades
    # One component per street cell, independent of window count. Hue and
    # distribution are fixed by the address, never by the frame counter.
    for j,intensity in enumerate((.071,.103,.153,.211,.298)):
        finish('HearthLinen'+str(j),0x68412b,.846,0.,glow=[intensity,.438*intensity,.161*intensity])
    sconce()
    groups=defaultdict(list)
    total=0
    for row in rows:
        if row['occupation'] not in ('household','occupied'):continue
        key=address(row)
        frames=facades(row)
        have=0
        for side,k,cells in row['openings']:
            if side!=0 and (row['stage'] or row['exposure'][side]<.53):continue
            if k>1 and side!=0:continue
            f=frames[side][0]
            z=sum(row['heights'][:k])
            for x,y,w,h,kind,gate in cells:
                if gate:continue
                pick=seed(key,side,k,round(x*100),'lamp')
                # Leave selected sleeping chambers shuttered from evening.
                if (side or have) and pick%10<(6 if side else 3):continue
                groups[row['model']].append((f.sub(x+w*.5,0,z+y),w,h,1+pick//10%3))
                have+=1
        info=row['lighting']=dict(windows=have)
        total+=have
        door=row.get('door')
        if not door or row['stage'] or door['free']<1.47:continue
        f,w=frames[door['face']]
        x=door['x']
        # Hang beside the jamb, below the eaves, away from the swing and
        # the trade shelf. Alternate sides where the casing is near an edge.
        s=1 if x<0 else -1
        u=x+1.097*s
        if abs(u)>w*.5-.162:continue
        p=f.sub(u,0,1.896)
        p.instance('DoorBracket',limit=56)
        p.instance('EveningWick',0,.48,.006,k=.837,limit=41.,style='DoorWick')
        at=p.pt(0,.537,.164)
        lamp(at,'DoorLamp',22.+seed(key,'threshold')%9,253,2060)
        info['threshold']=at
    for key,cells in groups.items():
        name='Hearth_'+key
        mesh=Piece(name,cast=False,df=False,nanite=False)
        for origin,w,h,tone in cells:
            screen(origin.sub(mesh=mesh),w,h,tone)
        mesh.save(False)
        Frame(mesh).instance(name,style='HouseGlow',limit=184)
    print('Evening windows',total,'in',len(groups),'cells')
