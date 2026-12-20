"""Render a lighting proof from the original First Hill material functions.

A single oblique light and broad sky illuminate sample planes in texture
space. This makes changes to relief easy to inspect independently of Unreal
streaming, weather, exposure, vertex painting and the shape of a particular
building. No saved texture files are read or edited.
"""
import cv2
import numpy as np
from PIL import Image

import guide
from house_surfaces import craft, LACQUER, PAN_COLOUR, RECIPES, STONE_TINT
from stonework import OUT


def render(maps,w,h,span,origin=(.0,.0),tint=(1.,1.,1.)):
    """Evaluate the three source channels at a common physical scale."""
    colour,normal,mask,size=maps
    uy,ux=(np.indices((h,w),dtype='f')+.5)
    u=ux/w*span/size[0]+origin[0]
    v=uy/w*span/size[1]+origin[1]
    def lookup(field):
        a=cv2.remap(field,u*field.shape[1]-.5,v*field.shape[0]-.5,
                    cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
        return a.astype('f')/255.
    N=lookup(normal)*2.-1.
    N/=np.linalg.norm(N,axis=2)[...,None]
    ao,r,metal=cv2.split(lookup(mask))
    albedo=np.power(lookup(colour),2.2)*np.array(tint,dtype='f')
    light=np.array([-.71,-.55,.43],dtype='f')
    light/=np.linalg.norm(light)
    half=light+(0.,0.,1.)
    half/=np.linalg.norm(half)
    nl=np.maximum(N@light,.0)
    nh=np.clip(N@half,.0,1.)
    rough=r**4
    specular=rough/(np.pi*(nh*nh*(rough-1.)+1.)**2)
    sky=np.array([.41,.445,.516],dtype='f')
    sun=np.array([1.39,1.27,1.11],dtype='f')
    diffuse=ao[...,None]*sky+sun*nl[...,None]
    glossy=(.036 if not metal.any() else .036+.46*metal)*specular*nl
    rgb=albedo*diffuse*(1.-.8*metal[...,None])+glossy[...,None]*sun
    return np.rint(255.*np.clip(rgb,0.,1.)**(1./2.2)).astype('u1')


def sheet():
    names={'Porters':('Porters’ Courts','A double wave and pearl'),
           'Dyers':('Dyers’ Steps','Indigo and madder lozenges'),
           'Cypress':('Cypress Close','Pairs of leaves on a stem'),
           'Market':('Upper market','Roundels and rosettes'),
           'Mese':('The Mese','A stepped two-tone braid')}
    W,H=1760,1720
    page=guide.Canvas(W,H,'#10262e')
    edge=60
    ink='#f4eedf'
    brass='#e2b575'
    stone='#b2c4c4'
    def label(t,x,y,w=0):
        page.text(t.upper(),x,y,17,brass,weight=620,tracking=2.5,
                  anchor='rm' if w else 'lm')
    def tile(x,y,w,h,*args,**kwargs):
        frame=render(args[0],w*guide.S,h*guide.S,*args[1:],**kwargs)
        page.img.paste(Image.fromarray(frame),guide.XY(x,y))
    label('Constantinople   /   1150',edge,48)
    label('First Hill    ·    Material studies',W-edge,48,1)
    page.line([(edge,76),(W-edge,76)],'#607376',1)
    page.text('Limewash and the crafts of First Hill',edge,134,65,ink,'title',600)
    page.text('Five local patterns',edge,206,29,ink,weight=615)
    page.text('Painted borders appear on selected houses. The cloth below shows the dye on a shop awning.',
              edge+252,207,23,stone,weight=420)
    fabric=craft.make('Valance',1024)
    for i,(key,(name,desc)) in enumerate(names.items()):
        x=edge+332*i
        wall=craft.make(key,RECIPES[key])
        tile(x,244,312,288,wall,3.23,(.102,.012))
        j=(0,0,1,0,0)[i]
        dye=.091+.865*np.asarray(LACQUER[key][j])
        tile(x,536,312,65,fabric,1.75,(.0,.67),tint=dye)
        page.text(name,x,637,32,ink,'title',650)
        page.text(desc,x,674,20,stone,weight=410)
    page.line([(edge,716),(W-edge,716)],'#607376',1)
    label('At the threshold',edge,758)
    label('The same light on each sample',W-edge,758,1)
    samples=(('Door',248,1.36,(.0,.0),(.78,.52,.32),'Incised timber','Worn grip and nail heads'),
             ('Screen',304,1.98,(.0,.0),(.89,.84,.74),'Recessed screens','Lattice, linen and slats'),
             ('Shutters',510,1.69,(.038,.135),LACQUER['Porters'][0],
              'Painted shutters','Knots, split boards and worn paint'),
             ('Kiln',518,2.41,(.011,.023),PAN_COLOUR['RosePans'],
              'Fired clay','Raised covers over water channels'))
    x=edge
    for key,width,span,origin,tint,name,caption in samples:
        sample=craft.make(key,RECIPES[key])
        tile(x,797,width,374,sample,span,origin,tint)
        page.text(name,x,1206,30,ink,'title',615)
        page.text(caption,x,1242,20,stone,weight=420)
        x+=width+20
    assert x==W-edge+20
    page.line([(edge,1284),(W-edge,1284)],'#607376',1)
    label('Stone at street level',edge,1326)
    label('Each sample spans 2.40 metres',W-edge,1326,1)
    bases=(('Bond','Dyers','Brick and stone','Paired levelling courses over lime mortar'),
           ('Rake','Porters','Reused stone','Patches of old lime and damp joints'),
           ('Ashlar','Mese','Dressed limestone','Chisel marks and lime repairs'))
    for j,(key,ward,name,caption) in enumerate(bases):
        x=edge+553*j
        sample=craft.make(key,RECIPES[key])
        tile(x,1364,534,215,sample,2.40,(.072,.32),STONE_TINT[ward])
        page.text(name,x,1616,30,ink,'title',615)
        page.text(caption,x,1653,20,stone,weight=420)
    folder=OUT/'Campaign'
    folder.mkdir(parents=True,exist_ok=True)
    page.img.convert('RGB').resize((W,H),Image.Resampling.LANCZOS).save(folder/'HouseProof.png')
    print(folder/'HouseProof.png')


if __name__=='__main__':
    sheet()
