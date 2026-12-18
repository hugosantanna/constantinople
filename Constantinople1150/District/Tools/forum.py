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
    """Bronze lost after the Byzantine period. Equestrian silhouette guided by
    descriptions and later drawings. Body profile and equipment are inferred.
    """
    m='Bronze'
    def line(points,r=.021,mat=m):
        for a,b in zip(points,points[1:]):p.rod(mat,a,b,r,n=7)
    sweep(p,m,[(-.962,0,1.33,.065,.119),(-.837,0,1.34,.243,.296),(-.63,0,1.31,.304,.351),(-.456,0,1.3,.304,.327),(-.314,0,1.268,.307,.353),(-.101,0,1.235,.343,.367),(.174,0,1.218,.346,.326),(.404,0,1.234,.338,.367),(.598,0,1.272,.349,.381),(.783,0,1.297,.265,.303),(.851,0,1.341,.146,.189)],24)
    # Arched neck, forehead, cheek, sloping muzzle, tail and mane.
    sweep(p,m,[(.368,0,1.354,.287,.222),(.539,0,1.51,.317,.332),(.661,0,1.675,.236,.306),(.728,0,1.822,.203,.249),(.844,0,1.947,.171,.194),(.975,0,2.005,.152,.149)],20)
    sweep(p,m,[(.886,0,2.023,.132,.121),(.978,0,2.017,.175,.19),(1.06,0,1.962,.171,.182),(1.174,0,1.879,.141,.14),(1.21,0,1.778,.105,.105),(1.265,0,1.685,.107,.115),(1.288,0,1.621,.104,.08),(1.277,0,1.582,.077,.061)],18)
    for s in (-1,1):
        sweep(p,m,[(.958,.098*s,2.064,.062,.055),(.946,.109*s,2.18,.048,.047),(.932,.132*s,2.274,.013,.018)],10)
        p.round('Gilt',1.118,.144*s,1.923,.029,.044,n=10)
        p.round('Iron',1.336,.083*s,1.692,.025,.039,n=9)
        line([(1.323,.098*s,1.71),(1.188,.137*s,1.747),(.997,.191*s,1.976),(.938,.151*s,2.126)],.015,'Gilt')
        line([(1.21,s*.122,1.674),(.871,s*.244,1.501),(.603,s*.272,1.617),(.16,s*.121,1.891)],.011,'Gilt')
        for leg in (-1,1):
            up=leg>0;x=.576 if up else -.616;y=.212*s
            knee=(x+.052 if up else x-.139,y,.595)
            heel=(x+.149*s if up else x-.102+.134*s,y,.167)
            toe=(heel[0]+.035,heel[1],.058)
            if up and s==1:
                knee=(x+.361,y,.835);heel=(x+.303,y,.437);toe=(x+.25,y,.338)
            elif not up and s==-1:
                knee=(x-.224,y,.561);heel=(x-.337,y,.17);toe=(x-.282,y,.058)
            arm=[(x,y,1.348,.154,.201),(x+.07,y,1.073,.11,.153)]
            if not up:arm.append((x+.176,y,.874,.098,.137))
            arm+= [(*knee,.068,.094),(*blend(knee,heel,.336),.049,.069),(*blend(knee,heel,.749),.039,.051),(*heel,.066,.057),(*toe,.053,.073)]
            sweep(p,m,arm,12)
            p.drum('Bronze',toe[0]+.014,toe[1],toe[2]-.061,.089,.101,12,top=.709*.089)
    for j in range(13):
        u=j/12
        line([(.269+u*.654,.04*sin(u*11),1.647+.589*sin(u*1.39)),(.273+u*.623,-.087,1.597+.583*sin(u*1.52)),(.319+u*.579,-.161,1.466+.545*sin(u*1.563))],.039)
    for k in range(5):
        v=k*.023
        sweep(p,m,[(-.871,v,1.5,.073,.077),(-1.048,v,1.31,.067,.112),(-1.149-v,v,.921,.077,.1),(-1.116-v,v,.54,.083,.089),(-1.296-v,v,.284+v,.021,.044)],8)
    # Saddle cloth with a separate folded cloak behind the torso.
    for s in (-1,1):
        p.profile('Bronze',[(-.531,1.564),(-.416,.985),(.271,.931),(.334,1.53)],s*.297,.095)
        p.rod('Gilt',(-.416,s*.351,.987),(.282,s*.351,.939),.018,n=8)
        sweep(p,m,[(-.139,s*.146,1.67,.168,.149),(.207,s*.32,1.337,.131,.126),(.162,s*.381,1.075,.105,.089),(.013,s*.41,.862,.065,.056)],12)
        p.beam('Bronze',(.008,s*.41,.817),(.221,s*.437,.791),.117,.138)
        for j in range(8):p.rod('Bronze',(-.275+j*.037,s*.264,1.77),(-.337+j*.081,s*.373,1.399),.037,n=8)
    sweep(p,m,[(-.169,0,1.465,.201,.213),(-.173,0,1.683,.234,.171),(-.14,0,1.893,.202,.151),(-.119,0,2.183,.273,.193),(-.117,0,2.296,.23,.162),(-.096,0,2.344,.094,.091)],18)
    for k in range(9):
        a=k/8
        sweep(p,m,[(-.219,.205-a*.427,2.256,.042,.082),(-.362,.192-a*.377,2.176,.05,.051),(-.525,.23-a*.451,1.919,.083,.062),(-.691+.136*sin(6*a),.24-a*.471,1.707,.041,.047)],8)
    p.ring('Gilt',-.153,0,1.841,.208,.017,20)
    p.drum(m,-.098,0,2.281,.095,.202,n=16)
    p.round(m,-.06,0,2.338,.143,.361,18)
    p.rod(m,(.064,0,2.492),(.125,0,2.473),.027,n=9)
    p.drum('Gilt',-.091,0,2.551,.185,.052,18)
    p.round(m,-.111,0,2.505,.175,.217,n=18)
    for j in range(15):
        u=j/14
        p.rod('Gilt',(-.119,u*.071-.04,2.684),(-.218-.316*u,.106*sin(tau*u),2.893-.217*u),.032,n=7)
    sweep(p,m,[(-.104,.208,2.173,.099,.134),(.098,.317,2.138,.098,.104),(.336,.336,2.115,.09,.091),(.536,.327,2.142,.055,.066),(.648,.297,2.145,.049,.049)],14)
    p.round(m,.684,.291,2.103,.071,.162,n=9)
    for j in range(4):
        p.rod(m,(.704,.268+j*.023,2.212),(.754,.26+j*.025,2.328-j*.014),.012,n=6)
    sweep(p,m,[(-.111,-.232,2.198,.101,.12),(.035,-.344,2.004,.088,.084),(.218,-.37,1.963,.076,.072),(.361,-.358,2.04,.061,.059)],14)
    p.round('Gilt',.386,-.368,2.01,.158,.316,n=18)
    cross_finial(p,.386,-.368,2.32,.245,a=90)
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
    p.box('Bronze',0,0,36.126,5.269,5.269,.426,.083)
    p.box('Gilt',0,0,36.508,5.073,5.073,.148,.021)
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
