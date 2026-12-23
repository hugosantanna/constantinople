from folio import *
def chart():
    d=Sheet(1,'From the ridge to the Golden Horn','A compact horizon for the ride through the trees and the last step out onto the landing.','Plan  /  1∶12 500','Measured in the city model   ·   Relief intervals on the right   ·   Numbers follow the skyline east to west')
    X,Y,W,H=65,233,1780,1121
    K=.32
    f=lambda q:(1628+K*q[0],859+K*q[1])
    with d.clip(X,Y,W,H):
        d.rect(X,Y,W,H,LAKE);d.rect(X,Y,W,H,'url(#waves)')
        plan_slope(d,f)
        for u in range(-4500,501,500):
            x,_=f([u,0]);d.line(x,Y,x,Y+H,INK,.75,'5 5',.34)
            d.tx(x,Y+H-12,num(u,0),17,TEXT,'middle',MONO,halo=3)
        for v in range(-1500,1401,500):
            _,y=f([0,v]);d.line(X,y,X+W,y,INK,.75,'5 5',.34)
            d.tx(77,y-5,num(v,0),17,TEXT,f=MONO,halo=3)
        for u in GROVES:
            d.dot(*f([u['x'],u['y']]),2.75,HERB)
        for r in PLOTS:
            d.poly([f(p)for p in r['eaves']],RUST if r['role']=='trace'else '#886c4d',NONE,a=.64)
        d.lines([f(q)for q in METRIC['valens_plan']],DEEP,3.7)
        d.lines([f(q)for q in PATH[PATH[:,0]<=5550,1:3]],TEAL,1.7)
        runways(d,f)
        for k,r in METRIC['reservations'].items():
            if k in ['neorion','prosphorion','blachernae']:d.poly([f(p)for p in r['boundary']],NONE,SUB,1.45,1,'5 5')
        eye=f(EYE);high=f(EYES['SurveyReveal'])
        for head,n,clr in [(18,935,DEEP),(84,730,DEEP),(40.6569,1591,RUST),(139.4821,2138,RUST),(68.309,1532,RUST)]:
            end=f(EYE[:2]+n*vector(head));d.line(*eye,*end,clr,2.0 if head in (18,84) else 1.4,'11 6')
        d.line(*high,*f([0,0]),INK,1.85,'4 7')
        d.line(*f(BEAR['Start']),*f(BEAR['Far']),INK,1.8)
        d.lines([f(EYES[k])for k in ['SurveyGlimpse','SurveyReveal','SurveyRidge','Saddle','Step','Jetty']],RUST,2.5,'5 6')
        d.poly([f(q)for q in BEAR['Actors'][1]['envelope']],INK,INK)
        d.poly([f(q)for q in BEAR['Actors'][-1]['envelope']],INK,INK)
        for x,y in [eye,high,f(EYES['Saddle'])]:mark(d,x,y,TEAL,3.8)
        d.leader(high,(high[0]-56,high[1]-58),(high[0]-190,high[1]-58),'First reveal',20)
        d.leader(eye,(eye[0]-47,eye[1]-1),(eye[0]-131,eye[1]-1),'Landing',20)
        d.leader(f(EYES['Saddle']),(1170,440),(1100,440),'Bend',19)
        d.leader(f(BEAR['Far']),(1493,502),(1493,502),'Chain anchorage',18,an='middle')
        d.tx(815,584,'G O L D E N   H O R N',23,DEEP,'middle',SER,sp=4)
        d.tx(1340,301,'G A L A T A',27,INK,'middle',SER,sp=5)
        d.tx(544,1051,'W E S T E R N    H I L L S',26,INK,'middle',SER,sp=3,halo=4,bg='#bbca9d')
        d.tx(1472,1180,'F I R S T    H I L L',23,INK,'middle',SER,sp=2.5,halo=4)
        d.tx(174,745,'Blachernai',28,TEXT,f=SER,halo=5)
        for n,t in [(1050,'Upper Horn'),(2160,'Orchards'),(3290,'Long reach'),(4350,'Working landings'),(5280,'Headland')]:
            x,y=f(coast(n))
            if n==4350:d.leader((x,y),(x-68,y+61),(x-210,y+61),t,19)
            elif n==5280:d.leader((x,y),(x+35,y-44),(x+18,y-44),t,19)
            else:d.tx(x,y+53,t,20,TEXT,'middle',b=True,halo=5)
        labels=[(1710,628),(1708,785),(1718,858),(1706,925),(1556,1022),(1422,1042),(1223,1126),(954,1056),(915,808),(733,913)]
        for u,(x,y)in zip(MARK,labels):
            col=RUST if u['code']=='03'else DEEP
            x0,y0=f([u['box_x'],u['box_y']])
            d.dot(x0,y0,6,col,WHITE,1.5);d.line(x0,y0,x,y,col,1.7)
            d.tag(x,y,u['code'],col,19)
        arrow_n(d,160,332)
        d.bar(169,1273,K,4,1000)
        d.tx(169,1310,'1∶12 500',20,INK,b=True,halo=5)
    d.rect(X,Y,W,H,NONE,INK,1.2)
    d.sub(1888,265,'Key to the front')
    d.tx(1890,314,'No.',18,SUB,b=True);d.tx(1952,314,'Landmark',18,SUB,b=True)
    d.tx(2215,314,'Yaw',18,SUB,'end',b=True);d.tx(2332,314,'Top H',18,SUB,'end',b=True)
    labels=['Goths','Eirene','Hagia Sophia','Justinian','Carceres','Constantine','Taurus','Valens','Pantokrator','Apostles']
    for j,(u,label)in enumerate(zip(MARK,labels)):
        y=367+j*49
        col=RUST if j==2 else DEEP
        d.line(1889,y-34,2334,y-34,RULE,1)
        d.tag(1910,y-8,u['code'],col)
        d.tx(1950,y,label,21,col,b=(j==2))
        d.tx(2215,y,num(u['yaw_box_deg'],1)+'°',20,INK,'end',MONO)
        d.tx(2333,y,num(u['h_top'],2),20,INK,'end',MONO)
    d.line(1889,827,2334,827,RULE)
    d.p(1889,865,'Yaw from the jetty to the centre of each source envelope. H marks its top before nearer roofs hide it.',436,21,SUB,30)
    d.sub(1889,979,'Ground above water')
    for i,h in enumerate([0,6,15,25,35,45,55,65,75]):
        x=1889+i*49;d.rect(x,1003,49,23,['#ece2c8','#e7debd','#d7d4ae','#c0cba6','#b2c29a','#a2b58f','#8ea687','#84997d','#788f73'][i]);d.tx(x+24,1051,str(h),18,TEXT,'middle',MONO)
    d.sub(1889,1114,'Reading the plan')
    for i,(col,t)in enumerate([(RUST,'Ridge roofs traced in the model'),('#886c4d','Further street groups'),(TEAL,'Game water edge'),(INK,'Chain and terminal works')]):
        y=1161+i*40;d.rect(1889,y-14,30,10,col);d.tx(1935,y,t,21,TEXT)
    d.p(68,1403,'01   Approach eyes',432,22,INK,b=True)
    d.p(68,1442,'The dashed approach links camera samples. It does not set out a new road.',625,21)
    d.p(802,1403,'02   City coordinates',480,22,INK,b=True)
    d.p(802,1442,'X increases right and Y down. The centre of the great dome is (0, 0). Grid spacing 500 m.',667,21)
    d.p(1576,1403,'03   Separate scenery',460,22,INK,b=True)
    d.p(1576,1442,'Leave the player bank, fort and chain clear. Keep the outer city behind the inhabited waterfront.',717,21)
    d.save('Banks')
if __name__=='__main__':chart()
