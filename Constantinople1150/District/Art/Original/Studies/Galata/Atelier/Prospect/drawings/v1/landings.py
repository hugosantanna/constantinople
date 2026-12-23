from folio import *
def panel(d,centre,Y,labels,Tlist):
    X=65;W=1674;H=501;r0=coast(centre);u,v=frame(centre,48);K=8
    X0=902;Y0=Y+304
    def f(p):
        a=np.array(p)-r0
        return (X0+(a@u)*K,Y0-(a@v)*K)
    with d.clip(X,Y,W,H):
        d.rect(X,Y,W,H,LAKE);d.rect(X,Y,W,H,'url(#waves)')
        q=[f(p)for p in PATH[abs(PATH[:,0]-centre)<153,1:3]]
        d.poly(q+[(q[-1][0],Y-30),(q[0][0],Y-30)],'#ece4c6',TEAL,1.35)
        for t in PLOTS:
            if abs(t['bank_s']-centre)>200:continue
            d.poly([f(p)for p in t['eaves']],'#d5c8ac',RULE,.82)
            d.line(*f(t['ridge_xy'][0]),*f(t['ridge_xy'][-1]),SUB,.7)
        for c in WALL.values():
            crop=c.intersection(Point(r0).buffer(153))
            if not crop.is_empty:d.poly([f(a)for a in crop.exterior.coords],WALLCOLOUR,LINE,1.55)
        for k in Tlist:
            t=STAND[k];x,y=f(t.centroid.coords[0])
            d.poly([f(a)for a in fprint(t)],WARM if k.startswith('G')else WALLCOLOUR,LINE,1.6)
            if k.startswith('G'):
                p=next(r for r in TOWERS if r['id']==k);b=vector(p['yaw']-90)
                d.poly([f(np.array([p['x'],p['y']])+i*1.90*vector(p['yaw'])+j*4.50*b)for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],SAND,LINE,.92)
                d.dot(*f(np.array([p['x'],p['y']])-4.58*b),6,AMBER,INK,1.3)
            if X+28<x<X+W-28:d.tag(x,y,k,DEEP,18)
        for k in labels:
            m=LOTS[k];lot_view(d,f,k)
            x,y=f(pos(m['station'],0,m['apron_back']-1.7))
            d.tag(x,y,k,DEEP,17)
            for lamp in LAMPS:
                if lamp['host']==k:
                    lx,ly=f([lamp['x'],lamp['y']])
                    d.line(lx,ly+5,lx,ly+37,INK,1.25)
                    d.tx(lx,ly+59,lamp['id'],18,INK,'middle',MONO,True,halo=4,bg=LAKE)
        d.bar(X+68,Y+H-34,K,4,20)
        d.tx(X+W-140,Y+H-24,'SEA',20,DEEP,'middle',b=True,sp=4)
        d.arrow([X+W-105,Y+H-31],[X+W-38,Y+H-31],DEEP,2.1,11)
        d.tx(X+W-63,Y+H-47,'West',17,INK,'middle',b=True)
        if centre==4503:
            d.tx(X+53,Y+305,'Retained shore',19,SUB,b=True,halo=4)
            d.tx(X+642,Y+27,'Continuous curtain',19,TEXT,b=True,halo=5)
            d.tx(X+217,Y+215,'Public way',19,SUB,b=True,halo=4)
            for k in ['G1','G2']:
                r=next(g for g in LAMPS if g['host']==k);x,y=f([r['x'],r['y']])
                d.tx(x+13,y+30,r['id'],19,INK,b=True,halo=4)
        else:
            x,y=f(pos(LOTS['W3']['station'],0,14.4))
            d.leader((x,y),(x-30,y-49),(x-216,y-49),'W3 on sheet 05',18)
            d.tx(298,Y+154,'Public way',19,SUB,b=True,halo=4)
            d.leader(f(LOTS['W4']['hull']['centre']),(1387,Y+438),(1495,Y+438),'Moored',17,an='end')
    d.rect(X,Y,W,H,NONE,INK,1.1)
    d.sub(1784,Y+20,'PLAN FRAME   /   1∶500')
    d.tx(1784,Y+68,f'Centre at S {centre:.0f} m',24,TEXT,b=True)
    d.tx(1784,Y+105,f'XY   ({num(r0[0],2)}, {num(r0[1],2)})',20,TEXT,f=MONO)
    d.tx(1784,Y+139,f'Right   {num(angle(u),2)}°   •   up   {num(angle(v),2)}°',20,SUB)
    d.line(1785,Y+164,2336,Y+164,RULE)
    if centre==4503:
        d.title(1784,Y+213,'The two gates',29)
        d.p(1784,Y+252,'Approach from the eastern point. Keep the reach beside the chain quiet, then let the small courts step out towards the water.',526,21,SUB,30)
        d.p(1784,Y+369,'The public way stays behind the roof groups. Stair returns at the west end of each stage connect the landing and the apron.',526,21,SUB,30)
    else:
        d.title(1784,Y+213,'The second knot of lamps',29)
        d.p(1784,Y+252,'Tile ridges change direction as the bank turns. Two lean hulls break the waterline without adding sailcloth.',526,21,SUB,30)
        d.p(1784,Y+371,'Leave the central passage dark. Light the post tips at W1 and W2, and the two inner posts at W3.',526,21,SUB,30)
def plate():
    d=Sheet(4,'The landings outside the wall','The plans follow the bends of the same shore. In each view the ground rises up the page and the water lies below.','Setting out  /  bank','S increases towards the eastern point    ·    One origin per yard    ·    Amber dots show lamp centres')
    d.title(67,260,'East group    /    E1–E5')
    d.tx(1736,260,'Gate to gate     153.55 m along the bank',22,TEAL,'end',b=True)
    panel(d,4503,283,['E1','E2','E3','E4','E5'],['G1','G2','T34'])
    d.title(67,851,'West group    /    M4 to W5')
    d.tx(1736,851,'W3 frontage     25.00 m',22,TEAL,'end',b=True)
    panel(d,4172,875,['M4','M5','W1','W2','W3','W4','W5'],['T30','T31','T32'])
    d.line(65,1412,2334,1412,RULE)
    d.sub(65,1451,'Mouth of the Horn')
    d.tx(65,1490,'The 234 existing barrier envelopes remain clear by at least 18.29 m.',21,TEXT)
    d.sub(962,1451,'Depth')
    d.tx(962,1490,'Stage 6.60 m    ·    Forecourt 16.40 m in these two groups    ·    Curtain 2.58 m',21,TEXT)
    d.sub(1957,1451,'Plan controls')
    d.tx(1957,1490,'Landings.json  ·  Towers.csv',21,TEXT)
    d.save('Landings')
if __name__=='__main__':plate()
