"""Render offline material studies from the original Mangana generators."""
import argparse

import cv2
import numpy as np
from PIL import Image

import guide
import mangana_finishes as art
from stonework import OUT


FOLDER=OUT/'Campaign'
INK='#f5eddd'
MUTED='#b4c3c1'
GOLD='#dcae70'


def _heading(w,h,title,category):
    page=guide.Canvas(w,h,'#12282e')
    page.text('MANGANA    /    1150',54,44,18,GOLD,weight=620,tracking=2.4)
    page.text(category, w-54,44,18,GOLD,weight=620,anchor='rm',tracking=2.4)
    page.line([(54,77),(w-54,77)],'#5b6f6f',1)
    page.text(title,54,132,62,INK,'title',610)
    return page


def _plane(page,maps,x,y,width,height,span,u0=0.,v0=0.,reflect=False):
    """A raking key and a cool sky. Mirror the gilt studs with the leaf."""
    colour,normal,mask,(mu,mv)=maps
    n=colour.shape[0]
    w,h=guide.XY(width,height)
    light=np.array([-.70,-.49,.52],dtype='f')
    light/=np.linalg.norm(light)
    half=light+np.array([0.,0.,1.],dtype='f')
    half/=np.linalg.norm(half)
    sky=np.array([.34,.381,.44],dtype='f')
    sun=np.array([1.23,1.15,1.05],dtype='f')
    for start in range(0,h,48):
        size=min(48,h-start)
        v,u=(np.indices((size,w),dtype='f')+.5)/w
        u=u*span/mu+u0
        v=(v+start/w)*span/mv+v0
        if reflect:
            u=1.-u
        def sample(a):
            q=cv2.remap(a,u*n-.5,v*n-.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
            return q.astype('f')/255.
        albedo=sample(colour)**2.2
        N=sample(normal)*2.-1.
        if reflect:
            N[:,:,0]*=-1.
        N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),.2)
        ao,rough,metal=cv2.split(sample(mask))
        nl=np.maximum(N@light,.0)
        nh=np.clip(N@half,.0,1.)
        # Broad specular from the sky on the polished metal. Diffuse
        # reflection on stone retains its own porosity and roughness.
        alpha=rough**4
        D=alpha/(np.pi*(nh*nh*(alpha-1.)+1.)**2)
        refl=.038+(albedo-.038)*metal[...,None]
        diffuse=(ao[...,None]*sky+nl[...,None]*sun)*albedo*(1.-metal[...,None])
        glossy=(.32*D*nl)[...,None]*sun*refl
        ambient=albedo*(.84-.28*rough+.37*nl)[...,None]*metal[...,None]*ao[...,None]
        colour_lit=np.clip(diffuse+glossy+ambient,0.,1.)**(1./2.2)
        pixels=np.rint(colour_lit*255.).astype('u1')
        page.img.paste(Image.fromarray(pixels),guide.XY(x,y+start/guide.S))


def _save(page,name):
    FOLDER.mkdir(exist_ok=True,parents=True)
    width,height=page.img.size
    p=FOLDER/(name+'.png')
    page.img.resize((width//guide.S,height//guide.S),Image.Resampling.LANCZOS).convert('RGB').save(p)
    print(p,flush=True)


def terraces():
    page=_heading(1500,1376,'The terraces of St George','SURFACE STUDY    /    01')
    samples=(
        ('FG_Cloister',2.46,.046,.339,'Monastery exterior','Pale limestone and five thin courses of brick'),
        ('FG_Brick',1.48,.053,.373,'Vault brick','Rose clay and crushed brick in lime'),
        ('FG_Paving',2.17,.022,.107,'Terrace paving','Clipped flags, coloured inserts and moss'),
        ('FG_Wash',2.93,.171,.173,'Neighbouring houses','Cool limewash over an older buff coat'),
        ('FG_Cistern',2.28,.065,.523,'Cistern render','Salt deposits along the receding waterline'),
        ('FG_Marble',1.80,.0,.17,'Wall revetment','Blue-grey seams and pale calcite veins'),
    )
    for i,(key,span,u,v,title,caption) in enumerate(samples):
        x=54+(i%2)*708
        y=197+(i//2)*388
        _plane(page,art.make(key),x,y,684,274,span,u,v)
        page.text(title,x,y+308,31,INK,'title',630)
        page.text(caption,x,y+343,21,MUTED,weight=410)
    _save(page,'ManganaWalls')


def inlay():
    page=_heading(1600,1184,'Green stone and chased bronze','SURFACE STUDY    /    02')
    _plane(page,art.make('FG_Sectile'),54,197,810,810,2.40)
    gate=art.make('FG_Portal')
    _plane(page,gate,892,197,324,810,1.20)
    _plane(page,gate,1222,197,324,810,1.20,reflect=True)
    page.text('Opus sectile',54,1055,37,INK,'title',610)
    page.text('Eight green leaves in a 2.40 m pavement panel',54,1096,23,MUTED,weight=410)
    page.text('The bronze doors',892,1055,37,INK,'title',610)
    page.text('One 1.20 × 3.00 m leaf reflected across the opening',892,1096,23,MUTED,weight=410)
    _save(page,'ManganaInlay')


def sheets():
    cv2.setNumThreads(1)
    terraces()
    inlay()


def detail():
    """Check the relief and the pull mount without running an Unreal bake."""
    cv2.setNumThreads(1)
    page=_heading(1500,1324,'Bronze and marble at close range','SURFACE STUDY    /    03')
    samples=(
        ('FG_Portal',.61,1.-art.PULL[0],.14,'Rosette','Raised petals and fine silver-coloured wire'),
        ('FG_Portal',.61,*art.PULL,'Pull mount','Polished crests on a darkened field'),
        ('FG_Marble',.96,.46,.215,'Marble','Folds in the blue-grey bedding and calcite seams'),
        ('FG_Sectile',1.22,.42,.415,'Green stone','Cut inlays and fine joins around the central wheel'),
    )
    current=None
    maps=None
    for i,(key,span,u,v,title,caption) in enumerate(samples):
        if key!=current:
            del maps
            maps=art.make(key)
            current=key
        x,y=54+(i%2)*708,197+(i//2)*549
        w,h=684,440
        mu,mv=maps[-1]
        _plane(page,maps,x,y,w,h,span,u-.5*span/mu,v-.5*span*h/w/mv)
        page.text(title,x,y+h+35,31,INK,'title',620)
        page.text(caption,x,y+h+71,21,MUTED,weight=410)
    _save(page,'ManganaDetail')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--detail',action='store_true',help='Render only the close-up plate')
    if parser.parse_args().detail:
        detail()
    else:
        sheets()
