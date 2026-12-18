"""Milion approach and commercial fabric at the head of the Mese.
A visitor route follows a break between two groups of shops, then the public
road west of the Augustaion. The arcade floor stays open on the long sides.
"""
from house import *
from transfer import bay
MILION=(-128.,116.,-.46)
ANGLE=-16.15
def streetFrame(mesh):return Frame(mesh,*MILION,ANGLE)
def deck(p,low,high,width=19.1):
    rng=p.rng
    x=(low+high)*.5;w=high-low
    p.slab('Mortar',x,0,-.084,w,width,.614,c=.84)
    # Wide central lane. Lower veining and rounded, slightly dished blocks.
    strips=[0.,.816,1.432,2.211,2.888,3.492,4.302,4.962]
    strips=[-q for q in strips[:0:-1]]+strips[1:]
    n=len(strips)-1
    for j in range(n):
        dx=strips[j+1]-strips[j]
        y=(strips[j]+strips[j+1])*.5
        s=low
        first=True
        while s<high-.01:
            l=rng.uniform(.722,1.57) if not first else rng.uniform(.626,1.016)
            if high-s<l+.36:l=high-s
            c=rng.uniform(.778,.912)
            if j in (1,2,3,10,11,12):c*=.916
            if j in (0,13):c*=.775
            h=-.023-.00102*(j-6.5)**2+rng.uniform(-.009,.008)
            q=p.sub(s+l*.5,y,0,rng.uniform(-.44,.44))
            mat=rng.choice(['Road','Causeway','Road','Causeway','Road','Road','Road','Road','SlabGrey'])
            if mat=='SlabGrey':c*=.781
            if mat=='Causeway':c*=.971
            q.slab(mat,0,0,h,l-.011,dx-.012,.144,.013,
                c=shade(c,rng.uniform(-.019,.049)),offset=True,chip=rng.uniform(.6,1.73))
            s+=l;first=False
        if j%4==0:p.mesh.flush()
    for side in [-1,1]:
        p.slab('Mortar',x,side*7.39,-.015,w,3.865,.218,c=.611)
        p.slab('Shady',x,side*5.154,-.074,w,.453,.161,c=.577)
        p.slab('Shady',x,side*9.169,-.028,w,.735,.189,c=.733)
        salt=random.Random(seedfor('side'+str(side)+str(low)))
        for j,(left,right) in enumerate([(5.57,6.317),(6.317,7.028),(7.028,7.802),(7.802,8.51),(8.51,9.372)]):
            u=low
            while u<high-.045:
                span=salt.uniform(.761,1.393)
                if high-u<span+.316:span=high-u
                m=salt.choices(['Bedrock','SlabGrey','SlabLight','FadedStep'],[15,24,7,1])[0]
                p.slab(m,u+span*.5,side*(left+right)*.5,salt.uniform(.007,.016),span-.009,right-left-.009,.113,.014,c=salt.uniform(.684,.831),chip=1.147,offset=True)
                u+=span
        u=low
        while u<high-.038:
            span=salt.uniform(.653,1.49)
            if high-u<span+.416:span=high-u
            p.box('Bedrock',u+span*.5,side*5.484,-.217,span-.012,.288,.278,.019,c=salt.uniform(.634,.837),chip=1.11,offset=True)
            if salt.random()<.178:
                for j in range(5):
                    p.box('Bedrock',u+span*(j+.5)/5,side*5.16,-.097,span/5-.029,.42,.126,.016,c=.531,chip=1.216)
            u+=span
        for j in range(round(w*3.3)):
            x1=rng.uniform(low+.1,high-.1)
            y1=rng.uniform(4.879,5.359)*side
            rz=rng.uniform(.014,.061)
            p.round(rng.choice(['Mortar','Bedrock','Rubble']),x1,y1,-.076,rz,rz*.74,n=5,c=rng.uniform(.31,.81))
        p.mesh.flush()
def simple_floor(tests=False):
    terrain=Frame(Piece('BaseGround','Solid'))
    # The eastern grade beyond the high walk is in panorama.py.
    terrain.slab('Dust',-121.38,58.,-.738,397.24,490,3.,c=.81)
    if tests:terrain.slab('Gravel',-185,132,-.697,145,116,.8,c=.8)
    terrain.mesh.save()
def line():
    ground=streetFrame(Piece('Regia_Paving'))
    deck(ground,-96.,-11.)
    ground.mesh.save()
    proxy=streetFrame(Piece('Regia_Kerb','Proxy'))
    proxy.slab('Collision',-53.5,0,-.025,85.33,10.64,.315)
    for side in [-1,1]:
        proxy.slab('Collision',-53.5,side*7.51,.002,85.33,4.411,.41)
        proxy.slab('Collision',-53.5,side*5.48,.065,85.33,.306,.341)
    proxy.mesh.save()
def market_blocks():
    return [
        (-27.,-9.25,0,9.6,8.65,1,'silversmith'),
        (-36.5,-9.26,0,9.18,8.12,2,'cloth'),
        (-46.9,-9.39,0,11.44,9.41,3,'ceramics'),
        (-26.83,9.27,180,9.38,8.52,4,'grocer'),
        (-36.25,9.35,180,9.28,8.49,5,'druggist'),
        (-46.16,9.21,180,10.37,8.63,6,'cashier'),
        (-62.26,-9.27,0,9.41,8.33,7,'tavern'),
        (-72.6,-9.25,0,11.1,9.76,8,'druggist'),
        (-83.38,-9.35,0,10.28,8.48,9,'skeins'),
        (-61.63,9.30,180,9.35,8.71,10,'candles'),
        (-72.1,9.26,180,11.48,9.3,11,'jeweller'),
        (-83.2,9.28,180,10.54,8.49,12,'cloth')]
def first_shops(full=False):
    from dwellings import roof_tiles
    from envelope import register_glass
    register_glass()
    roof_tiles()
    lampshades()
    street=streetFrame(None)
    blocks=market_blocks()
    for block in blocks if full else blocks[:6]:
        storefront(street,*block,has_awning=block[5] not in (3,7,10,11,12))
def view(name,x,y,z=0,pitch=4,yaw=0,wait=1.15,warp=True,night=False):
    a=streetFrame(None)
    return stop(name,*a.pt(x,y,z),pitch,a.a+yaw,wait,warp,night)
def routes():
    inspection('Shops',[
        view('Market',-51.87,1.17,0,4,-6,1.97),
        view('ShopRow',-47.41,-3.13,0,5,-23),
        view('Silk',-40.,-4.5,0,7,-58),
        view('Overhang',-36.211,-5.61,0,32,-90),
        view('Steps',-36.61,-8.03,0,-18,-113),
        view('Door',-33.63,-7.33,0,2,-79),
        view('Goods',-47.,-8.42,0,-22,-134),
        view('Counters',-30.08,6.02,0,-6,123),
        view('Spices',-36.564,8.16,0,-17,49),
        view('Inside',-30.23,-12.18,.06,0,53),
        view('Back',-35.32,12.98,.059,1,-133),
        view('Dusk',-47,-4.,0,2,-29,3.5,True,True)])
    inspection('Enter',[
        view('WalkUp',-42.,0.,0,2,-42,1.82),
        view('_Kerb',-35.74,-6.57,0,0,-90,.05,False),
        view('Portal',-35.62,-8.24,0,1,-95,1.13,False),
        view('Inside',-35.61,-11.67,.06,0,-133,1.5,False),
        view('Shelves',-36.91,-13.38,.06,-4,-86,1.45,False),
        view('Reverse',-35.58,-11.26,.06,4,89,1.5,False),
        view('Cross',-35.49,-6.91,.06,0,69,1.17,False),
        view('_Stall',-36.99,5.61,0,1,91,.08,False),
        view('Entry',-37.2,8.17,0,1,88,1.31,False),
        view('Merchant',-37.18,12.26,.07,1,18,1.67,False)])
if __name__=='__main__':
    external()
    make_goods()
    simple_floor(True)
    line()
    first_shops()
    routes()
    publish(streetFrame(None).pt(-51.87,1.17,0.),(3,ANGLE-6),(-37,-75))
