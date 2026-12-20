"""Surface features and an inset cut from the actual undersides of First Hill.

The two vault systems do not connect. Test the walker collision at tread
height so walls, changes in level and the cross pier survive at map scale.
"""
from pathlib import Path
import cv2
import numpy as np

from campaign_area import north
from monastery_site import point, local, BEARING, EAST, LEVEL, COURT, UPPER, CISTERN, CRYPT, SOUTH
from monastery_vaults import STEP
from monastery_lane import LANE, APRON, BAKERY
from monastery_terraces import TERRACE

# A square crop at 10 px per metre, registered to the same north as the M map.
SIDE=1536
SCALE=10.
CU,CV=north(*point(-35.,14.)[:2])
SHEET=(SIDE*.5-SCALE*CU,SIDE*.5-SCALE*CV,SCALE)


def header(lines):
    lines.extend((f'constexpr double AbbeyX={EAST[0]:.9f},AbbeyY={EAST[1]:.9f},AbbeyZ={LEVEL:.5f};',
                  f'constexpr double AbbeyBearing={BEARING:.9f};',
                  f'constexpr double AbbeySheetX={SHEET[0]:.6f},AbbeySheetY={SHEET[1]:.6f};',
                  f'constexpr float AbbeySheetScale={SCALE:.1f}f,AbbeySheetSide={SIDE:.1f}f;'))


def above(record,poly,line):
    def rect(rectangle,tone,rim=None):
        u,v,a,b=rectangle
        poly([point(x,y) for x,y in ((u,v),(a,v),(a,b),(u,b))],tone,rim)
    def path(rows,tone,w):
        line([point(x,y) for x,y in rows],tone,w)
    poly([point(*pt) for pt in APRON],'#817b65','#47483b')
    line(record['lane']['landing'],'#beb286',5.9)
    rect(TERRACE,'#aaa382','#e0c798')
    rect((-89.5,-24.6,-50.,14.),'#587054')
    rect((-67.,17.,-43.,44.),'#617651')
    for x in (-65.,-62.,-59.,-51.,-48.,-45.):
        path(((x,18.),(x,43.)),'#3e543f',1.34)
    for plot in record['lane']['plots']:
        poly(plot['plan'],'#bd946a','#454b3d')
    if 'stable' in record:
        rect((-108.98,113.95,-93.42,125.94),'#817b65','#47483b')
        poly(record['stable']['plan'],'#c99c74','#494234')
    x,y,_=BAKERY
    rect((x-3.3,y-4.7,x+3.3,y+4.7),'#f2b85f','#473b31')
    for r in ((-17.,-12.,12.,12.),(-2.,-15.,1.,-12.),(12.,-3.4,15.8,3.4),
              (-66.4,47.5,-43.6,56.5),(-18.7,21.,-13.,43.)):
        rect(r,'#e0c698','#71533e')
    rect((-4.98,-4.98,4.98,4.98),'#c4a073','#754d3c')
    if 'cells' in record and 'table' in record:
        # Draw the same two footprints at both M-map scales. Leave the
        # gate, the climb through the vines and the underground plan clear.
        from monastery_rooms import CELLS, RANGE, TABLE, HALL
        for f,(x0,y0,x1,y1) in ((CELLS,RANGE),(TABLE,HALL)):
            corners=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
            poly([point(*f.pt(x,y,0.)) for x,y in corners],'#dfbe8c','#754d3c')
        path([CELLS.pt(x,1.04,0.)[:2] for x in (RANGE[0],RANGE[2])],'#c79065',1.7)
    path([*(p[1:] for p in LANE),(-34.,17.4),(-16.,19.4),(-16.,22.)],'#efe3b2',1.63)


def level(u,v):
    # Interpolate on the actual pitch of each of the three flights.
    plain=np.interp(v,[15.45,19.65],[CRYPT,SOUTH])
    wing=np.interp(v,[22.,27.4,28.75,34.15,35.5,40.9],
                   [0.,-2.5,-2.5,-5.,-5.,SOUTH])
    tank=np.interp(u,[-74.32,-67.92,-66.4,-60.],[CISTERN,-.625,-.625,UPPER])
    return np.where(u<-35.,np.where(v>7.1,tank,CISTERN),
                    np.where((u<-14.2)&(v>21.),wing,plain))


def below(world,folder):
    from sight import Probe
    from PIL import Image
    folder=Path(folder)
    names={'FH_George'+k+'Body' for k in ('ConduitSteps','CourtReservoir','Descent',
                                          'SixBays','SouthPassage','UnderChurch')}
    body=Probe(False,filter=lambda key,_:key in names,manifest=world,folder=folder/'Scene')
    assert names<=set(body.names)
    c,s=north(1.,0.)
    y,x=np.ogrid[:SIDE,:SIDE]
    a,b=(x+.5-SHEET[0])/SCALE,(y+.5-SHEET[1])/SCALE
    u,v,_=local(a*c+b*s,b*c-a*s)
    crop=(((u>-83.)&(u<-55.)&(v>-7.)&(v<12.))|
          ((u>-20.)&(u<14.)&(v>-14.)&(v<45.)))
    a,b=u[crop],v[crop]
    z=level(a,b)
    feet=np.stack(point(a,b,z),axis=-1)
    floor,_=body.cast(feet+[0,0,1.71],[0.,0.,-1.])
    mask=np.zeros_like(u,dtype='uint8')
    mask[crop]=np.abs(floor-1.71)<.18
    assert mask.sum()>700*SCALE*SCALE
    edge=cv2.dilate(mask,np.ones((9,9),np.uint8))
    plate=np.full((SIDE,SIDE,3),[23,36,39],dtype='uint8')
    plate[edge>0]=(131,107,76)
    plate[mask>0]=(213,193,149)
    cistern=(u<-35.)&(mask>0)
    water=cistern&(np.abs(v)<5.26)&(np.abs(v)>.84)&(np.abs(u-COURT+7.)>1.)
    plate[water]=(66,130,144)
    # Mark stair noses, never cut a path through a collision wall.
    for start in (22.,28.75,35.5):
        stair=(v>=start)&(v<start+5.4)&(np.abs(u+16.)<1.75)
        plate[stair&(np.mod(v-start,.36)<.123)&(mask>0)]=(119,95,67)
    for start in (-74.32,-66.4):
        stair=(u>=start)&(u<start+6.4)&(np.abs(v-9.)<1.65)
        plate[stair&(np.mod(u-start,.4)<.133)&(mask>0)]=(119,95,67)
    plate[(np.abs(u-STEP[0])<.97)&(np.abs(v-STEP[1])<.33)&(mask>0)]=(161,61,42)
    assert cv2.connectedComponents(mask)[0]==3, 'Expected two independent walks under Mangana'
    Image.fromarray(plate).save(folder/'Guide'/'FHManganaBelow.png',compress_level=3)
