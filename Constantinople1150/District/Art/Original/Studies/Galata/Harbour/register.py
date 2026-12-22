from pen import *
from layout import *
def eight():
 d=Sheet('08','Set-out and building kit','Coordinates mark the centre of each plan at sill height. Yaw is clockwise in the plan. Ridge Z refers to game sea level.','Dimensions & finishes')
 d.small(65,245,'01   /   Main building masses     •     Roof projection measured from finished wall or outer frame grid')
 xs=[83,165,432,516,663,807,926,1056,1185,1310,1445,1727,1875,2012,2199]
 heads=['ID','Use','Kit','Centre X','Centre Y','Yaw','Width','Depth','Floor Z','Eaves','Roof','Pitch','Edge','Rise','Ridge Z']
 d.rect(64,281,2273,55,ink)
 for x,t in zip(xs,heads):d.tx(x,318,t,21,white,b=1)
 for j,b in enumerate(buildings):
  y=374+j*44
  d.rect(64,y-34,2273,44,wash if j%2 else cream)
  data=[b['id'],b['use'],b['kit'],fnum(anchors[b['id']][0]),fnum(anchors[b['id']][1]),lab(f"{anchors[b['id']][2]:+d}°"),fnum(b['width']),fnum(b['depth']),znum(b['ffl']),fnum(b['eaves']),{'hip':'Hip','gable':'Gable along X','long gable':'Gable along Y'}[b['form']],f"{b['pitch']*100:.0f}%",fnum(b['overhang']),f"{b['ridge']-b['eaves']:.3f}",f"+{b['ridge_z']:.3f}"]
  for k,(x,t)in enumerate(zip(xs,data)):d.tx(x,y,t,21,teal if k in [0,5,8,14]else ink,F=sans if k in [0,1,2,10]else mono,b=k in[0,2,5,8,14])
 d.line(64,976,2336,976,rule)
 d.tx(66,1012,'Width follows the local X axis. Depth runs inland from the front door along local −Y. The first and last frames define the depth of B1.',21,ash)
 d.line(65,1050,2336,1050,rule)
 for x in [802,1567]:d.line(x,1084,x,1558,rule)
 for x,txt,n,lines in [(66,'House and workshop','02    /    Wall types',[('H','M1 has 0.45 lower walls and 0.28 above a timber floor at +3.30 from its sill. The arched windows rise to 5.52 above the sill.'),('R','House with the upper floor at 3.00. The M2 and W3 projecting rooms keep 2.72 beneath the floor. Their fronts step out 1.30 and 1.17.'),('W','Single-storey workshop. Set 0.45 rubble walls behind a 3.65 loading opening and a 1.10 door.')]),
 (842,'Open working frames','03    /    Roofs and yards',[('B','Five hull-shed bents at 3.60 centres. Two low timber rails support the hull. Keep clear of the stone quay return.'),('S','The silk gallery opens onto a sheltered court. Frame with 0.24 posts and a rear screen. The dry hides stay beyond the hull shed.'),('P','The masonry terraces carry the level streets. A lamp or jar belongs in a recess, clear of passing panniers.')]),
 (1605,'Material cues','04    /    Evidence & finish',[('01','Cream lime over bonded rubble. Let worn corners show red brick and yellow stone. Keep the narrow upper windows deep in shade.'),('02','Clay cover tiles on pitched timber. Leave the porch posts exposed. Ochre linen and madder silk mark different trades.'),('03','The fort and game ground anchor the plan. Work at silk and hides has period support. The buildings and exact locations are conjectural.')])]:
  d.small(x,1107,n);d.subhead(x,1160,txt)
  yy=1214
  for num,t in lines:
   d.tag(x+23,yy-8,num,teal,17)
   yy=d.paragraph(x+62,yy,t,625,21,29,ink)+24
 d.save('08-Setout')
if __name__=='__main__':eight()
