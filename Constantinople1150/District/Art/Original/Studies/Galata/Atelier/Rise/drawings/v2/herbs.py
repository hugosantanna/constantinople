from brush import *
def wild(d,e):
    # Selected branches of a common sward. A light catches an arc of seed, then breaks.
    r=random.Random(68142)
    proj=e.draw(pos[:,:2],pos[:,2]);top=e.draw(pos[:,:2],pos[:,2]+ht)
    z=e.reach(pos[:,:2]);X,Y=proj.T
    keep=(z>3)&(z<114)&(X>-12)&(X<e.width+12)&(Y>e.height*.48)&(Y<e.height+37)
    ids=np.where(keep)[0]
    for i in ids[np.argsort(-z[ids])]:
        x=X[i];y=Y[i];k=kind[i];W=e.f/z[i];h=max(1,y-top[i,1])
        if h<1.35:continue
        u,v=pos[i,:2]
        if k in ['thyme','clover','fern','scrub','leaf','edge']:
            if r.random()>(.16 if e is T else .23) and k!='scrub':continue
            if k=='edge' and i%4:continue
            bright=.4*sin(.29*u+.84*v)+.63*cos(.77*u-.16*v)
            h=min(h,1.33*W);w=W*r.uniform(.16,.47)
            x+=r.uniform(-.22,.22)*w;y-=h*.14
            if k=='edge':w*=.43
            base,mid,light=r.choice([('#1b2518','#474f1e','#879c42'),('#24301b','#465727','#657e34'),('#12241c','#263d1e','#587d2a'),('#122019','#293b17','#85943c')])
            if k=='scrub':h*=.85;w*=1.5
            for j in range(8 if w>9 else 3):
                q=r.uniform(-.88,.88);u=x+w*q;v=y-h*r.uniform(.2,.54)*(1-.55*abs(q))
                t=r.uniform(.33,.72)
                foliage_use(d,u,v,w*t,h*t*.61,base,i+j)
                foliage_use(d,u+.11*t*w,v-.14*h,w*t*.89,h*t*.54,mid,i+j+6)
                if bright>-.31 or j%3==0:foliage_use(d,u+.22*t*w,v-.27*h,w*t*.54,h*t*.31,light,i+j+3)
            if h>6 and (i%4==0 or k=='clover'):
                col=r.choice(['#f5dba4','#d59144','#c090b1','#e7d28a','#f7efce'])
                for j in range(r.randrange(3,8)):
                    u=x+r.uniform(-.85,.85)*w;v=y-r.uniform(.3,.72)*h
                    stem=r.uniform(-.31,.17)*h
                    d.path(f'M{u:.2f} {v:.2f}q{stem*.23:.2f} {-h*.23:.2f} {stem:.2f} {-h*.48:.2f}',NONE,'#93a356',.75)
                    for t in range(3):d.dot(u+stem+r.uniform(-1.4,1.4),v-h*.48+r.uniform(-1.1,1.1),r.uniform(.41,1.3),col)
        elif k in ['grass','straw'] and h>6 and i%19==0:
            color=r.choice(['#b19951','#a2ab46','#dfac56','#e9bd78'])
            # Branching green and bronze stems curl away from a common root.
            for n in range(r.randrange(4,11)):
                dx=r.uniform(-.61,.42)*h;dy=r.uniform(.48,1.00)*h
                d.path(f'M{x:.1f} {y:.1f}q{dx*.06:.1f} {-dy*.82:.1f} {dx:.1f} {-dy:.1f}',NONE,color,r.uniform(.47,1.1))
                if h>15 and n%3==0:
                    for j in range(6):
                        t=.71+j*.048
                        q=x+t*t*dx;z0=y-(1.64*(1-t)*t+t*t)*dy
                        d.line(q,z0,q+(-1)**j*h*.094,z0-h*.13,'#f0d298' if n%2 else '#cc9f56',.90)
        elif k=='worn' and r.random()<.45:
            # Sun-bleached stone root, a short fallen twig, occasional herb outside.
            for n in range(4):
                a=x+W*r.uniform(-.24,.28);b=y+r.uniform(-1,2);sz=r.uniform(.035,.119)*W
                ink(d,[(a-sz,b),(a,b-sz*.6),(a+sz,b-sz*.1),(a+sz*.55,b+sz*.41)],'#574339')
                ink(d,[(a-sz,b),(a,b-sz*.67),(a+sz,b-sz*.12),(a+sz*.31,b+.16*sz)],'#c7b58f')
            if W>24:d.path(f'M{x-W*.37} {y+2}l{W*.28} -3 {W*.22} 1m{-W*.25} -1l{-W*.064} -4',NONE,'#644931',1.46)
def atmosphere(d):
    r=random.Random(4028)
    for i in range(24):
        x=r.uniform(-230,1420);y=r.uniform(-97,161);w=r.uniform(80,490);h=r.uniform(3,24)*(176-y)/173
        q=[]
        for j in range(61):
            g=j/60.;t=2*g-1
            q.append((x+t*w,y-h*sin(math.pi*g)*(1+.28*sin(g*11)+.15*cos(g*31)+r.uniform(-.10,.10))+.043*t*w))
        p=q+[(x+w*.7,y+.06*w),(x+w*.25,y+.17*h),(x-w*.72,y-.027*w)]
        ink(d,p,r.choice(['#675e69','#dfb498','#f0ba94','#db9f90']),r.uniform(.13,.29))
        d.lines(q,'#efbe96',.67,a=.31)
