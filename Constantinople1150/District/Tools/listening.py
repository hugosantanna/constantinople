"""Same walk repeated for mix comparisons. The app records its own output."""
from stonework import *
def take(name,labels,wait=.387):
    group=json.loads((TESTS/(name+'.json')).read_text('utf8'))['stops']
    steps={r[0]:r for r in group}
    result=[]
    for i,k in enumerate(labels.split()):
        row=steps[k][:]
        row[0]='_'+k.lstrip('_')
        row[7]=not i
        row[6]=wait
        result.append(row)
    return result
def listen():
    trip=take('Enter','WalkUp')+take('Hearth','Yard Well Balcony _West First _Half Above Turn Crossing Pass Threshold Table Room Bed Coffer')+take('Passage','Fountains Cup OverWater Front')+take('Joined','Arrival Inside Light Curve _Centre King')+take('Terrace','Upper View Sea')
    trip[0][6]=3.01
    trip[-1][6]=4.513
    trip[-4][6]=3.219
    trip[18][6]=2.09
    inspection('Listening',trip)
    print('Listening',len(trip))
if __name__=='__main__':listen()
