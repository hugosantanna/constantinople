from pathlib import Path
import cv2, numpy as np
root=Path(__file__).resolve().parents[1]
for stem in ['Fountain-Unreal','Fountain-Close','Fountain']:
    clip=root/'Preview'/(stem+'.mp4')
    if not clip.exists():continue
    reader=cv2.VideoCapture(str(clip))
    frames=[]
    while True:
        ok,img=reader.read()
        if not ok:break
        frames.append(cv2.resize(cv2.cvtColor(img,cv2.COLOR_BGR2GRAY),(640,360),interpolation=cv2.INTER_AREA))
    fps=reader.get(cv2.CAP_PROP_FPS)
    assert len(frames)==4*fps
    a=np.array(frames,dtype='f')
    step=np.abs(a-np.roll(a,1,axis=0))
    motion=step.mean(axis=(1,2))
    print(stem,'frames',len(a),'avg',round(float(motion.mean()),3),'wrap',round(float(motion[0]),3),'peak',round(float(motion.max()),3),'min',round(float(motion.min()),3))
    assert motion.min()>.09 and motion.max()<motion.mean()*3
    assert a.std(axis=0)[150:265,120:440].mean()>.85
    reader.release()
