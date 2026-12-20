"""Local additions to the original surfaces. Interpretive, in game metres."""
import math
import stonework as sw
from mason import Frame
from landmark_arena import gate

def approach():
    """Pave the change in level from South Lane to the existing open stall."""
    entry=gate()
    v=entry['entry']
    f=Frame(sw.Piece('FH_GateLane','Solid'),*v,entry['yaw'])
    for i in range(32):
        x=-16.+i*.50
        # Build real steps below the 29 cm maximum rise.
        h=-.164+.164*min(1.,max(0.,(x+12.)/10.))
        f.slab('Setts',x+.25,0,h, .50,4.38,.38,c=.91+.014*(i%5))
        for s in (-1,1):
            f.slab('Limestone',x+.25,s*2.30,h+.058,.497,.22,.44,b=.012,c=.92)
    f.mesh.save()

def fittings(world):
    # Move both planters and their flower stems to the other side of the
    # opening as one group. The old doorknocker belonged to the removed door.
    from lanes import streetFrame
    f=streetFrame(None)
    moved=[]
    for row in world['actors']:
        name,x,y=row[:3]
        if not name.startswith(('RingPull','HerbPot','Bloom','Herb','Orchard')):
            continue
        u=(x-f.x)*f.c+(y-f.y)*f.s
        v=(y-f.y)*f.c-(x-f.x)*f.s
        if name.startswith('Orchard') and abs(u+102.264)<.01 and abs(v-33.814)<.01:
            # The lowest branch used to sweep across the new arch at eye level.
            row[1:3]=f.pt(-104.93,36.51,0.)[:2]
            row[3]+=.337
        elif name=='RingPull' and -102.73<u<-99.59 and 30.39<v<32.27:
            moved.append(row)
        elif -102.14<u<-101.02 and 29.84<v<30.36:
            row[1:3]=f.pt(u-2.33,v+2.29,0.)[:2]
            row[3]-=.022
    for row in moved:
        world['actors'].remove(row)

def market_bay():
    # A small segmental arch at the end of the dyers’ yard. Leave the vats,
    # eaves, neighbouring door and inner cypress at their original sites.
    from campaign_mesh import MARKET_X,MARKET_Y
    from lanes import streetFrame
    f=streetFrame(sw.Piece('FH_MarketPassage','Solid')).sub(MARKET_X,MARKET_Y)
    f.slab('Setts',0.,0.,-.015,3.19,2.12,.44,c=.87)
    for side in (-1,1):
        x=side*1.384
        for j in range(8):
            f.box('Limestone' if j in (0,4,7) else 'OldBrick',x,0.,-.035+.293*j,
                  .39,.85,.293,.008,c=.78+.033*(j%3))
        f.box('MarbleCut',x,0.,2.30,.52,1.02,.132,.016,c=.81)
    f.spandrel('OldBrick',0,0,2.394,1.197,.72,3.074,n=18,c=.78,rise=.514)
    for side in (-1,1):
        g=f.sub(0.,side*.377,0.,0. if side>0 else 180.)
        g.voussoirs('Limestone',0.,0.,2.394,1.197,.198,.205,n=15,accent='ArchBrick',every=3,rise=.514,gap=.009)
        g.box('MarbleCut',0.,.044,2.882,.231,.237,.241,.014,c=.91)
    f.mesh.save()

def streets(world):
    fittings(world)
    market_bay()
    approach()
    from campaign_connections import build
    build()
    import campaign_lanes as lanes
    import campaign_blocks as blocks
    areas=lanes.precincts()
    homes,info=blocks.build(world,areas)
    info['roadsides']=lanes.streets(areas)
    sw.emit(sw.OUT/'Campaign'/'Courts.json',
            dict(plots=[h.record() for h in homes],ways=lanes.paths(),courts=lanes.COURTS,summary=info))
    print('New wards',info)
    from campaign_life import build as populate
    return populate(world,homes,areas)
