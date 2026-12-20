"""Walkable St George of Mangana. See Docs/StGeorgeChurch.md for evidence."""
import george_mosaic
import monastery_church_stone
import stonework as sw
from monastery_site import BEARING, NAOS, point
from monastery_church_art import ALTAR, MOSAIC_X, MOSAIC_Y, SOLEA, contents
from monastery_church_body import EDGE, structure
from monastery_church_east import enclose
from monastery_church_front import EXON, NARTHEX, NORTH_DOOR, PIVOT, PORTAL_HALF, WEST

# Public local coordinates from the fountain, through the crossing and out
# under the sheltered north colonnade. Fall away to the court at either end.
PORCH_PATH=NORTH_DOOR+.16
WALK=((-21.,0.,0.),(-17.62,0.,0.),(-16.32,0.,NAOS),(NARTHEX,0.,NAOS),(-7.98,0.,NAOS),
      (0.,0.,NAOS),(0.,-8.73,NAOS),(PORCH_PATH,-8.73,NAOS),
      (PORCH_PATH,-13.28,NAOS),(PORCH_PATH,-14.94,NAOS),(PORCH_PATH,-16.32,0.))
# Positions are feet. Add BEARING to each local yaw for the campaign camera.
VIEWS=(
    ('West',-21.,0.,0.,0.,8.,76.),
    ('Portal',-14.49,-.388,NAOS,-115.,-15.,79.),
    ('Patron',-14.836,MOSAIC_Y,NAOS,0.,8.,74.),
    ('Crossing',-7.98,0.,NAOS,0.,6.,87.),
    ('Dome',.11,-.12,NAOS,0.,86.,94.),
    ('Sanctuary',4.,-.41,NAOS,3.,6.,82.),
    ('Chancel',7.88,.13,NAOS+SOLEA,0.,8.,85.),
    ('North',NORTH_DOOR,-17.88,0.,90.,18.,89.),
)


def build(world):
    """Call once after mangana_finishes.register and monastery_craft.register."""
    start=len(sw.chunks)
    lights=len(sw.lights)
    art=george_mosaic.register(world)+monastery_church_stone.register(world)
    structure()
    enclose()
    contents()
    doors={'west':point(WEST,0.,NAOS),'north':point(NORTH_DOOR,-EDGE,NAOS),
           'northNarthex':point(NARTHEX,-EDGE,NAOS),
           'westSide':[point(WEST,y,NAOS) for y in (-4.67,4.67)],
           'inner':point(-EDGE,0.,NAOS)}
    height=round(sw.mesh_records['FH_GeorgeChurchCrown']['bbox'][1][2],3)
    return dict(doors=doors,entryWidth=round(2*PORTAL_HALF,3),
                leaves=[point((EXON+WEST)*.5-.112,y,NAOS+.008) for y in (-PIVOT,PIVOT)],
                centre=point(0.,0.,NAOS),crown=point(0.,0.,height),
                saint=point(MOSAIC_X,MOSAIC_Y,NAOS+1.979),altar=point(ALTAR,0.,NAOS+SOLEA),
                walk=[point(*p) for p in WALK],bearing=BEARING,art=art,
                placements=len(sw.chunks)-start,lights=len(sw.lights)-lights)
