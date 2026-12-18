"""Fixed walking views for house and market comparisons. No marker geometry."""
from plots import *
def balcony(row,face,at,distance,height,roll,pitch,label,field=75):
    f,_=facades(row)[face]
    return stop(label,*f.pt(at,distance,height),pitch,f.a-90.+roll,2.77,True,False)+[float(field)]
def plan(folder):
    rows=json.loads((folder/'Scene'/'world.json').read_text('utf8'))['parcels']
    poses=[]
    for i,x,t,pitch,pan,label in [
            (1,-1.,6.12,21.,16.,'Baker'),
            (3,-2.92,4.26,22.,32.,'Cypress'),
            (5,2.7,5.8,21.,-23.,'DownHill'),
            (5,1.3,3.23,41.,-16.,'Trellis'),
            (6,1.73,2.155,3.,-13.,'Baskets'),
            (12,-1.,4.3,17.,18.,'Storehouse'),
            (17,-1.7,5.98,19.,22.,'Street'),
            (18,.48,3.72,15.,-77.,'Crossing'),
            (22,1.21,7.,19.,-18.,'West'),
            (25,.41,2.34,39.,24.,'Alley'),
            (27,.16,1.92,8.,-66.,'Jars'),
            (29,.12,1.77,52.,-12.,'Cloth'),
            (54,0.,6.86,14.,-3.,'Corner'),
            (60,-.73,5.113,17.,32.,'Steps'),
            (68,0.,8.13,16.,22.,'Well'),
            (72,2.41,6.12,14.,-34.,'Pillar'),
            (108,-1.31,8.47,19.,23.,'North'),
            (112,1.21,5.32,17.,-22.,'Cistern'),
            (121,.26,6.79,16.,-12.,'Fortune'),
            (217,-.413,3.062,22.,9.,'Mud'),
            (221,-1.53,8.,19.,43.,'Dyehouse')]:
        poses.append(balcony(rows[i],0,x,t,.003,pan,pitch,label,78))
    for i in [0,3,6,15,18,24,29,60,68,112,217]:
        r=rows[i]
        poses.append(balcony(r,r['door']['face'],r['door']['x']+.04,1.943,.005,-4.,-6.,'Knocker'+str(i),71))
    poses[0][6]=4.97
    inspection('Lintels',poses)
if __name__=='__main__':plan(OUT/'64_Lots')
