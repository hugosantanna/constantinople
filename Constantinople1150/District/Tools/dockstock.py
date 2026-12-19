"""Working waterfront stock. Every item here uses the common UCX library.

Positions are given in metres in the postern frame. The top of a support
is taken from its physical hull, including for the fish on the trestles.
"""
from math import degrees,atan2
from mason import Frame
from stonework import inspection,stop
from wares import Shop
from shore_plan import GATE,HIGH,WHARF,YAW
from shorework import FISH_STALLS


def stock(book):
    deck=Frame(None,*GATE,WHARF-.009,YAW)
    quay=Frame(None,*GATE,WHARF-.012,YAW)
    court=Frame(None,*GATE,HIGH-.012,YAW)
    def place(name,f):
        return Shop(book,name,f.pt(0.,0.,0.),f.a)
    # Leave the trays in the tubs as set dressing. A customer can pick
    # up individual fish on the three tables, the measures and the bowls.
    for i,u in enumerate(FISH_STALLS):
        counter=place('Catch%d'%i,quay.sub(u-.496,16.50))
        top=counter.add('Table','TrestleTable',0.,0.)
        for j in range(7+i):
            x=.239-.452*(j//5)
            y=.137*(j%5-2)
            counter.add('Fish%d'%j,'Fish',x,y,top,180.*(j%2)+2.*i-3.)
        counter.add('Pan',('Bowl','Mortar','CookingPot')[i],.682,.056,top)
        counter.add('Trade',('Balance','Jug','Bowl')[i],-.679,-.04,top,90.)
        counter.add('Salt','Cup',.716,-.228,top)
        counter.add('Coin','Weight_Bronze',-.764,.263,top)
        counter.add('Pail','Bucket',.931,1.678,0.,35.)
    # The fruit stand uses the same controls and exercise as the Mese.
    stand=quay.sub(27.533,22.941,0.,-90.)
    shop=place('Quay',stand)
    top=shop.add('Board','TrestleTable',1.39,0.,yaw=90.)
    jug=shop.add('Jug','Jug',1.24,0.,top,-15.)
    shop.add('Fruit','Melon',1.347,-.53,top,3.)
    shop.add('Ripe','Melon',1.572,-.242,top,81.)
    shop.add('Dish','Bowl',1.552,.608,top,32.)
    shop.add('Cup','Cup',1.32,.287,top,8.)
    shop.add('Loaf','BreadLoaf',1.256,.687,top,15.)
    shop.add('Sack','Sack',1.198,-1.286,0.,22.)
    shop.add('Basket','Basket_Round',1.468,1.321,0.,-14.)
    pitch=degrees(atan2((top+jug)*.5-1.70,1.24))
    customer=stop('Counter',*stand.pt(0.,0.,0.),pitch,stand.a,2.1)
    for name in ['QuayTrade','QuayShoulder']:
        inspection(name,[customer,stop('_Away',*court.pt(-21.,-4.,0.),3.,stand.a)])
    for name,frame,items in [
        ('Quayside',quay,[
            ('HandCart',-5.923,27.896,-8.),('Barrel',-7.768,28.461,8.),
            ('Box_Wooden',-7.838,27.77,-4.),('Sack',-5.064,28.678,-13.),
            ('Barrel',5.032,28.26,7.),('Barrel',5.533,28.31,13.),
            ('Bucket',5.343,27.767,-11.),('Stool',8.211,27.931,44.),
            ('Box_Wooden',8.994,27.888,12.),('Amphora_Tall',9.502,28.263,31.),
            ('Sack',-25.473,27.728,-8.),('Sack',-24.883,27.913,17.),
            ('Barrel',-24.167,27.77,13.),('Amphora_Round',-24.468,28.388,19.),
            ('Bench',-16.273,22.956,2.),('Basket_Shallow',-17.611,23.135,-4.),
            ('Box_Wooden',14.038,21.329,3.),('Barrel',13.322,21.441,31.),
            ('Amphora_Tall',13.612,21.917,6.)]),
        ('Store',court,[
            ('HandCart',-7.384,5.499,23.),('Basket_Shallow',-9.978,6.672,0.),
            ('Barrel',-8.871,5.713,13.),('Bucket',-9.116,5.232,41.),
            ('Bench',8.301,3.179,-1.),('Box_Wooden',10.467,3.437,11.),
            ('Amphora_Round',11.184,3.378,-4.),('Sack',11.698,3.431,19.),
            ('Barrel',7.067,-10.592,12.),('Barrel',6.512,-10.32,27.),
            ('Basket_Round',7.047,-11.231,4.),('Jug',-8.941,-7.986,43.)]),
        ('Pier',deck,[
            ('Bucket',-2.429,36.512,14.),('Barrel',2.434,40.617,30.),
            ('Box_Wooden',2.441,38.962,-7.),('Basket_Shallow',-2.516,46.935,0.),
            ('Sack',-2.417,47.638,17.),('Box_Wooden',-2.394,48.329,8.),
            ('Barrel',-9.581,57.151,-12.),('Barrel',-9.342,56.564,24.),
            ('Box_Wooden',-6.50,57.218,12.),('Basket_Round',-5.797,57.159,2.),
            ('Amphora_Round',-5.221,57.216,-6.),('Box_Wooden',5.296,57.367,-8.),
            ('SilkBolt',5.451,56.93,5.),('Amphora_Tall',6.036,57.396,17.),
            ('Amphora_Tall',6.489,57.324,6.),('Amphora_Round',7.042,57.419,-17.),
            ('Bucket',-21.55,33.734,32.),('Basket_Shallow',-21.643,34.417,-8.),
            ('Box_Wooden',19.126,39.662,21.),('Bucket',19.066,40.435,0.)])]:
        obj=place(name,frame)
        for i,(kind,x,y,yaw) in enumerate(items):
            obj.add(kind+str(i),kind,x,y,yaw=yaw)
    p=place('Surf',deck)
    p.add('Pail','Bucket',2.574,42.675,yaw=15.)
    p.add('Pitcher','Jug',2.537,42.224,yaw=-11.)
    point=deck.pt(1.571,42.667,0.)
    for test in ('SeaDrop','SeaFilm'):
        inspection(test,[stop('Rail',*point,-52.,YAW,1.8)])
    inspection('DockGoods',[customer,stop('Catch',*quay.pt(-20.758,17.846,0.),-30.,YAW-90.,2.6),
            stop('Weighing',*quay.pt(-24.285,17.821,0.),-21.,YAW-116.,2.6),
            stop('Cart',*quay.pt(-4.25,25.645,0.),-15.,YAW+123.,2.6),
            stop('Pail',*point,-41.,YAW,2.6),
            stop('Hemp',*deck.pt(2.089,36.52,0.),-33.,YAW,2.6)])
