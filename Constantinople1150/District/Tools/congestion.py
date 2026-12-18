"""Long dwell near a junction plus passing checks. All movement comes from
the player or the scripted walkers.
"""
from street import *
def challenges():
    for name,initial,stops in [
        ('MarketWatch',(-68.811,-3.331,-.018,0.,30),[80,90,90,90,90,90,70]),
        ('Standstill',(-47.,1.,0,4,-14),[100,100,100,100,100,100])]:
        inspection(name,[view('_Minute'+str(i),*initial,wait,i==0) for i,wait in enumerate(stops)])
if __name__=='__main__':challenges()
