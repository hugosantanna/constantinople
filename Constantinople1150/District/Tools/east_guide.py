"""Surface survey and signed walks for the palace side of the First Hill guide.

Coordinates are the campaign's district metres. The overview and the HUD
read the same plate. Nothing here registers a destination or a shortcut.
"""
from collections import defaultdict
from math import cos, dist, radians, sin
from struct import unpack

import cv2
import numpy as np
from PIL import Image, ImageColor

import guide
import marmara_site as sea
from stonework import VERTEX


# Exterior assemblies only. The reservoir, sanctuary, vault passages, buried
# chambers and service tunnels overlap the surface in plan. Furniture, moving
# ships, shell blockers and the two off-site water planes are excluded too.
EXTERIORS = frozenset("""
    PalaceEnclosure AudienceHall TribunalPostern Tribunal AccountsArcades AccountsOffice AccountsUpper TribunalStoa
    BanquetEnclosure BanquetRoof OnopousPaving OnopousPortico OnopousPlanting
    TribunalLane TribunalGardens DaphneWalk OctagonCover AugusteusCarpet AugusteusRoof
    DaphneThreshold DaphneAscent DaphneOratories
    MagnauraGarden MagnauraHall MagnauraBath MagnauraBackLane
    EastSecretariat EastService EastGalleryWays EastGallery EastSupply
    KitchenTerraces KitchenLanes KitchenBakehouse KitchenArcade KitchenGreengrocer
    KitchenHouse KitchenPress KitchenStore KitchenCrossing KitchenReceptionStair
    PeristyleWalk MosaicCorridor LiftedPavement SigmaHill ThreeExedrae HalfMoon
    Bower EastGarden_Pool EastGarden_Orchard EastGarden_Terraces WaterGarden ChurchWalk
    EastNeaTerrace EastNeaChurch EastNeaDome EastNeaCupola EastNeaVaults EastNeaChancel
    EastNeaPorticoes EastNeaParterres EastNeaOrchard EastNeaPhialai
    WesternSlope WestGardenArcade WesternSpring WesternVines WesternFigSteps
    SlopeSteps SlopeLanes SlopeMarket SlopeOrchards SlopePergola SlopeGrafts
    SlopeService SlopeMats SlopeMargins EastWalks EastCourtStudio EastCourtPortico
    WestHillTerraces WestHillWays WestHillUpper WestHillMiddle WestHillLower
    EastCourtNursery EastCourtWater EastCourtDrying
    GoldCurtainTerraces GoldCypress PharosCourt Chrysotriklinos ChrysotriklinosCrown
    Tripeton PharosChapel PharosCrown SeaLoggias WindRose SeaReading
    WatchRoad ShieldYard TurnToSea CarriersWell GroveSteps
    BoukoleonImperialStair BoukoleonServiceGate BoukoleonLanding
    BoukoleonWestWalls BoukoleonWestWindows BoukoleonWestCourt
    BoukoleonEastWalls BoukoleonEastWindows BoukoleonEastCourt
    BoukoleonWestReturn BoukoleonSeaCurtain BoukoleonWallRepairs BoukoleonGardenLane
""".split())

# Layers in print order, with a fine inner edge where a change of surface
# matters. A court remains visible between separate roof wings.
INKS = {
    'woodland': ('#446152', None),
    'terrace':  ('#878d70', '#536450'),
    'stone':    ('#aaa382', None),
    'beds':     ('#658355', '#394f3d'),
    'pool':     ('#79c4be', '#346666'),
    'roof':     ('#ce905f', '#704d39'),
    'hall':     ('#ebbd81', '#865f41'),
    'lead':     ('#b8c8c2', '#4c6360'),
    'crown':    ('#edd295', '#866844'),
}
HALLS = {'AudienceHall','MagnauraHall','BanquetRoof','AugusteusRoof','ThreeExedrae',
         'BoukoleonWestWindows','BoukoleonEastWindows','BoukoleonImperialStair'}
CROWNS = {'EastNeaDome','EastNeaCupola','ChrysotriklinosCrown','PharosCrown','OctagonCover'}
SURFACES = {
    'woodland': {'GroveLeafVerge','GroveWoodland'},
    'terrace': {'RegiaPaving','RegiaPatch','PaleFlags','Flags','DaphnePaving','DaphneHex',
                'HearthFlag','GroveWetFlags','GroveCartGrit','WardEastPaving','Setts','Dust',
                'TidePaleFlags','BoukoleonQuay','TideSetts','TideSteps','TideFlags'},
    'stone': {'PalatineVein','Proconnesian','Pavonazzetto','Verde','Cipollino','MarbleCut'},
    'beds': {'ClayLoam','PeninsulaTurf'},
    'pool': {'GroveRainPool','Water'},
    'lead': {'Lead','VaultLead','GoldVault'},
}
MATERIAL = {m:layer for layer,items in SURFACES.items() for m in items}


def ink(name, material):
    if material.endswith(('Tiles','Pans')) or material in ('RoofClay','PanCovers'):
        return 'hall' if name in HALLS else 'roof'
    if name in CROWNS and material in ('Lead','VaultLead','GoldVault','Gilt','ImperialCopper'):
        return 'crown'
    return MATERIAL.get(material)


# The survey is sampled just once, before making the five printed variants.
# One third of a metre resolves paths well below a pixel at the overview scale.
ORIGIN = (-145., 130.)
GRID = 3
SHAPE = (740*GRID, 550*GRID)


def stamp(layers, folder, name, meta, poses):
    """Project upward-facing surfaces, including instanced domes and orchards."""
    keys = [ink(name,m) for m in meta['materials']]
    if not any(keys):
        return
    with (folder/('FH_'+name+'.regia')).open('rb') as src:
        magic,nv,nf,nm = unpack('<4i',src.read(16))
        if (magic,nf,nm) != (115023,meta['triangles'],len(keys)):
            raise ValueError('Stale guide input for '+name)
        v = np.fromfile(src,VERTEX,nv)
        f = np.fromfile(src,'<i4',nf*4).reshape(-1,4)
    # Discard mouldings and tiny tesserae before expanding actor instances.
    valid = np.array([bool(k) for k in keys])[f[:,3]]
    f = f[valid & (v['normal'][f[:,0],2]>.30)]
    tri = v['pos'][f[:,:3],:2]
    a,b,c = tri.transpose(1,0,2)
    dx,dy = (b-a).T
    ux,uy = (c-a).T
    use = np.abs(dx*uy-dy*ux) > .08
    for x,y,_,yaw,sx,sy,*_ in poses:
        angle = radians(yaw)
        cp,sp = cos(angle),sin(angle)
        matrix = np.array([[sx*cp,sx*sp],[-sy*sp,sy*cp]])
        pixel = np.rint((tri[use]@matrix + ((x,y)-np.asarray(ORIGIN)))*GRID).astype('int32')
        for material,pts in zip(f[use,3],pixel):
            cv2.fillConvexPoly(layers[keys[material]],pts,1)


def footprint(world, folder):
    """Keep holes in arcades, pools and harbour arms. Paint only occupied pixels."""
    by_name = defaultdict(list)
    for key,*pose in world['actors']:
        if key.startswith('FH_') and key[3:] in EXTERIORS:
            by_name[key[3:]].append(pose)
    layers = {name:np.zeros(SHAPE,'uint8') for name in INKS}
    for name,poses in by_name.items():
        stamp(layers,folder,name,world['meshes']['FH_'+name],poses)
    plate = np.zeros(SHAPE,'uint8')
    palette = [(0,0,0,0)]
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3))
    for name,(color,border) in INKS.items():
        mask = layers.pop(name)
        cv2.morphologyEx(mask,cv2.MORPH_CLOSE,kernel,dst=mask)
        if border:
            plate[mask!=0] = len(palette)
            palette.append(ImageColor.getrgb(border)+(255,))
            cv2.erode(mask,kernel,dst=mask)
        plate[mask!=0] = len(palette)
        palette.append(ImageColor.getrgb(color)+(255,))
    return plate,bytes(n for rgba in palette for n in rgba)


def paint(g, at, footprint):
    """Apply the existing guide projection to a small transparent area."""
    stamp,palette = footprint
    origin = np.asarray(at(*ORIGIN))
    basis = np.asarray((at(ORIGIN[0]+1,ORIGIN[1]),at(ORIGIN[0],ORIGIN[1]+1)))-origin
    basis *= guide.S/GRID
    origin *= guide.S
    size = np.array(stamp.shape[::-1])
    lo = np.floor(origin+size@np.minimum(basis,0)).astype(int)
    hi = np.ceil(origin+size@np.maximum(basis,0)).astype(int)
    transform = np.vstack((basis,origin-lo)).T
    indices = cv2.warpAffine(stamp,transform,tuple(hi-lo),flags=cv2.INTER_NEAREST)
    layer = Image.fromarray(indices)
    layer.putpalette(palette,'RGBA')
    g.img.alpha_composite(layer.convert('RGBA'),tuple(lo))


# All lines use the same records as the native walking inspections. No
# interpolation across a court, through a room or down to the undercroft.
WALK = '#acf0b2'
MAIN = ('FirstHillToSea','EasternProcession','KitchenDescent',
        'GoldTerrace','GoldNorthern','GoldEastern')
LANES = ('DaphneGate','GroveDaphneSigma','LowerLink','KitchenStores','KitchenDelivery',
         'KitchenReception','MagnauraBackLane','EasternGalleries','WaterGarden',
         'EastPergola','FruitWalk','FountainWay','EastCouriers',
         'SlopeHoney','SlopeFlowers','SlopeUpper','SlopeThyme','SlopeLaurel',
         'EastHerbRow','EastStudio','EastLoaves','EastWreaths',
         'ToGardenWell','GardenWatch','SilkMarket','PharosToSea','PalaceQuay')


def harbour():
    """Flood only the shore lowered by the two campaign terrain meshes."""
    from district_land import ground_z
    x,y = np.meshgrid(np.arange(-175.,487.),np.arange(450.,872.))
    z = ground_z(x,y)
    points = np.column_stack((x.ravel(),y.ravel(),z.ravel()))
    # Same positions and cut as campaign_mesh, with one-metre sampling.
    sea.cutback({'pos':points})
    wet = (points[:,2].reshape(z.shape)<=sea.SEA) & (z>sea.SEA-.6)
    # The extension underlaps the mean waterline of the full city so the
    # old coastline stroke cannot run across the inner face of the moles.
    wet = cv2.dilate(wet.astype('uint8'),np.ones((3,3),'uint8'))
    contours,_ = cv2.findContours(wet,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    return [cv2.approxPolyDP(c,.64,True)[:,0,:]+[-175.,450.]
            for c in contours if cv2.contourArea(c)>4.]


def trees(world):
    """Scale the larger planted crowns from their individual actor bounds."""
    kinds = ('FH_WestGardenCypress','FH_WestGardenFig','FH_WestGardenCanopy',
             'FH_EastGarden_FruitTree','FH_EastGarden_Myrtle','FH_EastGarden_Laurel')
    for name,x,y,_,_,size,*_ in world['actors']:
        if name.startswith(kinds):
            lo,hi = world['meshes'][name]['bbox']
            radius = .41*size*(hi[0]-lo[0])
            yield x,y,radius,name.startswith('FH_EastGarden')


def survey(world, folder, report, lots):
    def trail(key):
        stops = guide.route(key)
        positions = [p[1:4] for p in stops]
        measured = round(sum(dist(a,b) for a,b in zip(positions,positions[1:])),2)
        proof = report['eastRoutes'][key]
        if (len(stops),measured) != (proof['count'],proof['metres']) or any(s[7] for s in stops[1:]):
            raise ValueError('Stale or discontinuous palace guide walk '+key)
        return positions
    return dict(stamp=footprint(world,folder),water=harbour(),trees=list(trees(world)),
                houses=[p['lot'] for p in lots['plots'] if p['opening'] in ('room','counter')],
                lanes=[trail(key) for key in LANES],walk=[trail(key) for key in MAIN])


# The connecting wall and the birth chamber are small at this scale. Print
# their measured profiles to keep the two gate openings distinct from roofing.
WALL_Y = 525.38
GATES = ((8.,5.70),(90.,5.70))
PORPHYRA = (32.30,694.10)


def wall():
    start = -21.62
    for x,width in GATES:
        yield [(start,WALL_Y),(x-width/2,WALL_Y)]
        start = x+width/2
    yield [(start,WALL_Y),(118.62,WALL_Y)]


def chamber():
    a = radians(-32.5)
    c,s = cos(a)*5.42,sin(a)*5.42
    x,y = PORPHYRA
    return [(x+i*c-j*s,y+i*s+j*c) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]


def ground(g, data, at, poly, scale):
    # The full city's shoreline predates the local cut for this basin. Restore
    # water below the apron and moles in the same rotated frame as their mesh.
    for patch in data['water']:
        poly(patch,'#132f37')
    paint(g,at,data['stamp'])
    for x,y,r,fruit in data['trees']:
        g.disk(*at(x,y),max(.8,r*scale),'#8ba761' if fruit else '#597b4f','#304f3d',.59)
    poly(chamber(),'#d58e78','#6a4c43')
    for lot in data['houses']:
        poly(lot,'#b29a74','#595d4f')


def routes(data,line,local):
    for part in wall():
        line(part,'#544e3d',2.84)
        line(part,'#efdab3',1.52)
    for p in data['lanes']:
        line(p,'#d1be8f',1.51 if local else 1.87)
    # Print all casings first so that turns and shared junctions stay open.
    for p in data['walk']:
        line(p,'#213e39',2.56 if local else 5.04)
    for p in data['walk']:
        line(p,WALK,1.42 if local else 3.1)


def labels(g, pt, project, palace):
    """Static leaders use smaller diamond tips, never the round travel keys."""
    from places import SITES
    courts = next(bounds[:2] for name,bounds,*_ in SITES if name=='Palace')
    east = palace['east']
    gate = (GATES[0][0],WALL_Y)
    captions = (
        (courts, 880,573, 'Palace courts','Pátios do palácio'),
        (palace['augusteus']['centre'], 880,663, 'Daphne','Dafne'),
        (east['peristyle']['exposed'], 880,710, 'Mosaic court','Pátio do mosaico'),
        (gate, 880,757, 'Lower gate','Porta inferior'),
        (east['gold']['centres'][0], 880,804, 'Chrysotriklinos','Salão Dourado'),
        (east['magnaura']['hall'], 1460,738, 'Magnaura','Magnaura'),
        # Keep the orchard marker fixed. Leave room before the fast travel cards.
        (east['orchards']['fruit'][1], 1368 if pt else 1412,798, 'Palace Complex','Complexo Palaciano'),
        (east['nea']['centre'], 1388,857, 'Nea Ekklesia','Nea Ekklesia'),
        (east['gold']['centres'][1], 1366,915, 'Pharos chapel','Capela do Farol'),
        (PORPHYRA, 1314,974, 'Porphyra','Pórfira'),
        (sea.world(0.,11.), 1262,1032, 'Boukoleon harbour','Porto de Bucoleão'),
    )
    for spot,u,v,en,br in captions:
        x,y = project(*spot)
        anchor = 'lm' if u>x else 'rm'
        text = br if pt else en
        # The elbow threads between the Mese bakery and silk workshop
        # hit circles. The leader must not run through either travel key.
        bend = [(1263,621),(1156,621)] if spot==courts else []
        tip = (x-6,y-1.7) if spot==gate else (x,y)
        leader = [tip,*bend,(u-9 if u>x else u+9,v)]
        g.line(leader,guide.INK,2.45)
        g.line(leader,'#bec9ad',1.35)
        if spot==gate:
            # Keep the green passage visible through the open diamond.
            ring = [(x-6,y),(x,y-6),(x+6,y),(x,y+6),(x-6,y)]
            g.line(ring,guide.INK,2.7)
            g.line(ring,guide.LIGHT,1.35)
        else:
            g.poly([(x,y-5.),(x+5.,y),(x,y+5.),(x-5.,y)],guide.LIGHT,guide.INK,1.25)
        for dx,dy in ((2,2),(-1,1),(1,-1)):
            g.text(text,u+dx,v+dy,26,guide.INK,weight=645,anchor=anchor)
        width = g.text(text,u,v,26,guide.IVORY,weight=620,anchor=anchor)
        assert (u+width<1609 if u>x else u-width>659),(text,width)
