"""Matched sheet comparison (system Python + Pillow). Same metric scale, no fitting. Usage: python Source/compare.py"""
import os
from PIL import Image, ImageDraw
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); DR=os.path.join(R,'../../drawings/v2')
# sheet, crop centre in 3200 px sheet, sheet px/m, render, render px/m
J=[('02-Villa-and-Byre.png','02_Front_Matched02A',(574*1.6,625*1.6),(26.4,.26),+1,(24.8,4.2),17.),('02-Villa-and-Byre.png','03_Lane_Matched02B',(1411*1.6,625*1.6),(21.5,.26),-1,(20.6,4.2),14.),('03-Sections-and-Fabric.png','05_SectionS_Matched03S',(574*1.6,617*1.6),(26.4,.26),+1,(24.8,4.2),17.)]
for sh,rn,px,org,sg,cen,w in J:
    if not os.path.exists(f'{R}/Renders/{rn}.png'): print('skip, not rendered:',rn); continue
    d=Image.open(os.path.join(DR,sh)).convert('RGB'); r=Image.open(f'{R}/Renders/{rn}.png').convert('RGB'); W,H=r.size; k=W/w; s=52.55*1.6; cx=px[0]+sg*(cen[0]-org[0])*s; cy=px[1]-(cen[1]-org[1])*s; hw,hh=W/k*s/2,H/k*s/2
    c=d.crop((round(cx-hw),round(cy-hh),round(cx+hw),round(cy+hh))).resize((W,H),Image.LANCZOS); o=Image.new('RGB',(W*3,H),'white'); o.paste(c,(0,0)); o.paste(r,(W,0)); o.paste(Image.blend(c,r,.5),(2*W,0)); o.resize((W*3//2,H//2),Image.LANCZOS).save(f'{R}/Renders/Compare_{rn}.png'); print(rn)

# plan, sheet 01 at 48 px/m with (0,0) at sheet pixel (193.6,1800)
d=Image.open(os.path.join(DR,'01-Woodland-Arrival.png')).convert('RGB'); r=Image.open(f'{R}/Renders/04_Plan_Matched01A.png').convert('RGB'); W,H=r.size; k=W/49.; box=lambda x0,y0,x1,y1:(d.crop((round(193.6+48*x0),round(1800-48*y1),round(193.6+48*x1),round(1800-48*y0))),r.crop((round(W/2+(x0-16)*k),round(H/2-(y1-14.5)*k),round(W/2+(x1-16)*k),round(H/2-(y0-14.5)*k))))
for nm,b,px in (('Plan',(-2,-1,33,30),26),('Plan_Cottages',(-.5,5.5,13,29.3),60)):
    a,c=box(*b); s=(int((b[2]-b[0])*px),int((b[3]-b[1])*px)); a,c=a.resize(s,Image.LANCZOS),c.resize(s,Image.LANCZOS); o=Image.new('RGB',(s[0]*3,s[1])); o.paste(a,(0,0)); o.paste(c,(s[0],0)); o.paste(Image.blend(a,c,.5),(2*s[0],0)); o.save(f'{R}/Renders/Compare_{nm}.png'); print(nm)
def pair(name,a,b,la,lb):
    w=1200; a,b=[q.resize((w,int(q.size[1]*w/q.size[0])),Image.LANCZOS) for q in(a,b)]; o=Image.new('RGB',(2*w,max(a.size[1],b.size[1])+34),'white'); o.paste(a,(0,34)); o.paste(b,(w,34)); t=ImageDraw.Draw(o); t.text((10,10),la,fill='black'); t.text((w+10,10),lb,fill='black'); o.save(f'{R}/Renders/Compare_{name}.png'); print(name)
f=lambda p: Image.open(p).convert('RGB')
pair('Gables_05C',f(os.path.join(DR,'05-Gables-at-the-Spring.png')).crop((1378,355,3117,1333)),f(f'{R}/Renders/25_Walk_ThreeGables_Matched05C.png'),'Drawing 05 C','Model v2, same origin, yaw and 64 degree field')
for n,p in (('Ride_R_v1_v2','01_Ride_R'),):
    q=os.path.join(R,'../v1/Renders',p+'.png')
    if os.path.exists(q): pair(n,f(q),f(f'{R}/Renders/{p}.png'),'Model v1','Model v2')
