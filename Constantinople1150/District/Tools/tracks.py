"""Check the centre-line clearance of ground-level walks between waypoints.
Print only problem segments, giving interpolated position in the church frame.
"""
from stonework import *
import cv2
def tracks(routes,path=OUT/'MapAll.npz'):
    info=np.load(path)
    u=info['unit'];x=info['x'];y=info['y']
    walk=info['open']&~info['base'];z=info['z']
    for name in routes:
        seq=json.loads((TESTS/(name+'.json')).read_text('utf8'))['stops']
        print(name,len(seq),'stops')
        for i,(label,X,Y,Z,_,__,t,warp,night,*rest) in enumerate(seq):
            count=max(1,round(2*hypot(X-seq[i-1][1],Y-seq[i-1][2])/u)) if i and not warp else 1
            a=np.linspace(seq[i-1][1:3] if i and not warp else (X,Y),(X,Y),count)
            if Z>.35 or (i and not warp and seq[i-1][3]>.35):
                print(' ',label,'multi-level, use in-engine test')
                continue
            j,k=np.rint((a-[x,y])/u).astype(int).T
            miss=np.flatnonzero(~walk[k,j])
            if miss.size:
                bad=a[miss]
                print(' ',label,'blocked',np.round(bad[0],2),np.round(bad[-1],2),'on',round(len(miss)*u*.5,2),'m')
            if abs(z[k[-1],j[-1]]-Z)>.139:
                print(' ',label,'floor',round(float(z[k[-1],j[-1]]),3),'expected',round(Z,3))
if __name__=='__main__':tracks(sys.argv[1:])
