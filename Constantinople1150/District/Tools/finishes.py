"""Material recipes. PBR scans are CC0, sources recorded per swatch in
Art/PublicDomain. Original carved details and mineral variation use metric UVs.
"""
from transfer import *
import cv2
cv2.setNumThreads(2)
def noise(n,cells,rng):
    g=rng.standard_normal((cells,cells),dtype='f')
    return cv2.resize(np.pad(g,1,'wrap'),(n+2*(n//cells),n+2*(n//cells)),interpolation=cv2.INTER_CUBIC)[n//cells:n//cells+n,n//cells:n//cells+n]
def basis(n,rng):
    return sum(scale*noise(n,2**j,rng) for j,scale in [(2,.54),(3,.45),(5,.32),(7,.255),(8,.23)])+.24*rng.standard_normal((n,n),dtype='f')
def norm(height,factor):
    dx=.5*(np.roll(height,1,axis=1)-np.roll(height,-1,axis=1))*factor
    dy=.5*(np.roll(height,1,axis=0)-np.roll(height,-1,axis=0))*factor
    xyz=np.dstack([dx,dy,np.ones_like(dx)])
    return np.clip(127.5+xyz*(127.5/np.sqrt(np.sum(xyz*xyz,axis=2))[:,:,None]),0,255).astype('u1')
def maps(name,rough=.74,metal=0.,repeat=(1.,1.),tint=0xffffff,**kw):
    return finish(name,tint,rough,metal,repeat,colorMap=name+'_C',normalMap=name+'_N',armMap=name+'_M',**kw)
def scanned(name,source,repeat=None,tint=0xffffff,rough=.82,shrink=None,neutral=None,**kw):
    sub=ART/'PublicDomain'/source
    record=json.loads((sub/'source.json').read_text())
    if repeat is None:repeat=tuple(round(a*.001,3) for a in record['dimensionsMM'])
    for slot,field in (('C','Diffuse'),('N','nor_dx'),('M','arm')):
        dest=TEXTURES/(name+'_'+slot+'.png')
        if dest.exists():continue
        path=next(sub.glob('*_'+field+'_*.*'))
        im=cv2.imread(str(path),cv2.IMREAD_COLOR)
        if shrink and im.shape[0]>shrink:im=cv2.resize(im,(shrink,shrink),interpolation=cv2.INTER_AREA)
        if slot=='C' and neutral:
            gray=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
            im=np.clip((gray.astype('f')-gray.mean())*neutral[1]+neutral[0],8,245).astype('u1')
            im=cv2.cvtColor(im,cv2.COLOR_GRAY2BGR)
        elif slot=='N':
            # Remove a scan-wide directional bias so repeated brickwork takes
            # light evenly from either side of the lane.
            for k in (1,2):
                m=im[:,:,k].mean()
                if abs(m-127.5)>5:im[:,:,k]=np.clip(im[:,:,k].astype('f')+127.5-m,0,255).astype('u1')
        elif slot=='M':
            im[:,:,0]=0
        writeimage(dest,cv2.cvtColor(im,cv2.COLOR_BGR2RGB))
    return maps(name,rough,1.,repeat,tint,**kw)
def clone(name,material,color=0xffffff,rough=None,metal=None,**kw):
    d=surfaces[material].copy()
    d['color']=list(linear(color)) if isinstance(color,int) else list(color)
    if rough!=None:d['rough']=rough
    if metal!=None:d['metal']=metal
    d.update(kw);surfaces[name]=d
def procedural(name,n,tone,kind='rock',repeat=(2.,2.),gloss=.67,metal=0.,strength=.25,amp=13):
    if not (TEXTURES/(name+'_M.png')).exists():
        rng=np.random.default_rng(seedfor(name))
        colors=np.array([(tone>>i)&255 for i in (16,8,0)],'f')
        grain=basis(n,rng)
        pore=rng.standard_normal((n,n),dtype='f')
        y,x=np.mgrid[0:n,0:n].astype('f')/n
        if kind=='metal':
            patina=np.clip(.52*noise(n,4,rng)+.44*noise(n,8,rng)+.33*grain+.34*pore,0,1)**2
            base=colors[None,None,:]*(1+.06*grain[:,:,None]) + (amp*.38*pore)[:,:,None]
            rub=.11*np.cos(x*16*pi)
            if name=='Bronze':
                base=base*(1-patina[:,:,None]*.66)+patina[:,:,None]*np.array([19,62,57],'f')
            rough=gloss+grain*.11+patina*.21+rub
            height=.15*pore+.6*grain
            spec=metal*(1-.53*patina)
        else:
            if kind=='ceramic':
                grain=.54*grain+.18*np.sin(89*y*pi+2*noise(n,2,rng))
                pore=pore*.36
            if kind=='oak':
                u=x+.022*noise(n,4,rng)+.012*noise(n,8,rng)
                ring=np.sin(39*pi*u+.89*grain)
                grain=.59*grain+np.maximum(.51,ring)*1.73
            base=colors[None,None,:]+(amp*grain)[:,:,None]
            rough=gloss+grain*.075+.071*pore
            spec=np.full((n,n),metal,dtype='f')
            height=.19*grain+.34*pore+.46*np.minimum(0.,grain-1.)
            if kind=='rock':
                cracks=np.minimum(0.,noise(n,64,rng)+pore*.41-1.31)
                grit=np.clip(-cracks-2.13,0,.98)
                base*=1.-.24*grit[:,:,None]
                height-=.84*grit
        packed=np.dstack([.975+.025*height,rough,spec])*255.
        writeimage(TEXTURES/(name+'_C.png'),base)
        writeimage(TEXTURES/(name+'_N.png'),norm(height,strength))
        writeimage(TEXTURES/(name+'_M.png'),packed)
    return maps(name,1.,1.,repeat)
def marble(name,source,repeat):
    periodic={'Proconnesian':'ProconnesianCool','Pavonazzetto':'PavonazzettoVeined','Porphyry':'PorphyrySpeckled',
              'RedMarble':'IasianRedTile','Verde':'VerdeAnticoTile','Giallo':'GialloAnticoTile',
              'Cipollino':'CipollinoVerdeTile','Alabaster':'OnyxAlabasterTile','Black':'BosporusBlackTile'}
    if name in periodic:
        # These slabs already tile. Keep their natural grain at 2.73 m.
        q=periodic[name]
        for key,suffix in [('BaseColor','_C'),('Normal','_N'),('ORM','_M')]:
            inject(q+suffix,SHARED/'Marbles2'/(q+'_'+key+'.png'),key=='Normal',key=='Normal')
        return finish(name,0xffffff,1.08,1.,(2.73,2.73),colorMap=q+'_C',normalMap=q+'_N',armMap=q+'_M')
    if not (TEXTURES/(name+'_M.png')).exists():
        src=SHARED/'Veins'/(source+'.jpg')
        im=cv2.cvtColor(cv2.imread(str(src)),cv2.COLOR_BGR2RGB)
        # Mirror extensions preserve veins across both seams. Each cut uses
        # its own UV origin and rotation to keep reused stock from repeating.
        im=np.vstack([im,im[::-1]])
        im=np.hstack([im,im[:,::-1]])
        n=1024
        im=cv2.resize(im,(n,n),interpolation=cv2.INTER_AREA)
        rng=np.random.default_rng(seedfor(name))
        g=basis(n,rng)
        p=rng.standard_normal((n,n),dtype='f')
        b=im.astype('f')+(2.76*p)[:,:,None]
        f=cv2.cvtColor(im,cv2.COLOR_RGB2GRAY).astype('f')/255
        rough=.37+g*.083+p*.04+.13*(.5-f)
        height=.42*f+.08*p+.12*g
        writeimage(TEXTURES/(name+'_C.png'),b)
        writeimage(TEXTURES/(name+'_N.png'),norm(height,.27))
        writeimage(TEXTURES/(name+'_M.png'),np.dstack((.971+.027*height,rough,0.*p))*255.)
    return maps(name,1.,1.,repeat)
def external():
    import fabric
    fabric.build()
    def patch(name,base,extent,tint=0xffffff):
        # Keep the placement names stable throughout the script library.
        s=finish(name,tint,1.,1.,(extent,extent),colorMap=base+'_C',
            normalMap=base+'_N',armMap=base+'_M',weathered=True)
        return s
    # The two values for repeats are metres per full tile.
    patch('OldBrick','WallPlateD',4.52,[.91,.919,.91])
    patch('RedBrick','WallPlateE',4.184,[.9,.9,.91])
    patch('FiredPatch','WallPlateE',4.184,[.752,.736,.743])
    scanned('Blocks','medieval_blocks_05',(2.3,2.3),rough=.86)
    scanned('Rubble','plaster_stone_wall_02',(2.18,2.18),rough=.87)
    scanned('Battered','rough_plaster_brick_04',(2.68,2.68),rough=.9)
    scanned('Ochre','clay_plaster',(1.86,1.99),rough=.93,neutral=(189,.94),weathered=True)
    scanned('Lime','worn_cracked_plaster',(1.34,1.34),rough=.9,neutral=(200,.63),weathered=True)
    patch('Flaking','ChalkRender',5.782,0xeeeae2)
    scanned('Tiles','clay_roof_tiles_02',(2.78,2.78),rough=.83)
    scanned('Wood','rough_wood',(.48,1.81),rough=1.)
    scanned('Panel','old_planks_02',(1.8,2.3),rough=1.)
    scanned('Linen','rough_linen',(.42,.42),rough=1.,neutral=(223,.91),both=True)
    scanned('Setts','cobblestone_floor_05',(2.67,2.67),rough=.86)
    scanned('Shady','mossy_cobblestone',(2.44,2.44),rough=.89)
    scanned('Flags','monastery_stone_floor',(2.34,2.34),rough=.83)
    scanned('Steps','stone_pathway',(2.31,2.31),rough=.89)
    scanned('Road','stone_pavers',(2.98,2.98),rough=.93,neutral=(151,1.08))
    clone('Causeway','Road',[1.09,1.028,.94],rough=.811)
    scanned('Dust','dirt_floor',(2.54,2.54),rough=.85)
    scanned('Gravel','sandy_gravel_02',(2.61,2.61),rough=.97)
    # Modulate the tinted grains in linear space.
    clone('RedLime','Lime',0xdf9872)
    clone('HoneyLime','Lime',0xf1cd8e)
    clone('Milk','Lime',0xfff8e3)
    clone('Wheat','Ochre',0xefca93)
    clone('DryRose','Flaking',0xd99069)
    clone('Ash','Flaking',0xf6ecda)
    clone('Ivory','Ochre',0xfff5dc)
    clone('Smoke','Flaking',0x928376)
    clone('PaleBrick','OldBrick',[1.086,1.151,1.186])
    clone('LimePatch','Flaking',[.692,.553,.435])
    clone('LimeChips','Flaking',[.753,.696,.61])
    clone('LeadStone','Blocks',[.878,1.,1.16],weathered=True)
    clone('PaleFlags','Flags',[1.52,1.57,1.58])
    clone('FloorBoard','Panel',[1.19,.97,.79])
    clone('OldDoor','Panel',0xc1a37d)
    clone('Shutter','Panel',[.38,.55,.48])
    clone('Cedar','Wood',[1.49,.95,.73])
    clone('Pine','Wood',[1.82,1.3,.92])
    clone('Char','Wood',0x8c7971)
    clone('TileShade','Tiles',0xc6c8c2)
    clone('Cinnabar','Linen',0xb54b38)
    clone('Lapis','Linen',0x4c6378)
    clone('Saffron','Linen',0xd8a254)
    clone('Ivy','Linen',0x526850)
    clone('Mulberry','Linen',0x813644)
    clone('Flax','Linen',0xf9dfb3)
    clone('MilkCloth','Linen',0xfff7da)
    clone('Walnut','Linen',0x936344)
    clone('Turquoise','Linen',0x509598)
    clone('Indigo','Linen',0x353954)
    procedural('Limestone',1024,0xcabda3,repeat=(1.53,1.53),gloss=.65,strength=.38,amp=17)
    procedural('MarbleCut',1024,0xd4d1c5,repeat=(1.2,1.2),gloss=.4,strength=.14,amp=9)
    procedural('Mortar',512,0xa38c72,repeat=(.62,.62),gloss=.87,strength=.62,amp=15)
    procedural('Lead',512,0x756f65,'metal',(.83,.83),.58,.77,.28)
    procedural('Bronze',512,0x92663d,'metal',(.73,.73),.42,.92,.37)
    procedural('Iron',512,0x4f453b,'metal',(.45,.45),.44,.88,.37,20)
    procedural('Gilt',512,0xe4b14c,'metal',(.7,.7),.265,.94,.11)
    procedural('Pottery',512,0xb3603d,'ceramic',(.63,.72),.63,0,.21,21)
    procedural('Glaze',512,0x558575,'ceramic',(.59,.56),.21,0,.145,23)
    clone('Amphora','Pottery',[1.1,1.44,1.58])
    clone('Blackware','Pottery',[.16,.24,.32])
    clone('RoofClay','Pottery',[1.,.8,.56])
    clone('Umber','Limestone',0xaa805c)
    clone('Cream','Limestone',0xfff7e7)
    clone('BlueGrey','Limestone',0xb7cae3)
    clone('Bedrock','Limestone',0xafac9a)
    clone('Pewter','Gilt',[.69,1.21,4.57])
    for name,src in [('Proconnesian','proconnesian'),('Chalk','white_marble'),('Porphyry','imperial_porphyry_2'),('Verde','verde_antico'),('Giallo','giallo_antico_2'),('Pavonazzetto','pavonazzetto'),('Black','bosporus_black_2'),('RedMarble','iasian_red_2')]:
        marble(name,src,(2.73,2.73))
    finish('Dark',0x17130f,.92,both=True)
    finish('Glass',0x433e2f,.19,.22,both=True)
    finish('Water',0x497b7e,.16,.32,both=True)
    finish('Flame',0xffac48,.21,glow=[6.55,2.76,.59],both=True)
if __name__=='__main__':
    external();emit(OUT/'Finishes.json',surfaces)
    print(len(surfaces),'finishes')
