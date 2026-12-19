"""The Augustaion, its equestrian monument and the entrance from the Milion.
Paving, colour, access and dimensions are reconstructive choices.
"""
from arcades import *
from street import streetFrame
def sweep(p,m,seq,n=16,c=.96):
    """Elliptic rings perpendicular to a curved centreline. Radius is local width
    then depth, and the sections can rotate with the long axis of the form.
    """
    rows=[]
    for i,k in enumerate(seq):
        xyz=k[:3];ry,rz=k[3:]
        tangent=unit(minus(seq[min(len(seq)-1,i+1)][:3],seq[max(0,i-1)][:3]))
        axis=(0,1,0) if abs(tangent[1])<.94 else (1,0,0)
        up=unit(cross(tangent,axis));side=cross(up,tangent)
        rows.append([plus(xyz,plus(times(side,ry*cos(j*tau/n)),times(up,rz*sin(j*tau/n)))) for j in range(n)])
    for i in range(len(seq)-1):
        a,b=rows[i:i+2]
        for j in range(n):
            pts=[a[j-1],a[j],b[j],b[j-1]]
            p.face(m,pts,c)
    p.face(m,rows[0][::-1],c);p.face(m,rows[-1],c)
def horseman(p):
    from equestrian import sculpture
    sculpture(p)

def justinian():
    p=Frame(Piece('ImperialBronze'),-56.75,104.72,-.304)
    q=p.sub(mesh=Piece('ImperialStairs','Proxy'))
    for j in range(7):
        w=13.7-j*.813
        p.box('Proconnesian',0,0,.236*j-.04,w,w,.279,.023,c=.92,chip=.94,offset=True)
        q.box('Collision',0,0,.236*j-.057,w,w,.29)
        # Warm seams at regular intervals across the exposed treads.
        for k in range(4):
            b=p.sub(a=k*90)
            for i in range(-3,4):
                b.box('Mortar',i*w*.127,w*.5-.164,.236*(j+1)-.012,.019,.329,.021,c=.73)
    q.box('Collision',0,0,1.56,7.11,7.11,4.608)
    p.box('Black',0,0,1.644,7.72,7.72,.17,.022)
    p.box('Limestone',0,0,1.81,7.213,7.213,.362,.037,chip=.77)
    p.box('Cream',0,0,2.16,6.684,6.684,3.797,.036,chip=.88)
    for j in range(4):
        b=p.sub(a=j*90)
        b.box('Porphyry',0,3.381,2.47,5.788,.114,3.037,.016,offset=True)
        b.box('Gilt',0,3.446,2.567,5.561,.038,2.831,.008)
        b.box('Verde',0,3.491,2.674,5.372,.073,2.607,.011,offset=True)
        for s in (-1,1):
            for k in range(3):
                cx=s*(1.24+.377*k)
                b.box('Bronze',cx,3.551,3.071,.217,.049,1.803,.012)
                b.box('Gilt',cx,3.584,3.158,.176,.026,1.53,.012)
        b.rod('Bronze',(0,3.51,3.943),(0,3.65,3.943),1.029,n=40)
        b.rod('Gilt',(0,3.629,3.943),(0,3.679,3.943),.91,n=40)
        b.rod('Porphyry',(0,3.668,3.943),(0,3.703,3.943),.81,n=40)
        b.box('Gilt',0,3.714,3.334,.162,.074,1.222,.012)
        b.box('Gilt',0,3.729,3.954,1.148,.088,.153,.012)
        for s in (-1,1):
            b.drum('Pavonazzetto',s*3.028,3.332,2.192,.226,3.656,n=16,top=.202)
            b.box('MarbleCut',s*3.028,3.364,5.534,.6,.575,.418,.021)
    for j in range(4):
        p.box(('Black','Giallo','Limestone','Proconnesian')[j],0,0,5.816+j*.17,6.873+j*.297,6.873+j*.297,.178,.017,c=.94)
    p.lathe('Proconnesian',0,0,6.481,[(0,3.21),(.24,3.17),(.37,2.86),(.48,2.889),(.67,2.661),(.85,2.323),(1.11,2.14),(1.34,2.25),(1.58,1.842)],40)
    p.drum('Bronze',0,0,8.01,1.679,25.4,48,top=1.497)
    for i in range(13):
        z=8.03+i*2.061;r=1.689-.0146*i
        p.drum('Gilt',0,0,z,r+.063,.117,n=40,b=.029)
        p.drum('Bronze',0,0,z+.10,r+.086,.189,n=40,b=.036,c=.86)
        p.ring('Gilt',0,0,z+.29,r+.05,.039,n=40)
        for j in range(12):
            a=p.sub(a=j*30+i%2*15)
            a.box('Bronze',r-.003,0,z+.294,.054,.047,1.77,c=.61)
    capital(p.sub(z=33.28),1.443,2.78,stone='Gilt')
    p.box('Proconnesian',0,0,36.11,5.34,5.34,.348,.054,offset=True)
    p.box('UmberBronze',0,0,36.455,5.28,5.28,.12,.026)
    p.box('FadedFireGold',0,0,36.523,5.34,5.34,.046,.011)
    p.box('Proconnesian',0,0,36.567,5.181,5.181,.082,.017,offset=True)
    horseman(p.sub(-.036,0,36.649,-33.5,2.37))
    p.mesh.save();q.mesh.save()
def patterned_square(p,proxy,x,y,z,w,d,step=4.,terrain='Proconnesian',trim='Verde'):
    q=p.sub(x,y,z)
    proxy.slab('Collision',x,y,z,w,d,.72)
    q.slab('Mortar',0,0,-.036,w,d,.794,c=.83)
    nx=round(w/step);ny=round(d/step)
    for j in range(ny):
        for i in range(nx):
            u=(i+.5)*w/nx-w*.5;v=(j+.5)*d/ny-d*.5
            edgemost=i in (1,nx-2) or j in (1,ny-2)
            main=terrain if q.rng.random()>.286 else 'MarbleCut'
            if edgemost:main='Limestone'
            color=q.rng.uniform(.65,.92)
            if main=='MarbleCut':color*=.86
            cell=q.sub(u,v,0.)
            for side in [-1,1]:
                q1=cell.sub(w*.25/nx*side,0,0,q.rng.choice([0,180]))
                q1.slab(main,0,0,q.rng.uniform(-.006,.006),w*.5/nx-.009,d/ny-.017,.151,.011,c=shade(color,q.rng.uniform(.016,.087)),chip=.87,offset=True)
            if edgemost:
                if i in (1,nx-2):cell.slab(trim,0,0,.019,.23,d/ny-.01,.091,.005,c=.96)
                if j in (1,ny-2):cell.slab(trim,0,0,.014,w/nx-.011,.23,.094,.005,c=.95)
        if j%5==0:q.mesh.flush()
def courtyard():
    # 22 by 14 intercolumniations. West gate onto the Milion approach. Two
    # entrances north pass through to the Patriarchate and the south vestibule.
    p=Frame(Piece('Augustaion'),-40.,108.,-.319)
    q=p.sub(mesh=Piece('AugustaionGround','Proxy'))
    patterned_square(p,q,0,0,0,118.887,80.72,3.61)
    p.mesh.save();q.mesh.save()
    for i in range(4):
        a=Frame(Piece('Stoa_'+str(i)),-40.,108.,-.31,90*i)
        b=a.sub(mesh=Piece('Stoa_'+str(i)+'_Body','Proxy'))
        d=33.25 if i%2==0 else 52.25
        gaps=[(6,10),(8,),(9,15),(5,)][i]
        long_arcade(a.sub(0,-d),b.sub(0,-d),22 if i%2==0 else 14,back='RedBrick',gaps=gaps,m=i)
        for s in (-1,1):
            end=52.25 if i%2==0 else 33.25
            for k in range(2):
                a.box('Proconnesian',s*(end-.751),-d+(.817+k*.351),.044,1.137,.225,.255,.018,c=.9)
        a.mesh.save();b.mesh.save()
    justinian()
def approach():
    market_marker()
    p=Frame(Piece('Approach'))
    q=p.sub(mesh=Piece('ApproachBody','Proxy'))
    # Pavement under the Milion and gap to the west stoa.
    p.slab('Setts',-119.6,113.,-.469,41.4,38.776,.664,c=.84)
    q.slab('Collision',-119.6,113.,-.458,41.4,38.776,.614)
    p.slab('PaleFlags',-105.276,115.3,-.397,13.912,10.348,.178,c=.94)
    q.slab('Collision',-105.276,115.3,-.398,13.912,10.348,.216)
    for sign in [-1,1]:
        p.box('Limestone',-105.59,115.266+4.938*sign,-.53,13.993,.28,.189,.029,chip=.64)
    p.mesh.save();q.mesh.save()
def west_stoas():
    from avenue import avenue
    avenue()
def square_views():
    inspection('Square',[
        stop('Through',-146.,121.84,-.46,12,-17,1.65),
        stop('Threshold',-123,116,-.38,3,-3,1.13),
        stop('Arcade',-95,119.,-.31,6,-90,1.21),
        stop('Imperial',-89.77,117.9,-.31,23,-23,1.87),
        stop('Shaft',-68.14,97.42,-.31,58,34,1.39),
        stop('Panels',-62.121,105.87,1.31,-6,-7,1.18),
        stop('Stone',-61.54,71.32,-.31,4,0,1.36),
        stop('Mese',-130.06,117.41,-.38,2,165,1.37)])
def squarewalk():
    inspection('Headway',[
        stop('Start',*streetFrame(None).pt(-49.691,0.,0.),3,-16,1.2),
        stop('_Near',-141.33,119.93,-.46,2,-16,.02,False),
        stop('Mile',-128,116.,-.38,8,-3,1.,False),
        stop('West',-103.12,115.3,-.39,2,-7,1.,False),
        stop('_Port',-86.6,115.13,-.31,0,-8,.02,False),
        stop('Horse',-69.71,110.22,-.31,57,-21,1.,False),
        stop('_Turn',-70.7,88.,-.309,0,-68,.01,False),
        stop('InsideGate',-61.365,71.31,-.31,4,-89,1.28,False),
        stop('North',-61.32,65.71,-.31,3,-87,1.1,False)])
def build_forum():
    stock_columns()
    west_stoas()
    approach()
    courtyard()
    square_views()
    squarewalk()
if __name__=='__main__':
    from street import simple_floor,first_shops,routes,line
    external();make_goods()
    simple_floor();line();first_shops(True);routes()
    build_forum()
    publish(streetFrame(None).pt(-47.,1.,0.),(4,-14),(-35,-71))
