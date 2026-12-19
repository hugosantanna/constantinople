"""Metric PBR masonry, lime and wall discolouration. Grounded in the brick
sizes and mortar samples at Hagia Sophia. See Docs/HISTORICAL_SOURCES.md.
Texture generation only. No survey, photograph or render baked into the maps.
"""
from transfer import writeimage,TEXTURES,np,seedfor
import cv2
cv2.setNumThreads(2)
def field(rng,n,y,x=None):
    if x is None:x=y
    grid=rng.standard_normal((y,x),dtype='f')
    # Sample on the torus, including the subpixel margin on the last cell.
    step=(np.arange(n,dtype='f')+.5)/n
    return cv2.remap(grid,np.broadcast_to(step*x,(n,n)),np.broadcast_to(step[:,None]*y,(n,n)),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
def sat(x):
    return np.clip(x,0.,1.)
def soft(x):
    v=sat(x)
    return v*v*(3.-2.*v)
def normal(height):
    # Height measured in texels. V runs downward in both the bitmap and DX.
    x=(np.roll(height,1,1)-np.roll(height,-1,1))*.5
    y=(np.roll(height,1,0)-np.roll(height,-1,0))*.5
    d=127.48/np.sqrt(1.+x*x+y*y)
    return np.dstack([127.5+x*d,127.5+y*d,127.5+d])
def export(name,colour,height,ao,rough):
    writeimage(TEXTURES/(name+'_C.png'),colour)
    writeimage(TEXTURES/(name+'_N.png'),normal(height))
    writeimage(TEXTURES/(name+'_M.png'),np.dstack([sat(ao)*255.,sat(rough)*255.,np.zeros_like(ao)]))
def kiln(name,n,wall,rows,columns,older):
    rng=np.random.default_rng(seedfor(name))
    f=lambda a,b=None:field(rng,n,a,b)
    # Survey-range plate bricks interleaved with crushed-tile lime mortar.
    # The vertical perpend widths and course alignment are reconstruction.
    index=np.arange(n,dtype='f')+.5
    x=index[None,:];y=index[:,None]
    noise=lambda:rng.standard_normal((n,n),dtype='f')
    grit=noise()
    sand=f(717)
    coarseness=f(173)
    pores=soft((grit*.64+sand*.72+coarseness*.31-1.43)*1.54)
    pock=soft((f(305)+grit*.32-1.78)*1.11)
    body=f(13)*.44+f(47)*.33+f(129)*.23+f(471)*.22
    # Rows wander by a few millimetres. Individual bricks have worn corners,
    # inclusions, small offsets, cambers and crushed ends.
    xx=x+f(19)*1.48+f(115)*.68+.47*coarseness+.36*sand+.15*grit
    yy=y+f(7,4)*2.13+f(22,14)*1.01+f(64,46)*.51+coarseness*.33+sand*.29+grit*.12
    rowstep=n/rows;pix=n/wall
    dy=np.full_like(body,np.nan);dx=np.empty_like(body)
    clay=np.empty_like(body);fire=np.empty_like(body);skew=np.empty_like(body)
    # Process each row in a narrow band, wrapping across the repeat.
    for j in range(rows):
        iy=np.arange(int((j-.35)*rowstep),int((j+1.36)*rowstep)+1)
        ind=iy%n
        line=yy[ind]+(iy-ind).astype('f')[:,None]
        mask=(line>=j*rowstep)&(line<(j+1)*rowstep)
        ctr=(j+.5)*rowstep
        count=columns+rng.choice([-1,-1,0,0,0,1,2])
        br=rng.uniform(.816,1.212,count)
        if rng.random()<.72:
            k=rng.integers(count);br[k]*=.58
        edge=np.r_[0.,br.cumsum()*n/br.sum()].astype('f')
        v=(xx[ind]+(j%2*.5+rng.uniform(-.16,.16))*n/count)%n
        which=np.searchsorted(edge[1:],v).clip(0,count-1)
        pick=lambda a,b:rng.uniform(a,b,count).astype('f')[which]
        scale=edge[which+1]-edge[which]
        t=v-edge[which]
        h=pick(.0184,.0261)*pix
        ydev=line-ctr+pick(-1.54,1.54)+pick(-2.08,2.08)*(t/scale-.5)
        sl=ind[np.where(mask)[0]],np.where(mask)[1]
        dx[sl]=(np.minimum(t,scale-t)-pick(.004,.0107)*pix)[mask]
        dy[sl]=(h-np.abs(ydev))[mask]
        clay[sl]=pick(-1.,1.)[mask]
        fire[sl]=pick(-1.,1.)[mask]
        skew[sl]=(pick(-.79,.75)+pick(-1.,1.)*(t/scale-.5))[mask]
    assert np.isfinite(dy).all()
    corner=3.34+soft(coarseness-.04)*1.39
    a=dx-corner;b=dy-corner
    margin=np.maximum(0.,np.minimum(a,b))+corner-np.hypot(np.minimum(a,0.),np.minimum(b,0.))
    bruise=soft((f(73)+.36*f(211)+.14*grit-.88)*.84)
    margin-=bruise*2.96
    edge=soft((margin+1.08)*.56)
    roll=soft((margin+2.)/6.)
    bloom=soft((f(8)*.51+f(36)*.27+coarseness*.16+body*.33+sand*.08-.58)*1.25)
    brick=np.asarray([148,88,62] if older else [155,79,53],dtype="f")+np.dstack((clay*24.+fire*8.,clay*21.+fire*14.,clay*15.+fire*13.))
    mortar=np.asarray([177.,148.,124.] if older else [162.,129.,108.],dtype='f')
    clasts=soft((sand*.61+grit*.71+f(461)*.26-1.16)*1.62)
    # Light lime fines and ceramic grog in deep beds. Avoid a black outline.
    stain=9.4*body+6.*f(19)+6.3*grit+3.8*sand
    bed=mortar+((stain+.5*coarseness*9.+clasts*30.-pores*27.-pock*43.)[:,:,None])
    grog=soft((coarseness*.86+grit*.23+sand*.59-1.55)*1.7)
    bed-=grog[:,:,None]*np.asarray([25.,51.,62.],dtype='f')
    brick+=(stain-21.*pores-23.*pock-10.*bruise+4.*f(263,55))[:,:,None]
    colour=bed+(brick-bed)*(edge*sat(.997-bloom*.61))[:,:,None]
    colour+=((12.*bloom-8.5*(1.-roll)*edge-5.*(1.-edge)*soft((margin+5.)*.21)))[:,:,None]
    # A shallow concavity on the mortar and a ~6 mm arris. Diffuse occlusion
    # falls at the junction with the tile, independent of direct illumination.
    deepen=soft((margin+10.)*.107)
    height=(2.83+skew)*roll+.24*body+.114*sand+.107*grit+.068*f(241,79)
    height+=(1.-edge)*(.24*coarseness-.36*deepen+.28*clasts-.163*sand)
    height-=pores*.57+pock*.78+bruise*.48
    ao=.992-.17*(deepen-roll)-.143*pock-.075*pores-.045*bruise
    rough=.858-.104*edge+grit*.047+coarseness*.036+.063*bloom+.077*pores
    export(name,np.clip(colour,27.,233.),height,ao,rough)
def lime(name,n):
    rng=np.random.default_rng(seedfor(name))
    f=lambda a,b=None:field(rng,n,a,b)
    grit=rng.standard_normal((n,n),dtype='f')
    paint=f(5)*.33+f(12)*.273+f(43)*.21+f(106)*.13+f(279)*.09+grit*.034
    crust=f(9)*.41+f(21)*.31+f(59)*.206+f(132)*.155+f(305)*.091+grit*.058
    chink=soft((crust*.703+paint*.45-.66)*17.)
    old=soft((paint-.476)*11.)
    pits=soft((f(463)+grit*.52+crust*.41-1.39)*1.26)
    flow=f(26,8)*.51+f(36,256)*.26+f(14,418)*.18
    tooth=f(173)*.51+grit*.36+f(601)*.414
    patina=f(8)*.418+f(46)*.255+f(93)*.27+f(242)*.16
    grain=.549*patina+.48*tooth+.341*flow
    # Feathered lime washes exposing the coarser mortar below.
    g=203.+grain*13.1-paint*6.7-crust*4.7-old*(12.+tooth*5.)-chink*(39.+tooth*9.)-pits*(7.+15.*chink)
    h=.62*grain-.46*old-1.73*chink-.41*pits+tooth*(.129+.26*chink)
    export(name,np.dstack([g+chink*7.,g,g-chink*12.-old*2.]),h,.993-.089*chink-.12*pits,.856+.052*tooth+.063*old)
def weather(n):
    rng=np.random.default_rng(413287)
    f=lambda a,b=None:field(rng,n,a,b)
    patches=.5*f(5)+.336*f(11)+.16*f(25)+.128*f(64)+.077*f(148)
    stains=.4*f(5,13)+.314*f(8,56)+.191*f(36,145)+.121*f(69,249)+.069*f(198)
    runoff=soft((stains+patches*.44-.266)*1.47)
    salts=soft((patches-.19+.185*f(78)+.127*f(149)+.074*f(278))*2.11)
    key=sat(.54+.352*patches-.51*runoff+.286*salts)
    # R modulates diffuse, G accentuates lime bleeds, B varies roughness.
    writeimage(TEXTURES/'Mottling.png',np.dstack([key,salts,sat(.36+.381*patches+.704*runoff)])*255.)
def build(force=False):
    for name,params in [('WallPlateD',(2048,4.52,44,12,True)),('WallPlateE',(2048,4.184,41,11,False)),('ChalkRender',(2048,))]:
        if force or any(not (TEXTURES/f'{name}_{s}.png').is_file() for s in 'CNM'):
            print('Fabric',name,flush=True)
            (lime if name=='ChalkRender' else kiln)(name,*params)
    if force or not (TEXTURES/'Mottling.png').exists():weather(1024)

def tiled_roof(name='PanCovers',n=2048,force=False):
    """Reconstruct a field of baked covers and pan tiles. Twelve ribs in
    4.20 m with variable camber and about ten overlaps per 4.20 m of fall.
    The ends and ridge of each roof are separate geometry.
    """
    if not force and all((TEXTURES/(name+'_'+s+'.png')).exists() for s in 'CNM'):return
    rng=np.random.default_rng(seedfor(name))
    f=lambda a,b=None:field(rng,n,a,b)
    g=rng.standard_normal((n,n),dtype='f')
    grain=f(747);chip=f(236)
    grit=grain*.36+g*.24+chip*.4
    # Torus with a half-tile phase at its boundary.
    u=(np.arange(n,dtype='f')+.5)[None,:]*12/n
    v=(np.arange(n,dtype='f')+.5)[:,None]*10/n
    h=(u+.017*f(5,14)+.006*f(24,16)+.003*chip)
    j=np.floor(h+.5).astype('i4')
    x=h-j
    across=(v+.049*f(11,12)+.017*f(29)+.0063*grit)
    col=np.floor(h).astype('i4')
    pan=across+rng.random(12,dtype='f')[col%12]*.213
    ridge=across+rng.random(12,dtype='f')[j%12]*.466
    def val(a,b):return rng.standard_normal((10,12),dtype='f')[a.astype('i4')%10,b%12]
    row=np.floor(ridge);p=np.floor(pan)
    y=ridge-row;t=pan-p
    edge=soft((.217-.027*y+.012*val(row,j)-np.abs(x))/.036)
    arc=np.sqrt(sat(1.-(x/(.218-.029*y+.006*grit))**2))
    contact=soft((.285-np.abs(x))/.116)
    oxide=val(p,col)*.45*(1.-edge)+val(row,j)*edge*.473+f(6)*.31
    repair=soft((val(p,col)*(1.-edge)+val(row,j)*edge-1.48)*1.76)
    kiln=val(p,col)*(1.-edge)+val(row,j)*edge
    mix=y*edge+t*(1.-edge)
    groove=soft((.057-mix)*22)
    dust=soft((f(28)+.514*f(86)+.327*grain-.872)*.71)
    ao=(.953-.21*contact+.189*edge-.39*groove-.04*grit).clip(.3,1.)
    pixels=n/4.2
    depth=.022+.017*sat(np.abs(2.*(h-col-.5)))**2+.023*t
    height=(depth*(1.-edge)+(.051+.057*arc+.014*y)*edge-.013*groove)*pixels
    height=cv2.GaussianBlur(height.astype('f'),(7,7),1.25)+grit*.43+f(77)*.57
    hue=np.array([161.,86.,57.],'f')+np.array([23.,19.,12.],'f')*oxide[:,:,None]+np.array([4,17,22],'f')*repair[:,:,None]
    light=1.+.095*kiln+.041*f(36)+.043*grit+.044*edge+.104*dust
    col=hue*light[:,:,None]
    export(name,col,height,ao,.747+.059*grit+.053*f(41)+.09*dust)
if __name__=='__main__':
    build(True)
    tiled_roof(force=True)
