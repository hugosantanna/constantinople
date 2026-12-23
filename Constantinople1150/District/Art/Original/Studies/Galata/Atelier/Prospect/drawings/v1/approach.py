from profile import *

def tests():
    rows=[];a=next(q for q in LAMPS if q['id']=='L01')
    loc=(a['x'],a['y'],a['h'])
    t=np.linspace(0,1,201)
    for name,e in EYES.items():
        yaw,pitch,r=ray([0,0,96.36015],e)
        b,h,d=ray(loc,e)
        # Numerical clearance to lower lead edge. Foreground trees need their own in-game check.
        p=e[:2]*(1-t[:,None])
        clearance=e[2]+(79.03-e[2])*t-terrain(p)
        rows.append(dict(origin=name,x=round(e[0],5),y=round(e[1],5),h=round(e[2],5),dome_deg=round(yaw,5),
                      pitch_deg=round(pitch,5),distance=round(r,4),gate_light_deg=round(b,5),gate_light_pitch=round(h,5),
                      gate_to_dome_deg=round(yaw-b,5),min_clearance_ground=round(float(clearance.min()),3)))
    records(S/'Eyes.csv',rows)
    return {q['origin']:q for q in rows}
def canopy(d,x,y,w,height):
    # Schematic foreground, never included in the distant work.
    rng=random.Random(831)
    with d.clip(x,y,w,height):
        for start,sign in [(x,1),(x+w,-1)]:
            for i in range(9):
                dx=i*16
                h=height*(.65-.058*i)+rng.uniform(-25,12)
                c=hexmix('#254336','#617055',i/13)
                for j in range(4):
                    X=start+sign*(dx+rng.uniform(-25,20));Y=y+h*rng.uniform(-.35,.55)
                    r=rng.uniform(20,55)
                    pts_=[]
                    for a in np.linspace(0,2*pi,14):
                        b=r*rng.uniform(.64,1.24)
                        pts_.append((X+b*cos(a),Y+b*sin(a)))
                    d.poly(pts_,c,NONE,a=.82)
            d.lines([(start,y+height),(start+sign*16,y+height*.36),(start+sign*111,y)],'#403f2e',12)
            d.lines([(start,y+height*.65),(start+sign*64,y+height*.27),(start+sign*156,y+14)],'#4d4b38',5)
def plate():
    test=tests()
    d=Sheet(3,'The turn below the trees','Hold the same 26°–63° field through three stages of the descent. Compare the near gate with the distant dome.','Moving eyes','Linear bearing strips   ·   Level datum   ·   Dotted lines at the two sightlines   ·   Tree cover is a framing study')
    for j,(name,title,note) in enumerate([
        ('SurveyReveal','The first opening','Frame the two domes and leave sky over the lead.'),
        ('Saddle','The turn above the market','The nearer gate passes almost under the dome.'),
        ('Jetty','The last boards','The gate now reads well to the left of the dome.')]):
        z=test[name];Y=287+j*414
        d.title(68,Y-28,title)
        d.tx(1606,Y-29,note,21,SUB,'end')
        g=Strip(d,name,68,Y,1538,334,26,63,Y+[138,205,234][j]);g.draw()
        if j==0:canopy(d,68,Y,1538,334)
        dx=g.px(z['dome_deg']);lx=g.px(z['gate_light_deg'])
        dy=g.py(z['pitch_deg']);ly=g.py(z['gate_light_pitch'])
        d.line(dx,Y+19,dx,Y+300,RUST,1.8,'5 5')
        d.line(lx,Y+30,lx,Y+295,DEEP,1.5,'6 6')
        d.dot(dx,dy,4.8,RUST,BONE,1.4)
        d.dot(lx,ly,4.8,BRASS,INK,1.3)
        d.lines([(dx,dy-8),(dx+39,Y+34),(dx+117,Y+34)],RUST,1.6)
        d.tx(dx+45,Y+26,'Hagia Sophia',18,RUST,b=True,halo=4,bg='#d6e4e4')
        d.lines([(lx,ly+8),(lx-32,Y+291),(lx-98,Y+291)],WHITE,1.6)
        d.tx(lx-102,Y+297,'G1',18,WHITE,'end',b=True,halo=4,bg=DEEP)
        d.tx(1582,Y+307,'Eye     +'+num(z['h'],2)+' m',19,WHITE,'end',MONO,True,halo=5,bg=DEEP)
        d.rect(68,Y,1538,334,NONE,INK,1.3)
    x=1665
    d.sub(x,261,'Parallax check')
    d.p(x,311,'As the eye descends, the sea gate moves farther across the view than the great dome. Keep each on its original ground line.',638,23,TEXT,34)
    d.line(x,435,2335,435,RULE)
    for xx,t in [(x,'Eye'),(2023,'G1'),(2180,'Dome'),(2332,'Gap')]:
        d.tx(xx,476,t,21,TEAL,'start' if xx==x else 'end',b=True)
    for k,(key,t) in enumerate([('SurveyGlimpse','Glimpse'),('SurveyReveal','First opening'),('SurveyRidge','Ridge'),('Saddle','Turn'),('Step','Market stair'),('West','West quay'),('East','East quay'),('Jetty','Landing')]):
        r=test[key];y=526+k*49;col=RUST if k in [1,3,7]else INK
        d.line(x,y-33,2335,y-33,RULE,1.2)
        d.tx(x,y,t,22,col,b=True)
        for xx,v in [(2023,r['gate_light_deg']),(2180,r['dome_deg']),(2333,r['gate_to_dome_deg'])]:
            d.tx(xx,y,num(v,2)+'°',22,col,'end',MONO)
    d.sub(x,970,'Movement test')
    d.p(x,1019,'At the turn G1 should lie just under one degree left of the church. On the jetty the gap opens to five degrees. The sail can cross this line independently.',635,22,TEXT,33)
    d.sub(x,1205,'Look through the opening')
    d.p(x,1251,'The tree edges here indicate a desired aperture only. Check the actual foliage and the rider’s camera in the game. Keep the view uncluttered between the gate and the church.',627,22,TEXT,33)
    d.line(65,1474,2335,1474,RULE)
    d.tx(65,1504,'Bearings refer to the lamp above the entrance and the top of the dome cross. The two upper strips use projected roof heights. Only the landing has a full trace.',20,SUB)
    d.save('Descent')
if __name__=='__main__':plate()
