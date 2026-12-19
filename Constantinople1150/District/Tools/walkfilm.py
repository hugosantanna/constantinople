"""Reproducible lighting checks and a single-take visit for the player pawn."""
from stonework import TESTS,inspection,stop
from street import streetFrame,view
from bread import LOT
import json

def film():
    shop=streetFrame(None).sub(*LOT)
    def mark(name,x,y,pitch,yaw,width,hold=0.):
        z=-.055 if y>.282 else 0.
        return stop(name,*shop.pt(x,y,z),pitch,yaw,hold,False)+[width]
    inspection('WalkFilm',[
        view('Start',-42.065,1.331,0.,2.24,-9.4,3.87,True)+[79.],
        view('Light',-34.67,1.422,0.,3.11,-5.36,0.,False)+[76.],
        view('Road',-26.8,2.724,0.,-.37,12.,0.,False)+[71.],
        mark('Gutter',3.49,5.384,1.,32.,73.),
        mark('Shade',2.495,3.52,1.03,48.,71.),
        mark('Lintel',.314,1.6,-1.15,69.1,72.),
        mark('Portico',.013,.015,-2.41,74.6,76.),
        mark('Inside',.11,-1.154,-3.76,88.,74.),
        mark('Worktop',1.431,-2.724,-9.33,119.87,56.,2.41),
        mark('Hearth',1.175,-3.595,-9.05,75.34,63.,2.1),
        mark('Room',.135,-2.493,-6.58,34.7,69.),
        mark('Counter',-2.011,-2.177,-6.63,56.71,77.,1.07)])

def lighting():
    def collect(name):
        return {p[0]:p for p in json.loads((TESTS/(name+'.json')).read_text('utf8'))['stops']}
    for name,req in [
        ('MarketLight',{'Stoa':'Approach Bays Money Along Street','Bread':'Outside Inside Knead Peel Walkup Sale Coals Counter'}),
        ('StoneLight',{'Zeuxippos':'Milion Cloth Front Loom','Senate':'Steps Parchment','Chalke':'Forum Chalke Icon Chandelier','Through':'Yard Well','NaveStart':'Centred FromNave'})]:
        out=[]
        for path,names in req.items():
            poses=collect(path)
            for label in names.split():
                p=poses[label].copy()
                p[7]=True
                p[6]=2.35 if out and out[-1][8]!=p[8] else 1.6
                out.append(p)
        inspection(name,out)
    market,stone=map(collect,['MarketLight','StoneLight'])
    sweep=[]
    for i in range(4):
        for p in [market[n] for n in ['Approach','Street','Outside','Inside','Walkup','Sale','Peel']]+[stone['Centred']]:
            q=p.copy();q[0]+=str(i);q[6]=2.9 if p[0]=='Approach' else 1.6
            sweep.append(q)
    inspection('LightSweep',sweep)
    inspection('LightDesk',[market[k] for k in ['Approach','Peel','Walkup','Counter']])
    inspection('Sightline',[market[k] for k in ['Approach','Street','Outside','Inside','Walkup','Sale','Peel','Knead','Counter']]+[stone[k] for k in ['Centred','Front']])
    lantern=[market[k].copy() for k in ['Approach','Along','Street']]
    for p,pitch in zip(lantern,[2,9,3]):p[4]=pitch
    for name,x,y,z,pitch,yaw,night in [
        ('Mese',-145.5673,120.3896,-.457,-.7355,64.7657,False),
        ('Arch',-141.6006,128.7273,-.451,-5.2525,73.0262,False),
        ('Interior',-140.718,131.3222,-.399,-12.7783,32.1008,False),
        ('Baker',-141.8786,133.1241,-.399,-14.5584,149.8335,False),
        ('Seller',-138.8741,131.1464,-.399,-9.3017,52.9694,False),
        ('Sale',-139.69,132.9703,-.399,-12.7753,-15.3415,False),
        ('Wall',-142.0314,131.1258,-.399,-10.319,79.6269,True)]:
        lantern.append(stop(name,x,y,z,pitch,yaw,2.441,True,night))
    for p in lantern:
        p[6]=2.441
        p[9:]=[74]
    inspection('Lantern',lantern)
    # Inspect the actual resident at known instants of the same clips
    # in the live scene. Keep the cameras at the ordinary walking height.
    from math import atan2,hypot,degrees
    shop=streetFrame(None).sub(*LOT)
    poses=[]
    for name,x,y,u,v,h,w,night in [
        ('Welcome',-2.118,-2.779,-2.642,-3.993,1.531,31,False),
        ('Palm',-2.014,-2.864,-2.642,-3.744,1.171,58,False),
        ('Till',-2.014,-2.864,-2.643,-3.972,1.465,38,False),
        ('Gather',-1.798,-3.097,-2.501,-3.826,1.331,52,False),
        ('Meet',-1.989,-2.917,-2.534,-3.906,1.457,36,False),
        ('Loaf',-2.014,-2.864,-2.647,-3.611,1.167,54,False),
        ('Kneeling',2.015,-3.163,3.556,-3.546,1.174,43,False),
        ('Light',1.695,-4.247,.139,-5.937,1.094,73,False),
        ('Lamplight',-2.013,-2.872,-2.576,-3.888,1.466,39,True)]:
        pitch=degrees(atan2(h-1.695,hypot(v-y,u-x)))
        yaw=degrees(atan2(v-y,u-x))+shop.a
        poses.append(stop(name,*shop.pt(x,y,0.),pitch,yaw,4.25 if not poses else 2.35,True,night)+[float(w)])
    inspection('Portrayal',poses)
    # Cross the loading boundary twice, returning to the first resident after the sale.
    portrait=[]
    for name,x,y,angle,delay,buyer in [
        ('Partner',-49.52,23.45,41.,4.1,True),
        ('Linen',-49.03,23.86,36.,2.15,True),
        ('Queue',-1.741,-2.179,42.,4.13,False),
        ('Counter',-2.127,-2.871,39.,2.29,False),
        ('Crust',-2.101,-2.898,34.,1.44,False),
        ('Return',-49.13,23.75,36.,3.75,True)]:
        u,v,z=(-47.92,24.23,1.554) if buyer else (-2.636,-4.056,1.544)
        yaw=degrees(atan2(v-y,u-x))
        pitch=degrees(atan2(z-1.695,hypot(u-x,v-y)))
        pose=(view(name,x,y,-.041,pitch,yaw,delay,True,False) if buyer else
              stop(name,*shop.pt(x,y,0.),pitch,yaw+shop.a,delay,True,False))
        portrait.append(pose+[angle])
    inspection('ResidentDetail',portrait)
    plan=[p.copy() for p in (lantern[0],lantern[2],lantern[4],stone['FromNave'],stone['Chalke'])]
    for p,wait in zip(plan,[3.,1.7,4.6,1.7,4.3]):p[6]=wait
    inspection('Minimap',plan)

if __name__=='__main__':
    film()
    lighting()
