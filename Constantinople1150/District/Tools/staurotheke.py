"""Portable Holy Wood, shown in the bema for a feast.
The two arms follow Fig. 14, middle example, in Lethaby and Swainson.
The small blue case, decoration, size and removable rest are conjectural.
All coordinates of the object are local metres. Nothing on the altar
participates in the handling of street props.
"""
from mason import *

def outline(gap=0.):
    # The upper arm is shorter. Preserve the straight ends of the
    # Menologion example rather than the flared coin silhouette.
    s=.012+gap
    a=.064+gap
    b=.091+gap
    c=.283
    d=.205
    h=.0105+gap
    right=[(s,.344+gap),(s,c+h),(a,c+h),(a,c-h),(s,c-h),
           (s,d+h),(b,d+h),(b,d-h),(s,d-h),(s,.003-gap),(.007+gap,-gap)]
    return [(-x,z) for x,z in right]+right[::-1]

def frame(p,x,y,z,w,h,b,t,m):
    # Mitred corners in a continuous bezel.
    out=[(-w,-h),(w,-h),(w,h),(-w,h)]
    inn=[(-w+b,-h+b),(w-b,-h+b),(w-b,h-b),(-w+b,h-b)]
    for i in range(4):
        j=(i+1)%4
        p.profile(m,[(x+a,z+d) for a,d in [out[i],out[j],inn[j],inn[i]]],y,t)

def jewel(p,x,z,r,mat,back=.028):
    p.rod('CarvedGold',(x,back-.001,z),(x,back+.002,z),r*1.32,n=12)
    p.rod(mat,(x,back+.001,z),(x,back+.004,z),r,n=12,end=.783)
    if mat=='Pearl':p.round(mat,x,back+.003,z-r*.86,r*.91,1.72*r,n=8)

def staurotheke(p):
    # The lower lip is caught by two small jaws on the older stand.
    p.box('CarvedGold',0,-.691,1.487,.173,.077,.022,.004)
    p.box('Niello',0,-.691,1.506,.147,.062,.003,.001)
    for s in (-1,1):
        p.box('CarvedGold',s*.052,-.717,1.507,.024,.013,.064,.003)
        p.box('CarvedGold',s*.052,-.659,1.507,.024,.012,.019,.002)
    # At ALTAR=33.24, positive x faces south, positive y faces west.
    p.instance('DoubleArmRelic',0,-.691,1.509,0.,limit=56.)
    a=Frame(Piece('DoubleArmRelic',df=False))
    a.box('Cedar',0,0,0,.291,.038,.421,.004,c=.656)
    a.box('CarvedGold',0,.008,.002,.292,.027,.418,.0022)
    a.box('Niello',0,.021,.005,.283,.003,.411,.001)
    a.box('Sapphire',0,.023,.014,.26,.002,.393,.0007,c=.793)
    for plane,w,h,b,t,m in [(.021,.145,.21,.005,.009,'CarvedGold'),
        (.023,.14,.205,.012,.005,'CarvedGold'),(.025,.129,.194,.003,.004,'Niello'),
        (.025,.126,.191,.003,.006,'CarvedGold'),(.024,.121,.186,.0018,.004,'CarvedGold')]:
        frame(a,0,plane,.211,w,h,b,t,m)
    # Inset wooden cross and a dark line just inside the fitted gold socket.
    field=a.sub(z=.038)
    field.profile('CarvedGold',outline(.0065),.025,.006)
    field.profile('Niello',outline(.0035),.028,.004)
    field.profile('Cedar',outline(),.030,.005,c=.53)
    for sx in (-1,1):
        q=a.sub(x=sx*.145)
        q.box('CarvedGold',0,-.003,.002,.004,.038,.419,.001)
        q.box('Niello',0,-.007,.006,.0045,.005,.409)
        for k in range(19):
            jewel(a,sx*.134,.028+k*.0203,.00385,'Pearl' if k%3 else 'Garnet',.025)
        for i in range(7):
            x=sx*(.04+.055*(i%2))
            z=.067+(i//2)*.043
            # Red enamel flowers with gold cloisons, set into the blue.
            for j in range(5):
                t=j*2*pi/5+i*.75
                u=x+.009*cos(t);v=z+.009*sin(t)
                a.rod('CarvedGold',(u,.023,v),(u,.0262,v),.0058,n=8)
                a.rod('Garnet',(u,.025,v),(u,.0267,v),.0044,n=8)
            jewel(a,x,z,.0038,'Pearl',.025)
        for z in (.286,.365):
            for x in (.049,.096):
                jewel(a,sx*x,z,.0066,'Beryl' if x>.05 else 'Garnet',.024)
                for i in range(4):
                    t=.5*pi*i
                    u=sx*x+.015*cos(t);v=z+.015*sin(t)
                    a.rod('CarvedGold',(u,.023,v),(u,.026,v),.0028,n=8)
        for z in (.321,.209):
            jewel(a,sx*.104,z,.0048,'Pearl',.024)
        for z in (.01,.411):
            jewel(a,sx*.134,z,.005,'Beryl',.025)
    for z in (.011,.411):
        for k in range(13):
            jewel(a,(k-6)*.0195,z,.004,'Garnet' if k%4==2 else 'Pearl',.025)
    # Finished reverse, skinned edges and hanging hoop.
    b=a.sub(a=180.)
    b.box('CarvedGold',0,.018,.004,.284,.004,.412,.001)
    frame(b,0,.021,.211,.127,.192,.003,.002,'Niello')
    b.sub(z=.038).profile('Niello',outline(.0015),.021,.002)
    b.sub(z=.038).profile('CarvedGold',outline(-.002),.022,.002)
    a.box('CarvedGold',0,-.002,.419,.294,.04,.004,.001)
    a.rod('CarvedGold',(0,0,.42),(0,0,.434),.008,n=16)
    a.arch('CarvedGold',0.,0.,.448,.013,.007,.004,n=40,start=-86.,span=352.)
    a.mesh.save(False)
