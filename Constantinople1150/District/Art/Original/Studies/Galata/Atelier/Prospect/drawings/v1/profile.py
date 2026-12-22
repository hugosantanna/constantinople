"""Bearing and height strips. Vector analytical elevations, not camera renders."""
from folio import *
import random
from scipy.ndimage import maximum_filter1d, gaussian_filter1d
class Strip:
    def __init__(self,d,name,x,y,w,h,a,b,zero,vertical=None,night=False):
        self.d=d;self.eye=EYES[name];self.name=name;self.a=a;self.b=b;self.zero=zero
        self.k=w/(b-a);self.v=vertical or self.k
        self.x=x;self.y=y;self.w=w;self.h=h;self.night=night
        self.lo=np.linspace(a-.1,b+.1,int(2*w))
    def px(self,a):return self.x+(a-self.a)*self.k
    def py(self,p):return self.zero-self.v*p
    def pos(self,p):
        yaw,h,r=ray(p,self.eye)
        if yaw< -50:yaw+=360
        return self.px(yaw),self.py(h)
    def survey(self):
        d=self.d;bg=self.night;e=self.eye;dark='#11232f'
        # The upper edge for the main eye uses the actual visible source profile.
        # Behind moving sails and beyond the last strip, use high points on the retained plots.
        yy=np.full_like(self.lo,-100.);ribbon=np.full_like(self.lo,-100.)
        houses=[]
        for i,t in enumerate(PLOTS):
            p=np.array(t['xy']);a,h,r=ray([*p,t['h_ridge']],e)
            if a< -50:a+=360
            if not self.a-2<=a<=self.b+2:continue
            u=np.array(t['eaves'])-e[:2]
            b=np.degrees(np.arctan2(u[:,1],u[:,0]))
            b=np.where(b< -50,b+360,b)
            if np.ptp(b)>15:continue
            l=np.searchsorted(self.lo,b.min());m=np.searchsorted(self.lo,b.max())
            if l>=m: continue
            foot=degrees(atan2(t['h_foot']-e[2],r))
            y=degrees(atan2(t['h_eaves']-e[2],r))
            houses.append((r,b.min(),b.max(),foot,y,h,i))
            yy[l:m]=np.maximum(yy[l:m],h)
            ribbon[l:m]=np.maximum(ribbon[l:m],foot)
        # Actual game crest for primary eye. The gaps over the moving sail remain estimated.
        ok=yy>-98
        est=np.interp(self.lo,self.lo[ok],yy[ok])
        rkeep=ribbon>-98
        ground=np.interp(self.lo,self.lo[rkeep],ribbon[rkeep])
        ground=gaussian_filter1d(maximum_filter1d(ground,size=10),5)
        if self.name=='Jetty':
            tags=np.asarray([[r['angle_deg'],r['top_deg']]for r in PROFILE],float)
            a=tags[:,0];q=np.clip(np.searchsorted(a,self.lo),1,len(a)-1)
            ok=(np.minimum(abs(a[q]-self.lo),abs(a[q-1]-self.lo))<.10)
            est=np.where(ok,np.interp(self.lo,a,tags[:,1]),est)
        else:
            # Project the upper measured envelope in a common front-facing strip.
            for tag in MARK:
                if tag['code']=='05':continue
                key=tag['source']
                a0,h,r=ray([tag['crest_x'],tag['crest_y'],tag['h_top']],e)
                if a0< -50:a0+=360
                if not self.a-1<=a0<=self.b+1:continue
                parts=[key]
                if tag['code']=='03':
                    parts=[k for k in FLATS if k.startswith(('Crown','Tower_','Axial','UpperWestern','LightWall','GreatDome','DomeTransitions','WestWindow','Sanctuary'))]
                for piece in parts:
                    c=np.array(FLATS[piece]['pier'])
                    ref=np.array([tag['box_x'],tag['box_y']])
                    a1,_,rd=ray([*ref,tag['h_top']],e)
                    uc=ref@vector(130.657)
                    da=np.degrees(np.arctan((c[:,0]-uc)/rd))
                    pp=np.degrees(np.arctan((c[:,1]-e[2])/rd))
                    mask=(self.lo>=a1+da[0])&(self.lo<=a1+da[-1])
                    est[mask]=np.maximum(est[mask],np.interp(self.lo[mask]-a1,da,pp))
        baseline=np.minimum(ground,est)
        d.rect(self.x,self.y,self.w,self.h,'url(#night)' if bg else 'url(#air)')
        X=self.px(self.lo);Y=self.py(est)
        # Upper silhouette and rose-coloured ridges.
        def skirt(ordinate,col):
            d.poly(list(zip(X,ordinate))+[(X[-1],self.y+self.h),(X[0],self.y+self.h)],col,NONE)
        skirt(Y,'#344252'if bg else '#9e9c87')
        skirt(np.maximum(self.py(baseline),Y),'#233442'if bg else '#7e8968')
        # Hipped and gable elevations are projected to the plotted upper boundary.
        for r,b0,b1,h0,he,h1,i in sorted(houses,reverse=True):
            x=self.px(b0);w=self.px(b1)-x
            y=max(self.py(h1),np.interp(x+w*.5,X,Y));ye=max(y+1,self.py(he));yf=self.py(h0)
            if yf<=y:continue
            tint=min(1.,max(0,(r-620)/1800))
            c=hexmix(['#dcc39f','#c49e79','#dccba6','#b69577','#d9ae85'][i%5],'#b5b4a4',tint*.60)
            roof=hexmix(['#ab5135','#bc6944','#995232','#c3875e'][i%4],'#b2a285',tint*.64)
            if bg:c=hexmix('#1a2935','#495467',.38*tint+.057*(i%6));roof=hexmix('#263745','#5b6373',.5*tint)
            d.rect(x,ye,w,yf-ye,c)
            d.rect(x,ye,.27*w,max(0,yf-ye),INK,a=.13)
            if i%3==0 and w>6 and yf-ye>6:
                for k in [.33,.65]:d.rect(x+w*k,ye+(yf-ye)*.24,min(2.2,w*.12),min((yf-ye)*.26,3.2),INK,a=.34)
            off=(i%4+1)*.087*w
            d.poly([[x,ye],[x+off,y],[x+w-off,y],[x+w,ye]],roof,NONE)
        # Monument silhouettes remain tied to their actual projected upper lines.
        for r in MARK:
            k=r['code'];u,p,rng=ray((r['box_x'],r['box_y'],r['h_top']),e)
            if not self.a-1<u<self.b+1:continue
            if k=='05':continue
            if k in ['01','04','06','07']:
                zbase=r['h_top']-15
                x=self.px(u);y=self.py(p)
                L=max(self.v*.08,1.0)
                d.rect(x-L*.36,y,L*.72,max(1,min(self.v*.61,self.py(degrees(atan2(zbase-e[2],rng)))-y)),SLATE if not bg else DARK)
                d.rect(x-L*.68,y,L*1.36,L*.43,INK if bg else '#685448')
                if k=='04':d.dot(x,y+1,1.5,'#956a3d' if not bg else DARK)
            elif k=='08':
                points=METRIC['valens_plan']
                d.lines([self.pos([*v,60.965])for v in points],DARK if bg else '#8e8267',2)
            elif k in ['02','03','09','10']:
                # In the actual azimuthal trace the dome belongs to one surveyed angular interval.
                parts={'02':['Landmark_Eirene'],'03':['GreatDome','LightWall','CrownEN','Tower_EN','Tower_WS','UpperWesternWindows'],
                       '09':['Landmark_Pantokrator'],'10':['Landmark_Apostles']}[k]
                a1=[v['angle_deg']for v in PROFILE if v['model'] in parts]
                if a1 and self.name=='Jetty':l,h=min(a1),max(a1)
                else:
                    angle0=.5*degrees(atan2({'02':89,'03':120,'09':52,'10':82}[k],rng))
                    l,h=u-angle0,u+angle0
                mi,ma=np.searchsorted(self.lo,[l,h])
                if ma-mi>3:
                    top=Y[mi:ma];xx=X[mi:ma]
                    y0=max(top.max(),self.py(degrees(atan2((r['h_top']-(43 if k=='03'else 22))-e[2],rng))))
                    d.poly(list(zip(xx,top))+[(xx[-1],y0),(xx[0],y0)],('#1f3141'if bg else ['#b97655','#a76a46'][k=='03']),NONE)
                    d.poly(list(zip(xx,top))+list(zip(xx[::-1],np.minimum(top[::-1]+self.v*.16,y0))),SLATE if not bg else '#425365',NONE)
                    for a,b in zip(xx[::12],top[::12]):
                        if b+4<y0:
                            d.rect(a,b+3,1.8,min(5,y0-b-3),INK,a=.67);d.line(a+1.8,b+11,a+1.8,y0,INK,1.3,'',.21)
        self.upper=est
        # The water level is the angle to the recorded outer land edge, not an arbitrary flat baseline.
        pts=np.asarray([self.pos([x,y,0.])for _,x,y,*_ in PATH[PATH[:,0]<5400]])
        order=np.argsort(pts[:,0]);pts=pts[order]
        water=np.interp(X,pts[:,0],pts[:,1]);skirt(water,'url(#deep)' if bg else 'url(#sea)')
        rng=random.Random(1150)
        for _ in range(round(self.w*.45)):
            x=rng.uniform(self.x,self.x+self.w);y=rng.uniform(np.interp(x,X,water)+2,self.y+self.h)
            d.line(x,y,x+rng.uniform(2,27),y,'#bdcdd8'if bg else WHITE,rng.uniform(.4,1.6),'',rng.uniform(.08,.36))
        for k in ['West','East']:
            q=[v for v in NODES if v['run']==k]
            for v1,v2 in zip(q,q[1:]):
                c1=[v1['x'],v1['y']];c2=[v2['x'],v2['y']]
                l=[self.pos([*p,z])for p,z in [(c1,0),(c2,0),(c2,v2['crown']),(c1,v1['crown'])]]
                if abs(l[0][0]-l[1][0])>100:continue
                d.poly(l,'#182735'if bg else '#bca583',LINE if not bg else INK,.52)
                A,B,C,D=[np.array(pt) for pt in l]
                for ratio in [.19,.48,.72]:d.line(*(A*(1-ratio)+D*ratio),*(B*(1-ratio)+C*ratio),'#805740' if not bg else DARK,.65,'',.48)
                d.line(*l[-2],*l[-1],SLATE if bg else '#f1ce93',1.2)
        for t in TOWERS:
            x,y=self.pos([t['x'],t['y'],t['crown']]);r=np.linalg.norm(e[:2]-[t['x'],t['y']])
            w=self.k*degrees(atan2(t['span'],r));b=self.py(degrees(atan2(-e[2],r)))
            d.rect(x-w*.5,y,w,b-y,'#283b49'if bg else '#d8bf93',INK,.85)
            d.rect(x-w*.5,y,.30*w,b-y,INK,a=.32)
            for k in [-.38,0,.38]:d.rect(x+w*(k-.10),y-.1*w,.22*w,.13*w,'#384b55'if bg else '#bda37e',INK,.52)
            d.rect(x+.04*w,y+w*.3,.09*w,.22*w,INK)
            if t['id'].startswith('G'):d.rect(x-w*.18,b-(b-y)*.59,.36*w,(b-y)*.54,INK)
        for k,t in LOTS.items():
            def projected(u,v,h):return self.pos([*pos(t['station'],u,v),h])
            w=t['span']/2
            d.poly([projected(u,-2,h)for u,h in [(-w,0),(w,0),(w,HAP),(-w,HAP)]],'#7b604c' if not bg else INK,NONE)
            d.line(*projected(-w,VDECK,HDECK),*projected(w,VDECK,HDECK),INK,1.5)
            for u0 in np.linspace(-w+.6,w-.6,5):d.line(*projected(u0,VDECK,0),*projected(u0,VDECK,HDECK+.35),INK,1.18)
            for m in t['sheds']:
                f=m['front'];l=m['u0'];r=m['u1'];z=m['eave']
                d.poly([projected(u,f,h)for u,h in [(l,HAP),(r,HAP),(r,z),(l,z)]],'#2b3b4b'if bg else '#e3b982',INK,.54)
                for u in [(l+r)/2,.82*l+.18*r,.18*l+.82*r]:d.line(*projected(u,f,HAP),*projected(u,f,z*.86),INK,1.55)
                k0=(r-l)*(.49 if m['ridge_along']=='v'else .07)
                d.poly([projected(u,f,h)for u,h in [(l,z),(r,z),(r-k0,m['ridge']),(l+k0,m['ridge'])]],'#162435'if bg else TERRA,INK,.54)
            if 'hull'in t:
                h=t['hull'];v=h['v'];top=projected(0,v,h['mast']);bot=projected(0,v,0)
                d.line(*bot,*top,INK,1.45)
                d.line(*projected(-4,v,h['mast']*.94),*projected(4,v,h['mast']*.67),INK,1.6)
                d.line(*projected(-h['length']/2,v,1.1),*projected(h['length']/2,v,1.1),INK,3)
        if bg:
            for lamp in LAMPS:
                x,y=self.pos([lamp['x'],lamp['y'],lamp['h']]);wick(d,x,y,2.55)
                for i in range(6):
                    yy=np.interp(x,X,water)+i*5+3;offset=rng.uniform(-3,3)
                    d.line(x-2+offset,yy,x+1.8+offset,yy,AMBER,1.42,'',.78-i*.11)
    def draw(self):
        d=self.d
        with d.clip(self.x,self.y,self.w,self.h):
            self.survey()
        d.rect(self.x,self.y,self.w,self.h,NONE,SUB,1)
def view_sheet():
    d=Sheet(2,'The city at eye level','One continuous bearing scale, read left to right on each line. The middle of the inlet keeps the lowest roof groups.','Profile  /  jetty','Angles from +X towards +Y   ·   Equal pitch and bearing scale   ·   Blue ticks mark 1° of elevation')
    bands=[(-5,59,265,[('01',10,'Goths',0),('02',36,'Eirene',-116),('03',40.66,'Hagia Sophia',-12),('04',44.78,'Justinian',96)]),
           (59,123,665,[('06',68.3,'Constantine',0),('07',92.62,'Taurus',0),('08',117.5,'Valens',0)]),
           (123,187,1065,[('09',136.46,'Pantokrator',-81),('10',139.48,'Apostles',66)])]
    zones=['01   The headland and First Hill','02   The markets and the aqueduct','03   The western hills and upper Horn']
    for j,(a,b,Y,labels)in enumerate(bands):
        d.title(67,Y-8,zones[j],32)
        d.tx(2330,Y-8,f'{num(a,0)}°    —    {b}°',22,TEAL,'end',MONO,True)
        g=Strip(d,'Jetty',67,Y+13,2266,288,a,b,Y+221)
        g.draw()
        for yaw in range(a,b+1,4):
            x=g.px(yaw)
            d.line(x,Y+296,x,Y+311,INK,1.44)
            if yaw in [a,b]or (yaw-a)%8==0:d.tx(x,Y+335,f'{num(yaw,0)}°',18,TEXT,'middle',MONO)
        for ph in range(4):
            y=g.py(ph);d.line(68,y,87,y,DEEP,1.8);d.tx(92,y+6,f'{ph}°',16,DEEP,f=MONO,halo=4,bg='#daebeb')
        for k,x,t,dx in labels:
            v=next(v for v in MARK if v['code']==k)
            xx=g.px(x);yy=g.py(v['pitch_box_deg'])
            xx2=xx+dx
            d.lines([(xx,yy-3),(xx2,Y+65)],INK,1.28)
            d.tx(xx2,Y+53,t,21,INK,'middle',b=True,halo=4,bg='#d8e6e7')
        if j==0:d.tx(174,Y+59,'Chain gap at 16.7°',18,TEXT)
        if j==1:d.tx(1460,Y+56,'The aqueduct drops behind the ridge',19,TEXT)
        if j==2:
            x=g.px(161);d.line(x,Y+14,x,Y+298,INK,1.4,'6 7')
            d.sub(x+18,Y+51,'Plot estimate beyond 161°',17,DEEP)
    d.line(65,1434,2335,1434,RULE)
    d.tx(66,1481,'Plot heights bridge the passing sail and extend beyond 161°. From about 165° near-bank trees interrupt the player’s view.',23,TEXT)
    d.save('Profile')
if __name__=='__main__':view_sheet()
